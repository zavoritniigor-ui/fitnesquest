"""Fit focal length from the projected platform circle (ground circle seen by a pitched pinhole camera).
Usage: arcfit.py horizon_y points...   (points as x,y in pixels)"""
import sys

import numpy as np
from scipy.optimize import least_squares

yh = float(sys.argv[1])
pts = np.array([[float(v) for v in a.split(",")] for a in sys.argv[2:]])
cx, cy = 512.0, 512.0


def project(phi, f, a, c, d, p):
    den = a * np.sin(p) + (d + np.cos(phi)) * np.cos(p)
    x = cx + f * (c + np.sin(phi)) / den
    y = cy - f * (-a * np.cos(p) + (d + np.cos(phi)) * np.sin(p)) / den
    return x, y


def resid(params):
    f, a, c, d = params
    p = np.arctan((cy - yh) / f)
    out = []
    for xm, ym in pts:
        lo, hi = -1.45, 1.45
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if project(mid, f, a, c, d, p)[0] < xm:
                lo = mid
            else:
                hi = mid
        out.append(project(0.5 * (lo + hi), f, a, c, d, p)[1] - ym)
    return np.array(out)


best = None
for f0 in (300, 500, 800, 1200):
    for a0 in (0.3, 0.6, 1.0):
        r = least_squares(resid, [f0, a0, 0.0, 0.0], bounds=([150, 0.05, -1.5, -1.5], [3000, 5, 1.5, 1.5]))
        if best is None or r.cost < best.cost:
            best = r
f, a, c, d = best.x
print(f"f = {f:.0f} px   h/R = {a:.3f}   offset c = {c:+.3f} R, d = {d:+.3f} R   rms residual {np.sqrt((best.fun**2).mean()):.1f} px")
print(f"horizontal FOV of the 1024 px frame = {2*np.degrees(np.arctan(512/f)):.1f} deg")
# sensitivity: cost vs fixed f
for ff in (300, 400, 500, 600, 800, 1000, 1400):
    def r2(p):
        return resid([ff, *p])
    rr = least_squares(r2, [a, c, d], bounds=([0.05, -1.5, -1.5], [5, 1.5, 1.5]))
    print(f"  fixed f={ff:5d}: rms {np.sqrt((rr.fun**2).mean()):6.1f} px  h/R {rr.x[0]:.3f}  c {rr.x[1]:+.3f}  d {rr.x[2]:+.3f}")
