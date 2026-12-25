"""Places of "Pledges Have to Win Christmas" (setlib/pledge_*.py)."""
import math, random
import sets as S
import sets_school as K
import xmas_kit as X
from sets import Batch, cutaway
import pledge_fx as FX
m = X.m
BULB = ["#ff4a4a", "#ffd34d", "#4ade80", "#6ec6ff"]
bulb = lambda k: m("pb%d" % (k % 4), BULB[k % 4], emit=3.5)


def txt(s, loc, size, col, emit=0.0, yaw=0.0, ex=.06): return K.text(s, loc, size, col, rot=(math.radians(90), 0, math.radians(180 + yaw)), emit=emit, extrude=ex)


def greek(B, L, z, h, mt, gap=1.25, dy=0.0):
    """N O and gamma in timber, reading left to right for someone in front (+y side)."""
    w, s = h * .72, h * .17
    for i, ch in enumerate("NOG"):
        cx = -(i - 1) * w * gap * 1.12
        b = lambda dx, dz, sx, sz: B.box(L(cx - dx, dy, z + dz), (sx, .5, sz), mt, L.yaw)
        if ch == "N":
            b(-w / 2 + s / 2, 0, s, h); b(w / 2 - s / 2, 0, s, h)
            for k in range(13): u = k / 12; b((-w / 2 + s) + (w - 2 * s) * u, h / 2 - s * .6 - (h - 1.2 * s) * u, s * 1.0, s * 1.1)
        if ch == "O": b(-w / 2 + s / 2, 0, s, h * .8); b(w / 2 - s / 2, 0, s, h * .8); b(0, h / 2 - s / 2, w * .8, s); b(0, -h / 2 + s / 2, w * .8, s)
        if ch == "G": b(-w / 2 + s / 2, 0, s, h); b(0, h / 2 - s / 2, w, s); b(w / 2 - s / 2, h / 2 - s, s, s * 1.4)


