"""xmas_crack: the lonely stretch of border where the wall has crumbled. The wall runs along x at y = 0 with a gap
x -8.5..8.5; Santa's kingdom is behind the default camera (+y), Krampus' beyond the gap (-y). A fallen log at (0, 7.5)
is their bench. The abandoned house stands on Krampus' side at (-15, -21), door facing +x/+y."""
import math
import random

import sets as S
import xmas_kit as X


def build(rng, lk):
    X.ground()
    X.mountains(random.Random(4))
    r = random.Random(8)
    L = 22.0
    for sx in (-1, 1):
        for k in range(12):
            X.wall_segment(sx * (8.5 + L / 2 + k * L), 0, L, 30.0, 6.0, "x", r)
    B = X.Batch("crack")
    st = [X.m("wl%d" % i, c, .85) for i, c in enumerate(("#5d6079", "#6b6e88", "#4f526b", "#747790"))]
    sn = X.m("wl_snow", "#eef1ff", .6)
    for sx in (-1, 1):                                        # broken, stepped edges on both sides of the gap
        for k, (w, h) in enumerate(((1.5, 21), (1.1, 12.5), (.8, 6.2), (.6, 2.6))):
            x = sx * (8.5 - sum((1.5, 1.1, .8, .6)[:k]) - w / 2)
            B.box((x, 0, h / 2), (w, 5.4 - k * .5, h), st[k % 4]); B.box((x, 0, h + .2), (w + .1, 5.6 - k * .5, .45), sn)
    for k in range(16):
        a = r.uniform(0, 3.14)
        x, y = r.choice((-1, 1)) * r.uniform(5.6, 12), r.choice((-1, 1)) * r.uniform(3.6, 7)
        s = r.uniform(.8, 2.2)
        B.box((x, y, s * .35), (s, s * .8, s * .8), r.choice(st), math.degrees(a)); B.box((x, y, s * .78), (s * .9, s * .7, .2), sn, math.degrees(a))
    log, lg2 = X.m("log", "#5b4030", .9), X.m("log_end", "#c9a577", .8)
    for k in range(9 if lk.get("stage", {}).get("log", True) else 0):
        B.box((-3.9 + k * .975, 7.9, .72), (.98, 1.5, 1.44), log if k % 2 else X.m("log_b", "#664835", .9))
    if lk.get("stage", {}).get("log", True): B.box((-4.42, 7.9, .72), (.1, 1.2, 1.15), lg2); B.box((4.42, 7.9, .72), (.1, 1.2, 1.15), lg2)
    X.pine(B, -11.5, 9.5, 1.15, "santa", r, lights=True)
    for (x, y, s) in ((21, 6, 1.3), (-18, 14, 1.6), (22, 17, 1.5), (-27, 9, 1.3)):
        X.pine(B, x, y, s, "santa", r, lights=False)
    for (x, y, s) in ((12, -11, 1.4), (24, -18, 1.8), (-42, -15, 1.5), (33, -9, 1.2), (6, -32, 1.6)):
        X.pine(B, x, y, s, "krampus", r)
    X.lamp(B, 9.6, -6.0, "krampus", .95)
    X.town("krampus", r, -190, 190, -300, -62, step=27, keep=lambda x, y: abs(x) < 26 and y > -130)
    X.town("santa", r, -190, 190, 66, 220, step=27, keep=lambda x, y: abs(x) < 22 and y < 120)
    X.krampus_castle(B, -10, -215, 0, 1.25)
    X.santa_castle(B, 16, 190, 180, 1.2)
    # the abandoned house
    H = X.Loc(-15.5, -23, 24)
    wd = [X.m("ah%d" % i, c, .9) for i, c in enumerate(("#5b4a44", "#4c3d39", "#675550"))]
    for k in range(7):
        B.box(H(0, 0, .75 + k * 1.5), (15, 11, 1.46), wd[k % 3], H.yaw)
    X.prism(B, H, 10.5, 17.5, 13.5, 6.5, X.m("ah_roof", "#3a2f38", .9)); X.prism(B, H, 11.1, 17.9, 13.7, 6.6, sn)
    B.box(H(3.0, 5.6, 3.1), (3.6, .4, 6.2), X.m("ah_void", "#0b0a14", .9), H.yaw)
    B.box(H(1.0, 5.75, 3.2), (.5, .5, 6.4), wd[2], H.yaw); B.box(H(5.0, 5.75, 3.2), (.5, .5, 6.4), wd[2], H.yaw); B.box(H(3.0, 5.75, 6.5), (4.6, .5, .5), wd[2], H.yaw)
    B.box(H(5.6, 7.2, 3.0), (.25, 3.2, 5.9), X.m("ah_door", "#7a5a48", .9), H.yaw - 12)
    B.box(H(-3.4, 5.6, 5.0), (3.0, .3, 2.8), X.m("ah_void", "#0b0a14", .9), H.yaw)
    for a in (-1, 1):
        B.box(H(-3.4, 5.85, 5.0 + a * .55), (3.9, .2, .55), wd[2], H.yaw + 0)
    B.box(H(3.0, 7.6, .25), (6.0, 4.0, .5), wd[0], H.yaw)
    B.build()
    S.point((0.5, 4.5, 6.5), "#ffcf95", 420, .7)
    S.point((9.6, -5.2, 7.0), "#b070ff", 1300, .8)
    S.point((-11, 11.5, 6), "#ffc27a", 700, .8)
