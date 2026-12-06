"""Extract the frames nearest to given times (true PTS), with an optional pixel grid.
Usage: frames_at.py in.mp4 pts.txt outdir "t1,t2,..." [cellw] [grid_step]
File names are f_00000.jpg ... in the order of the times; the time is burnt in at the bottom-left."""
import os
import sys

import cv2
import numpy as np

src, pts_file, outdir, times = sys.argv[1], sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(",")]
cellw = int(sys.argv[5]) if len(sys.argv) > 5 else 0
grid = int(sys.argv[6]) if len(sys.argv) > 6 else 0
with open(pts_file) as fh:
    pts = np.array([float(x.strip()) for x in fh if x.strip()])
os.makedirs(outdir, exist_ok=True)
for f in os.listdir(outdir):
    os.remove(os.path.join(outdir, f))
want = {int(np.argmin(np.abs(pts - t))): t for t in times}
cap = cv2.VideoCapture(src)
i, n = 0, 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    if i in want:
        im = bgr.copy()
        if grid:
            for x in range(0, im.shape[1], grid):
                cv2.line(im, (x, 0), (x, im.shape[0]), (0, 255, 255) if x % (grid * 2) == 0 else (0, 200, 200), 1)
                if x % (grid * 2) == 0:
                    cv2.putText(im, str(x), (x + 3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
            for y in range(0, im.shape[0], grid):
                cv2.line(im, (0, y), (im.shape[1], y), (0, 255, 255) if y % (grid * 2) == 0 else (0, 200, 200), 1)
                if y % (grid * 2) == 0:
                    cv2.putText(im, str(y), (3, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
        label = f"{pts[i]:.3f}"
        hh = im.shape[0]
        cv2.rectangle(im, (0, hh - 34), (14 + 15 * len(label), hh), (0, 0, 0), -1)
        cv2.putText(im, label, (5, hh - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2, cv2.LINE_AA)
        if cellw and im.shape[1] != cellw:
            im = cv2.resize(im, (cellw, round(im.shape[0] * cellw / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(outdir, f"f_{n:05d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        n += 1
    i += 1
cap.release()
print("wrote", n, "frames to", outdir)
