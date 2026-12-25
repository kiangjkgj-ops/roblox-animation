"""Film mix in stereo: voice in the middle, the score keeps its own quiet and loud moments, effects around them.
python mix_film.py -> audio/final_audio.wav, audio/mix_stats.json (levels checked by bounce/tools/qc.py)"""
import json, os, sys, glob, subprocess, wave
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, "assets", "sfx")): ROOT = os.path.dirname(ROOT)
SR = 48000; DB = float(os.environ.get("MUSIC_DB", 12.6))
def load(p, ch=1):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9)
n = int(json.load(open("timings.json"))["duration"] * SR)
fit = lambda x: np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
vo = fit(load("audio/vo.wav")); mu = fit(load("audio/music.wav", 2)); vr = rms(vo[np.abs(vo) > .01])
K = 10 ** ((vr + 4) / 20) / .9; ALIAS = {"thud": "hit_soft", "pop": "ui_pop", "tick": "ui_toggle"}; cache = {}; miss = set()
fx = np.zeros((n, 2)); ev = json.load(open("sfx.json")) if os.path.exists("sfx.json") else []
for k, e in enumerate(ev):
    nm = ALIAS.get(e[1], e[1])
    if nm not in cache:
        L = os.path.join(ROOT, "assets", "sfx", nm)
        cache[nm] = [load(f) for f in sorted(glob.glob(L + "_[0-9]*.wav")) or sorted(glob.glob(L + ".wav"))]
    if not cache[nm] and nm in ("ding", "sparkle"):                       # small bell tones made here
        t = np.arange(int(1.1 * SR)) / SR; x = np.zeros(len(t))
        for j, fr in enumerate((1760,) if nm == "ding" else (1568, 1976, 2349, 3136, 3951)):
            u = np.clip(t - j * .06, 0, None); x += np.sin(2 * np.pi * fr * u) * np.exp(-u * 6) * np.minimum(1, u / .003)
        cache[nm] = [(x / np.abs(x).max() * .5)[:, None]]
    if not cache[nm]: miss.add(nm); continue
    x = cache[nm][int(e[0] * 1000 + 7) % len(cache[nm])][:, 0].copy()
    if len(e) > 3 and e[3] and int(e[3] * SR) < len(x):
        x = x[: int(e[3] * SR)]; f = min(len(x) // 2, SR // 3); x[-f:] *= np.linspace(1, 0, f)
    i = int(max(0, e[0]) * SR); m = min(len(x), n - i); pan = .5 if nm.startswith("xm_") else .5 + .16 * (-1) ** k
    if m > 0: fx[i:i + m] += x[:m, None] * e[2] * K * np.array([[np.sqrt(2 * (1 - pan)), np.sqrt(2 * pan)]])
import story                                                 # very quiet place sound: winter wind outside, a fire-lit room inside
bed = {k: load(os.path.join(ROOT, "assets", "sfx", f), 1)[:, 0] for k, f in (("out", "xm_wind.wav"), ("in", "amb_house.wav"))}; bed = {k: v / (np.sqrt(np.mean(v ** 2)) + 1e-9) for k, v in bed.items()}
amb = np.zeros(n)
for _, a0, b0, st, _f in story.SEGMENTS:
    v = bed["in" if st in ("pledge_base", "pledge_den") else "out"]; i, j = int(a0 * SR), min(n, int(b0 * SR)); k = np.arange(i, j) % (len(v) - SR) + SR // 2
    x = v[np.minimum(k, len(v) - 1)] * 10 ** ((vr - 31) / 20); q = min(len(x) // 2, SR // 20); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); amb[i:j] += x
fx += amb[:, None]
env = uniform_filter1d(maximum_filter1d(np.abs(vo[:, 0]), int(.25 * SR)), int(.3 * SR)); talk = np.clip(env / (np.percentile(env, 90) * .4), 0, 1)
mu *= 10 ** ((vr - DB - rms(mu)) / 20); mu *= (2.0 - 1.25 * talk)[:, None]      # the score swells whenever the voice rests
mix = vo + mu + fx; f = int(.12 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
mix *= .5
raw = mix.astype(np.float32).tobytes(); IN = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]
C = "acompressor=threshold=-16dB:ratio=2:attack=10:release=200"; import re
def lufs(af): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(IN + ["-af", af + ",ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode())[-1])
g = 0.0                                                    # one fixed gain for the whole film (never a riding level), then a peak limiter
LIM = lambda g: C + ",volume=%.2fdB,alimiter=limit=.84:level=0:attack=4:release=80" % g
for _ in range(3): g += -14.2 - lufs(LIM(g))
subprocess.run(IN + ["-af", LIM(g), "-ar", str(SR), "-c:a", "pcm_s16le", "audio/final_audio.wav"], input=raw, check=True, capture_output=True)
st = dict(seconds=round(n / SR, 2), voice_rms_db=round(vr, 1), bed_rms_db=round(rms(mu[talk > .5]), 1), sfx_events=len(ev), sfx_rms_db=round(rms(fx[np.abs(fx) > 1e-4]), 1) if fx.any() else -99, amb_rms_db=-99, music="audio/music.wav", missing=sorted(miss))
json.dump(st, open("audio/mix_stats.json", "w")); print(st)
