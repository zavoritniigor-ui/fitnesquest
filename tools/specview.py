"""Spectrogram image with a beat grid. Usage: specview.py in.wav out.png t0 t1 period phase"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from scipy.signal import stft

src, dst, t0, t1, period, phase = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
sr, x = wavfile.read(src)
x = x.astype(np.float64)
if x.ndim > 1:
    x = x.mean(axis=1)
x /= max(1e-9, np.abs(x).max())
hop = 220
f, t, Z = stft(x, fs=sr, nperseg=1024, noverlap=1024 - hop, boundary=None, padded=False)
m = (t >= t0) & (t <= t1)
S = 20 * np.log10(np.abs(Z[:, m]) + 1e-6)
S = np.clip((S + 80) / 80, 0, 1)
fmin, fmax = 60.0, 16000.0
W, H = 1900, 700
# log-frequency resample
fr = np.exp(np.linspace(np.log(fmax), np.log(fmin), H))
idx = np.clip(np.searchsorted(f, fr), 0, len(f) - 1)
img = S[idx, :]
import cv2  # noqa: E402

img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
rgb = np.stack([np.clip(img * 3, 0, 1), np.clip(img * 3 - 1, 0, 1), np.clip(img * 3 - 2, 0, 1)], axis=2)
im = Image.fromarray((rgb * 255).astype(np.uint8))
d = ImageDraw.Draw(im)
tt = t[m]
for k in range(int((t0 - phase) / period) - 1, int((t1 - phase) / period) + 2):
    b = phase + k * period
    if t0 <= b <= t1:
        xb = (b - t0) / (t1 - t0) * W
        d.line([(xb, 0), (xb, H)], fill=(0, 255, 255), width=1)
        d.text((xb + 2, 2), f"{b:.2f}", fill=(0, 255, 255))
for s in np.arange(np.ceil(t0), t1 + 0.01, 1.0):
    xs = (s - t0) / (t1 - t0) * W
    d.line([(xs, H - 8), (xs, H)], fill=(255, 255, 255), width=1)
    d.text((xs + 2, H - 12), f"{s:.0f}", fill=(255, 255, 255))
for fq in (100, 200, 500, 1000, 2000, 5000, 10000):
    y = (np.log(fmax) - np.log(fq)) / (np.log(fmax) - np.log(fmin)) * H
    d.line([(0, y), (8, y)], fill=(255, 255, 0), width=1)
    d.text((10, y - 5), f"{fq}", fill=(255, 255, 0))
im.save(dst)
print("wrote", dst, "window", t0, t1)
