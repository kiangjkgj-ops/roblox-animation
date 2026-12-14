"""Sound for the ATM video: repo SFX samples + the repo's synth SFX + a synth music bed. No voice (no TTS here)."""
import glob, os, subprocess, wave
import numpy as np

REPO = "/home/claude/repo_src/town-story-engine"
src = open(REPO + "/audio_tools/mix.py").read()
ns = {}
exec(src[:src.index("def bed(d)")], ns)          # SR, tone, env, noise, smooth, SFX (the repo's own synth effects)
SR, tone, env, noise, smooth, t_, SFX = ns["SR"], ns["tone"], ns["env"], ns["noise"], ns["smooth"], ns["t_"], ns["SFX"]
DUR = 30.0
N = int(DUR * SR)

def load(p):
    tmp = "/tmp/_a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ar", str(SR), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768

_lib = {}
def sample(name, k=0):
    if name not in _lib:
        fs = sorted(glob.glob(f"{REPO}/assets/sfx/{name}_[0-9]*.wav")) or sorted(glob.glob(f"{REPO}/assets/sfx/{name}.wav"))
        _lib[name] = [load(f) for f in fs]
    v = _lib[name]
    return v[k % len(v)] if v else None

def kaching():
    a = tone(2093, 0.9, 0.002, (1, 0.5, 0.25)) + 0.8 * np.pad(tone(2637, 0.8, 0.002, (1, 0.4)), (int(0.07 * SR), int(0.1 * SR)))[:int(0.9 * SR)]
    r = smooth(noise(0.12), 2) * env(0.12, 0.001) * 0.5
    return np.pad(r, (0, len(a) - len(r))) + a

