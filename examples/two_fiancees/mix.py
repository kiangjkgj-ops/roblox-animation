"""Voices + score + sound effects -> audio/final_audio.wav (stereo, about -14 LUFS). Takes audio/vo/ID.wav (or .mp3)"""
import os, re, glob, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.ndimage import uniform_filter1d, maximum_filter1d
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); import story; S = 48000; n = int(story.D * S); FX = os.path.join(H, "../../assets/sfx"); R = np.random.default_rng(5); c = story.SHOTS
def load(p, ch=1, af=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-f", "f32le", "-ar", str(S), "-ac", str(ch), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
db = lambda x: 10 ** (x / 20); rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12); bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=S, output="sos"), x)
vo = np.zeros(n); room = R.normal(size=int(.35 * S)) * np.exp(-np.arange(int(.35 * S)) / S * 16); room /= np.sqrt((room ** 2).sum())
for i, t in story.VO.items():
    x = load(next(q for e in ("mp3", "wav") for q in [f"audio/vo/{i}.{e}"] if os.path.exists(q)), 1, "highpass=f=80")[:, 0]; a = np.abs(x); x = x / rms(x[a > .05 * a.max()]) * db(-19)
    if i not in story.NAR and i != "n4": w = fftconvolve(x, room)[:len(x) + 9000]; x = np.pad(x, (0, len(w) - len(x))) + .10 * w                    # people in a place get a little room; the narrator stays close
    q = 300; x[:q] *= np.linspace(0, 1, q); x[-960:] *= np.linspace(1, 0, 960); j = int(t * S); m = min(len(x), n - j); vo[j:j + m] += x[:m]
mu = load("audio/music.wav", 2); mu = np.pad(mu, ((0, max(0, n - len(mu))), (0, 0)))[:n]; fx = np.zeros((n, 2))
def put(t, x, g, pan=0):
    x = np.asarray(x, float).ravel(); x = x / (np.abs(x).max() + 1e-9) * db(g); j = int(t * S); m = min(len(x), n - j)
    if m > 0 and j >= 0: fx[j:j + m] += x[:m, None] * np.array([[np.sqrt(1 - pan), np.sqrt(1 + pan)]])
def f(name, k=0): L = sorted(glob.glob(os.path.join(FX, name + "_[0-9]*.wav"))) or [os.path.join(FX, name + ".wav")]; return load(L[k % len(L)])[:, 0]
def bed(a, z, x, g, fade=.2):
    t0, t1 = c[a][0], c[z][0]; m = int((t1 - t0) * S); y = np.resize(x, m).copy(); y = y / rms(y) * db(g); q = int(fade * S); y[:q] *= np.linspace(0, 1, q); y[-q:] *= np.linspace(1, 0, q); j = int(t0 * S); m = min(m, n - j); fx[j:j + m] += y[:m, None]
T = story.at
def steps(s, k0, k1, dt, kind, g, pan=0, off=.05): [put(T(s, off + k * dt), f("step_" + kind, k), g, pan) for k in range(k0, k1)]
def tone(f0, f1, d, wob=0, k=4): q = np.arange(int(d * S)) / S; f_ = f0 * (f1 / f0) ** (q / d) * (1 + wob * np.sin(q * 38)); return np.sin(2 * np.pi * np.cumsum(f_) / S) * np.exp(-k * q / d) * np.minimum(1, q / .004)
def paper(d=.28): e = np.linspace(0, 1, int(d * S)); return bp(R.normal(size=len(e)), 1800, 9000) * np.sin(np.pi * e) ** 1.5 * (.6 + .4 * np.sin(e * 60) ** 2)
def glass(d=1.4):
    m = int(d * S); y = np.zeros(m); q = np.arange(m) / S; y += bp(R.normal(size=m), 2500, 15000) * np.exp(-q * 16) * 1.4
    for _ in range(90): a = R.exponential(.22); j = int(a * S); fr = R.uniform(2200, 11000); w = np.sin(2 * np.pi * fr * q[:max(0, m - j)]) * np.exp(-q[:max(0, m - j)] * R.uniform(18, 60)) * R.uniform(.05, .4); y[j:j + len(w)] += w
    return y
