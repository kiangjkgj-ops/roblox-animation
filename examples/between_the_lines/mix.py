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
# ---------------------------------------------------------------- scenes 3-7
S0 = lambda x, d=0: c[x][0] + d
def tone(f0, f1, d, wob=0, k=4): q = np.arange(int(d * S)) / S; f_ = f0 * (f1 / f0) ** (q / d) * (1 + wob * np.sin(q * 38)); return np.sin(2 * np.pi * np.cumsum(f_) / S) * np.exp(-k * q / d) * np.minimum(1, q / .004)
def boing(d=.55): return tone(190, 420, d, .16, 3)
def tick(): return bp(R.normal(size=int(.03 * S)), 1500, 6000) * np.exp(-np.arange(int(.03 * S)) / S * 190) + .5 * tone(900, 700, .03, 0, 6)[:int(.03 * S)]
def zap(d=1.1): q = np.arange(int(d * S)) / S; return bp(np.sign(np.sin(2 * np.pi * 95 * q)) * (R.random(len(q)) > .4), 700, 7000) * (.5 + .5 * np.sign(np.sin(q * 61))) * np.minimum(1, (d - q) / .1)
def scratch(d, ga=-27, t0=0, pan=.1, st=.15): [put(t0 + k * st + R.uniform(-.02, .02), bp(R.normal(size=int(.11 * S)), 2200, 7000) * np.hanning(int(.11 * S)), ga + R.uniform(-3, 2), pan) for k in range(int(d / st))]
bed(S0("T_reach"), S0("T_seat"), f("amb_school_hall"), -35, .1); [put(S0("T_reach", x), f("plate", k), -30, .5 * (-1) ** k) for k, x in enumerate((.2, 1.0, 1.9, 2.7))]; put(S0("T_reach", .3), f("whoosh", 0), -20); put(S0("T_reach", .42), f("hit_soft", 0), -17); put(S0("T_stare", .5), zap(1.2), -25)
bed(S0("T_seat"), S0("T_bed"), f("amb_school_hall"), -45); put(S0("T_seat", .25), f("cloth", 0), -22); put(S0("T_seat", 1.05), f("ui_drop", 1), -26)
[put(S0("T_tap") + (k + .5) * np.pi / 14, tick(), -19 - (k > 7) * 3) for k in range(8)]; [put(S0("T_grin", .0) + k * np.pi / 14 + .08, tick(), -21) for k in range(8)]; put(S0("T_angry", .45), f("creak"), -25); put(S0("T_angry", .92), f("ui_pop", 2), -20)
bed(S0("T_bed"), S0("T_cooked"), f("amb_night"), -40); put(S0("T_bed", .1), paper(.3), -25); put(S0("T_cooked", .33), f("ui_pop", 0), -22); put(S0("T_cooked", .8), tone(300, 1500, .7, .02, 1.2), -31); put(S0("T_cooked", 2.4), f("hit_soft", 2), -22)
for q in ("U_board", "U_mira"): put(S0(q), f("whoosh", 1), -21); scratch(1.0, -25, S0(q, .15), -.2, .13); [put(S0(q, x), f("wood_knock", k), -21, -.3) for k, x in enumerate((.95, 1.75, 2.35))]
for q in ("U_flaw", "U_mflaw"): put(S0(q, .12), f("whoosh", 2), -21); put(S0(q, .3), f("ui_confirm", 1), -24)
bed(S0("U_hide"), S0("V_exam"), f("amb_house"), -46); put(S0("U_hide", .2), f("cloth", 2), -23, .4); put(S0("U_hide", .5), f("cloth", 3), -23, -.4); [put(S0(q, .02), f("whoosh", k), -21) for k, q in enumerate(("U_susn", "U_susm"))]
[put(S0("U_lib", .05 + k * .24), f("step_wood", k), -20, .4 - .1 * k) for k in range(4)]; put(S0("U_lib", 1.45), paper(.3) , -22); put(S0("U_lib", 1.5), f("wood_knock", 3), -24); put(S0("U_place", .5), f("wood_knock", 1), -16, .3); put(S0("U_place", .9), f("ui_pop", 4), -27)
[(put(S0(q, .06), f("whoosh", 1), -16), put(S0(q, .16), f("punch", k), -17)) for k, q in enumerate(("U_horn", "U_horm"))]; z = story.words("nar")[-1][1]; put(z + .02, f("punch_light", 1), -20); put(z + .42, boing(), -24); put(S0("U_zero", .15), f("creak"), -30)
bed(S0("V_exam"), S0("V_find"), f("amb_school_hall"), -45); put(S0("V_exam", .02), paper(.35), -21); put(S0("V_exam", .25), f("xm_boom"), -27)
e_ = np.arange(int(1.5 * S)) / S; hiss = bp(R.normal(size=len(e_)), 1800, 5200) * (np.abs(np.sin(e_ * 13)) ** 2 * (.5 + .5 * np.sin(e_ * 4.1) ** 2)) * np.sin(np.pi * e_ / 1.5); put(S0("V_whisper"), hiss, -25, .3); put(S0("V_whisper"), np.roll(hiss, 9000), -26, -.3)
[put(S0("V_window", .1 + k * .4), f("step_tile", k), -27 - k, -.3) for k in range(6)]; put(S0("V_window", 2.3), f("door_close", 1), -30, -.4); bed(S0("V_find"), S0("V_read"), rain, -39, .5); put(S0("V_find", .4), paper(.45), -23); put(S0("V_stop", .8), paper(.25), -29); scratch(2.3, -28, S0("V_write", .5)); scratch(1.5, -25, S0("V_pen", .05))
bed(S0("V_read"), S0("W_enter"), f("amb_suburb"), -45); put(S0("V_read", .3), paper(.3), -27); put(S0("V_tear", 1.1), f("cloth", 4), -27); put(S0("V_tear", 2.0), paper(.2), -31)
bed(S0("W_enter"), S0("X_alone"), f("amb_school_hall"), -43); [put(S0("W_enter", .1 + k * .28), f("step_wood", k), -22, -.3 + .1 * k) for k in range(5)]; put(S0("W_enter", 1.0), f("cloth", 1), -20); put(S0("W_enter", 1.48), f("hit_soft", 3), -14); put(S0("W_enter", 1.5), paper(.3), -19); put(S0("W_pick", .55), paper(.3), -20)
put(S0("W_shock", .1), bp(R.normal(size=S), 150, 1800) * (np.arange(S) / S) ** 3, -22); put(S0("W_shock", 1.1), f("xm_boom"), -17); [put(S0("W_flash", k * .3), f("whoosh", k), -20, .4 * (-1) ** k) for k in range(5)]
put(S0("W_grab", .08), f("whoosh", 2), -15); put(S0("W_grab", .32), paper(.22), -14); put(S0("W_nothing", .3), f("ui_drop", 2), -28); put(S0("W_narrow", .35), f("ui_question", 1), -29)
bed(S0("X_alone"), S0("X_black"), f("amb_suburb"), -44); put(S0("X_alone", 1.7), paper(.2), -28); put(S0("X_open", .05), f("hit_soft_light", 1), -22); put(S0("X_open", .1), paper(.45), -21); put(S0("X_rise", .6), bp(R.normal(size=int(1.6 * S)), 200, 2200) * np.hanning(int(1.6 * S)), -27); put(S0("X_red", .28), f("ui_pop", 0), -22); put(S0("X_red", .32), tone(320, 1700, .7, .02, 1.2), -31); put(S0("X_black"), f("xm_boom"), -19)
env = uniform_filter1d(maximum_filter1d(np.abs(vo), int(.25 * S)), int(.3 * S)); talk = np.clip(env / (np.percentile(env[env > .01], 60) * .5), 0, 1); mu *= db(-19 - 12) / rms(mu) * (1.9 - 1.0 * talk)[:, None]
mix = vo[:, None] + mu + fx; e = int(.35 * S); mix[-e:] *= np.linspace(1, 0, e)[:, None]; raw = mix.astype(np.float32).tobytes(); IN = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", "-"]; g = 0
L = lambda g: "volume=%.2fdB,alimiter=limit=.82:level=0:attack=4:release=80" % g
for _ in range(3): g += -14.2 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(IN + ["-af", L(g) + ",ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode())[-1])
subprocess.run(IN + ["-af", L(g), "-ar", str(S), "-c:a", "pcm_s16le", "audio/final_audio.wav"], input=raw, check=True, capture_output=True)
t = talk > .5; print("gain %.1f  voice %.1f  music under voice %.1f  music alone %.1f  fx %.1f dB" % (g, 20 * np.log10(rms(vo[t])), 20 * np.log10(rms(mu[t])), 20 * np.log10(rms(mu[~t])), 20 * np.log10(rms(fx))))
