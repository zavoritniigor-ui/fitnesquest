"""Strike-point estimate for every target with a spark burst.
Usage: strike_points.py approach.csv bursts.txt f_px
bursts.txt: one burst time per line. Uses the last clean cap sample (no bat merge) before the burst."""
import csv
import sys

import numpy as np

ap, bursts_file, f = sys.argv[1], sys.argv[2], float(sys.argv[3])
rows = [(float(r["t"]), int(r["cap_w"]), float(r["cx"]), float(r["cy"])) for r in csv.DictReader(open(ap))]
t = np.array([r[0] for r in rows]); w = np.array([r[1] for r in rows], float); cx = np.array([r[2] for r in rows]); cy = np.array([r[3] for r in rows])
bursts = [float(x) for x in open(bursts_file) if x.strip()]
out = []
for b in bursts:
    m = np.where((t >= b - 0.50) & (t <= b - 0.13) & (w >= 50) & (w <= 260))[0]
    if len(m) < 5:
        continue
    # keep the longest run of smooth growth (width ratio between consecutive samples <= 1.35)
    best, cur = [], [m[0]]
    for i in m[1:]:
        if w[i] / w[cur[-1]] <= 1.35 and w[i] >= w[cur[-1]] * 0.85:
            cur.append(i)
        else:
            if len(cur) > len(best):
                best = cur
            cur = [i]
    if len(cur) > len(best):
        best = cur
    if len(best) < 5:
        continue
    i = best[-1]
    out.append((b, t[i], w[i], (cx[i] - 512) / w[i], (cy[i] - 512) / w[i], f / w[i], len(best)))
print(f"{len(out)} targets with a clean track (of {len(bursts)} bursts)")
print(" burst   t_samp   w_px   X/D    Y/D   Z/D   n")
for o in out:
    print(f"{o[0]:7.2f} {o[1]:7.3f} {o[2]:6.0f} {o[3]:+6.2f} {o[4]:+6.2f} {o[5]:5.1f} {o[6]:3d}")
a = np.array([[o[3], o[4], o[5]] for o in out])
for k, name in enumerate(("X/D (right +)", "Y/D (below eyes +)", "Z/D (ahead)")):
    v = a[:, k]
    print(f"{name:20s} median {np.median(v):+5.2f}  p10 {np.percentile(v,10):+5.2f}  p90 {np.percentile(v,90):+5.2f}  min {v.min():+5.2f}  max {v.max():+5.2f}")
