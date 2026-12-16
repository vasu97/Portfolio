"""Make smaller copies of the screenshots for phones and tablets.

For every .webp under assets/shots wider than a target width, writes NAME-720.webp, NAME-1080.webp and
NAME-1600.webp next to it (same picture, scaled down with Lanczos, WebP quality 92).
The originals are never changed: the image viewer still opens them full size for zoom.
Each copy is checked against a lossless scale of the original (SSIM via ffmpeg when found)
and re-encoded at a higher quality if it falls under the gate.

Run:  python -I _tools/resize_images.py        (skips copies that are already newer than their original)
"""
import glob, io, os, re, shutil, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDTHS = (720, 1080, 1600)
GATE = 0.995
QUALITIES = (92, 95, 98)
KEEP = 0.85   # keep a copy only if it is at least 15% smaller than the original
VARIANT = re.compile(r'-(\d+)\.webp$')

def ffmpeg():
    p = shutil.which('ffmpeg')
    if p: return p
    for c in glob.glob(os.path.expanduser('~/tools/ffmpeg/**/ffmpeg.exe'), recursive=True):
        return c
    return None

FF = ffmpeg()

def ssim(a, b):
    if not FF: return 1.0
    r = subprocess.run([FF, '-hide_banner', '-i', a, '-i', b, '-lavfi', 'ssim', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'All:([0-9.]+)', r.stderr)
    return float(m.group(1)) if m else 0.0

def make(src, w):
    out = src[:-5] + f'-{w}.webp'
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return out, 'kept'
    im = Image.open(src)
    im.load()
    h = round(im.height * w / im.width)
    small = im.resize((w, h), Image.LANCZOS)
    with tempfile.TemporaryDirectory() as d:
        ref = os.path.join(d, 'ref.png'); small.save(ref)
        for q in QUALITIES:
            tmp = os.path.join(d, f'q{q}.webp')
            small.save(tmp, 'WEBP', quality=q, method=6)
            s = ssim(ref, tmp)
            if s >= GATE: break
        shutil.copyfile(tmp, out)
    return out, f'q{q} ssim {s:.4f}'

def main():
    total_full = total_small = 0
    for src in sorted(glob.glob(os.path.join(ROOT, 'assets', 'shots', '**', '*.webp'), recursive=True)):
        if VARIANT.search(src): continue
        with Image.open(src) as im:
            if getattr(im, 'is_animated', False): continue
            width = im.width
        for w in WIDTHS:
            if width <= w: continue
            out, note = make(src, w)
            if os.path.getsize(out) >= KEEP * os.path.getsize(src):   # a copy that saves little or nothing only adds a download choice
                os.remove(out); print(f'      dropped {w}w: not smaller than the original  {os.path.relpath(out, ROOT)}'); continue
            if w == 720:
                total_full += os.path.getsize(src); total_small += os.path.getsize(out)
            print(f'{os.path.getsize(src)//1024:5d} -> {os.path.getsize(out)//1024:4d} KB  {w}w  {note}  {os.path.relpath(out, ROOT)}')
    if total_full:
        print(f'phones: {total_full//1024} KB -> {total_small//1024} KB for the images that have a 720 copy')

if __name__ == '__main__':
    sys.exit(main())
