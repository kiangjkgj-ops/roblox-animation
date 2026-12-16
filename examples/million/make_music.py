"""Original background score for "Everyone Got $1,000,000 Except Him" -> audio/music.wav (numpy only).

Mood changes with the story (times from the beats):
  0.0  bouncy major (town, school)          26.4 gentle (park, sandwich)      39.8 mystery (the key)
  51.8 spooky (old house)                   64.6 tech suspense + clock (control room)
  76.3 reveal swell, 89.6 big happy hit ($10,000,000)                   92.6 midnight bells, then
  94.7 silly sad-trombone bounce (money gone)   102.2 warm and emotional (restaurant)
  112.5 mystery again (phase two)  118.9 music stops for the final sting.
"""
import os
import wave

import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
import sys  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import plan_story  # noqa: E402


def T(spec):
    return plan_story.clip_time(HERE, spec)


DUR = T("end")                   # as long as the voice track
rs = np.random.RandomState(3)
out = np.zeros(int(DUR * SR) + SR)


def t_(d):
    return np.arange(int(d * SR)) / SR


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def put(x, t, g=1.0):
    i = int(t * SR)
    if 0 <= i < len(out):
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n] * g


def pluck(f, d=0.35, bright=0.3):           # marimba / piano-ish
    t = t_(d)
    return (np.sin(2 * np.pi * f * t) + bright * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)) \
        * np.minimum(1, t / 0.003) * np.exp(-t / (d / 3.5))


def pad(f, d, att=0.4):                      # soft sustained chord voice
    t = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * t + 0.2 * np.sin(2 * np.pi * 4.5 * t)) / k ** 1.6 for k in (1, 2, 3))
    env = np.minimum(1, t / att) * np.minimum(1, (d - t) / 0.4).clip(0, 1)
    return x * env


def bass(f, d=0.4):
    t = t_(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.005) * np.exp(-t / (d / 2.5))


def kick():
    t = t_(0.25)
    return np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 20) + 45) / SR) * np.exp(-t / 0.09)


def hat(d=0.05):
    x = rs.randn(int(d * SR))
    x = x - np.convolve(x, np.ones(8) / 8, "same")
    return x * np.exp(-t_(d) / (d / 4))


def tick():
    t = t_(0.03)
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.006)


def brass(f, d):                              # cartoon trombone (sawtooth-ish with a wobble)
    t = t_(d)
    ph = np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))) / SR
    x = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 7))
    return x * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08).clip(0, 1)


