#!/usr/bin/env python3
"""Build HTML checklists (work/review/*.html) for the owner's decisions on the doubtful readings.

Items are every `uncertain` comment in the page files and every `disagreement` line in proofread-disagreements.md,
split into three checklists: text.html (words, punctuation, running heads; what reaches the combined outputs),
refmarks.html (superscript reference letters in the text) and footnotes.html (the cross-reference bands).

Each item quotes the page file verbatim and shows an image from the scan. For text items, tesseract is used only to
find the line to crop; if it cannot be found with confidence the whole page is shown. Footnote items show the page's
footnote band(s). Decisions are kept in the browser (localStorage) and exported as text. Output is under work/
(gitignored); no images go in tracked files. Needs Pillow and tesseract.

Usage:  ~/.venvs/lds-transcribe/bin/python tools/make_review_checklist.py
"""
import difflib
import hashlib
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelist  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'source'
OUT = ROOT / 'work' / 'review'
IMG = OUT / 'img'

SETS = {'text': ('T', 'Main text, punctuation and running heads'),
        'refmarks': ('R', 'Reference marks in the text'),
        'footnotes': ('F', 'Footnotes')}


def raw(p):
    return (pagelist.PAGES_DIR / f'page-{p:03d}.md').read_text(encoding='utf-8')


