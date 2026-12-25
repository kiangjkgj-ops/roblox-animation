"""pledge_shop: the enormous workshop at night. Doors at (0, -22), sleigh is an item near (0, -4)."""
import math, random
import sets as S, xmas_kit as X, pledge_kit as P, pledge_fx as FX
def build(rng, lk):
    m = X.m; r = random.Random(9); X.ground(); X.mountains(random.Random(4)); B = X.Batch("shop"); PL = X.pal("santa"); L = X.Loc(0, -36, 0); wd, w2, t = m("ws_w", "#a8562f", .8), m("ws_w2", "#94482a", .8), PL["trim"]
    B.box((0, -36, 13), (60, 28, 26), wd); [B.box((-29 + k * 2.32, -21.95, 13), (.35, .2, 26), w2) for k in range(26)]; X.prism(B, L, 26, 64, 34, 20, PL["roof"]); X.prism(B, L, 27, 65, 34, 20.6, PL["snow"])
    for sx in (-1, 1): B.box((sx * 30, -22, 13), (1.6, 1.6, 26), t); X.santa_house(B, sx * 46, -30, 0, 1.6, r); FX.loft(B, [(0, 7), (30, 6.4), (31, 8), (32, 8), (46, .1)], wd, 14, (sx * 33, -40, 0)); FX.loft(B, [(36, 5.8), (46.6, .1)], PL["snow"], 14, (sx * 33, -40, 0))
    B.box((0, -21.8, 7.5), (14, .8, 15), t); [B.box((sx * 3.2, -21.3, 7), (5.9, .5, 13.6), m("ws_d", "#b3202a", .6)) for sx in (-1, 1)]; [B.box((sx * 3.2, -21.0, z), (4.2, .2, 4.6), PL["win"]) for sx in (-1, 1) for z in (4, 10)]
    for x in (-24, -16, 16, 24):
        for z in (8, 19): B.box((x, -21.8, z), (5.4, .5, 6.4), t); B.box((x, -21.5, z), (4.4, .4, 5.4), PL["win"]); B.box((x, -21.2, z), (.3, .2, 5.4), t); B.box((x, -21.0, z - 3.3), (6, 1.2, .5), PL["snow"])
    B.box((0, -21.4, 20.2), (24, .8, 5.6), m("ws_s", "#1f5a3c", .7)); B.box((0, -21.3, 23.3), (25, 1.4, .6), PL["snow"]); [B.box((-30 + k * 1.25, -20.6, 25.4 - .8 * abs(math.sin(k * .6))), (.5, .5, .6), P.bulb(k)) for k in range(49)]
    for k in range(7): X.lamp(B, 9.5 * (-1) ** k, -18 + (k // 2) * 14, "santa", 1.3)
    for k in range(12): X.pine(B, (22 + r.uniform(0, 24)) * (-1) ** k, r.uniform(-14, 34), r.uniform(1.1, 2.0), "santa", r, lights=k % 3 == 0)
    for k in range(16): c, rb = FX.gm(k); FX.gift(B, (11 + r.uniform(0, 8)) * (-1) ** k, -18 + r.uniform(0, 4), 0, r.uniform(1.6, 3), c, rb, r.uniform(0, 60))
    B.box((0, 6, .03), (13, 56, .08), m("path", "#a9a4b4", .85)); P.snow_yards(B, r, -12, 30, 0); B.build(); P.txt("CHRISTMAS WORKSHOP", (0, -20.9, 21.2), 1.75, "#ffe08a", 1.6); P.txt("AUTHORIZED ELVES ONLY", (0, -20.9, 18.9), 1.05, "#fff3d8", 1.0)
    S.point((0, -12, 12), "#ffc27a", 5200, 2.0); S.point((10, 6, 9), "#ffcf80", 1700, 1.2); S.point((-10, 4, 9), "#ffb27a", 1500, 1.2)
