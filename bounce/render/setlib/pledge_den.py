"""pledge_den: living room. stage kind "frat" (default: front door at x 0 in the back wall, photo wall, loot on +x) or "home" (a family's living room: tree, presents, cookies on a table)."""
import math, random
import sets as S, xmas_kit as X, pledge_kit as P, pledge_fx as FX
def fire(B, x, y):
    m = X.m; st = m("fp", "#8d6a5c", .9); [B.box((x + q * 2.4, y + .9, 2.6), (1.4, 1.8, 5.2), st) for q in (-1, 1)]; B.box((x, y + .9, 5.6), (7, 2.4, .7), m("fp_m", "#5a3422", .6)); B.box((x, y + .8, 8.8), (4.4, 1.4, 5.8), st); B.box((x, y + .3, 2.4), (3.6, .3, 5), m("fp_v", "#120c0c", .9))
    for k in range(6): B.cone((x - 1.1 + k * .45, y + .9, .3), .42, 0, 1.0 + .7 * ((k * 5) % 3) / 2, m("fl%d" % (k % 2), ("#ff8a2a", "#ffd34d")[k % 2], emit=5), 6)
    for k in range(4): FX.loft(B, [(0, .28), (.6, .3), (1.1, .34)], m("stk%d" % (k % 2), ("#c8202f", "#1f7a45")[k % 2], .9), 9, (x - 2 + k * 1.33, y + 2.2, 4.1)); B.box((x - 2 + k * 1.33, y + 2.2, 5.15), (.8, .75, .3), m("stk_w", "#fff6ea", .9))
def build(rng, lk):
    m = X.m; st = lk.get("stage", {}); r = random.Random(6); X.ground(); B = X.Batch("den"); fl = [m("dn_f%d" % i, c, .55) for i, c in enumerate(("#8a5a36", "#7d5030", "#95643e"))]
    if st.get("kind") == "home":
        P.room("hm", 12, 9, 11, m("hm_w", "#3f6a5e", .9), fl, trim=m("hm_t", "#f0e4cc", .6)); fire(B, 5.6, -9); B.box((0, 0, .05), (12, 8, .06), m("hm_r", "#a8323c", .95)); B.box((0, 0, .075), (11, 7, .06), m("hm_r2", "#d9b98a", .95))
        T = X.Batch("hmt"); FX.tree(T, .92); [o.__setattr__("location", (-6.0, -5.2, 0)) for o in T.build()]
        for k in range(26): a = r.uniform(-.7, 2.9); R = r.uniform(2.2, 5.2); c, rb = FX.gm(k); FX.gift(B, max(-10.5, -6 + math.cos(a) * R), -5.2 + math.sin(a) * R, 0 if k < 18 else 1.2, r.uniform(1.0, 1.9), c, rb, r.uniform(0, 60))
        B.box((2.2, .2, 2.5), (3.0, 2.2, .3), m("hm_tb", "#7a4a2a", .5)); [B.box((2.2 + a, .2 + b, 1.2), (.3, .3, 2.4), m("hm_tb", "#7a4a2a", .5)) for a in (-1.2, 1.2) for b in (-.8, .8)]
        P.bulbs(B, (11.6, -8.6, 10), (-11.6, -8.6, 10), 40, .9); B.build(); S.point((5.6, -5.4, 3), "#ff9a4a", 420, .8); S.point((0, 3, 9.5), "#ffe0b0", 950, 1.0); S.point((-5, 0, 7), "#ffc27a", 350, 1.0); return
    P.room("dn", 15, 10, 11.5, m("dn_w", "#33456e", .9), fl, door=0, trim=m("dn_t", "#e6dcc4", .6)); fire(B, -11, -10)
    B.box((0, 1, .05), (13, 8, .06), m("dn_r", "#8f2c36", .95)); B.box((0, 1, .075), (12, 7, .06), m("dn_r2", "#a83c44", .95))
    T = X.Batch("dnt"); FX.tree(T, .88); [o.__setattr__("location", (11, -6.2, 0)) for o in T.build()]
    for k in range(20): a = r.uniform(0, 2.6); R = r.uniform(2.2, 4.6); c, rb = FX.gm(k); FX.gift(B, min(13.8, 11 + math.cos(a) * R), -6.2 + math.sin(a) * R, 0, r.uniform(1.0, 1.8), c, rb, r.uniform(0, 60))
    B.box((5.2, -9.75, 6.4), (3.0, .12, 2.0), m("bnr", "#1f2f5c", .9)); P.greek(B, X.Loc(5.2, -9.62, 0), 6.4, 1.05, m("bn_g", "#e9a92c", .6))
    P.bulbs(B, (14.6, -9.6, 10.6), (-14.6, -9.6, 10.6), 48, .8)
    if st.get("front"):                                                                     # wall behind the camera: only for shots that look at it
        P.bulbs(B, (14.6, 9.6, 10.2), (-14.6, 9.6, 10.2), 48, .9)
        for sx in (-1, 1):
            B.box((sx * 6.2, 9.85, 5.6), (4.6, .3, 4.6), m("dn_t", "#e6dcc4", .6)); B.box((sx * 6.2, 9.7, 5.6), (3.9, .2, 3.9), m("dn_ng", "#31508f", .3, emit=.5)); B.box((sx * 6.2, 9.58, 5.6), (.25, .1, 3.9), m("dn_t", "#e6dcc4", .6)); B.box((sx * 6.2, 9.58, 5.6), (3.9, .1, .25), m("dn_t", "#e6dcc4", .6))
        for k in range(14): a = k * math.pi / 7; B.box((1.35 * math.cos(a), 9.6, 6.4 + 1.35 * math.sin(a)), (.62, .4, .62), m("dn_wr%d" % (k % 2), ("#1f6a3c", "#2c8350")[k % 2], .9), k * 20)
        B.box((0, 9.4, 5.0), (.9, .3, .5), m("dn_bw", "#c8202f", .7))
    for k in range(4): X.santa_house(B, -45 + k * 27, -58, r.uniform(-4, 4), 1.2, r)                                       # the night outside the door
    B.box((0, -12.5, .02), (5, 5, .12), m("dn_p", "#8d8792", .9)); B.build()
    S.point((-11, -6.6, 3), "#ff9a4a", 380, .8); S.point((0, 2.5, 10), "#ffe0b0", 1300, 1.0); S.point((8, -2, 8), "#ffc27a", 500, 1.0); S.point((-8, 3, 8), "#ffd9b0", 450, 1.0); S.point((0, -13, 9), "#a9bcff", 700, 1.0)