def clean(s):
    """Page-file text without comments, reference marks and markdown."""
    s = re.sub(r'<!--.*?-->|<sup>.*?</sup>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'[*#]|\*\*Header:\*\*', ' ', s)).strip()


def notes_start(t):
    i = t.find('### Footnotes')
    return len(t) if i < 0 else i


def is_refmark(q):
    """Is the comment about a superscript reference letter (not a punctuation mark)?"""
    if re.search(r'reference (mark|letter)|superscript|footnote mark|letter inferred|\b(mark|note letter) (is )?worn,', q, re.I):
        return True
    punct = re.search(r'comma|period|colon|point|stop\b', q, re.I)
    return not punct and bool(re.search(r'\bmark (before|ahead of|is)\b|\bthe mark \S{1,3} is\b|\bmark \d?[a-z]\b', q, re.I))


def uncertain_items():
    for f in pagelist.all_files():
        p = pagelist.pdf_number(pagelist.label(f))
        t = f.read_text(encoding='utf-8')
        for m in re.finditer(r'<!--\s*(uncertain.*?)\s*-->', t, flags=re.S):
            q = re.sub(r'\s+', ' ', m.group(1))
            line = t[t.rfind('\n', 0, m.start()) + 1:m.start()]
            if m.start() > notes_start(t):
                group = 'footnotes'
            elif is_refmark(q):
                group = 'refmarks'
            else:
                group = 'text'
            yield {'kind': 'uncertain', 'group': group, 'p': p, 'q': q, 'span': m.span(), 'head': line.startswith('**Header')}


def locate(p, q):
    """Span in the page file of the words a disagreement is about, or None. A verse number narrows the search."""
    t = raw(p)
    lo, hi = 0, notes_start(t)
    verse = re.search(r'\b(?:verse|vv?\.?)\s*(\d+)', q, re.I)
    paras = list(re.finditer(rf'(?m)^{verse.group(1)}\. .*$', t[:hi])) if verse else []
    if len(paras) == 1:
        lo, hi = paras[0].span()
    for quoted in sorted(re.findall(r'["`]([^"`]{2,})["`]', q), key=len, reverse=True):
        words = quoted.strip(' .,;:!?').split()
        if not words or (len(' '.join(words)) < 4 and len(paras) != 1):
            continue
        rx = r'(?<!\w)' + r'(?:\s|<!--.*?-->|<sup>.*?</sup>|\*)+'.join(map(re.escape, words)) + r'(?!\w)'
        hits = list(re.compile(rx, re.S).finditer(t, lo, hi))
        if len(hits) == 1:
            return hits[0].span()
    if len(paras) == 1:  # the start of the verse
        return lo, min(hi, lo + 40)
    return None


def disagreement_items():
    page, cur, found = None, None, []
    for line in (ROOT / 'proofread-disagreements.md').read_text(encoding='utf-8').split('\n'):
        m = re.match(r'### Page (\d+)', line)
        if m or line.startswith('#'):
            page, cur = (int(m.group(1)) if m else None), None
            continue
        m = re.match(r'\s*-\s*\**disagreements?\b\**\s*(.*)', line, re.I)
        if m and page:
            cur = {'kind': 'disagreement', 'p': page, 'q': m.group(1).lstrip(': '), 'span': None, 'head': False}
            found.append(cur)
        elif cur and re.match(r'\s{2,}\S', line):
            cur['q'] += ' ' + line.strip()
        else:
            cur = None
    for it in found:
        q = it['q']
        if re.search(r'foot ?note|\bfn\b|\bnote\b|\bband\b|\bentry\b', q, re.I):
            it['group'] = 'footnotes'
        elif is_refmark(q):
            it['group'] = 'refmarks'
        else:
            it['group'] = 'text'
        it['span'] = locate(it['p'], q)
        yield it


def excerpt(it):
    t = raw(it['p'])
    if not it['span']:
        return '<p class="cap">The spot could not be pinned to one place in the page file.</p>'
    a, b = it['span']
    s, e = max(0, a - 160), min(len(t), b + 120)
    while s and not t[s - 1].isspace():
        s -= 1
    while e < len(t) and not t[e].isspace():
        e += 1
    return (f'<p class="cap">From <code>page-{it["p"]:03d}.md</code>:</p><pre>{"…" if s else ""}{html.escape(t[s:a])}'
            f'<mark>{html.escape(t[a:b])}</mark>{html.escape(t[b:e])}{"…" if e < len(t) else ""}</pre>')


class Page:
    """The scan of one page at 4x, with OCR line positions (used only to place crops)."""

    def __init__(self, p, tmp):
        im = Image.open(SOURCE / f'{p:03d}.jpg').convert('L')
        self.p = p
        self.im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
        self.whole = f'img/p{p:03d}.jpg'
        im.resize((im.width * 2, im.height * 2), Image.LANCZOS).save(OUT / self.whole, quality=80)
        self.tmp = tmp
        self._lines = None

    @property
    def lines(self):
        if self._lines is None:
            self.im.save(self.tmp)
            tsv = subprocess.run(['tesseract', str(self.tmp), '-', '--psm', '3', 'tsv'], capture_output=True, text=True).stdout
            grouped = {}
            for row in tsv.split('\n')[1:]:
                f = row.split('\t')
                if len(f) == 12 and f[0] == '5':
                    grouped.setdefault(tuple(f[2:5]), []).append((int(f[7]), int(f[7]) + int(f[9]), f[11]))
            self._lines = [(min(w[0] for w in v), max(w[1] for w in v), norm(' '.join(w[2] for w in v)))
                           for v in grouped.values()]
        return self._lines

    def save(self, name, box):
        crop = self.im.crop(box)
        crop = crop.resize((crop.width * 3 // 4, crop.height * 3 // 4), Image.LANCZOS)
        crop.save(IMG / name, quality=85)
        return f'img/{name}'

    def line_crop(self, context, name):
        """Crop the line that best matches `context` and its neighbours, or None if no line matches well."""
        want = norm(context)
        if len(want) < 8:
            return None
        scored = []
        for top, bottom, text in self.lines:
            if len(text) >= 4:
                m = difflib.SequenceMatcher(None, want, text, autojunk=False)
                same = sum(b.size for b in m.get_matching_blocks() if b.size > 2)
                scored.append((same / min(len(want), len(text)), same, top, bottom))
        if not scored:
            return None
        share, same, top, bottom = max(scored, key=lambda x: (x[1], x[0]))
        if share < 0.5 or same < 8 or bottom - top > 200:
            return None
        return self.save(name, (0, max(0, top - 80), self.im.width, min(self.im.height, bottom + 80)))

    def bands(self):
        """Crops of the footnote band(s): below each long horizontal rule; the page foot if no rule is found."""
        w, h = self.im.size
        small = self.im.resize((w // 4, h // 4), Image.LANCZOS).point(lambda v: 255 if v < 140 else 0)
        sw, sh = small.size
        px = small.load()
        rules = []
        for y in range(int(sh * 0.2), int(sh * 0.97)):
            run = best = 0
            for x in range(sw):
                run = run + 1 if px[x, y] else 0
                best = max(best, run)
            if best > sw * 0.55 and (not rules or y - rules[-1] > 8):
                rules.append(y)
        if not rules:
            return [self.save(f'p{self.p:03d}_band.jpg', (0, int(h * 0.74), w, int(h * 0.97)))]
        out = []
        for i, y in enumerate(rules):
            end = int(sh * 0.965) if i == len(rules) - 1 else min(rules[i + 1], y + int(sh * 0.1))
            end = min(end, y + int(sh * 0.2))
            out.append(self.save(f'p{self.p:03d}_band{i}.jpg', (0, max(0, y * 4 - 40), w, end * 4)))
        return out


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def images(it, page):
    """HTML for the item's image(s)."""
    if it['group'] == 'footnotes':
        return ('<p class="cap">Footnote band(s) of the page:</p>'
                + ''.join(f'<img loading="lazy" src="{src}">' for src in page.bands()))
    crop = None
    if it['head']:
        crop = page.save(f'p{it["p"]:03d}_head.jpg', (0, 0, page.im.width, int(page.im.height * 0.13)))
    elif it['span']:
        t = raw(it['p'])
        a, b = it['span']
        # an uncertain comment follows its word; a disagreement span is the quoted words themselves
        end = a if it['kind'] == 'uncertain' else b
        before = clean(t[max(0, t.rfind('\n\n', 0, end)):end])[-45:]
        after = clean(t[b:b + 80]).split('---')[0][:15]
        crop = (page.line_crop(before, f'{it["id"]}.jpg') if len(norm(before)) >= 25 else
                page.line_crop(before + ' ' + after, f'{it["id"]}.jpg'))
    if crop:
        return f'<p class="cap">Line located by OCR (check that it is the right one):</p><img loading="lazy" src="{crop}">'
    return f'<p class="cap">The line was not located; whole page:</p><img loading="lazy" class="whole" src="{page.whole}">'


STYLE = '''
:root{--bg:#fff;--fg:#1c1c1c;--mu:#666;--bd:#ccc;--ac:#0b57d0}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#e8e8e8;--mu:#999;--bd:#444;--ac:#8ab4f8}}
body{background:var(--bg);color:var(--fg);font:16px/1.45 system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:0 16px 80px}
.item{border-top:1px solid var(--bd);padding:12px 0;scroll-margin-top:60px}img{display:block;max-width:100%;border:1px solid var(--bd);background:#fff;margin:4px 0}
img.whole{max-width:700px;width:100%}.q{font-weight:600;margin:.2em 0}.cap{color:var(--mu);margin:.4em 0 .2em;font-size:14px}
pre{white-space:pre-wrap;word-break:break-word;background:rgba(127,127,127,.12);padding:8px;margin:.2em 0;font:14px/1.4 ui-monospace,monospace}
mark{background:#ffe08a;color:#000}label{margin-right:16px}a{color:var(--ac)}h2{font-size:17px}
.top{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--bd)}button{font:inherit;padding:4px 12px;margin-left:8px}
textarea{width:100%;height:160px;margin-top:8px}body.hide .done{display:none}'''

SCRIPT = '''
const KEY="review-1879-pratt";let s={};try{s=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
const secs=[...document.querySelectorAll(".item")];
function save(){try{localStorage.setItem(KEY,JSON.stringify(s))}catch(e){alert("Could not save in this browser: export now.")}}
function loz(b){const t=b.previousElementSibling,a=t.selectionStart,z=t.selectionEnd;t.setRangeText("\\u25ca",a,z,"end");t.focus();t.dispatchEvent(new Event("input"))}
function count(){document.getElementById("cnt").textContent=secs.filter(x=>(s[x.dataset.id]||{}).d).length+" of "+secs.length}
secs.forEach(sec=>{const id=sec.dataset.id,v=s[id]||{};
 sec.querySelectorAll("input[type=radio]").forEach(r=>{r.checked=v.d===r.value;r.onchange=()=>{(s[id]=s[id]||{}).d=r.value;save();count()}});
 const t=sec.querySelector("input[type=text]");t.value=v.n||"";t.oninput=()=>{(s[id]=s[id]||{}).n=t.value;save()};});
count();
function mark(){secs.forEach(x=>x.classList.toggle("done",!!(s[x.dataset.id]||{}).d))}
function hide(){mark();document.body.classList.toggle("hide")}
function next(){const n=secs.find(x=>!(s[x.dataset.id]||{}).d&&x.getBoundingClientRect().top>80);if(n)n.scrollIntoView()}
function exp(){const L=[];secs.forEach(x=>{const v=s[x.dataset.id]||{};if(!v.d&&!v.n)return;
 L.push(x.dataset.id+" image "+x.dataset.p+": "+(v.d||"note").toUpperCase()+(v.n?" ["+v.n+"]":""))});
 const out=document.getElementById("out");out.value="Review decisions, "+document.title+" ("+L.length+" of "+secs.length+")\\n"+L.join("\\n");out.select()}
'''


def write(group, items, rows):
    prefix, title = SETS[group]
    nav = ' · '.join(f'<b>{t}</b>' if g == group else f'<a href="{g}.html">{t}</a>' for g, (_, t) in SETS.items())
    nd = sum(i['kind'] == 'disagreement' for i in items)
    (OUT / f'{group}.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>1879 review: {title}</title><style>{STYLE}</style></head><body>
<div class="top"><b>{title}</b> — <span id="cnt"></span> decided
<button onclick="next()">Next undecided</button><button onclick="hide()">Hide/show decided</button><button onclick="exp()">Export decisions</button></div>
<p>{nav}</p>
<p>{len(items) - nd} <code>uncertain</code> comments and {nd} proofreader disagreements, in image order. “Keep” leaves the page file as it is.
For “change”, type what the original shows. A single letter that is completely worn away or illegible is written ◊, not guessed
(the ◊ button adds it to the note). You can stop at any point and export what you have; exported lines go back into the chat.</p>
<textarea id="out" placeholder="exported decisions appear here"></textarea>
{"".join(rows)}
<script>{SCRIPT}</script></body></html>''', encoding='utf-8')


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    items = sorted(list(uncertain_items()) + list(disagreement_items()), key=lambda i: (i['p'], i['kind'] != 'uncertain'))
    seen = {}
    for it in items:  # ids depend on the item, not its position, so saved decisions survive a rebuild
        key = f'{it["p"]}|{it["kind"]}|{it["q"]}'
        seen[key] = seen.get(key, 0) + 1
        digest = hashlib.sha1(f'{key}|{seen[key]}'.encode()).hexdigest()[:4]
        it['id'] = f'{SETS[it["group"]][0]}{it["p"]:03d}-{digest}'
    assert len({i['id'] for i in items}) == len(items), 'id collision'

    rows = {g: [] for g in SETS}
    page, located = None, {'line': 0, 'whole': 0, 'band': 0}
    with tempfile.TemporaryDirectory() as tmp:
        for it in items:
            if page is None or page.p != it['p']:
                page = Page(it['p'], Path(tmp) / 'ocr.png')
                print(f'image {it["p"]}', file=sys.stderr)
            pics = images(it, page)
            located['band' if it['group'] == 'footnotes' else 'whole' if 'not located' in pics else 'line'] += 1
            i = it['id']
            rows[it['group']].append(f'''<section class="item" data-id="{i}" data-p="{it['p']:03d}">
<h2>{i} · image {it['p']:03d} (printed p. {pagelist.header_folio(pagelist.PAGES_DIR / f"page-{it['p']:03d}.md") or '—'}) · {it['kind']}
· <a href="{page.whole}" target="_blank">whole page</a></h2>
<p class="q">{html.escape(it['q'])}</p>{excerpt(it)}{pics}
<p><label><input type="radio" name="{i}" value="keep"> keep the file</label><label><input type="radio" name="{i}" value="change"> change</label>
<label><input type="radio" name="{i}" value="unsure"> can't tell</label><input type="text" placeholder="what it should read / note" size="40"> <button type="button" onclick="loz(this)" title="insert ◊ (worn-away letter)">◊</button></p></section>''')
    for g in SETS:
        sub = [i for i in items if i['group'] == g]
        write(g, sub, rows[g])
        print(f'{len(sub):5d} items -> {OUT / (g + ".html")}')
    (OUT / 'items.json').write_text(json.dumps({i['id']: {k: i[k] for k in ('p', 'kind', 'group', 'q', 'span')} for i in items},
                                               indent=0), encoding='utf-8')
    print('images:', located)


if __name__ == '__main__':
    main()
