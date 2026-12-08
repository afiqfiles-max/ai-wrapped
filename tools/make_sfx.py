"""Generate the synthetic sound effects in assets/sfx (released as CC0 with this repo).
Run: .venv/bin/python tools/make_sfx.py   (needs numpy + ffmpeg)"""
import os, subprocess, numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/sfx')
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(x, a, d):
    n = len(x)
    e = np.minimum(1, np.arange(n) / max(1, int(SR * a))) * np.exp(-np.arange(n) / (SR * d))
    return x * e


def lp(x, k):  # one-pole low-pass, k in 0..1 (bigger = brighter)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def sweep_noise(d, f0, f1, peak):
    n = rng.standard_normal(int(SR * d))
    k = np.linspace(f0, f1, len(n))
    y = np.zeros_like(n)
    acc = 0.0
    for i, v in enumerate(n):
        acc += k[i] * (v - acc)
        y[i] = acc
    shape = np.sin(np.pi * np.clip(np.arange(len(n)) / len(n) / peak, 0, 1) / 2) ** 2
    shape *= np.exp(-np.clip(np.arange(len(n)) / len(n) - peak, 0, None) * 9)
    return y * shape


def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    raw = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-ac', '2', '-b:a', '160k', os.path.join(OUT, name + '.mp3')], input=raw, check=True)


save('whoosh-short', sweep_noise(0.45, 0.02, 0.35, 0.7))
save('whoosh-cinematic', sweep_noise(1.2, 0.01, 0.25, 0.75) + 0.4 * env(np.sin(2 * np.pi * np.cumsum(np.linspace(90, 40, int(SR * 1.2))) / SR), 0.6, 0.4))
tt = t(1.1)
save('impact-bass-1', env(np.sin(2 * np.pi * np.cumsum(55 * np.exp(-tt * 3) + 38) / SR), 0.002, 0.35) + 0.5 * env(lp(rng.standard_normal(len(tt)), 0.08), 0.001, 0.05))
tt = t(0.18)
save('pop', env(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-tt * 40) + 380) / SR), 0.001, 0.04))
tt = t(1.6)
save('chime', sum(env(np.sin(2 * np.pi * f * tt), 0.003, dcy) * g for f, dcy, g in ((1046.5, .6, 1), (1568, .45, .6), (2093, .35, .4), (2637, .25, .25))))
tt = t(1.0)
sp = np.zeros(len(tt))
for k in range(9):
    s = int(SR * (0.03 + k * 0.07 + rng.random() * 0.03))
    f = 2600 + rng.random() * 2600
    seg = env(np.sin(2 * np.pi * f * t(0.25)), 0.001, 0.06) * (1 - k / 12)
    sp[s:s + len(seg)] += seg[:len(sp) - s]
save('sparkle', sp)
print('ok')
