"""Track target blobs in a first-person recording (true PTS from ffprobe).
Usage: targets.py in.mp4 pts.txt out.csv [t0 t1]
A target = a bright low-saturation component that overlaps the orange core mask.
Writes one row per target blob per frame: frame,t,id,area,w,h,cx,cy,orange."""
import csv
import sys

import cv2
import numpy as np

src, pts_file, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
pts = np.loadtxt(pts_file)
cap = cv2.VideoCapture(src)
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
rows = []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    t = float(pts[i]) if i < len(pts) else i / 60.0
    if t < t0 or t > t1:
        i += 1
        continue
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
    white = ((v > 170) & (s < 75)).astype(np.uint8)
    orange = ((h >= 4) & (h <= 18) & (s > 140) & (v > 170)).astype(np.uint8)
    orange_d = cv2.dilate(orange, k3)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(white, connectivity=8)
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 25 or area > 400000:
            continue
        x, y, w, hh = (int(stats[k, j]) for j in (cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP, cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
        ov = int((orange_d[y : y + hh, x : x + w] & (lab[y : y + hh, x : x + w] == k)).sum())
        if ov < 12:
            continue
        rows.append((i, t, k, area, w, hh, float(cent[k][0]), float(cent[k][1]), ov))
    i += 1
cap.release()
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame", "t", "comp", "area", "w", "h", "cx", "cy", "orange"])
    for r in rows:
        w.writerow([r[0], f"{r[1]:.4f}", *r[2:]])
print("frames with target blobs:", len({r[0] for r in rows}), "rows", len(rows), "->", dst)
