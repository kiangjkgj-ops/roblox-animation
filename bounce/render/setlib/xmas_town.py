"""xmas_town: the whole divided town. The wall runs along y at x = 0; Santa's kingdom is +x (screen-left from the
default camera), Krampus' is -x. look["stage"]: {"wall": "full" | "gap" | "none", "tree": bool}.
gap: the wall ends at y = -16, so the border field around the origin is open (the Christmas-morning showdown)."""
import math
import random

import sets as S
import xmas_kit as X


def build(rng, lk):
    st = lk.get("stage", {})
    X.ground(0.0)
    X.mountains(random.Random(4))
    r = random.Random(12)
    X.town("santa", r, 58, 330, -330, st.get("y1", 40), keep=lambda x, y: math.hypot(x - 128, y + 165) < 50)
    X.town("krampus", r, -330, -62, -330, st.get("y1", 40), step=24.0, keep=lambda x, y: math.hypot(x + 128, y + 165) < 50)
    C = X.Batch("castles")
    X.santa_castle(C, 128, -165, 14, 1.25)
    X.krampus_castle(C, -128, -165, -14, 1.2)
    C.build()
    wall = st.get("wall", "gap")
    if wall != "none":
        L = 22.0
        y = -16 - L / 2 if wall == "gap" else 170
        while y > -420:
            X.wall_segment(0, y, L, 34.0, 7.0, "y", r)
            y -= L
    D = X.Batch("dressing")
    P = {k: X.pal(k) for k in ("santa", "krampus")}
    ys = range(-330, 60 if wall != "full" else 170, 34)
    for y in ys:
        X.lamp(D, 52, y, "santa", 1.25); X.lamp(D, -54, y, "krampus", 1.25)
    for i in range(46):
        side = "santa" if i % 2 else "krampus"
        sg = 1 if side == "santa" else -1
        px, py = sg * r.uniform(46, 56), r.uniform(-300, 60 if wall != "full" else 160)
        X.pine(D, px, py, r.uniform(1.0, 1.7), side, r, lights=i % 3 == 0)
    if st.get("flags", True) and wall != "none":
        for y in (-13, 3, 19) if wall == "gap" else range(-250, 150, 26):
            X.flagpole(D, 45.5, y, "santa", 15); X.flagpole(D, -45.5, y, "krampus", 15)
    if wall == "none":
        for k in range(18):                                 # rounded rubble heaps of the old wall, dusted with snow
            a = r.uniform(0, 6)
            D.box((r.uniform(-5, 5), -62 - k * 14, .8), (r.uniform(4, 8), r.uniform(4, 8), 2.0), X.m("wl1", "#6b6e88", .85), r.uniform(0, 90))
        for k in range(26):                                 # string lights from pole to pole around the square
            a0, a1 = 2 * math.pi * k / 26, 2 * math.pi * (k + 1) / 26
            R = 44
            p, q = (math.cos(a0) * R, -22 + math.sin(a0) * R), (math.cos(a1) * R, -22 + math.sin(a1) * R)
            side = "santa" if p[0] > 0 else "krampus"
            if p[1] > 14 and abs(p[0]) < 16:
                continue
            if k % 2 == 0:
                X.lamp(D, p[0], p[1], side, 1.3)
            for j in range(9):
                u = j / 9
                D.box((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, 10.5 - 1.8 * math.sin(math.pi * u)), (.42, .42, .5), P["santa" if j % 2 else "krampus"]["bulbs"][j % 4])
        cols = [X.m("gift%d" % i, c, .5) for i, c in enumerate(("#c8202f", "#5b2a9c", "#f0b429", "#1f7a45", "#3f6fd8"))]
        for k in range(46):                                 # presents under the tree
            a, R = r.uniform(0, 6.28), r.uniform(12, 18)
            s_ = r.uniform(1.4, 2.8)
            c = r.choice(cols); c2 = r.choice([q for q in cols if q is not c])
            gx, gy, yw = math.cos(a) * R, -30 + math.sin(a) * R, r.uniform(0, 90)
            D.box((gx, gy, s_ / 2), (s_, s_, s_), c, yw)
            D.box((gx, gy, s_ / 2), (s_ * .22, s_ * 1.03, s_ * 1.03), c2, yw); D.box((gx, gy, s_ / 2), (s_ * 1.03, s_ * .22, s_ * 1.03), c2, yw)
    D.build()
    if st.get("tree"):
        X.big_tree(0, -30, 1.0)
        S.point((16, 6, 9), "#ffca85", 2600, 2.0); S.point((-16, 6, 9), "#b98bff", 2600, 2.0)
    elif wall == "gap":
        S.point((40, 4, 11), "#ffc27a", 5200, 2.0); S.point((-40, 4, 11), "#a765ff", 5200, 2.0)
