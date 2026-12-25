"""pledge_street: a residential street along x (road y -2..9), house row behind (fronts near y -10). stage: tiny (house with the tiny doorway at x 0), hole."""
import random
import sets as S, xmas_kit as X, pledge_kit as P, pledge_fx as FX
def build(rng, lk):
    st = lk.get("stage", {}); r = random.Random(st.get("seed", 21)); X.ground(); X.mountains(random.Random(4)); B = X.Batch("street"); PL = X.pal("santa")
    for x in range(-100, 101, 20):
        if st.get("tiny") and x == 0: continue
        X.santa_house(B, x, -19, r.uniform(-3, 3), 1.25, r)
    for x in range(-100, 101, 22): X.santa_house(B, x, 34, 180 + r.uniform(-3, 3), 1.25, r)
    X.town("santa", r, -230, 230, -230, -44, step=26); X.town("santa", r, -150, 150, 60, 130, step=28)
    if st.get("tiny"):
        w, w2, t = X.m("ty", "#a83a2a", .8), X.m("ty2", "#963223", .8), PL["trim"]; bx = lambda *a: B.box(*a)
        hole = st.get("hole"); a = 2.9 if hole else 1.7; h = 7.2 if hole else 6.0
        for sx in (-1, 1): bx((sx * (8.5 + a) / 2, -11, 5.5), (8.5 - a, 1, 11), w); bx((sx * 8.5, -10.8, 5.5), (.8, 1, 11), t)
        bx((0, -11, (11 + h) / 2), (2 * a, 1, 11 - h), w); bx((0, -17.5, 5.5), (17, .5, 11), w2); bx((0, -14.5, 3.5), (8, .3, 7), X.m("ty_d", "#2a1712", .9)); bx((0, -14, .1), (17, 6, .2), PL["wood"])
        if not hole: [bx((sx * 1.95, -10.4, 3.0), (.5, .4, 6.0), t) for sx in (-1, 1)]; bx((0, -10.4, 6.2), (4.4, .4, .5), t)
        else: [bx((sx * (2.9 - .25 * (k % 2)), -11, .6 + k * 1.2), (.7, 1.02, .6), w2) for sx in (-1, 1) for k in range(6)]
        L = X.Loc(0, -14.5, 0); X.prism(B, L, 11, 19, 10, 6.5, PL["roof"]); X.prism(B, L, 11.6, 19.6, 10.2, 6.8, PL["snow"])
        for sx in (-1, 1): bx((sx * 5.4, -10.4, 4.6), (3.0, .3, 3.2), t); bx((sx * 5.4, -10.3, 4.6), (2.4, .3, 2.6), PL["win"]); bx((sx * 5.4, -10.1, 2.9), (3.4, .7, .35), PL["snow"])
        for k in range(23): bx((-8 + k * .73, -10.1, 10.3 - .4 * abs(__import__("math").sin(k * .8))), (.32, .32, .4), P.bulb(k))
    road = S._noise_mat("road", "#6d7086", "#8b8fa6", scale=26, rough=.8, bump=.2); B.box((0, 3.5, .03), (300, 11, .06), road)
    for y in (-3, 10): B.box((0, y, .12), (300, 1.6, .24), PL["stone"]); B.box((0, y + (-1.1 if y < 0 else 1.1), .2), (300, .9, .4), X.m("p_snow", "#f2f6ff", .6))
    for x in range(-105, 106, 30): X.lamp(B, x + 10, -4.6, "santa", 1.15); X.lamp(B, x - 5, 12, "santa", 1.15)
    for x in range(-90, 91, 20): X.pine(B, x + 10.5, -12.5, r.uniform(.8, 1.1), "santa", r, lights=True)
    for x in range(-70, 71, 20):
        if not (st.get("tiny") and abs(x) < 9): P.bulbs(B, (x + 0, -4.6, 8.4), (x + 20, -4.6, 8.4), 16, 1.3)
    P.snow_yards(B, r, -9, -5.5, 26); P.snow_yards(B, r, 13, 20, 26)
    B.build()
    for x in (-20, 10): S.point((x, -1.5, 9), "#ffc27a", 1500, 1.2)
    S.point((0, 8, 10), "#ffd9a0", 800, 1.5)