def frat_house(x, y, yaw=0, z0=0.0, s=1.0, door=True, sad=True):
    """The chapter house: front wall at local y 0 facing +y, balcony at z 11.5 over the porch, door gap 3.4 x 7 at x 0."""
    B = Batch("frat"); L0 = X.Loc(x, y, yaw); L = lambda a, b, c=0.0: tuple(q + (z0 if i == 2 else 0) for i, q in enumerate(L0(a * s, b * s, c * s)))
    L_ = type("Q", (), {"__call__": lambda self, a, b, c=0.0: L(a, b, c), "yaw": yaw})()
    bx = lambda a, b, c, sz, mt: B.box(L(a, b, c), tuple(q * s for q in sz), mt, yaw)
    br, br2, tr, rf, sn, st, dk = m("fh_b", "#7a3b35", .85), m("fh_b2", "#8c463d", .85), m("fh_t", "#efe6d2", .65), m("fh_r", "#33364a", .8), m("fh_s", "#f2f5ff", .6), m("fh_st", "#8d8792", .85), m("fh_d", "#15151c", .8)
    win = m("fh_w", "#ffc56b", emit=2.2)
    W, H, D = 34, 21, 18
    for sx in (-1, 1): bx(sx * (W / 4 + .85), -.5, 3.6, (W / 2 - 1.7, 1, 7.2), br)
    bx(0, -.5, (H + 7.2) / 2, (W, 1, H - 7.2), br); bx(0, -D / 2 - .6, H / 2, (W, D - 1.2, H), br2) if not door else [bx(sx * 9.7, -D / 2 - .6, H / 2, (14.6, D - 1.2, H), br2) for sx in (-1, 1)]
    if door: bx(0, -D / 2 - .6, 14.2, (5, D - 1.2, H - 7.2), br2); bx(0, -7.5, 3.6, (5, .4, 7.2), m("fh_hall", "#c98a4a", emit=.55)); bx(0, -4, .1, (5, 7.5, .2), m("fh_fl", "#7a5230", .7))
    r = random.Random(8)
    for k in range(80): bx(r.uniform(-16, 16), .03, r.uniform(1, 20), (1.5, .12, .5), br2) if not -2.2 < 0 < -3 else None
    X.prism(B, L_, H * s, (W + 3) * s, (D + 4) * s, 9.5 * s, rf, 0, -D / 2 * 1.0); X.prism(B, L_, (H + .7) * s, (W + 3.4) * s, (D + 4) * s, 9.7 * s, sn, 0, -D / 2)
    for wx in (-12, -7, 7, 12):
        for wz in (4.4, 15.5):
            if wz > 10 and abs(wx) < 10 and False: continue
            bx(wx, .05, wz, (3.3, .35, 4.2), tr); bx(wx, .16, wz, (2.6, .3, 3.5), win); bx(wx, .3, wz, (.2, .2, 3.5), tr); bx(wx, .3, wz, (2.6, .2, .2), tr); bx(wx, .5, wz - 2.2, (3.7, .8, .35), sn)
    bx(0, .05, 15.3, (4.2, .35, 6.2), tr); bx(0, .2, 15.1, (3.5, .3, 5.6), win); bx(0, .34, 15.1, (.2, .2, 5.6), tr)                     # balcony door
    bx(0, 3.6, .35, (20, 8, .7), st); bx(0, 8.3, .18, (8, 1.8, .36), st)                                                          # porch + step
    for cx in (-9.2, -3.4, 3.4, 9.2):
        bx(cx, 6.8, 5.9, (1.0, 1.0, 10.6), tr); bx(cx, 6.8, .95, (1.5, 1.5, .6), tr); bx(cx, 6.8, 10.9, (1.5, 1.5, .5), tr)
    bx(0, 3.7, 11.4, (21, 8.2, .6), tr); bx(0, 7.6, 14.3, (21, .4, .35), tr); bx(0, 7.6, 14.6, (21, .55, .25), sn)
    for k in range(29): bx(-10.2 + k * .73, 7.6, 12.9, (.22, .22, 2.6), tr)
    for sx in (-1, 1):
        bx(sx * 10.3, 3.8, 14.3, (.4, 7.6, .35), tr)
        for k in range(9): bx(sx * 10.3, .5 + k * .8, 12.9, (.22, .22, 2.6), tr)
        bx(sx * 1.95, .1, 3.7, (.5, .5, 7.4), tr)
    bx(0, .1, 7.45, (4.6, .5, .5), tr)
    greek(B, L_, 23.6 * s, 4.6 * s, m("fh_gold", "#ffcf4a", emit=1.6), dy=.9 * s); bx(0, .5, 23.6, (17, .5, 6.0), m("fh_bd", "#1f2f5c", .7)); bx(0, .5, 26.8, (17.6, .9, .5), sn)
    for k in range(27):                                              # one string of lights, half of it dead, hanging crooked
        if sad and k % 3 == 1: continue
        bx(-10 + k * .77, 7.95, 11.1 - (k * .035 if sad else 0) - .35 * abs(math.sin(k * .7)), (.34, .34, .42), bulb(k) if not (sad and k > 15) else dk)
    B.build(); return L


def yard_sign(x, y, yaw=0):
    B = Batch("sign"); L = X.Loc(x, y, yaw); w = m("sg_w", "#6a4327", .85)
    for sx in (-1, 1): B.box(L(sx * 2.4, 0, 1.6), (.35, .35, 3.2), w, yaw)
    B.box(L(0, .05, 3.7), (7.0, .35, 3.4), m("sg_b", "#1f5a3c", .8), yaw); B.box(L(0, .05, 5.5), (7.4, .7, .3), m("fh_s", "#f2f5ff", .6), yaw); B.build()
    for s, z, q, c in (("CHRISTMAS CONTEST", 4.7, .55, "#fff3d8"), ("LAST PLACE", 3.75, .92, "#ffd34d"), ("39 YEARS RUNNING", 2.8, .5, "#fff3d8")):
        txt(s, L(0, .26, z), q, c, yaw=yaw, emit=.35, ex=.02)


