"""Helpers shared by real_audio.py and dialogue.py."""
import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.io import wavfile
R = 48000; H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, '..', 'audio_src'); OUT = os.path.join(H, '..', 'audio'); rng = np.random.default_rng(4)

def rec(n, a=0., d=None):
    p = [f for f in os.listdir(SRC) if os.path.splitext(f)[0] == n]; assert len(p) == 1, (n, p)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SRC, p[0]), '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(float); x = x[int(a * R):]; return x if d is None else x[:int(d * R)]
def trim(x, th=.02):
    k = np.where(np.abs(x) > th * np.abs(x).max())[0]; return x[max(0, k[0] - 60):k[-1] + 1]
def pitch(x, r):                      # r > 1: higher and shorter
    return resample_poly(x, 1000, int(round(1000 * r)))
def bp(x, lo=None, hi=None, o=2):
    s = butter(o, [lo, hi], 'band', fs=R, output='sos') if lo and hi else butter(o, lo or hi, 'high' if lo else 'low', fs=R, output='sos'); return sosfilt(s, x)
def ir(d, k): n = int(d * R); return bp(rng.normal(size=n) * np.exp(-np.arange(n) / R * k), 140, 5600) / np.sqrt(n) * 2.4
ROOM, ALLEY = ir(.8, 7), ir(1.6, 3.4)
def verb(x, i, w): x = np.r_[x, np.zeros(int(.35 * R))]; return x * (1 - w) + fftconvolve(x, i)[:len(x)] * w
def n1(x): return x / (np.abs(x).max() + 1e-9)
def lay(d, *parts):                   # (time, gain, clip)
    y = np.zeros(int(d * R))
    for t, g, c in parts:
        i = int(t * R); c = n1(c)[:len(y) - i]; y[i:i + len(c)] += g * c
    return y
def env(x, a=.004, b=.03):
    x = x.copy(); i, j = min(int(a * R), len(x) // 2), min(int(b * R), len(x) // 2); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
def loop(x, f=.6):
    k = int(f * R); y = x[:-k].copy(); u = np.linspace(0, np.pi / 2, k); y[:k] = y[:k] * np.sin(u) + x[-k:] * np.cos(u); return y
def fill(x, d):                       # extend a steady recording by cross-fading it with itself
    while len(x) < d * R:
        k = min(len(x) // 4, R // 2); u = np.linspace(0, np.pi / 2, k); x = np.r_[x[:-k], x[-k:] * np.cos(u) + x[:k] * np.sin(u), x[k:]]
    return x[:int(d * R)]
def save(n, x, peak=.75):
    x = n1(np.asarray(x, float)) * peak; wavfile.write(os.path.join(OUT, n + '.wav'), R, (x * 32767).astype(np.int16)); s = np.abs(np.fft.rfft(x)); print(f'{n:24s}{len(x) / R:6.2f}s  centre {(s * np.fft.rfftfreq(len(x), 1 / R)).sum() / s.sum():6.0f} Hz')
def loudest(x, d):
    e = np.convolve(np.abs(x), np.ones(int(.2 * R)) / (.2 * R), 'same'); c = int(np.argmax(e)); i = np.clip(c - int(d * R / 2), 0, max(0, len(x) - int(d * R))); return x[i:i + int(d * R)]

