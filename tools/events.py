"""Per-frame visual event signals from a first-person recording.
Usage: events.py in.mp4 out.csv
Columns: frame, t, white_small (count of small bright low-saturation blobs = shards),
         white_big (count of big bright blobs), yellow_px, blue_px, orange_px"""
import csv
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
rows = []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
    white = ((v > 185) & (s < 60)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(white, connectivity=8)
    areas = stats[1:, cv2.CC_STAT_AREA]
    small = int(((areas >= 12) & (areas <= 1500)).sum())
    big = int(((areas > 1500) & (areas <= 60000)).sum())
    yellow = int(((h >= 22) & (h <= 34) & (s > 110) & (v > 170)).sum())
    blue = int(((h >= 98) & (h <= 118) & (s > 120) & (v > 130)).sum())
    orange = int(((h >= 5) & (h <= 16) & (s > 150) & (v > 180)).sum())
    rows.append((i, i / fps, small, big, yellow, blue, orange))
    i += 1
cap.release()
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame", "t", "white_small", "white_big", "yellow_px", "blue_px", "orange_px"])
    for r in rows:
        w.writerow([r[0], f"{r[1]:.4f}", *r[2:]])
print("frames", len(rows), "fps", fps, "->", dst)
