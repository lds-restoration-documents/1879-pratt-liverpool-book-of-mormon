#!/usr/bin/env python3
"""Build printer-typos.md: a catalog of the likely printer's slips in the 1879 text.

The list is curated below (SECTIONS), each entry tied to its image number(s); every entry was looked up on the page
image before it was listed. Printed folios and context snippets come from the current book-of-mormon-1879.md. The script
fails loudly if an entry is no longer found where the list says it is. See `--candidates` for the dictionary scan that
the list was triaged from.

Usage:
  python3 tools/make_typo_catalog.py [--md FILE] [--out FILE]
  python3 tools/make_typo_catalog.py --candidates     # words not in /usr/share/dict, with counts and images
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelist  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIRST, LAST = 9, 631  # images with Book of Mormon text


def e(printed, should, images, note='', context=None):
    """printed form; expected form; image numbers; note; text to search for when `printed` alone is ambiguous."""
    return printed, should, [images] if isinstance(images, int) else images, note, context or printed


# (title, introduction, entries)
SECTIONS = [
    ('Letters dropped, added or wrong', '', [
        e('grieviously', 'grievously', 105, 'extra i'),
        e('Counselior', 'Counsellor', 105, 'i added, one l; `counsellor` is printed on image 97'),
        e('comfortedest', 'comfortedst', 110, 'extra e'),
        e('witholding', 'withholding', 180, 'one h'),
        e('arriven', 'arrived', 193, 'wrong ending'),
        e('bablings', 'babblings', 244, 'one b'),
        e('shublons', 'shiblons', 273, 'u for i; `shiblon` is printed above'),
        e('Mow', 'Now', 369, 'M for N'),
        e('fraid', 'afraid', 421, 'no a; the word begins a line'),
        e('dilligence', 'diligence', 498, 'extra l'),
        e('Jordon', 'Jordan', 565, 'the city; the river is printed `Jordan`'),
    ]),
    ('Running heads', '', []),
    ('Grammar kept as printed',
     'Wrong verb forms of the kind found throughout early editions. They are the wording of the text rather than '
     'compositors\' slips, and are listed for reference only.', [
        e('had came', 'had come', 19), e('had spake', 'had spoken', 76), e('had began', 'had begun', [223, 396, 400, 447]),
        e('have went', 'have gone', 279), e('had wrote', 'had written', 379), e('has fell', 'has fallen', 384),
        e('have took', 'have taken', 408), e('had gave', 'had given', 409), e('had shook', 'had shaken', 451),
        e('have wrote', 'have written', 489), e('were shook', 'were shaken', 503), e('had smote', 'had smitten', 616),
    ]),
]

# Running heads are not in the combined text, so they are checked against the page files: (printed, should, image, note).
HEADS = [('158', '156', 164, 'wrong folio; the last digit is worn'),
         ('BOCK OF ALMA.', 'BOOK OF ALMA.', 406, 'C for O')]

NOT_INCLUDED = """## Not included

