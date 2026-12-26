"""Voices + score + sound effects -> audio/final_audio.wav (stereo, about -14 LUFS)"""
import os, re, glob, subprocess, numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); import story; S = 48000; n = int(story.D * S); FX = os.path.join(H, "../../assets/sfx"); R = np.random.default_rng(5)
def load(p, ch=1, af=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-f", "f32le", "-ar", str(S), "-ac", str(ch), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
db = lambda x: 10 ** (x / 20); rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12); bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=S, output="sos"), x)
vo = np.zeros(n)
for i, (t, o, k) in story.VO.items():
    x = load("audio/raw/%s.mp3" % i, 1, "atrim=start=%.3f,asetpts=PTS-STARTPTS,highpass=f=80,atempo=%.3f" % (o, k))[:, 0]; a = np.abs(x); x = x / rms(x[a > .05 * a.max()]) * db(-19 if i != "laugh" else -23); q = min(len(x), int(.012 * S)); x[:q] *= np.linspace(0, 1, q); x[-960:] *= np.linspace(1, 0, 960)
    j = int(t * S); m = min(len(x), n - j); vo[j:j + m] += x[:m]
mu = load("audio/music.wav", 2); mu = np.pad(mu, ((0, max(0, n - len(mu))), (0, 0)))[:n]; fx = np.zeros((n, 2))
def put(t, x, g, pan=0, ref=True):
    x = np.asarray(x, float).ravel(); x = x / (np.abs(x).max() + 1e-9) * db(g); j = int(t * S); m = min(len(x), n - j)
    if m > 0 and j >= 0: fx[j:j + m] += x[:m, None] * np.array([[np.sqrt(1 - pan), np.sqrt(1 + pan)]])
def f(name, k=0): L = sorted(glob.glob(os.path.join(FX, name + "_[0-9]*.wav"))) or [os.path.join(FX, name + ".wav")]; return load(L[k % len(L)])[:, 0]
def bed(t0, t1, x, g, fade=.25):
    m = int((t1 - t0) * S); y = np.resize(x, m).copy(); y = y / rms(y) * db(g); q = int(fade * S); y[:q] *= np.linspace(0, 1, q); y[-q:] *= np.linspace(1, 0, q); j = int(t0 * S); m = min(m, n - j); fx[j:j + m] += y[:m, None]
def paper(d=.28): e = np.linspace(0, 1, int(d * S)); return bp(R.normal(size=len(e)), 1800, 9000) * np.sin(np.pi * e) ** 1.5 * (.6 + .4 * np.sin(e * 60) ** 2)
c = story.SHOTS
bed(0, 3.4, f("amb_park"), -38); bed(3.3, 17.8, f("amb_school_hall"), -44); [put(t, f("bird", k), -24, (-.4, .4, .1)[k % 3]) for k, t in enumerate((.3, 1.4, 2.5, 30.2, 31.6, 37.6))]
[put(.2 + k * .23, f("step_concrete", k), -30, .3 * (-1) ** k) for k in range(13)]
put(3.42, f("whoosh", 0), -24); put(5.12, f("whoosh", 1), -25); s = c["C_exams"][0]; put(s + .30, f("hit_soft", 1), -13); put(s + .30, paper(.2), -17); put(s + .05, paper(.25), -24)
put(c["D_smug"][0] + .15, f("cloth", 1), -28); put(10.0, f("cloth", 3), -30); put(10.35, paper(.35), -23); put(12.6, paper(.3), -28)
q = np.arange(int(1.0 * S)) / S; put(17.05, bp(R.normal(size=len(q)), 300, 3000) * (q / q[-1]) ** 3, -25)      # breath into the flashback
rain = bp(R.normal(size=n), 500, 9000) + .7 * bp(R.normal(size=n), 120, 700); drops = np.zeros(n); drops[R.integers(0, n, 900)] = R.uniform(.3, 1, 900); drops = bp(drops, 900, 3500); drops /= rms(drops); rain = rain / rms(rain) + .5 * drops; bed(17.55, 30.6, rain, -36, .8)
h = c["H_walk"][0]; [put(h + .28 + k * .42, f("step_wood", k), -22, .2) for k in range(5)]
i = c["I_pull"][0]; put(i + .5, paper(.6) + .6 * np.resize(f("cloth", 2), int(.6 * S)), -20); put(i + 1.05, f("wood_knock", 1), -30)
j = c["J_fall"][0]; [put(j + k * .2, paper(.2), -27 + k) for k in range(3)]; put(j + .66, paper(.12), -22)
w = c["M_write"][0]
for k in range(17): put(w + .12 + k * .15 + R.uniform(-.02, .02), bp(R.normal(size=int(.11 * S)), 2200, 7000) * np.hanning(int(.11 * S)), -27 + R.uniform(-3, 2), .15)
for k in range(9): put(c["R_table"][0] + k * .17, bp(R.normal(size=int(.11 * S)), 2200, 7000) * np.hanning(int(.11 * S)), -31)
put(c["O_return"][0] + .05, paper(.4), -23); put(c["O_return"][0] + .5, paper(.25), -22); st = c["S_stranger"][0]; put(st + .05, paper(.5), -24); put(st + .58, f("wood_knock", 2), -22); [put(st + 1.1 + k * .24, f("step_wood", k + 1), -25 - 2 * k, -.3) for k in range(5)]; put(st + 1.55, f("cloth", 4), -30, .2)
env = uniform_filter1d(maximum_filter1d(np.abs(vo), int(.25 * S)), int(.3 * S)); talk = np.clip(env / (np.percentile(env[env > .01], 60) * .5), 0, 1); mu *= db(-19 - 12) / rms(mu) * (1.9 - 1.0 * talk)[:, None]
mix = vo[:, None] + mu + fx; e = int(.35 * S); mix[-e:] *= np.linspace(1, 0, e)[:, None]; raw = mix.astype(np.float32).tobytes(); IN = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", "-"]; g = 0
L = lambda g: "volume=%.2fdB,alimiter=limit=.82:level=0:attack=4:release=80" % g
for _ in range(3): g += -14.2 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(IN + ["-af", L(g) + ",ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode())[-1])
subprocess.run(IN + ["-af", L(g), "-ar", str(S), "-c:a", "pcm_s16le", "audio/final_audio.wav"], input=raw, check=True, capture_output=True)
t = talk > .5; print("gain %.1f  voice %.1f  music under voice %.1f  music alone %.1f  fx %.1f dB" % (g, 20 * np.log10(rms(vo[t])), 20 * np.log10(rms(mu[t])), 20 * np.log10(rms(mu[~t])), 20 * np.log10(rms(fx))))
