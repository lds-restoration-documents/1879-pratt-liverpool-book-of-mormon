#!/usr/bin/env python3
"""Flag places where the transcription disagrees with a local tesseract OCR of the scan (main text only).

Each source/NNN.jpg is enlarged 4x, cut off above the footnote rule, OCR'd (cached in work/ocr/) and compared with the
page file (running head and text; footnotes, reference marks, footer, comments and markdown are left out). Two lists
are made, because the OCR of these small images is noisy:
  blocks: runs of 4 or more differing characters, compared with spaces removed (dropped lines, phrases, longer words);
  words:  single-word differences where both readings are dictionary words, or a short word is missing on one side.
Nothing is edited. Writes work/ocr/summary.tsv, work/ocr/diffs.tsv (image, kind, transcription, ocr).
Needs Pillow and tesseract.  Usage: ~/.venvs/lds-transcribe/bin/python tools/ocr_diff.py [--pages 1-631] [--force]
"""
import argparse
import difflib
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelist  # noqa: E402
from prepare_images import SOURCE, parse_pages  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'work' / 'ocr'
WORDS = set()
for _f in ('/usr/share/dict/web2', '/usr/share/dict/words'):
    try:
        WORDS |= {l.strip().lower() for l in open(_f, errors='ignore')}
    except OSError:
        pass
SUFFIXES = ('', 's', 'es', 'ed', 'd', 'ing', 'eth', 'th', 'est', 'st')


def is_word(w):
    return any(w.endswith(s) and (w[:len(w) - len(s)] in WORDS or w[:len(w) - len(s)] + 'e' in WORDS) for s in SUFFIXES)


def tok(text):
    return re.findall(r'[a-z0-9]+', text.lower().replace("'", '').replace('’', ''))


def page_tokens(n):
    t = (pagelist.PAGES_DIR / f'page-{n:03d}.md').read_text(encoding='utf-8')
    t = t.split('### Footnotes')[0]
    t = re.sub(r'<!--.*?-->|<sup>.*?</sup>|\[illegible\]|(?m:^Footer:.*$)', '', t, flags=re.S)
    return tok(t.replace('**Header:**', ' ').replace('*', ''))


def footnote_top(im):
    """Row (in source pixels) of the first long horizontal rule below the top fifth of the page, or the full height."""
    bw = im.point(lambda v: 255 if v < 140 else 0)
    w, h = bw.size
    px = bw.load()
    for y in range(int(h * 0.2), int(h * 0.97)):
        run = 0
        for x in range(w):
            run = run + 1 if px[x, y] else 0
            if run > w * 0.55:
                return y
    return h


def ocr_page(n, force):
    f = OUT / f'p{n:03d}.txt'
    if f.exists() and not force:
        return f.read_text(encoding='utf-8')
    im = Image.open(SOURCE / f'{n:03d}.jpg').convert('L')
    cut = footnote_top(im)
    im = im.crop((0, 0, im.width, cut))
    png = OUT / f'tmp{n}.png'
    im.resize((im.width * 4, im.height * 4), Image.LANCZOS).save(png)
    psm = '3' if n <= 8 else '6'  # the title page and CONTENTS columns need layout analysis
    out = subprocess.run(['tesseract', str(png), 'stdout', '--psm', psm], capture_output=True, text=True,
                         env={'OMP_THREAD_LIMIT': '1', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}).stdout
    png.unlink()
    out = re.sub(r'-\s*\n\s*', '', out)
    f.write_text(out, encoding='utf-8')
    return out


def compare(a, b):
    """a, b = token lists of transcription and OCR. Returns [(kind, transcription context, ocr context)]."""
    found = []
    x, y = ''.join(a), ''.join(b)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op == 'equal' or max(i2 - i1, j2 - j1) < 4:
            continue
        if op == 'insert':  # extra OCR text counts only if it contains a real word (a possible dropped word)
            frag = y[j1:j2]
            if not any(frag[k:k + m] in WORDS for k in range(len(frag)) for m in range(4, 9) if k + m <= len(frag)):
                continue
        found.append(('block', x[max(0, i1 - 15):i1] + '[' + x[i1:i2] + ']' + x[i2:i2 + 15],
                      y[max(0, j1 - 15):j1] + '[' + y[j1:j2] + ']' + y[j2:j2 + 15]))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    ops = sm.get_opcodes()
    for k, (op, i1, i2, j1, j2) in enumerate(ops):
        # only differences with two agreeing words on each side, so that garbled OCR lines are skipped
        if op == 'equal' or k == 0 or k == len(ops) - 1:
            continue
        if min(ops[k - 1][2] - ops[k - 1][1], ops[k + 1][2] - ops[k + 1][1]) < 2:
            continue
        t, o = a[i1:i2], b[j1:j2]
        if len(t) > 2 or len(o) > 2 or ''.join(t) == ''.join(o):
            continue
        if all(is_word(w) and (len(w) > 1 or w in 'aio') for w in t + o):
            found.append(('word', ' '.join(a[i1 - 3:i1] + ['[' + ' '.join(t) + ']'] + a[i2:i2 + 3]),
                          ' '.join(b[max(0, j1 - 3):j1] + ['[' + ' '.join(o) + ']'] + b[j2:j2 + 3])))
    return found


def one(args):
    n, force = args
    a = page_tokens(n)
    if len(a) < 20:
        return n, len(a), None
    return n, len(a), compare(a, tok(ocr_page(n, force)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pages', default='1-631')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--jobs', type=int, default=6)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(args.jobs) as pool:
        results = pool.map(one, [(n, args.force) for n in parse_pages(args.pages)])
    with open(OUT / 'summary.tsv', 'w') as s, open(OUT / 'diffs.tsv', 'w') as d:
        s.write('image\twords\tblocks\tword_diffs\n')
        for n, size, found in results:
            if found is None:
                continue
            s.write(f'{n}\t{size}\t{sum(f[0] == "block" for f in found)}\t{sum(f[0] == "word" for f in found)}\n')
            for kind, t, o in found:
                d.write(f'{n}\t{kind}\t{t}\t{o}\n')
    done = [r for r in results if r[2] is not None]
    print(f'{len(done)} images compared; {sum(f[0] == "block" for r in done for f in r[2])} blocks, '
          f'{sum(f[0] == "word" for r in done for f in r[2])} word differences -> {OUT / "diffs.tsv"}')


if __name__ == '__main__':
    main()
