"""Extract labelled frames by true PTS using OpenCV (sequential read) + ffprobe PTS list.
Usage: frames.py in.mp4 pts.txt outdir t0 t1 [step] [crop x0,y0,x1,y1] [cellw]
Writes outdir/f_XXXXX.jpg (index = position in the sheet) with the true time burnt in."""
import os
import sys

import cv2

src, pts_file, outdir, t0, t1 = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
crop = tuple(int(v) for v in sys.argv[7].split(",")) if len(sys.argv) > 7 and sys.argv[7] != "-" else None
cellw = int(sys.argv[8]) if len(sys.argv) > 8 else 0
with open(pts_file) as fh:
    pts = [float(x.strip()) for x in fh if x.strip()]
os.makedirs(outdir, exist_ok=True)
for f in os.listdir(outdir):
    os.remove(os.path.join(outdir, f))
cap = cv2.VideoCapture(src)
i, n = 0, 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    t = pts[i] if i < len(pts) else i / 60.0
    if t0 <= t <= t1 and (i % step == 0):
        im = bgr
        if crop:
            im = bgr[crop[1] : crop[3], crop[0] : crop[2]]
        if cellw and im.shape[1] != cellw:
            im = cv2.resize(im, (cellw, round(im.shape[0] * cellw / im.shape[1])), interpolation=cv2.INTER_AREA)
        label = f"{t:.3f}"
        hh = im.shape[0]
        cv2.rectangle(im, (0, hh - 30), (12 + 13 * len(label), hh), (0, 0, 0), -1)
        cv2.putText(im, label, (5, hh - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.imwrite(os.path.join(outdir, f"f_{n:05d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
        n += 1
    i += 1
cap.release()
print("wrote", n, "frames to", outdir)
