"""Synthesises the extra effects of the pledge film -> assets/sfx/pl_*.wav (numpy only)."""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx"); rs = np.random.RandomState(4)
t_ = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def save(n, x, pk=.9):
    x = x / abs(x).max() * pk; k = int(.01 * SR); x[-k:] *= np.linspace(1, 0, k)
    f = wave.open(os.path.join(OUT, n + ".wav"), "w"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
for i, (f0, d) in enumerate(((760, .15), (840, .13), (700, .17))):          # tiny furious dog
    t = t_(d); f = f0 * (1 + .55 * np.sin(np.pi * np.minimum(1, t / d * 1.15)) - .25 * t / d); s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x = (bp(s, 900, 1700) + .7 * bp(s, 2200, 3400) + .25 * bp(rs.randn(len(t)), 1500, 5000)) * np.minimum(1, t / .008) * np.exp(-t * 9); save("pl_yap_%d" % i, np.pad(x, (0, 3000)))
t = t_(1.1)                                                                  # a very large fist on a wooden door
x = np.sin(2 * np.pi * np.cumsum(52 + 70 * np.exp(-t * 38)) / SR) * np.exp(-t * 9) * 1.6 + bp(rs.randn(len(t)), 140, 520) * np.exp(-t * 26) * 1.5 + bp(rs.randn(len(t)), 900, 2600) * np.exp(-t * 90) * .7
for d, g in ((.047, .3), (.083, .2), (.131, .13)): k = int(d * SR); x[k:] += x[:-k] * g
save("pl_knock", np.tanh(x * 1.3))
print("ok")