def room(tag, wx, wy, H, wall, floor, door=None, trim=None, ceil=True):
    """Four walls that vanish when the camera is behind them. door: x of a 3.4 x 7 gap in the back wall."""
    F_ = Batch(tag + "f"); r = random.Random(5)
    n = int(2 * wx)
    for k in range(n): F_.box((-wx + (k + .5) * 2 * wx / n, 0, -.07), (2 * wx / n - .05, 2 * wy, .2), floor[k * 7 % len(floor)])
    F_.box((0, 0, -.25), (2 * wx, 2 * wy, .1), m("rm_u", "#2a1a12", .9)); F_.build()
    def w(nm, p, n_, boxes):
        B = Batch(tag + nm); [B.box(*b) for b in boxes]; cutaway(B.build(), p, n_)
    t = trim or wall
    if door is None: bk = [((0, -wy - .2, H / 2), (2 * wx, .4, H), wall)]
    else: a, b = door - 1.7, door + 1.7; bk = [(((-wx + a) / 2, -wy - .2, H / 2), (a + wx, .4, H), wall), (((wx + b) / 2, -wy - .2, H / 2), (wx - b, .4, H), wall), ((door, -wy - .2, (H + 7) / 2), (3.4, .4, H - 7), wall)] + [((door + q * 1.9, -wy + .1, 3.6), (.45, .5, 7.2), t) for q in (-1, 1)] + [((door, -wy + .1, 7.3), (4.4, .5, .5), t)]
    bk += [((0 if door is None else (q * wx + door) / 2 + q * 1, -wy + .05, .5), (2 * wx if door is None else abs(q * wx - door) - 2, .25, 1.0), t) for q in ((1,) if door is None else (-1, 1))]
    w("b", (0, -wy, 0), (0, 1, 0), bk); w("l", (wx, 0, 0), (-1, 0, 0), [((wx + .2, 0, H / 2), (.4, 2 * wy, H), wall), ((wx - .05, 0, .5), (.25, 2 * wy, 1), t)])
    w("r", (-wx, 0, 0), (1, 0, 0), [((-wx - .2, 0, H / 2), (.4, 2 * wy, H), wall), ((-wx + .05, 0, .5), (.25, 2 * wy, 1), t)]); w("fr", (0, wy, 0), (0, -1, 0), [((0, wy + .2, H / 2), (2 * wx, .4, H), wall), ((0, wy - .05, .5), (2 * wx, .25, 1), t)])
    if ceil: w("c", (0, 0, H), (0, 0, -1), [((0, 0, H + .1), (2 * wx, 2 * wy, .2), m("rm_c", "#4a372c", .9))] + [((0, -wy + 2 + k * 4, H - .3), (2 * wx, .6, .6), m("rm_bm", "#3a2519", .9)) for k in range(int(wy / 2))])


def bulbs(B, p, q, n=16, sag=1.0):
    for k in range(n + 1): u = k / n; B.box((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u - sag * math.sin(math.pi * u)), (.26, .26, .34), bulb(k))


def armchair(B, x, y, yaw=0, c="#5a2a1c", s=1.0):
    L = X.Loc(x, y, yaw); a, b, g = m("ac", c, .38), m("ac2", "#472015", .4), m("ac_g", "#d9a53a", .3)
    bx = lambda p, q, r, sz, mt: B.box(L(p * s, q * s, r * s), tuple(v * s for v in sz), mt, yaw)
    bx(0, 0, .75, (4.6, 3.6, 1.0), b); bx(0, .25, 1.5, (3.0, 3.1, .7), a); bx(0, -1.6, 3.6, (4.4, .8, 5.4), a); bx(0, -1.6, 6.4, (3.6, .9, .7), b)
    for sx in (-1, 1): bx(sx * 1.95, .1, 1.9, (.8, 3.5, 1.9), a); bx(sx * 1.95, .1, 2.95, (1.0, 3.7, .4), b); bx(sx * 2.0, -1.55, 4.6, (.7, 1.1, 2.6), b); bx(sx * 1.8, 1.4, .15, (.4, .4, .4), g)
    for k in range(3):
        for j in range(3): bx((k - 1) * 1.1, -1.17, 3.0 + j * 1.05, (.16, .08, .16), g)


def snow_yards(B, r, y0, y1, n=30, x=90):
    for _ in range(n): FX.loft(B, [(0, r.uniform(1.5, 3.4)), (r.uniform(.3, .7), .5)], m("p_snow", "#f2f6ff", .6), 9, (r.uniform(-x, x), r.uniform(y0, y1), 0))
