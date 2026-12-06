"""Per-frame scene signals from a first-person recording (true PTS):
 - triangle outline: topmost row and horizontal span of very bright pixels above the horizon band
 - background yaw: horizontal shift of the horizon band between consecutive frames (phase correlation)
Usage: scene.py in.mp4 pts.txt out.csv [t0 t1]"""
import csv
import sys

import cv2
import numpy as np

src, pts_file, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
with open(pts_file) as fh:
    pts = [float(x.strip()) for x in fh if x.strip()]
cap = cv2.VideoCapture(src)
win = cv2.createHanningWindow((1024, 150), cv2.CV_32F)
prev = None
rows = []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    t = pts[i] if i < len(pts) else i / 60.0
    if t0 <= t <= t1:
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
        bright = ((v > 243) & (s < 110)).astype(np.uint8)
        top = bright[:380]
        ys, xs = np.nonzero(top)
        apex, span, n = -1, 0, int(top.sum())
        if n >= 25:
            rowsum = top.sum(axis=1)
            yy = int(np.argmax(rowsum >= 3))
            apex = yy
            band = top[yy + 40 : yy + 60].sum(axis=0)
            cols = np.nonzero(band)[0]
            span = int(cols.max() - cols.min()) if len(cols) else 0
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        bandimg = gray[330:480]
        shift = 0.0
        if prev is not None:
            (dx, dy), resp = cv2.phaseCorrelate(prev, bandimg, win)
            shift = float(dx) if resp > 0.05 else 0.0
        prev = bandimg
        rows.append((i, t, n, apex, span, shift))
    i += 1
cap.release()
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame", "t", "bright_n", "apex_y", "span", "shift_px"])
    for r in rows:
        w.writerow([r[0], f"{r[1]:.4f}", *r[2:]])
print("rows", len(rows), "->", dst)