def engine(d, f0=70, f1=48): q = np.arange(int(d * S)) / S; ph = np.cumsum(np.linspace(f0, f1, len(q))) / S; return np.tanh(2 * np.sin(2 * np.pi * ph) + np.sin(4 * np.pi * ph)) * .6 + bp(R.normal(size=len(q)), 60, 500) * .7
def screech(d=.5): q = np.arange(int(d * S)) / S; return (np.sin(2 * np.pi * np.cumsum(1150 + 160 * np.sin(q * 70) + R.normal(size=len(q)) * 90) / S) + .5 * bp(R.normal(size=len(q)), 900, 3500)) * np.sin(np.pi * np.minimum(1, q / d)) ** .6
hall, night, street, house, park = f("amb_school_hall"), f("amb_night"), f("amb_street"), f("amb_house"), f("amb_park")
# 1
bed("A_cafe", "A_city", hall, -33, .05); [put(T("A_cafe", .3 + k * .7), f("plate", k), -30, .5 * (-1) ** k) for k in range(4)]; steps("A_cafe", 0, 7, .26, "tile", -30, .2); put(0, f("whoosh", 1), -20); put(T("A_city"), f("xm_boom"), -20); steps("A_boss", 0, 5, .33, "concrete", -20); [put(T("A_vault", .05 + k * .22), f("ui_confirm", k), -32) for k in range(3)]; put(T("A_vault", .5), paper(.9), -26)
bed("A_bump", "A_exist", hall, -33); put(T("A_bump", .3), f("whoosh", 0), -20); put(T("A_bump", .48), f("hit_soft", 1), -13); put(T("A_bump", 1.24), f("plate", 1), -12, -.2); put(T("A_bump", 1.3), f("plate", 3), -16, .2); put(T("A_bump", 1.42), f("metal", 0), -20); bed("A_exist", "B_walk", hall, -38); put(T("A_exist", .85), f("ui_drop", 1), -30); put(T("A_pick", .2), f("cloth", 1), -22); put(T("A_pick", 1.28), f("ui_pop", 1), -24)
# 2
bed("B_walk", "B_gate", street, -36); steps("B_walk", 0, 4, .36, "concrete", -23); bed("B_gate", "B_vin1", night, -36); steps("B_gate", 0, 4, .36, "concrete", -26); put(T("B_gate", .35), f("cloth", 0), -20); put(T("B_gate", 1.15), f("door_close", 0), -20); bed("B_vin1", "C_pal", house, -40); fire = np.zeros(n)
for k in range(60): put(R.uniform(c["B_vin1"][0], c["B_unf"][1] - .1), bp(R.normal(size=900), 1500, 7000) * np.exp(-np.arange(900) / 160), -40 - R.uniform(0, 8), .2)
put(T("B_wide"), f("whoosh", 2), -26); [put(T("B_photos", x), paper(.5), -18, p) for x, p in ((.1, -.2), (.6, .2))]; put(T("B_noah1", .5), f("cloth", 2), -30); put(T("B_no", .1), f("xm_boom"), -20); put(T("B_unf", .15), f("cloth", 3), -24); put(T("B_unf", .1), tone(320, 130, .6, 0, 1.5), -32)
# 3
bed("C_pal", "C_ball", park, -34); put(T("C_pal", .3), f("bird", 0), -28); water = bp(R.normal(size=S * 2), 700, 6000); put(T("C_pal"), water[:int(1.2 * S)], -34); bed("C_ball", "C_hotel", hall, -36, .1); [put(T("C_ball", .3 + .4 * k), tone(2600 + 300 * k, 2590 + 300 * k, .5, 0, 5), -32) for k in range(2)]; bed("C_hotel", "C_lib", street, -36, .1); put(T("C_hotel", .05), f("whoosh", 1), -27); put(T("C_lib", .65), f("wood_knock", 1), -26); put(T("C_queen", .42), f("wood_knock", 2), -15); put(T("C_queen", .74), f("wood_knock", 0), -14); put(T("C_queen", .85), f("wood_knock", 3), -24)
put(T("C_fort"), engine(1.35, 90, 45) * np.linspace(1, .1, int(1.35 * S)), -22); put(T("C_guards", .4), f("hit_soft", 0), -16); steps("C_guards", 0, 1, 1, "concrete", -16, 0, .3); bed("C_din", "C_tear", house, -40); [put(T("C_din", .5 + k * .35), f("plate", k), -28, .5) for k in range(2)]; put(T("C_head", .3), f("ui_toggle", 0), -24); tear = paper(.55) + .7 * np.resize(f("cloth", 2), int(.55 * S)); put(T("C_tear", 1.2), tear, -11); put(T("C_tear", 1.27), f("xm_boom"), -17); put(T("C_fix", .55), f("cloth", 1), -30)
# 4
bed("D_sleep", "D_student", hall, -38); put(T("D_sleep", .1), bp(R.normal(size=int(.6 * S)), 200, 900) * np.hanning(int(.6 * S)), -33); put(T("D_sleep", 1.13), f("wood_knock", 1), -20); put(T("D_isa", 2.0), f("ui_pop", 4), -30); put(T("D_student", .03), f("ui_scratch", 0), -20); put(T("D_student", .58), f("whoosh", 2), -18); put(T("D_bag", .15), f("whoosh", 0), -20); put(T("D_bag", .3), f("hit_soft", 3), -10); put(T("D_bag", .31), f("metal", 1), -22); [put(T(q, .0), f("whoosh", k), -18, (-.4, .4)[k]) for k, q in enumerate(("D_gl1", "D_gl2"))]
def zap(d=1.0): q = np.arange(int(d * S)) / S; return bp(np.sign(np.sin(2 * np.pi * 95 * q)) * (R.random(len(q)) > .4), 700, 7000) * (.5 + .5 * np.sign(np.sin(q * 61))) * np.minimum(1, (d - q) / .1)
put(T("D_gl1", .9), zap(.4), -26); put(T("D_gl2", 1.2), zap(.6), -26); bed("D_ref", "D_dead", hall, -44); put(T("D_boys"), f("mystery_sting"), -26); put(T("D_boys", .5), f("creak"), -26); put(T("D_dead", .3), tone(700, 180, .8, .03, 1), -30)
# 5
wind = bp(R.normal(size=n), 150, 900) * (1 + .6 * np.sin(np.arange(n) / S * .9)); bed("E_door", "F_walk", wind, -42, .4); bed("E_door", "E_over", park, -42, .4); put(T("E_door", .02), f("door_open", 0), -22, -.4); steps("E_door", 0, 4, .3, "concrete", -24, -.2); [put(t, f("bird", k), -34, .4 * (-1) ** k) for k, t in enumerate(map(story.tmap, (66.9, 70.4, 73.0, 79.6)))]; put(T("E_weird", .98), f("hit_soft_light", 0), -20); put(T("E_laugh", .05), f("cloth", 1), -30)
# 6
bed("F_walk", "F_hands", night, -36, .4); steps("F_walk", 0, 6, .35, "concrete", -23); steps("F_smile", 0, 5, .38, "concrete", -24); put(T("F_shatter", .2), glass(), -5, .2); put(T("F_shatter", .19), f("xm_boom"), -13); put(T("F_shatter", .2), f("punch", 0), -14); heart = lambda t, g: (put(t, tone(62, 40, .2, 0, 5), g), put(t + .15, tone(56, 38, .2, 0, 5), g - 4)); [heart(T("F_freeze", .15 + k * .42), -10) for k in range(5)]
steps("F_shadow", 0, 4, .15, "concrete", -20, .1, .3); put(T("F_chaos", 0), engine(.6, 130, 60), -16, .4); put(T("F_chaos", .15), screech(.45), -17, .4); put(T("F_chaos", .38), f("door_open", 0), -17, .3); steps("F_chaos", 0, 5, .13, "concrete", -18, .1, .5); steps("F_rush", 0, 9, .13, "concrete", -16); put(T("F_rush", 1.0), f("door_close", 1), -11)
bed("F_hands", "G_lib", engine(4, 52, 52), -36, .3); [heart(T("F_hands", .1 + k * .75), -15 - k * 2) for k in range(4)]; put(T("F_hands", .2), f("cloth", 2), -28)
# 7
bed("G_lib", "G_room", house, -42); tk = lambda: bp(R.normal(size=1400), 1500, 6000) * np.exp(-np.arange(1400) / 250); [put(c["G_lib"][0] + .1 + k * .5, tk(), -31) for k in range(9)]; put(T("G_lib", .4), paper(.35), -26)
def buzz(d=.42): q = np.arange(int(d * S)) / S; return np.tanh(3 * np.sin(2 * np.pi * 155 * q)) * np.minimum(1, np.minimum(q, d - q) / .02)
for a, b_ in (("G_lib", .85), ("G_phone", 0), ("G_room", .55), ("G_ph2", 0)): put(T(a, b_), buzz(), -23); put(T(a, b_), f("ui_confirm", 1), -30)
put(T("G_int", .62), f("hit_soft_light", 1), -13); put(T("G_int", .6), paper(.15), -22); bed("G_room", "G_mem", night, -42); put(T("G_file", .05), paper(.4), -20); put(T("G_file", .1), f("hit_soft_light", 0), -18); put(T("G_file", .55), f("xm_boom"), -20); put(T("G_look", .1), paper(.25), -28); put(T("G_mem"), bp(R.normal(size=int(.4 * S)), 300, 3000) * np.hanning(int(.4 * S)), -26); put(T("G_isa", 0), f("whoosh", 1), -20); put(T("G_isa", .02), f("xm_boom"), -14)
# 8
bed("H_isa", "H_smile", hall, -37); put(T("H_isa", .02), f("bell"), -30); put(T("H_isa", .15), f("bird", 1), -32); put(T("H_sit", .06), bp(R.normal(size=int(.28 * S)), 250, 2200) * np.hanning(int(.28 * S)), -16, .3); put(T("H_sit", .3), f("wood_knock", 3), -18); put(T("H_sigh", 1.05), bp(R.normal(size=int(.5 * S)), 400, 2600) * np.hanning(int(.5 * S)), -30); put(T("H_smile"), bp(R.normal(size=int(1.1 * S)), 150, 1800) * np.linspace(0, 1, int(1.1 * S)) ** 3, -20); put(T("X_title"), f("xm_boom"), -8); put(T("X_title", 2.35), f("ui_drop", 2), -30)
env = uniform_filter1d(maximum_filter1d(np.abs(vo), int(.25 * S)), int(.3 * S)); talk = np.clip(env / (np.percentile(env[env > .01], 60) * .5), 0, 1); mu *= db(-19 - 12) / rms(mu) * (2.0 - 1.1 * talk)[:, None]
mix = vo[:, None] + mu + fx; e = int(.5 * S); mix[-e:] *= np.linspace(1, 0, e)[:, None]; raw = mix.astype(np.float32).tobytes(); IN = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", "-"]; g = 0
L = lambda g: "volume=%.2fdB,alimiter=limit=.82:level=0:attack=4:release=80" % g
for _ in range(3): g += -14.2 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(IN + ["-af", L(g) + ",ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode())[-1])
subprocess.run(IN + ["-af", L(g), "-ar", str(S), "-c:a", "pcm_s16le", "audio/final_audio.wav"], input=raw, check=True, capture_output=True)
t = talk > .5; D = lambda x: 20 * np.log10(rms(x)); print("gain %.1f  voice %.1f  music under voice %.1f  music alone %.1f  fx %.1f dB" % (g, D(vo[t]), D(mu[t]), D(mu[~t]), D(fx)))
k = list(story.CUTS); names = story.NAMES
print("music+fx against voice, by scene:", {a: "%.0f/%.0f/%.0f" % tuple(D(x[int(c[p][0] * S):int(c[q][1] * S)]) for x in (vo, mu, fx)) for a, p, q in (("1", "A_cafe", "A_pick"), ("2", "B_walk", "B_unf"), ("3", "C_pal", "C_fix"), ("4", "D_sleep", "D_dead"), ("5", "E_door", "E_share"), ("6", "F_walk", "F_n2"), ("7", "G_lib", "G_isa"), ("8", "H_isa", "H_smile"))})
