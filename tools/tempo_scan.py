"""Scan candidate beat periods against strong onsets in a frequency band.
Usage: tempo_scan.py in.wav [t0 t1 [fmin fmax]]"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import stft, find_peaks

src = sys.argv[1]
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
fmin = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
fmax = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
sr, x = wavfile.read(src)
x = x.astype(np.float64)
if x.ndim > 1:
    x = x.mean(axis=1)
x /= max(1e-9, np.abs(x).max())
nper = 4096 if fmax <= 400 else 1024
hop = nper // 4
f, t, Z = stft(x, fs=sr, nperseg=nper, noverlap=nper - hop, boundary=None, padded=False)
band = (f >= fmin) & (f <= fmax)
mag = np.log1p(30.0 * np.abs(Z[band]))
flux = np.maximum(0.0, np.diff(mag, axis=1)).sum(axis=0)
env = np.concatenate([[0.0], flux])
fps = sr / hop
tt = np.arange(len(env)) / fps + nper / 2 / sr
m = (tt >= t0) & (tt <= t1)
env, tt = env[m], tt[m]
env = np.maximum(env - np.convolve(env, np.ones(int(fps)) / int(fps), mode="same"), 0)
pk, _ = find_peaks(env, height=0.25 * env.max(), distance=int(0.08 * fps))
pt, ph = tt[pk], env[pk]
print(f"band {fmin:.0f}-{fmax:.0f} Hz: {len(pk)} strong onsets in {t0:.0f}-{min(t1, tt[-1]):.0f}s")
print("onset times:", " ".join(f"{v:.2f}" for v in pt))

def score(P, sigma=0.03):
    best = (-1, 0)
    for ph0 in np.linspace(0, P, 60, endpoint=False):
        d = (pt - ph0 + P / 2) % P - P / 2
        s = (ph * np.exp(-0.5 * (d / sigma) ** 2)).sum()
        if s > best[0]:
            best = (s, ph0)
    return best

periods = np.arange(0.25, 1.25, 0.0005)
sc = np.array([score(P)[0] for P in periods])
order = np.argsort(sc)[::-1]
shown = []
for i in order:
    P = periods[i]
    if all(abs(P - q) > 0.01 for q in shown):
        shown.append(P)
        s, ph0 = score(P)
        print(f"period {P:.4f}s  bpm {60/P:7.2f}  score {s/sc.max():.3f}  phase {ph0:.3f}")
    if len(shown) >= 6:
        break
