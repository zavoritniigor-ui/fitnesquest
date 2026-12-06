"""Draw a labelled pixel grid on an image (optionally crop first).
Usage: gridview.py in out.jpg [--crop x0,y0,x1,y1] [--step N] [--scale S]"""
import sys
from PIL import Image, ImageDraw

args = sys.argv[1:]
src, dst = args[0], args[1]
crop, step, scale = None, 100, 1.0
i = 2
while i < len(args):
    if args[i] == "--crop":
        crop = tuple(int(v) for v in args[i + 1].split(","))
        i += 2
    elif args[i] == "--step":
        step = int(args[i + 1])
        i += 2
    elif args[i] == "--scale":
        scale = float(args[i + 1])
        i += 2
    else:
        i += 1
im = Image.open(src).convert("RGB")
ox = oy = 0
if crop:
    ox, oy = crop[0], crop[1]
    im = im.crop(crop)
if scale != 1.0:
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
d = ImageDraw.Draw(im)
s = step * scale
x = -(ox % step) * scale
while x < im.width:
    gx = round(x / scale + ox)
    major = gx % (step * 5) == 0
    d.line([(x, 0), (x, im.height)], fill=(255, 255, 0) if major else (0, 255, 255), width=1)
    if major:
        d.rectangle([x + 1, 1, x + 34, 13], fill=(0, 0, 0))
        d.text((x + 2, 1), str(gx), fill=(255, 255, 0))
    x += s
y = -(oy % step) * scale
while y < im.height:
    gy = round(y / scale + oy)
    major = gy % (step * 5) == 0
    d.line([(0, y), (im.width, y)], fill=(255, 255, 0) if major else (0, 255, 255), width=1)
    if major:
        d.rectangle([1, y + 1, 34, y + 13], fill=(0, 0, 0))
        d.text((2, y + 1), str(gy), fill=(255, 255, 0))
    y += s
im.save(dst, quality=90)
print("wrote", dst, im.size, "origin", (ox, oy), "step", step)
