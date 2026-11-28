#!/usr/bin/env python3
"""Build the sparse plain-text file (Book of Mormon text only) from book-of-mormon-1879.md.

Keeps book titles, chapter headings and paragraphs (with their verse numbers) from the page ranges that hold the
Book of Mormon proper, plus the title page (image 001: "An account written by the hand of Mormon upon
plates taken from the plates of Nephi ... Moroni"), which was translated from the plates; the imprint paragraphs
on it (translator, edition, printer, publishers, year) are dropped. Also dropped: the title-page verso, the
testimonies, the CONTENTS, the printer's imprint after the text (the imprint), and any paragraph that is only an end marker such as FINIS.

The compiled Markdown carries <!-- page NNN --> markers, which this script uses
to decide what is in range. PAGE_RANGES is specific to the scan (PDF page
numbers, not printed folios): see transcription-notes.md §1.

Writes two files: book-of-mormon-1879-sparse.txt (verse numbers removed) and
book-of-mormon-1879-sparse-verses.txt (verse numbers kept).

Usage:  python3 tools/make_sparse.py [--md FILE] [--out FILE] [--out-verses FILE] [--verbose]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelist  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# Inclusive image-number ranges kept: the title page (001, which also carries the abridgment translated from the plates)
# and the text from image 009 (1 Nephi, printed p. 1) through image 631 (end of Moroni, printed p. 623). Outside it: the
# testimonies (002), the CONTENTS (003-008) and the blank leaves (632-638).
# PROVISIONAL until the pages are transcribed: confirm against the page files.
PAGE_RANGES = [(1, 1), (9, 631)]

# On the title page, the paragraphs of the 1879 imprint are dropped (they start with these words).
TITLE_PAGE = 1
IMPRINT_PREFIXES = ('TRANSLATED BY', 'DIVISION INTO', 'BY ORSON', 'ELECTROTYPE', 'LIVERPOOL', 'PRINTED AND', '1879')  # PROVISIONAL: check against page-001.md

END_MARKERS = re.compile(r'\*?(THE END[.,]?|FINIS[.,]?)\*?', re.I)


def in_range(pg):
    return pg is not None and any(a <= pg <= b for a, b in PAGE_RANGES)


def annotate(md_text):
    """Split into paragraphs, each tagged with the image it starts on."""
    page = None
    items = []
    for p in md_text.split('\n\n'):
        ms = re.findall(r'<!-- page (\d+)[ab]? -->', p)
        clean = re.sub(r'\s*<!-- page \d+ -->\s*', ' ', p).strip()
        if ms and p.startswith('<!-- page'):
            page = int(ms[0])
        if clean:
            items.append((page, clean))
        if ms and not p.startswith('<!-- page'):
            page = int(ms[-1])
    return items


def plain(l):
    l = l.replace('**', '').replace('*', '')
    l = re.sub(r'^#{1,6}[ \t]+', '', l)
    l = re.sub(r'</?[a-zA-Z][^>]*>', '', l)
    return re.sub(r'(?<=\S) {2,}(?=\S)', ' ', l).strip()


VERSE_NUM = re.compile(r'^\d+\.\s+')


def strip_verse(p):
    return VERSE_NUM.sub('', p, count=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--md', default=str(ROOT / 'book-of-mormon-1879.md'))
    ap.add_argument('--out', default=str(ROOT / 'book-of-mormon-1879-sparse.txt'))
    ap.add_argument('--out-verses', default=str(ROOT / 'book-of-mormon-1879-sparse-verses.txt'))
    ap.add_argument('--verbose', action='store_true', help='list the paragraphs that were dropped')
    args = ap.parse_args()

    if not PAGE_RANGES:
        raise SystemExit('PAGE_RANGES is empty: set the Book of Mormon page ranges at the top of this script first.')

    items = annotate(pagelist.strip_frontmatter(Path(args.md).read_text(encoding='utf-8')))
    kept, dropped = [], []
    for pg, p in items:
        if (in_range(pg) and not END_MARKERS.fullmatch(p.strip())
                and not (pg == TITLE_PAGE and p.lstrip('*').startswith(IMPRINT_PREFIXES))):
            kept.append(p)
        else:
            dropped.append((pg, p))
    for out, fn, variant in ((args.out, strip_verse, 'sparse, no verse numbers'), (args.out_verses, lambda p: p, 'sparse, with verse numbers')):
        text = '\n\n'.join(q for q in (fn(plain(p)) for p in kept) if q) + '\n'
        text = pagelist.txt_header(variant) + re.sub(r'\n{3,}', '\n\n', text)
        Path(out).write_text(text, encoding='utf-8')
        print(f'kept {len(kept)} paragraphs, dropped {len(dropped)}, {len(text.split())} words -> {out}')
    if args.verbose:
        for pg, p in dropped:
            print(pg, p[:70])


if __name__ == '__main__':
    main()
