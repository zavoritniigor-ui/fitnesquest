"""Detect hit (shatter) frames in a first-person recording.
Usage: hits.py in.mp4 out.csv [t0 t1]
Signal: compact bright low-saturation components that are new relative to a dilated mask
from 4 frames earlier (bats leave only thin strips, which the opening removes), plus yellow sparks."""
import csv
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
hist = []
rows = []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    t = i / fps
    if t < t0 or t > t1:
        i += 1
        continue
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
    white = ((v > 180) & (s < 70)).astype(np.uint8)
    yellow = ((h >= 22) & (h <= 34) & (s > 110) & (v > 170)).astype(np.uint8)
    old = hist[0] if len(hist) >= 4 else np.zeros_like(white)
    new = cv2.morphologyEx(white & (1 - old), cv2.MORPH_OPEN, k_open)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(new, connectivity=8)
    areas = stats[1:, cv2.CC_STAT_AREA]
    cnt = int(((areas >= 60) & (areas <= 40000)).sum())
    area = int(areas[(areas >= 60) & (areas <= 40000)].sum())
    rows.append((i, t, cnt, area, int(yellow.sum())))
    hist.append(cv2.dilate(white, k_dil))
    if len(hist) > 4:
        hist.pop(0)
    i += 1
cap.release()
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame", "t", "new_white", "new_white_area", "yellow_px"])
    for r in rows:
        w.writerow([r[0], f"{r[1]:.4f}", *r[2:]])
print("frames", len(rows), "fps", fps, "->", dst)
