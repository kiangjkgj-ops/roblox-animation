"""Cast of "Pledges Have to Win Christmas": python tools/pledge_cast.py -> assets/avatars_classic/pl_*  (Noah himself is not touched)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xmas_cast as X
from xmas_cast import M, C, where, folds, load, build, rgb
NAVY, GOLD, CREAM, RED = "#1f2f5c", "#e9a92c", "#f3ead6", "#b3202a"

def varsity(main, sleeve, rib, line, skin, pants="#2c3a52", shoes="#e9e6e0", shirt="#f2f2f2", seed=0.):
    def fn(pn, x, y, z, n, base):
        c = C(x.shape, main) * folds(x, y, z, .08, seed); front = n[1] > .7
        if pn == "Torso":
            if front:
                v = (z > .30) & (np.abs(x) < (z - .30) * .45); where(c, v, shirt)
                where(c, (np.abs(x) < .03) & ~v, "#141a2c")
                for bz in (.1, -.25, -.6): where(c, (x - .11) ** 2 + (z - bz) ** 2 < .004, line)
            where(c, (z < -.80), rib); where(c, np.abs(z + .90) < .035, line)
            if not front: where(c, z > .86, rib)
        elif "Arm" in pn:
            c = C(x.shape, sleeve) * folds(x, y, z, .08, seed + 1)
            where(c, z < -.42, rib); where(c, np.abs(z + .54) < .035, line); where(c, z < -.66, skin)
        else:
            c = C(x.shape, pants) * folds(x, y, z, .12, seed + 2); where(c, z < -.66, shoes); where(c, z < -.9, "#2a2a2e")
        return c
    return fn

def letters(txt, part, col, c, h, y, flip, th=.07):
    """Blocky N / O / G letters built from boxes. flip=-1: on the back (reads from behind)."""
    m = M("Letters", part, col, .7); w = h * .62; s = h * .2; gap = w * 1.35
    for i, ch in enumerate(txt):
        cx = c[0] - flip * ((i - (len(txt) - 1) / 2) * gap) ; q = lambda dx, dz, sx, sz, r=0: m.box((cx - flip * dx, y, c[1] + dz), (sx, th, sz), (0, r * flip, 0))
        L, R, T, B = -w / 2 + s / 2, w / 2 - s / 2, h / 2 - s / 2, -h / 2 + s / 2
        if ch == "N": q(L, 0, s, h); q(R, 0, s, h); q(0, 0, s, h * 1.02, 24)
        if ch == "O": q(L, 0, s, h); q(R, 0, s, h); q(0, T, w, s); q(0, B, w, s)
        if ch == "G": q(L, 0, s, h); q(0, T, w, s); q(0, B, w, s); q(R, -h * .2, s, h * .5); q(w * .12, -h * .02, w * .5, s)
    return m

def patches(kind):
    """Chest letter + letters on the back."""
    col = GOLD if kind == "navy" else CREAM
    return [letters("N", "Torso", col, (-.48, .30), .52, .53, 1), letters("NOG", "Torso", col, (0, .22), .62, -.53, -1)]

def santa_hat(z=.62):
    r = M("SHat", "Head", "#c4212c", .85); w = M("SHatTrim", "Head", "#fbf7ef", .95)
    r.lathe([(.76, 0), (.70, .25), (.52, .55)], (0, 0, z), 20)
    r.tube([(0, 0, z + .5), (.12, -.05, z + .78), (.42, -.1, z + .92), (.74, -.1, z + .72), (.86, -.08, z + .42)], [.53, .40, .28, .17, .09], 14)
    w.tube([(.75 * math.cos(t), .75 * math.sin(t), z) for t in (2 * math.pi * k / 24 for k in range(25))], [.15] * 25, 8, cap=False); w.ball((.88, -.08, z + .34), .19, 10)
    return [r, w]

def low(*ms, d=.5):
    """Head pieces drawn with z = 0 at the chin: the head part's own origin is its centre."""
    for m in ms:
        for v in m.v: v[2] -= d
    return list(ms)

def shades():
    b = M("Shades", "Head", "#0c0c10", .12, .3); g = M("ShadesGlint", "Head", "#8fa8d8", .1, 0, .5)
    for s in (-1, 1): b.box((s * .27, .645, .59), (.46, .06, .38)); b.box((s * .63, .30, .68), (.05, .72, .07)); g.box((s * .27 - .1, .678, .67), (.12, .01, .05), (0, 30, 0))
    b.box((0, .645, .69), (.2, .06, .08)); return low(b, g)

