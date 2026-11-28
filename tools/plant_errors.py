"""Planted-error test for the blind proofread (run once, 2026-11-22: 35 of 36 planted errors were corrected).

Copies PAGES from book-of-mormon-1879-pages/ to work/planted/pages/ and plants 4 errors per page (dropped word,
inserted word, one-letter change, verse-number digit, comma->period, footnote digit, footnote letter), seed 1879.
The answer key goes to the directory given as the first argument (keep it OUT of the repo and away from the
proofreaders). Then run blind proofreaders on the copies (their prompt: use work/planted/pages/ instead of
book-of-mormon-1879-pages/) and score them against the key.
Usage: python3 tools/plant_errors.py KEYDIR [PAGES SEED OUTDIR]   (PAGES like 453,465; defaults = the first test)
"""
import random, re, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCR = Path(sys.argv[1])
OUT = ROOT / (sys.argv[4] if len(sys.argv) > 4 else 'work/planted/pages')
OUT.mkdir(parents=True, exist_ok=True)
random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1879)
PAGES = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [12, 19, 26, 34, 38, 44, 49, 57, 61]
SUBS = {'e':'c','c':'e','n':'u','u':'n','o':'a','a':'o','h':'b','l':'t','i':'l','m':'rn','d':'cl'}
key = []
def plant(n, text):
    lines = text.split('\n')
    foot_i = next((i for i,l in enumerate(lines) if l.startswith('### Footnotes')), len(lines))
    verse_idx = [i for i,l in enumerate(lines[:foot_i]) if re.match(r'^\d+\. \S', l)]
    kinds = ['drop', 'insert', 'letter', 'verse', 'comma', 'fn_digit', 'fn_letter']
    random.shuffle(kinds)
    done = 0
    for kind in kinds:
        if done >= 4: break
        if kind in ('drop','insert','letter','comma','verse'):
            if not verse_idx: continue
            i = random.choice(verse_idx); l = lines[i]
            m = re.match(r'^(\d+\. )(.*)$', l); head, body = m.groups()
            if kind == 'verse':
                num = int(head.split('.')[0]); alt = {3:8,8:3,5:6,6:5,1:7,7:1}.get(num % 10)
                if alt is None: continue
                new = f'{num - num % 10 + alt}. '; lines[i] = new + body
                key.append((n, kind, f'verse number "{head.strip()}" -> "{new.strip()}"')); done += 1; continue
            words = body.split(' ')
            cand = [j for j,w in enumerate(words) if re.fullmatch(r'[a-z]{4,}', w)]
            if not cand: continue
            j = random.choice(cand); w = words[j]
            if kind == 'drop':
                ctx = ' '.join(words[max(0,j-2):j+3]); del words[j]
                key.append((n, kind, f'dropped word "{w}" near "{ctx}"'))
            elif kind == 'insert':
                ins = random.choice(['also','the','that','unto','yea'])
                words.insert(j, ins); key.append((n, kind, f'inserted "{ins}" before "{w}"'))
            elif kind == 'letter':
                ks = [k for k in SUBS if k in w]
                if not ks: continue
                k = random.choice(ks); pos = w.index(k); nw = w[:pos]+SUBS[k]+w[pos+1:]
                words[j] = nw; key.append((n, kind, f'"{w}" -> "{nw}"'))
            elif kind == 'comma':
                cm = [j for j,w in enumerate(words) if w.endswith(',')]
                if not cm: continue
                j = random.choice(cm); w = words[j]; words[j] = w[:-1]+'.'
                key.append((n, kind, f'comma -> period after "{w[:-1]}"'))
            lines[i] = head + ' '.join(words); done += 1
        else:
            fl = [i for i,l in enumerate(lines) if i > foot_i and re.match(r'^- <sup>[a-z]</sup> ', l)]
            if not fl: continue
            i = random.choice(fl); l = lines[i]
            if kind == 'fn_digit':
                ds = [m for m in re.finditer(r'\d', l)]
                if not ds: continue
                m = random.choice(ds); d = m.group(); alt = {'3':'8','8':'3','5':'6','6':'5','1':'7','7':'1','2':'7','4':'9','9':'4','0':'6'}[d]
                lines[i] = l[:m.start()]+alt+l[m.end():]
                key.append((n, kind, f'footnote digit "{d}" -> "{alt}" in "{l[:60]}"')); done += 1
            else:
                m = re.match(r'^- <sup>([a-z])</sup>', l); c = m.group(1)
                alt = chr(ord(c)+1) if c < 'y' else chr(ord(c)-1)
                lines[i] = l.replace(f'<sup>{c}</sup>', f'<sup>{alt}</sup>', 1)
                key.append((n, kind, f'footnote letter "{c}" -> "{alt}" ("{l[:50]}")')); done += 1
    return '\n'.join(lines)
for n in PAGES:
    t = (ROOT/'book-of-mormon-1879-pages'/f'page-{n:03d}.md').read_text()
    (OUT/f'page-{n:03d}.md').write_text(plant(n, t))
(SCR/'plant-key.json').write_text(json.dumps(key, indent=1))
for k in key: print(k)
print(len(key), 'planted')
