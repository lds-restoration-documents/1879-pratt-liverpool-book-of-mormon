"""Page-file naming and printed order for the 1879 transcription (shared by the build tools).

Files are `page-NNN.md` (NNN = image number in source/). `main_order()` gives the files in printed order.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES_DIR = ROOT / 'book-of-mormon-1879-pages'

# No duplicate or moved leaves are known yet; fill these in if the survey finds any (see 1852 tools/pagelist.py for the mechanism).
SKIP = set()
MOVE_AFTER = {}
MOVED = set()

LABEL_RE = re.compile(r'page-(\d{3}[ab]?)\.md$')


def label(path):
    """'154a' for page-154a.md, '021' for page-021.md."""
    m = LABEL_RE.search(str(path))
    if not m:
        raise ValueError(f'not a page file: {path}')
    return m.group(1)


def pdf_number(lab):
    """PDF page number (int) of a label ('154a' -> 154)."""
    return int(lab[:3])


def all_files(pages_dir=PAGES_DIR):
    """Every page file in PDF order (154, 154a, 154b, 155, ...)."""
    return sorted(Path(pages_dir).glob('page-*.md'), key=lambda p: (pdf_number(label(p)), label(p)))


def main_order(pages_dir=PAGES_DIR):
    """Page files in printed order, each printed page once (twin copies skipped, 243-244 moved after 234)."""
    files = {label(p): p for p in all_files(pages_dir)}
    out = []
    for lab, p in files.items():
        n = pdf_number(lab)
        if n in SKIP or n in MOVED:
            continue
        out.append(p)
        for m in MOVE_AFTER.get(n, []):
            q = files.get(f'{m:03d}')
            if q is not None:
                out.append(q)
    return out


def header_folio(path):
    """The printed folio from the running head of a page file, or None (roman or missing)."""
    t = Path(path).read_text(encoding='utf-8')
    m = re.search(r'(?m)^\*\*Header:\*\*\s*(.*)$', t)
    if not m:
        return None
    parts = [re.sub(r'<!--.*', '', x).strip() for x in m.group(1).split('|')]
    for x in (parts[0], parts[-1]):
        if re.fullmatch(r'\d+|[ivxl]+\.?', x, re.I):
            return x.rstrip('.')
    return None


def strip_frontmatter(t):
    """Remove the YAML frontmatter block that compile_markdown.py puts at the top of book-of-mormon-1879.md."""
    if t.startswith('---\n'):
        end = t.find('\n---\n', 4)
        if end != -1:
            return t[end + 5:].lstrip('\n')
    return t


REPO_URL = 'https://github.com/lds-restoration-documents/1879-pratt-liverpool-book-of-mormon'


def txt_header(variant=''):
    """One-line header for the .txt outputs, followed by a blank line. variant: '' (full) or e.g. 'sparse, no verse numbers'."""
    v = variant + ', ' if variant else ''
    return f'# The Book of Mormon (Liverpool, 1879) ({v}AI draft, no full human proofread) - {REPO_URL}\n\n'