def engine(d=1.8):
    t = t_(d)
    f = 70 + 90 * np.minimum(t / 1.0, 1) - 50 * np.clip((t - 1.2) / 0.6, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    x = smooth(saw + 0.3 * np.sin(ph * 2), 6) * np.minimum(1, t / 0.1) * np.clip((d - t) / 0.3, 0, 1)
    return x

def laugh(d=1.3, f0=240):
    # short "ha" bursts: voiced buzz through a vowel-ish filter
    out = np.zeros(int(d * SR))
    for i, s in enumerate(np.arange(0, d - 0.15, 0.17)):
        L = int(0.12 * SR); tt = np.arange(L) / SR
        f = f0 * (1.0 - 0.15 * i / 8) * (1 + 0.04 * np.sin(2 * np.pi * 7 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        buzz = sum(np.sin(k * ph) / k * (1.6 if 3 <= k <= 5 else 0.6) for k in range(1, 12))
        e = np.minimum(1, tt / 0.01) * np.exp(-tt / 0.05)
        i0 = int(s * SR); out[i0:i0 + L] += (buzz * e + smooth(noise(0.12), 3) * e * 0.15)[:len(out) - i0]
    return out

EV = []
def ev(t, x, g):
    if x is None:
        return
    x = np.asarray(x, np.float32)
    x = x / (np.abs(x).max() + 1e-9)
    EV.append((t, x, g))
def S(t, name, g=0.5, k=0): ev(t, sample(name, k), g)
def Y(t, name, g=0.5): ev(t, SFX[name](), g)

# cuts: whooshes on the big moves
for t in (0.0, 3.0, 5.8, 9.25, 13.0, 14.6, 18.0, 22.4, 24.0, 28.3):
    S(t, "whoosh", 0.35, int(t))
# 1 laughed at
ev(0.15, laugh(1.4, 230), 0.4); ev(0.35, laugh(1.3, 330), 0.33); ev(1.55, laugh(0.7, 240), 0.45)
Y(2.3, "sad", 0.45)
# 2 alley
for i, t in enumerate(np.arange(3.05, 5.4, 0.27)):
    S(t, "step_concrete", 0.22, i)
Y(4.7, "sparkle", 0.35); Y(5.85, "sparkle", 0.5); Y(5.85, "rise", 0.35)
Y(7.0, "pop", 0.5); S(7.02, "ui_question", 0.45)
# 3 money
S(8.72, "ui_toggle", 0.6); Y(8.75, "ding", 0.4)
ev(9.22, kaching(), 0.65)
for i, t in enumerate(np.linspace(9.3, 11.0, 14)):
    Y(float(t), "pop", 0.18 + 0.1 * (i % 2))
for t in np.arange(9.3, 13.0, 1 / 1.7):
    S(float(t) + 0.29, "hit_soft_light", 0.25, int(t * 10))
Y(11.0, "sparkle", 0.45); ev(12.2, kaching(), 0.4)
# 4 car + mansion
ev(13.0, engine(1.75), 0.5); S(14.35, "ui_scratch", 0.35, 1)
S(14.75, "cloth", 0.4); S(15.25, "hit_soft", 0.5); ev(15.7, kaching(), 0.55); Y(16.2, "sparkle", 0.45)
# 5 rich kids
for i, t in enumerate(np.arange(18.05, 19.2, 0.26)):
    S(t, "step_concrete", 0.2, i + 3); S(t + 0.11, "step_concrete", 0.16, i + 7)
S(19.72, "ui_scratch", 0.55, 0); Y(19.86, "boing", 0.5); Y(20.6, "thud", 0.35)
Y(21.05, "pop", 0.45); S(21.08, "ui_question", 0.35, 2)
Y(22.45, "ding", 0.3)
# 6 the ATM returns
S(24.1, "ui_glitch", 0.6, 1); Y(24.12, "thud", 0.6)
ev(24.25, sample("fire_alarm")[:int(2.6 * SR)] if sample("fire_alarm") is not None else None, 0.28)
S(25.5, "ui_error", 0.45, 2); S(26.4, "ui_error", 0.4, 3)
Y(27.25, "fall", 0.4); S(27.65, "hit_soft_light", 0.4)
Y(28.3, "rise", 0.35); Y(28.75, "thud", 0.7); S(28.75, "metal_heavy", 0.45)

def music():
    out = np.zeros(N + SR)
    def put(x, t, g=1.0):
        i = int(t * SR)
        if i < len(out):
            n = min(len(x), len(out) - i); out[i:i + n] += x[:n] * g
    beat = 60 / 128
    ch = [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]]
    b = 0
    while b * beat < 23.9:
        t = b * beat
        c = ch[(b // 4) % 4]
        put(tone(c[0] / 2, 0.35, 0.004, (1, 0.6, 0.3)), t, 0.55)                         # bass
        put(tone(c[0] / 2, 0.2, 0.004, (1, 0.6, 0.3)), t + beat / 2, 0.35)
        arp = [c[0], c[1], c[2], c[1] * 2]
        for k in range(4):
            put(tone(arp[(k + b) % 4] * 2, 0.16, 0.002, (1, 0.35, 0.12)), t + k * beat / 4, 0.22)   # pluck arpeggio
        # kick + hat + clap
        put(np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t_(0.18) * 25) + 45) / SR) * env(0.18, 0.001), t, 0.7)
        put(smooth(noise(0.04), 2) * env(0.04, 0.001), t + beat / 2, 0.12)
        if b % 2 == 1:
            put(smooth(noise(0.12), 4) * env(0.12, 0.002), t, 0.22)
        b += 1
    # 24-30: tense: low drone + heartbeat kicks + high tremolo
    t0 = 24.0
    d = 5.9; tt = t_(d)
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 58.3 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt))
    drone *= np.minimum(1, tt / 0.6) * np.clip((d - tt) / 0.4, 0, 1)
    put(drone, t0, 0.35)
    trem = np.sin(2 * np.pi * 932 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(1, tt / 2) * np.clip((d - tt) / 0.4, 0, 1)
    put(trem, t0, 0.05)
    for k, t in enumerate(np.arange(24.3, 29.6, 0.75)):
        hb = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t_(0.2) * 20) + 40) / SR) * env(0.2, 0.002)
        put(hb, t, 0.6); put(hb, t + 0.2, 0.4)
    return out[:N]

mix = music() * 0.45
for t, x, g in EV:
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0:
        mix[i:i + n] += x[:n] * g
f = int(0.1 * SR); mix[-f:] *= np.linspace(1, 0, f)
os.makedirs("/home/claude/prod/out", exist_ok=True)
w = wave.open("/home/claude/prod/out/mix.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix * 0.6, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/home/claude/prod/out/mix.wav", "-af",
                "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1:LRA=7",
                "-ar", "48000", "-ac", "2", "/home/claude/prod/out/final_audio.wav"], check=True)
print("audio events:", len(EV))
