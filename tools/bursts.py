"""Spark-burst (yellow) rising edges with true PTS, and their phase vs a beat grid.
Usage: bursts.py in.mp4 pts.txt t0 t1 period phase"""
import sys

import cv2
import numpy as np

src, pts_file, t0, t1, period, phase = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
with open(pts_file) as fh:
    pts = [float(x.strip()) for x in fh if x.strip()]
cap = cv2.VideoCapture(src)
ye, ts = [], []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    t = pts[i] if i < len(pts) else i / 60.0
    if t0 <= t <= t1:
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        h, s, v = hsv[..., 0].astype(np.int16), hsv[..., 1], hsv[..., 2]
        ye.append(int(((h >= 22) & (h <= 34) & (s > 110) & (v > 170)).sum()))
        ts.append(t)
    i += 1
ye = np.array(ye); ts = np.array(ts)
bursts = [ts[k] for k in range(3, len(ye)) if ye[k] >= 250 and ye[k - 1] < 250 and ye[k - 2] < 250]
print(len(bursts), "spark bursts")
half = period / 2
ph = [((b - phase + half / 2) % half) - half / 2 for b in bursts]  # phase vs the eighth-note grid
ph = np.array(ph)
print("phase vs eighth-note grid (ms): mean %.0f  sd %.0f  median %.0f  p10 %.0f  p90 %.0f" % (ph.mean() * 1000, ph.std() * 1000, np.median(ph) * 1000, np.percentile(ph, 10) * 1000, np.percentile(ph, 90) * 1000))
on = np.abs(ph) <= 0.04
print(f"within +-40 ms of the eighth grid: {on.sum()}/{len(ph)}")
if len(sys.argv) > 7:
    with open(sys.argv[7], "w") as fh:
        fh.write("\n".join(f"{b:.4f}" for b in bursts) + "\n")
print("bursts:", " ".join(f"{b:.2f}" for b in bursts))
print("beats between consecutive bursts:", " ".join(f"{(bursts[k+1]-bursts[k])/period:.2f}" for k in range(len(bursts) - 1)))
