"""Synthesises the sound effects of the Christmas film -> assets/sfx/xm_*.wav (numpy only, no recordings)."""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")
rs = np.random.RandomState(9); t_ = lambda d: np.arange(int(d * SR)) / SR
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, "low", fs=SR, output="sos"), x)
def noise(d): return rs.randn(int(d * SR))
def verb(x, d=1.2, k=.35):
    ir = lp(noise(d), 3500) * np.exp(-t_(d) * 5 / d); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(x, ir); y[:len(x)] = y[:len(x)] * k + x; y[len(x):] *= k; return y
def save(n, x, peak=.9):
    x = x / (abs(x).max() + 1e-9) * peak; k = int(.01 * SR); x[-k:] *= np.linspace(1, 0, k)
    f = wave.open(os.path.join(OUT, n + ".wav"), "w"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
def boom(d=1.6, f0=95, f1=34):
    t = t_(d); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 9)) / SR
    return np.sin(ph) * np.exp(-t * 3.2) + lp(noise(d), 420) * np.exp(-t * 7) * 1.4
save("xm_boom", verb(boom(), 1.5, .5))
t = t_(.9); save("xm_fly", verb(bp(noise(.9), 300, 1500) * np.sin(np.pi * t / .9) ** 2 + .35 * np.sin(2 * np.pi * np.cumsum(700 - 420 * t / .9) / SR) * np.sin(np.pi * t / .9) ** 2, .8, .3))
d = 6.0; t = t_(d); w = lp(noise(d), 520, 3); w2 = bp(noise(d), 320, 460, 2)
save("xm_wind", (w * (.6 + .4 * np.sin(t * 1.3)) + 1.6 * w2 * (.5 + .5 * np.sin(t * 2.1 + 1)) ** 2) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .8))
def voice(f, d, vib, F, slide=0):
    t = t_(d); f_ = f * (1 + slide * np.sin(np.pi * np.minimum(1, t / d))) * (1 + .012 * np.sin(2 * np.pi * vib * t)); ph = np.cumsum(f_) / SR; s = 2 * (ph % 1) - 1
    return sum(g * bp(s, c * .88, c * 1.12) for c, g in F)
AH = [(750, 1), (1150, .6), (2600, .2)]; EY = [(480, 1), (1900, .5), (2550, .25)]; HO = [(430, 1), (850, .6), (2400, .1)]
d = 3.2; x = np.zeros(int(d * SR))
for k in range(46):
    L = rs.uniform(.6, 1.5); s = rs.uniform(0, d - L); v = voice(rs.choice([rs.uniform(130, 210), rs.uniform(230, 420)]), L, rs.uniform(4, 7), (AH, EY)[k % 2], rs.uniform(.05, .3)); v *= np.sin(np.pi * t_(L)[:len(v)] / L) ** .7
    i = int(s * SR); x[i:i + len(v)] += v * rs.uniform(.4, 1)
t = t_(d); save("xm_cheer", verb(x * np.minimum(1, t / .25) * np.minimum(1, (d - t) / 1.0), 1.0, .4))
d = 1.2; x = np.zeros(int(d * SR))
for k in range(9):
    L = rs.uniform(.3, .55); v = voice(rs.uniform(110, 190), L, 5, HO, .2) * np.sin(np.pi * t_(L) / L) ** .5; i = int(rs.uniform(0, .55) * SR); x[i:i + len(v)] += v
save("xm_shout", verb(x, .8, .3))
t = t_(1.5); save("xm_sting", verb(sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 4)) for f in (110, 155.6, 233)) * np.exp(-t * 2.6) * np.minimum(1, t / .01), 1.2, .4))
x = np.zeros(int(3.0 * SR))
for i, a in enumerate((0, .5, .75, 1.0, 1.5, 1.75, 2.0, 2.25, 2.5)): b = boom(.4, 140, 60); k = int(a * SR); x[k:k + len(b)] += b * (.9 if i % 3 == 0 else .55)
save("xm_drum", verb(x, .8, .35))
d = 5.0; t = t_(d); x = lp(noise(d), 110, 3) * 5 * np.minimum(1, t / .5) * np.minimum(1, (d - t) / 1.6)
for k in range(46):
    s = rs.uniform(.4, 4.0); L = rs.uniform(.15, .5); c = lp(noise(L), rs.uniform(300, 1300)) * np.exp(-t_(L) * 11 / L * .6); i = int(s * SR); x[i:i + len(c)] += c * rs.uniform(.2, .8)
save("xm_rumble", verb(x, 1.6, .4))
t = t_(.9); save("xm_flash", verb(bp(noise(.9), 900, 5000) * (t / .9) ** 3 * .4 + sum(np.sin(2 * np.pi * f * t) for f in (880, 1318.5, 1760)) * (t / .9) ** 2 * .25, 1.2, .8))
x = np.zeros(int(3.2 * SR))
for i, f in enumerate((1174.7, 1480, 1760, 1480, 2349.3, 1760)):
    b = sum(a * np.sin(2 * np.pi * f * m * t_(1.6)) * np.exp(-t_(1.6) * k) for m, a, k in ((1, 1, 3), (2.76, .4, 6), (5.4, .15, 11), (.5, .3, 2.5))); k = int(i * .28 * SR); x[k:k + len(b)] += b[:len(x) - k]
save("xm_bells", verb(x, 1.6, .4))
x = np.zeros(int(1.9 * SR)); b = boom(.7, 120, 45); x[:len(b)] += b
for k in range(90): s = .12 + rs.exponential(.35); c = noise(.006) * np.exp(-t_(.006) * 500); i = int(s * SR); x[i:i + len(c)] += c[:max(0, len(x) - i)] * rs.uniform(.05, .2) if i < len(x) - 400 else 0
save("xm_firework", verb(x, 1.6, .45))
print("ok")