def skin_of(n): return "#%02x%02x%02x" % tuple(int(255 * v) for v in load(n)["parts"]["Head"]["color"])

def main():
    ids = lambda n: {a["id"] for a in load(n)["accessories"]}
    for n in ("noah", "kai", "milo", "remy"): build("pl_%s_hat" % n, n, None, None, extra=santa_hat(1.30 if n == "milo" else .66), keep=ids(n))
    build("pl_noah_bro", "noah", None, varsity(NAVY, GOLD, NAVY, GOLD, skin_of("noah"), seed=1), extra=patches("navy"), keep=ids("noah"))
    for i, n in enumerate(("pizza_guy", "theo", "jax", "ben", "teacher")):
        build("pl_bro_%d" % (i + 1), n, None, varsity(NAVY, GOLD, NAVY, GOLD, skin_of(n), ("#2c3a52", "#8a7a5a", "#3a3a40", "#5a4632", "#2c3a52")[i], seed=i), extra=patches("navy"), keep=ids(n))
    # ---- Chet: chapter president, 58, has never left. Bleached mullet, handlebar moustache, headband, jacket full of patches
    sk, hc = "#e3a684", "#d9b65a"
    hair = M("Mullet", "Head", hc, .9)
    hair.lathe([(.70, .62), (.74, .85), (.68, 1.12), (.42, 1.34), (0, 1.40)], (0, -.02, 0), 14)
    hair.lathe([(.74, .30), (.76, .62), (.74, .9)], (0, -.02, 0), 16, a0=165, a1=375)
    for k in range(7):                                       # the party at the back
        a = math.radians(205 + k * 130 / 6); x, y = .66 * math.cos(a), .60 * math.sin(a)
        hair.tube([(x, y, .75), (x * 1.12, y * 1.16, .25), (x * 1.18, y * 1.22, -.22), (x * 1.42, y * 1.36, -.46)], [.26, .25, .20, .05], 8)
    for k in range(5): hair.tube([(-.42 + k * .21, .50, 1.14), (-.46 + k * .23, .68, 1.24), (-.5 + k * .25, .72, 1.02)], [.17, .15, .05], 8)
    band = M("Band", "Head", RED, .9); band.lathe([(.74, .86), (.77, .88), (.77, 1.02), (.74, 1.04)], (0, 0, 0), 22)
    mus = M("Stache", "Head", "#c79f42", .9)
    for s in (-1, 1): mus.tube([(0, .66, .40), (s * .17, .68, .38), (s * .36, .66, .29), (s * .42, .66, .08), (s * .52, .64, .02)], [.08, .095, .075, .055, .02], 8)
    pt = []
    for part, x, y, z, w, h, c in (("Torso", .52, .53, .42, .30, .22, "#c8452f"), ("Torso", .50, .53, .10, .34, .20, "#5fb0c8"), ("Torso", .54, .53, -.22, .26, .26, CREAM), ("Torso", -.52, .53, -.18, .36, .16, "#c8452f")):
        m = M("Patch", part, c, .85); m.box((x, y, z), (w, .05, h)); pt.append(m)
    medal = M("Medals", "Torso", "#8a8f9c", .3, .7)
    for k in range(3): medal.ball((-.62 + k * .15, .58, -.50), .065, 8)
    build("pl_chet", "principal", sk, varsity(NAVY, GOLD, RED, GOLD, sk, "#6b5a44", "#d8d2c4", "#e8e0cc", seed=4), extra=low(hair, band, mus) + [medal] + pt + patches("navy"))
    # ---- Santa in his old jacket
    keep = ids("santa"); jac = varsity(RED, CREAM, "#7e141d", CREAM, "#F0CDB4", "#23242c", "#1b1613", "#f7f2e8", seed=6)
    build("pl_santa", "santa", None, jac, extra=patches("red") + shades(), keep=keep)
    young = M("YBeard", "Head", "#6b3f22", .9); young.lathe([(.50, .02), (.70, .08), (.735, .26), (.70, .33)], (0, .0, 0), 18, a0=5, a1=175)
    yh = M("YHair", "Head", "#6b3f22", .9); yh.lathe([(.72, .90), (.78, 1.02), (.62, 1.3), (0, 1.42)], (0, -.03, 0), 14); yh.lathe([(.74, .25), (.77, .8)], (0, -.03, 0), 16, a0=168, a1=372)
    build("pl_santa87", "santa", None, jac, extra=patches("red") + shades() + low(young, yh), keep=set())
if __name__ == "__main__": main()
