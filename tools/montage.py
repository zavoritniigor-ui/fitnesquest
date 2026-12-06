"""Build a labelled montage from images. Usage: montage.py out.jpg cols cellw img1 img2 ..."""
import sys
from PIL import Image, ImageDraw

out, cols, cellw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
cells = []
for p in paths:
    try:
        im = Image.open(p).convert("RGB")
    except Exception as e:  # noqa
        print("skip", p, e)
        continue
    h = round(im.height * cellw / im.width)
    im = im.resize((cellw, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    label = p.split("/")[-2]
    d.rectangle([0, 0, 8 + 7 * len(label), 16], fill=(0, 0, 0))
    d.text((4, 2), label, fill=(255, 255, 0))
    cells.append(im)
if not cells:
    sys.exit("no images")
ch = max(c.height for c in cells)
rows = (len(cells) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cellw, rows * ch), (20, 20, 20))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * cellw, (i // cols) * ch))
sheet.save(out, quality=88)
print("wrote", out, sheet.size)
