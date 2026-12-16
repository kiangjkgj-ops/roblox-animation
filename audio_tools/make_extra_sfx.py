"""Makes extra sound effects into assets/sfx (synthesised with numpy; the laugh and scream with the offline Kokoro voice).

    python audio_tools/make_extra_sfx.py

bell, creak, owl, stomach_growl, mystery_sting, phone_ring, truck_beep, end_sting, tyler_laugh, noah_scream.
All original sounds made here, free to use.
"""
import os
import wave

import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "sfx")
rs = np.random.RandomState(11)


def t_(d):
    return np.arange(int(d * SR)) / SR


def save(name, x):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    f = min(len(x) // 4, int(0.01 * SR))
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    w = wave.open(os.path.join(OUT, name + ".wav"), "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()
    print("made", name, "%.2fs" % (len(x) / SR))


def lowpass(x, a):
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def bell():
    """Big clock-tower bong: inharmonic partials, long decay."""
    t = t_(2.6)
    parts = [(110, 1.0, 2.2), (220, 0.6, 1.6), (264, 0.5, 1.2), (330, 0.35, 0.9), (440, 0.3, 0.7),
             (553, 0.2, 0.5), (731, 0.12, 0.35)]
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in parts)
    return x * np.minimum(1, t / 0.003)


def creak():
    """Wooden floorboard creak: a slow buzzy pulse train with a wobbling pitch, band-limited."""
    d = 0.75
    t = t_(d)
    f = 90 + 40 * np.sin(2 * np.pi * 1.3 * t) + 25 * rs.randn(len(t)).cumsum() / np.sqrt(len(t))
    ph = np.cumsum(f) / SR
    pulses = (np.mod(ph, 1.0) < 0.08).astype(float)
    x = lowpass(pulses - pulses.mean(), 0.25) - lowpass(pulses - pulses.mean(), 0.02)
    return x * np.sin(np.pi * t / d) ** 0.7


def owl():
    """Hoo, hoo-hoo."""
    out = []
    for d, gap in ((0.32, 0.18), (0.2, 0.06), (0.36, 0.0)):
        t = t_(d)
        f = 370 - 40 * t / d
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        x *= np.sin(np.pi * t / d) ** 1.5
        x += 0.04 * lowpass(rs.randn(len(t)), 0.1) * np.sin(np.pi * t / d)
        out += [x, np.zeros(int(gap * SR))]
    return np.concatenate(out)


def stomach_growl():
    """Long rumbly gurgle: low wobbling tone + filtered noise bubbles."""
    d = 1.3
    t = t_(d)
    f = 70 + 30 * np.sin(2 * np.pi * 3.1 * t) + 20 * np.sin(2 * np.pi * 7.3 * t) + 40 * t
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = lowpass(x, 0.03)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) * np.sin(2 * np.pi * 2.3 * t)
    bub = lowpass(rs.randn(len(t)), 0.05) * (np.mod(t, 0.23) < 0.05)
    return (x * am + 0.6 * bub) * np.sin(np.pi * t / d) ** 0.5


def mystery_sting():
    """Low boom + dissonant swelling strings-like chord (tritone), for reveals."""
    d = 2.2
    t = t_(d)
    boom = np.sin(2 * np.pi * np.cumsum(80 * np.exp(-t * 3) + 35) / SR) * np.exp(-t / 0.5)
    chord = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t)) for f in (146.8, 207.7, 293.7, 415.3))
    chord *= np.minimum(1, t / 0.25) * np.exp(-t / 1.4) * 0.35
    return boom * 1.2 + chord


def end_sting():
    """Cut-to-black hit: deep boom + high shimmer."""
    d = 2.8
    t = t_(d)
    boom = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 5) + 32) / SR) * np.exp(-t / 0.9)
    hit = lowpass(rs.randn(len(t)), 0.3) * np.exp(-t / 0.08)
    chord = sum(np.sin(2 * np.pi * f * t) for f in (65.4, 98.0, 155.6, 196.0)) * np.exp(-t / 1.2) * 0.25
    return boom * 1.4 + hit * 0.5 + chord


def phone_ring():
    """Two bursts of a trilling phone ring."""
    out = []
    for _ in range(2):
        t = t_(0.9)
        x = (np.sin(2 * np.pi * 1300 * t) + np.sin(2 * np.pi * 1650 * t)) * (np.sin(2 * np.pi * 20 * t) > 0)
        out += [x * 0.5, np.zeros(int(0.35 * SR))]
    return np.concatenate(out)


def truck_beep():
    """Reversing tow-truck beeps."""
    out = []
    for _ in range(4):
        t = t_(0.28)
        out += [np.sin(2 * np.pi * 1040 * t) + 0.3 * np.sin(2 * np.pi * 2080 * t), np.zeros(int(0.22 * SR))]
    return np.concatenate(out)


def voice(text, v, speed):
    from kokoro_onnx import Kokoro
    cache = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
    tts = Kokoro(os.path.join(cache, "kokoro-v1.0.onnx"), os.path.join(cache, "voices-v1.0.bin"))
    a, sr = tts.create(text, voice=v, speed=speed, lang="en-us")
    a = np.asarray(a, np.float64)
    idx = np.round(np.arange(int(len(a) * SR / sr)) * sr / SR).astype(int).clip(0, len(a) - 1)
    a = a[idx]
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 200): nz[-1] + 2000] if len(nz) else a


if __name__ == "__main__":
    for name, fn in (("bell", bell), ("creak", creak), ("owl", owl), ("stomach_growl", stomach_growl),
                     ("mystery_sting", mystery_sting), ("end_sting", end_sting), ("phone_ring", phone_ring),
                     ("truck_beep", truck_beep)):
        save(name, fn())
    try:
        save("tyler_laugh", voice("Ha ha ha ha ha!", "am_liam", 1.15))
        save("noah_scream", voice("Aaaaaaah!", "am_puck", 1.0))
    except Exception as e:  # no Kokoro voice installed: these two are skipped (the mix just leaves them out)
        print("laugh/scream skipped:", e)
