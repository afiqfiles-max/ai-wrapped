"""Measure tempo and first downbeat of a song clip, for assets/music.json (maintainer tool).

  .venv/bin/python tools/beat.py SONG.mp3 [--start S] [--len 50] [--bpm-hint 108]

Prints bpm, first_downbeat (seconds after --start) and a confidence number. Needs numpy + ffmpeg.
Check by ear: render a click track with --click out.wav and listen over the song."""
import argparse, subprocess, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('song')
ap.add_argument('--start', type=float, default=0)
ap.add_argument('--len', type=float, default=50)
ap.add_argument('--bpm-hint', type=float)
ap.add_argument('--click')
a = ap.parse_args()

SR, HOP = 22050, 128
raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', str(a.start), '-t', str(a.len), '-i', a.song, '-ac', '1', '-ar', str(SR),
                      '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32)
n = len(x) // HOP
win = 1024
frames = np.lib.stride_tricks.sliding_window_view(np.pad(x, (0, win)), win)[::HOP][:n]
spec = np.abs(np.fft.rfft(frames * np.hanning(win), axis=1))
low = spec[:, :int(150 * win / SR)].sum(1)            # kick band, for the downbeat
flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
flux = np.concatenate([[0], flux])
flux = (flux - flux.mean()) / (flux.std() + 1e-9)
fps = SR / HOP

ac = np.correlate(flux, flux, 'full')[len(flux) - 1:]
lags = np.arange(len(ac))
with np.errstate(divide='ignore'):
    bpm_l = 60 * fps / lags
m = (bpm_l > 70) & (bpm_l < 180)
if a.bpm_hint:
    m &= np.abs(bpm_l - a.bpm_hint) < a.bpm_hint * 0.08
L = lags[m][np.argmax(ac[m])]
y0, y1, y2 = ac[L - 1], ac[L], ac[L + 1]
Lf = L + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)           # parabolic refine
beat = Lf / fps
bpm = 60 / beat

# fine tempo + phase: comb over the whole clip
best = (-1e9, 0, beat)
for b in np.linspace(beat * 0.995, beat * 1.005, 41):
    for ph in np.arange(0, b, 1 / fps):
        idx = np.round((ph + np.arange(0, a.len, b)) * fps).astype(int)
        idx = idx[idx < len(flux)]
        s = flux[idx].mean()
        if s > best[0]:
            best = (s, ph, b)
score, ph, beat = best
bpm = 60 / beat
lowz = (low - low.mean()) / (low.std() + 1e-9)
bars = []
for k in range(4):
    idx = np.round((ph + k * beat + np.arange(0, a.len, 4 * beat)) * fps).astype(int)
    idx = idx[idx < len(lowz)]
    bars.append(lowz[idx].mean())
k = int(np.argmax(bars))
down = ph + k * beat
print(f'bpm {bpm:.3f}  first_downbeat {down:.3f}  beat_score {score:.2f}  bar_kick {[round(b, 2) for b in bars]}')

if a.click:
    out = np.zeros(int(a.len * SR))
    t = np.arange(int(0.03 * SR)) / SR
    for i, tt in enumerate(np.arange(ph, a.len, beat)):
        f = 1800 if abs((tt - down) / beat) % 4 < 0.01 else 1000
        s = int(tt * SR)
        c = 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 120)
        out[s:s + len(c)] += c[:len(out) - s]
    mix = x[:len(out)] * 0.6 + out[:len(x)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', a.click],
                   input=mix.astype(np.float32).tobytes(), check=True)
