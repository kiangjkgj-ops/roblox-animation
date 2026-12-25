"""pledge_town: the whole snowy town seen from above, square with a big tree, chapter house on its hill at (0, -190)."""
import math, random
import sets as S, xmas_kit as X, pledge_kit as P, pledge_fx as FX
def build(rng, lk):
    r = random.Random(12); X.ground(); X.mountains(random.Random(4))
    keep = lambda x, y: math.hypot(x, y + 190) < 74 or (abs(x) < 30 and y > -112) or abs(x) < 9
    X.town("santa", r, -170, 175, -300, 70, step=27.0, keep=keep, detail_y=-90)
    B = X.Batch("hill"); sn = X.m("hill_s", "#e9effc", .65); R = [(0, 78), (6, 66), (14, 50), (22, 36), (26, 31), (26.4, 30)]
    FX.loft(B, R, sn, 40, (0, -190, -.5))
    pv = X.m("path", "#a9a4b4", .85)
    for k in range(40): u = k / 39; y = -112 - 56 * u; d = math.hypot(4 * math.sin(u * 9), y + 190); z = max(z0 + (z1 - z0) * (ra - d) / (ra - rb) for (z0, ra), (z1, rb) in zip(R, R[1:]) if rb <= d <= ra) if 30 < d < 78 else (26.6 if d <= 30 else 0); B.box((4 * math.sin(u * 9), y, z - .35), (6, 2.2, .6), pv)
    for k in range(10): X.lamp(B, 5.5 * (-1) ** k, -108 + k * 13.5 if k < 9 else 14, "santa", 1.2) if k * 13.5 - 108 > -108 else None
    B.box((0, -48, .05), (12, 130, .1), pv); B.box((0, 0, .06), (54, 34, .1), pv)
    for k in range(14): X.pine(B, r.uniform(-60, 60), -190 + r.uniform(30, 44) * (1 if k % 2 else -1), r.uniform(1, 1.7), "santa", r) if False else X.pine(B, math.cos(k * .45 + .1) * 58, -190 + math.sin(k * .45 + .1) * 58, r.uniform(1.2, 1.9), "santa", r)
    for x in (-24, 24):
        for y in (-14, 14): X.lamp(B, x, y, "santa", 1.3); X.pine(B, x * 1.25, y * .4, 1.3, "santa", r, lights=True)
        for y in (-14, 14): P.bulbs(B, (x, y, 9), (0, y * .3 - 8, 16), 14, 1.5)
    B.build(); X.big_tree(0, -16, .62); P.frat_house(0, -194, 0, z0=25.6, s=1.0, door=False)
    S.point((0, -178, 44), "#ffcf80", 9000, 3); S.point((14, 6, 9), "#ffca85", 2400, 2); S.point((-14, 6, 9), "#ffb27a", 2400, 2)
