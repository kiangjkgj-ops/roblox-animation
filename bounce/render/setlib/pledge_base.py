"""pledge_base: the chapter's basement. Leather chair at (0, -5) on a low stage facing +y; pledges stand near y 3.5."""
import math, random
import sets as S, sets_school as K, xmas_kit as X, pledge_kit as P, pledge_fx as FX
def build(rng, lk):
    m = X.m; r = random.Random(3); br = S._brick_mat("bs_brick", "#5f4440", "#54393a", "#3c302f", 1.2)
    P.room("bs", 14, 10, 11.5, br, [m("bs_f%d" % i, c, .8) for i, c in enumerate(("#4a4450", "#524b58", "#443f4b"))], trim=m("bs_t", "#33272a", .9))
    B = X.Batch("bs"); B.box((0, -5.6, .15), (13, 6.4, .5), m("bs_st", "#4a2f22", .7)); B.box((0, -2.35, .2), (13, .2, .5), m("bs_sg", "#c99a34", .4)); B.box((0, .6, .05), (9, 5.4, .06), m("bs_r", "#7a1f2a", .95)); B.box((0, .6, .075), (8.2, 4.6, .06), m("bs_r2", "#8f2c36", .95))
    for sx in (-1, 1):                                                                       # eggnog barrels, crates, trophy shelf
        for k, (dx, dy, dz) in enumerate(((0, 0, 0), (2.5, .3, 0), (1.2, .1, 2.6))):
            c = (sx * (9.0 + dx), -8.1 + dy, dz); FX.loft(B, [(0, .95), (.7, 1.18), (1.9, 1.18), (2.6, .95)], m("bar", "#8a5a30", .7), 14, c); [FX.loft(B, [(z, 1.2), (z + .16, 1.2)], m("bar_h", "#4a4a55", .4), 14, c) for z in (.55, 1.85)]
        for z in (4.6, 7.0):
            B.box((sx * 13.2, -1, z), (1.4, 8, .2), m("bs_sh", "#5a3a26", .8))
            for k in range(5): FX.loft(B, [(0, .32), (.15, .32), (.16, .1), (.6, .1), (.7, .34), (1.25, .42)], m("trp", "#a8743a", .35), 10, (sx * 13.1, -4 + k * 1.5, z + .1))
        P.bulbs(B, (sx * 13.6, -9.5, 10.6), (0, -9.5, 10.4), 20, 1.1); P.bulbs(B, (sx * 13.6, 9.4, 10.6), (0, 9.4, 10.4), 20, 1.1)
        B.box((sx * 8.4, 9.6, 5.5), (4.6, .2, 3.0), m("bnr", "#1f2f5c", .9))
    B.box((9.5, 8, 1.2), (3, 2.4, 2.4), m("crt", "#7a5a38", .9), 8); B.box((-10, 8, 1.0), (2.6, 2.4, 2.0), m("crt", "#7a5a38", .9), -14); B.box((0, 9.5, 3.6), (3.6, .3, 7.2), m("bs_dr", "#3a4a5c", .7))
    P.greek(B, X.Loc(0, -9.6, 0), 8.6, 2.5, m("neon", "#ffb43c", emit=6.0)); P.armchair(B, 0, -5.6)
    for i, x in enumerate((-10.4, -7.4, 7.4, 10.4)):                                          # pennants
        for k in range(8): B.box((x - 1.2 + k * .33, -9.85, 7.0), (.34, .12, 1.7 - k * .2), m("pn%d" % (i % 2), ("#1f2f5c", "#8f2c36")[i % 2], .9))
    B.build()
    for x, y in ((-10.4, "1988"), (-7.4, "1996"), (7.4, "2009"), (10.4, "2025")): P.txt("LAST", (x + .55, -9.72, 7.2), .42, "#ffe6a0", .5, ex=.02); P.txt(y, (x + .55, -9.72, 6.75), .36, "#ffe6a0", .5, ex=.02)
    S.point((0, -7.8, 8.6), "#ffb04a", 420, 1.0); S.point((0, .8, 10.2), "#ffd9a8", 1050, .7); S.point((-10, -3, 7), "#ff7a5a", 300, 1.2); S.point((10, -3, 7), "#5a8aff", 330, 1.2); S.point((0, 7.5, 8.5), "#ffcf9a", 420, 1.2)
    for sx, a, b in ((-1, "BROTHERHOOD", "SINCE 1987"), (1, "MAYBE", "NEXT YEAR")): P.txt(a, (sx * 8.4, 9.46, 5.7), .55, "#ffd34d", yaw=180, emit=.4, ex=.02); P.txt(b, (sx * 8.4, 9.46, 4.8), .55, "#fff3d8", yaw=180, emit=.4, ex=.02)
