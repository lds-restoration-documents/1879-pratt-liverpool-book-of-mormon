#!/usr/bin/env python3
"""Prepare viewing images for transcription from source/NNN.jpg.

The source images are small (about 564x897 px, a Google Books digitization). Upscaling adds no information, it only
helps the eye, so by default each page is written whole at 2x as work/img/pNNNN.jpg. With --halves it is written as two
overlapping halves (top 0-55%, bottom 45-100%) at 3x as pNNNN_a.jpg and pNNNN_b.jpg; a line seen in both is written once.
With --zoom Z and optionally --box L,T,R,B (fractions of the page, e.g. 0,0.85,1,1 for the footnote band) the page or box
is upscaled by Z and written as pNNNN_zZ[_box].jpg. Delete generated images afterwards with --clean.

Usage:
  prepare_images.py --pages 9-12
  prepare_images.py --pages 9-12 --halves
  prepare_images.py --pages 9 --zoom 4 --box 0,0.85,1,1 --out work/zoom
  prepare_images.py --pages 9-12 --clean
Requires Pillow (~/.venvs/lds-transcribe/bin/python).
"""
import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'source'


def parse_pages(spec):
    out = []
    for part in spec.split(','):
        if '-' in part:
            a, b = part.split('-')
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--source', default=str(SOURCE))
    ap.add_argument('--out', default=str(ROOT / 'work'))
    ap.add_argument('--pages', required=True, help='image numbers, e.g. 1-8,631')
    ap.add_argument('--halves', action='store_true', help='two overlapping halves at 3x instead of the whole page at 2x')
    ap.add_argument('--zoom', type=float, default=1)
    ap.add_argument('--box', help='L,T,R,B as fractions of the page (default: whole page)')
    ap.add_argument('--clean', action='store_true', help='delete generated images for --pages and exit')
    args = ap.parse_args()
    out = Path(args.out) / 'img'
    pages = parse_pages(args.pages)
    if args.clean:
        n = 0
        for p in pages:
            for f in out.glob(f'p{p:04d}*.jpg'):
                f.unlink()
                n += 1
        print(f'removed {n} files from {out}')
        return
    out.mkdir(parents=True, exist_ok=True)
    box = [float(v) for v in args.box.split(',')] if args.box else None
    custom = args.zoom != 1 or box
    suffix = f'_z{args.zoom:g}' + ('_box' + args.box.replace(',', '-') if box else '') if custom else ''
    for n in pages:
        im = Image.open(Path(args.source) / f'{n:03d}.jpg').convert('L')
        w, h = im.size
        if custom:
            if box:
                im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
            im = im.resize((int(im.width * args.zoom), int(im.height * args.zoom)), Image.LANCZOS)
            im.save(out / f'p{n:04d}{suffix}.jpg', quality=90)
            print(n, im.size)
        elif args.halves:
            for tag, (t, b) in (('a', (0, 0.55)), ('b', (0.45, 1))):
                part = im.crop((0, int(t * h), w, int(b * h)))
                part = part.resize((part.width * 3, part.height * 3), Image.LANCZOS)
                part.save(out / f'p{n:04d}_{tag}.jpg', quality=90)
            print(n, 'a+b', part.size)
        else:
            im = im.resize((w * 2, h * 2), Image.LANCZOS)
            im.save(out / f'p{n:04d}.jpg', quality=90)
            print(n, im.size)


if __name__ == '__main__':
    main()