- **Period and British spellings:** `shew`/`shewn`, `burthen`, `centre`, `sepulchre`, `marvellous`, `labour`, `favour`, `honour` and the like, `fulness`, `stedfastness`, `wilfulness`, `immoveable`, `moulten`, `cimeter`, `engraven`, `discernable`, and the Old English verb forms.
- **Intentional or ordinary wording:** `nor any manner of ites` (image 553) and repeated words such as `had had` and `the Lord, the Lord`.
- **Names** that differ from one another but where it is not clear that either is a slip (`Corom`/`Corum`, `Amoron`).
- **Worn or missing letters:** damaged letters, and letters worn away altogether (written `◊`); see `uncertain-log.md`.
- **`n` that looks like `u`:** read as `n` (owner rule), since the scan drops the thin arch of the letter.
- **Damage to the scan,** such as the cut-off line starts on image 579.
- **Punctuation, reference letters and footnotes.** The small digits and marks cannot be judged reliably from this scan.
"""


def load(md):
    raw = pagelist.strip_frontmatter(md.read_text(encoding='utf-8'))
    parts = re.split(r'<!-- page (\d+) -->', raw)
    return {int(parts[i]): re.sub(r'\s+', ' ', re.sub(r'<!--.*?-->', '', parts[i + 1], flags=re.S)).strip()
            for i in range(1, len(parts), 2)}


def printed_folio(image):
    return pagelist.header_folio(pagelist.PAGES_DIR / f'page-{image:03d}.md') or '—'


def snippets(text, printed, context):
    """Context for each occurrence of `context`, with `printed` inside it in bold."""
    rx = re.compile(r'(?<![A-Za-z])' + re.escape(context) + r'(?![A-Za-z])')
    for m in rx.finditer(text):
        start = m.start() + context.rindex(printed)
        end = start + len(printed)
        a, b = max(0, start - 38), min(len(text), end + 30)
        s = text[a:start] + '**' + printed + '**' + text[end:b]
        yield ('…' if a else '') + s.strip().replace('|', '\\|') + ('…' if b < len(text) else '')


def candidates(pages):
    words = {l.strip().lower() for l in open('/usr/share/dict/web2', errors='ignore')}
    suffixes = ('', 's', 'es', 'ed', 'd', 'ing', 'eth', 'th', 'est', 'st', 'ly', 'er', 'ers', 'ness', "'s")
    seen = defaultdict(list)
    for image, text in pages.items():
        if not FIRST <= image <= LAST:
            continue
        for w in re.findall(r'[A-Za-z]+', text):
            lw = w.lower()
            stems = [lw[:len(lw) - len(s)] for s in suffixes if lw.endswith(s)]
            if not any(x in words or x + 'e' in words for x in stems):
                seen[w].append(image)
    for w, images in sorted(seen.items(), key=lambda kv: (len(kv[1]), kv[0])):
        print(f'{w}\t{len(images)}\t{",".join(map(str, images[:6]))}')
    print(f'# {len(seen)} forms not in the dictionary (names and archaic words are expected)', file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--md', default=str(ROOT / 'book-of-mormon-1879.md'))
    ap.add_argument('--out', default=str(ROOT / 'printer-typos.md'))
    ap.add_argument('--candidates', action='store_true', help='list words not in the dictionary and exit')
    args = ap.parse_args()
    pages = load(Path(args.md))
    if args.candidates:
        candidates(pages)
        return

    header = '| Printed | Expected | Image | Printed p. | In context |\n|---|---|---|---|---|'
    body, counts, missing = [], {}, []
    for title, intro, entries in SECTIONS:
        rows = []
        for printed, should, images, note, context in entries:
            for image in images:
                found = list(snippets(pages.get(image, ''), printed, context))
                if not found:
                    missing.append((printed, image))
                for s in found:
                    rows.append((image, f'| `{printed}` | {should} | {image} | {printed_folio(image)} | {s}'
                                        f'{f" ({note})" if note else ""} |'))
        if title == 'Running heads':
            for printed, should, image, note in HEADS:
                page = (pagelist.PAGES_DIR / f'page-{image:03d}.md').read_text(encoding='utf-8')
                if printed not in page:
                    missing.append((printed, image))
                rows.append((image, f'| `{printed}` | {should} | {image} | {printed_folio(image)} | running head ({note}) |'))
        rows.sort(key=lambda r: r[0])
        counts[title] = len(rows)
        body.append(f'## {title} ({len(rows)})\n\n' + (intro + '\n\n' if intro else '') + header + '\n'
                    + '\n'.join(r for _, r in rows) + '\n')
    if missing:
        sys.exit(f'NOT FOUND, catalog not written: {missing}')

    total = sum(counts.values())
    intro = f"""# Printer's typos and misspellings in the 1879 Book of Mormon

Places where the 1879 Liverpool print appears to have a slip of the type, a misspelling or a wrong verb form, as the transcription records it: {total} occurrences, grouped by kind, each with its image number, printed page and context.

**How far to trust it.** The transcription keeps what is printed and corrects nothing. The candidates came from a dictionary scan of the whole text and from the comments in the page files, and each listed form was looked at again on the page image by the AI that built the list. No person has checked it. The source images are small (about 564x897 px), so some entries are uncertain. The list is **likely, not exhaustive:** a slip that happens to make another real word is only found where someone noticed it.

**Where to see the original.** Image numbers are those of the scan (`001`–`638`) and of the page files in `book-of-mormon-1879-pages/`. No images are included in this repository.

Generated by `tools/make_typo_catalog.py`.

"""
    Path(args.out).write_text(intro + '\n'.join(body) + '\n' + NOT_INCLUDED, encoding='utf-8')
    print(f'{total} occurrences -> {args.out}', counts)


if __name__ == '__main__':
    main()
