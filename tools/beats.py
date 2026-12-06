"""Beat grid from a WAV file (numpy/scipy only).
Usage: beats.py in.wav out_prefix [t0 t1]
Writes out_prefix.json (bpm, beats) and out_prefix.png (envelope + beats for a window)."""
import json
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import stft

src, prefix = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else None

sr, x = wavfile.read(src)
x = x.astype(np.float64)
if x.ndim > 1:
    x = x.mean(axis=1)
x /= max(1e-9, np.abs(x).max())

hop = 441  # 10 ms at 44.1 kHz
f, t, Z = stft(x, fs=sr, nperseg=2048, noverlap=2048 - hop, boundary=None, padded=False)
mag = np.log1p(30.0 * np.abs(Z))
flux = np.maximum(0.0, np.diff(mag, axis=1)).sum(axis=0)
env = np.concatenate([[0.0], flux])
env = env - np.convolve(env, np.ones(50) / 50, mode="same")  # remove slow trend
env = np.maximum(env, 0.0)
fps = sr / hop
tt = np.arange(len(env)) / fps + 1024 / sr  # frame centre time

# tempo by autocorrelation with a log-normal prior around 120 BPM
envn = env - env.mean()
ac = np.correlate(envn, envn, mode="full")[len(envn) - 1 :]
lo, hi = int(fps * 60 / 200), int(fps * 60 / 60)
lags = np.arange(lo, hi)
bpm = 60.0 * fps / lags
prior = np.exp(-0.5 * (np.log2(bpm / 120.0) / 0.9) ** 2)
score = ac[lags] * prior
best = lags[np.argmax(score)]
# refine: parabolic interpolation around the best lag
if 1 <= best < len(ac) - 1:
    a, b, c = ac[best - 1], ac[best], ac[best + 1]
    off = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
else:
    off = 0.0
period = (best + off) / fps
bpm_est = 60.0 / period

# phase: maximise the sum of the envelope at beat positions
n_beats = int((tt[-1] - tt[0]) / period)
best_phase, best_val = 0.0, -1.0
for ph in np.linspace(0, period, 200, endpoint=False):
    bt = tt[0] + ph + period * np.arange(n_beats)
    val = np.interp(bt, tt, env).mean()
    if val > best_val:
        best_val, best_phase = val, ph
beats = tt[0] + best_phase + period * np.arange(n_beats)
on = np.interp(beats, tt, env).mean()
off_grid = np.interp(beats + period / 2, tt, env).mean()
contrast = float(on / max(1e-9, off_grid))

# local tempo check in 20 s windows
local = []
for ws in np.arange(tt[0], tt[-1] - 20, 10):
    m = (tt >= ws) & (tt < ws + 20)
    e = env[m] - env[m].mean()
    a = np.correlate(e, e, mode="full")[len(e) - 1 :]
    l0, l1 = int(period * fps * 0.94), int(period * fps * 1.06) + 1
    if l1 < len(a):
        lb = l0 + int(np.argmax(a[l0:l1]))
        local.append((round(float(ws), 1), round(60.0 * fps / lb, 2)))

res = {
    "file": src,
    "bpm": round(float(bpm_est), 3),
    "period_s": round(float(period), 5),
    "first_beat_s": round(float(beats[0]), 4),
    "n_beats": int(len(beats)),
    "contrast_on_vs_off": round(contrast, 2),
    "local_bpm_20s": local,
    "beats": [round(float(b), 4) for b in beats],
}
with open(prefix + ".json", "w") as fh:
    json.dump(res, fh)
print(json.dumps({k: v for k, v in res.items() if k != "beats"}, indent=1))

# plot a window
from PIL import Image, ImageDraw  # noqa: E402

w0 = t0
w1 = t1 if t1 is not None else min(tt[-1], t0 + 20)
W, H = 1800, 500
im = Image.new("RGB", (W, H), (16, 16, 24))
d = ImageDraw.Draw(im)
m = (tt >= w0) & (tt <= w1)
e = env[m]
emax = max(1e-9, e.max())
for i in range(len(e) - 1):
    xa = (tt[m][i] - w0) / (w1 - w0) * W
    xb = (tt[m][i + 1] - w0) / (w1 - w0) * W
    ya = H - 20 - e[i] / emax * (H - 60)
    yb = H - 20 - e[i + 1] / emax * (H - 60)
    d.line([(xa, ya), (xb, yb)], fill=(120, 200, 255), width=1)
for b in beats[(beats >= w0) & (beats <= w1)]:
    xb = (b - w0) / (w1 - w0) * W
    d.line([(xb, 20), (xb, H - 20)], fill=(255, 80, 80), width=1)
for s in np.arange(np.ceil(w0), w1, 1.0):
    xs = (s - w0) / (w1 - w0) * W
    d.line([(xs, H - 20), (xs, H - 12)], fill=(200, 200, 200), width=1)
    d.text((xs + 2, H - 14), f"{s:.0f}", fill=(200, 200, 200))
d.text((8, 4), f"bpm {bpm_est:.2f}  window {w0:.1f}-{w1:.1f}s  (red = beats)", fill=(255, 255, 0))
im.save(prefix + ".png")
print("wrote", prefix + ".png")