def section(t0, t1, fn):
    """Render a section into its own buffer, fade 0.35 s at both ends, then mix in."""
    global out
    keep = out
    out = np.zeros(int((t1 - t0 + 2) * SR))
    fn(t1 - t0)
    seg = out[:int((t1 - t0) * SR)]
    f = int(0.35 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    out = keep
    put(seg, t0)


def bouncy(d):          # C major I-V-vi-IV, 112 bpm
    b = 60 / 112
    ch = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    k = 0
    while k * b < d:
        c = ch[(k // 4) % 4]
        put(bass(note(c[0] - 12)), k * b, 0.6)
        put(kick(), k * b, 0.35 if k % 2 == 0 else 0.0)
        put(pluck(note(c[[0, 2, 1, 2][k % 4]] + 12)), k * b, 0.3)
        put(pluck(note(c[[1, 0, 2, 1][k % 4]] + 12)), (k + 0.5) * b, 0.24)
        put(hat(), (k + 0.5) * b, 0.06)
        k += 1


def gentle(d):          # F major, slow and soft
    b = 60 / 88
    ch = [[53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55]]
    k = 0
    while k * b < d:
        c = ch[(k // 4) % 4]
        if k % 4 == 0:
            for m in c:
                put(pad(note(m), 4 * b + 0.3), k * b, 0.09)
        put(pluck(note(c[k % 3] + 24), 0.6, 0.15), k * b, 0.16)
        k += 1


def mystery(d):         # D minor pulse + tritone pad
    b = 60 / 96
    k = 0
    while k * b < d:
        put(bass(note(38), 0.25), k * b / 2, 0.45)
        if k % 8 == 0:
            for m in (50, 53, 56):
                put(pad(note(m), 8 * b / 2 * 2, 1.0), k * b / 2, 0.08)
        if k % 4 == 2:
            put(pluck(note([74, 73, 72, 71][(k // 4) % 4]), 0.9, 0.05), k * b / 2, 0.12)
        k += 1


def spooky(d):          # low drone + sparse music-box notes
    t = t_(d)
    put(np.sin(2 * np.pi * note(33) * t) * 0.6 + np.sin(2 * np.pi * note(40) * t + 0.5 * np.sin(2 * np.pi * 0.3 * t)) * 0.3, 0, 0.35)
    for k, m in enumerate([81, 77, 76, 72, 81, 80, 76, 71, 81, 77, 76, 72, 69]):
        put(pluck(note(m), 1.2, 0.05), 0.4 + k * 0.95, 0.12)


def tech(d):            # A minor arpeggio 120 bpm + clock ticks
    b = 60 / 120
    arp = [57, 60, 64, 69, 64, 60]
    k = 0
    while k * b / 2 < d:
        put(pluck(note(arp[k % 6] + 12), 0.2, 0.6), k * b / 2, 0.14)
        if k % 2 == 0:
            put(tick(), k * b / 2, 0.35)
        if k % 4 == 0:
            put(bass(note(33), 0.35), k * b / 2, 0.55)
            put(kick(), k * b / 2, 0.25)
        k += 1


def reveal(d):          # slow swell that rises, then a big happy major hit at the $10,000,000 moment
    hit = T("b23w7+0.07") - T("b21")
    t = t_(hit)
    swell = sum(np.sin(2 * np.pi * note(m) * t) for m in (45, 52, 57, 60)) * (t / hit) ** 1.5
    put(swell, 0, 0.12)
    for m in (48, 55, 60, 64, 67, 72):
        put(pad(note(m), d - hit, 0.02), hit, 0.1)
    put(kick(), hit, 0.8)
    for k, m in enumerate([72, 76, 79, 84]):
        put(pluck(note(m), 0.5, 0.3), hit + k * 0.09, 0.25)


def bells(d):
    for k in range(3):
        put(pad(note(45), 1.4, 0.01), k * 0.9, 0.08)


def silly(d):           # oompah in C minor + sad trombone "wah wah wah wahhh"
    b = 60 / 132
    ch = [[48, 51, 55], [43, 47, 50]]
    k = 0
    while k * b < d:
        c = ch[(k // 4) % 2]
        if k % 2 == 0:
            put(brass(note(c[0] - 12), 0.25), k * b, 0.18)
        else:
            put(pluck(note(c[1] + 12), 0.2, 0.4), k * b, 0.18)
            put(pluck(note(c[2] + 12), 0.2, 0.4), k * b, 0.15)
        k += 1
    for j, (m, dd) in enumerate([(58, 0.45), (57, 0.45), (56, 0.45), (55, 1.3)]):
        put(brass(note(m), dd), 0.5 + j * 0.5, 0.28)


def warm(d):            # F major I-V-vi-IV, piano arpeggios + pad, 76 bpm
    b = 60 / 76
    ch = [[53, 57, 60], [48, 52, 55], [50, 53, 57], [46, 50, 53]]
    k = 0
    while k * b / 2 < d:
        c = ch[(k // 8) % 4]
        if k % 8 == 0:
            for m in c:
                put(pad(note(m + 12), 4 * b + 0.4, 0.6), k * b / 2, 0.08)
            put(bass(note(c[0] - 12), 1.6), k * b / 2, 0.4)
        put(pluck(note([c[0], c[1], c[2], c[1]][k % 4] + 24), 0.9, 0.15), k * b / 2, 0.15)
        k += 1


# sections start on beats (word anchors, plan_story.clip_time), so the music follows any re-recorded voice
section(0.0, T("b8"), bouncy)          # the hook and the flex
section(T("b8"), T("b11"), gentle)     # the stranger
section(T("b11"), T("b14"), mystery)   # the mysterious key
section(T("b14"), T("b18"), spooky)    # the abandoned house
section(T("b18"), T("b21"), tech)      # the secret room, countdown ticks
section(T("b21"), T("b25"), reveal)    # the truth; big hit on "...helped me."
section(T("b25"), T("b26"), bells)     # midnight
section(T("b26"), T("b29"), silly)     # the money disappears
section(T("b29"), T("b32"), warm)      # the restaurant (emotional ending)
section(T("b32"), T("end") - 1.0, mystery)   # final twist

x = out[:int(DUR * SR)]
x = x / (np.abs(x).max() + 1e-9) * 0.8
os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
w = wave.open(os.path.join(HERE, "audio", "music.wav"), "w")
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(SR)
w.writeframes((x * 32767).astype(np.int16).tobytes())
w.close()
print("music.wav %.1fs" % (len(x) / SR))
