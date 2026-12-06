"""Fit 1/w = a + b*tau for every target, tau = hit_time - t (hit_time = spark burst - 0.10 s).
Usage: approach_fit.py approach.csv events.csv out.json"""
import csv
import json
import sys

import numpy as np

ap_path, ev_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [(float(r["t"]), int(r["cap_w"]), int(r["cap_h"]), int(r["cap_area"]), float(r["cx"]), float(r["cy"])) for r in csv.DictReader(open(ap_path))]
t = np.array([r[0] for r in rows]); w = np.array([r[1] for r in rows], float)
ev = list(csv.DictReader(open(ev_path)))
te = np.array([float(r["t"]) for r in ev]); ye = np.array([int(r["yellow_px"]) for r in ev])
bursts = [te[i] for i in range(3, len(ye)) if ye[i] >= 250 and ye[i - 1] < 250 and ye[i - 2] < 250]
res = []
for y in bursts:
    hit = y - 0.10
    m = (t >= hit - 1.30) & (t <= hit - 0.15) & (w <= 170) & (w >= 10)
    if m.sum() < 8:
        continue
    tt, ww = t[m], w[m]
    # keep the largest consistent branch: drop points whose width jumps > 30 % vs the previous kept one
    keep = [0]
    for i in range(1, len(ww)):
        if ww[i] / ww[keep[-1]] <= 1.30 and ww[i] >= ww[keep[-1]] * 0.9:
            keep.append(i)
    if len(keep) < 8:
        continue
    tau = hit - tt[keep]; inv = 1.0 / ww[keep]
    b, a = np.polyfit(tau, inv, 1)
    pred = a + b * tau
    r2 = 1 - ((inv - pred) ** 2).sum() / max(1e-12, ((inv - inv.mean()) ** 2).sum())
    w2 = 1.0 / (a + b * 1.262)
    res.append({"burst": round(y, 3), "hit": round(hit, 3), "n": len(keep), "b": round(float(b), 4), "a": round(float(a), 5),
                "r2": round(float(r2), 4), "w_at_2beats": round(float(w2), 1), "tau0": round(float(-a / b), 3),
                "w_first": int(ww[keep[0]]), "t_first": round(float(tt[keep[0]]), 3)})
good = [r for r in res if r["r2"] >= 0.97]
json.dump(res, open(out_path, "w"), indent=1)
print(f"{len(bursts)} bursts, {len(res)} fits, {len(good)} with R2 >= 0.97")
for r in good:
    print(f"  burst {r['burst']:6.2f} n {r['n']:2d}  b {r['b']:.4f}  a {r['a']:.5f}  R2 {r['r2']:.3f}  w@2beats {r['w_at_2beats']:5.1f}  tau0 {r['tau0']:+.3f}  first w {r['w_first']} at {r['t_first']}")
if good:
    for k in ("b", "a", "w_at_2beats", "tau0"):
        v = np.array([r[k] for r in good])
        print(f"{k:12s} median {np.median(v):.4f}  p25 {np.percentile(v,25):.4f}  p75 {np.percentile(v,75):.4f}")
