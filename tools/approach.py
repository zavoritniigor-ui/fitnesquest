"""Measure the white cap of a target (bright component overlapping the orange core) per frame.
Usage: approach.py in.mp4 pts.txt t0 t1 out.csv
One row per frame: frame,t,cap_area,cap_w,cap_h,cx,cy,orange_area,orange_cy"""
import csv
import sys

import cv2
import numpy as np

src, pts_file, t0, t1, dst = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
with open(pts_file) as fh:
    pts = [float(x.strip()) for x in fh if x.strip()]
cap = cv2.VideoCapture(src)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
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
        white = ((v > 170) & (s < 75)).astype(np.uint8)
        orange = ((h >= 4) & (h <= 18) & (s > 140) & (v > 170)).astype(np.uint8)
        od = cv2.dilate(orange, k)
        n, lab, stats, cent = cv2.connectedComponentsWithStats(white, connectivity=8)
        best = None
        for c in range(1, n):
            a = int(stats[c, cv2.CC_STAT_AREA])
            if a < 30 or a > 300000:
                continue
            x, y, w, hh = (int(stats[c, j]) for j in (cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP, cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
            ov = int((od[y : y + hh, x : x + w] & (lab[y : y + hh, x : x + w] == c)).sum())
            if ov < 10:
                continue
            if best is None or a > best[0]:
                best = (a, w, hh, float(cent[c][0]), float(cent[c][1]))
        if best is not None:
            ys, xs = np.nonzero(orange)
            rows.append((i, t, *best, int(orange.sum()), float(ys.mean()) if len(ys) else -1))
    i += 1
cap.release()
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame", "t", "cap_area", "cap_w", "cap_h", "cx", "cy", "orange_area", "orange_cy"])
    for r in rows:
        w.writerow([r[0], f"{r[1]:.4f}", *r[2:]])
print("rows", len(rows), "->", dst)
