"""xmas_throne: Santa's throne room. The hall runs along y: doors at +y 46, the throne dais at y -30 (top z 3.0,
steps from y -20). Striped columns, stained glass, garlands, chandeliers, two giant trees."""
import math
import random

import sets as S
import sets_school as K
import xmas_kit as X
from sets import Batch

W, Y0, Y1, H = 25.0, -42.0, 46.0, 44.0


def build(rng, lk):
    r = random.Random(6)
    P = X.pal("santa")
    red, cream, gold = X.m("t_red", "#a01622", .7), X.m("t_cream", "#ecd9ba", .7), X.m("t_gold", "#f0b02c", .28)
    dark, leaf = X.m("t_dark", "#5c0f18", .8), X.m("t_leaf", "#1f6a3c", .85)
    fl = [X.m("t_f1", "#7c2027", .25), X.m("t_f2", "#c9a878", .25)]
    B = Batch("throne")
    for i in range(-5, 5):
        for j in range(-9, 10):
            B.box((i * 5 + 2.5, j * 5, -.1), (4.96, 4.96, .2), fl[(i + j) % 2])
    B.box((0, 2, -.3), (54, 100, .2), dark)
    B.box((0, 10, .04), (8.0, 72, .08), X.m("t_carpet", "#c01826", .95))
    for s in (-1, 1):
        B.box((s * 3.8, 10, .06), (.4, 72, .09), gold)
        B.box((s * (W + .5), 2, H / 2), (1, 90, H), red)
        B.box((s * (W - .1), 2, 3), (.6, 90, 6), X.m("t_wood", "#5b2f1c", .6)); B.box((s * (W - .2), 2, 6.2), (.8, 90, .5), gold)
        for k in range(8):
            y = -34 + k * 11
            for q in range(16):                                   # candy-striped columns with gold rings
                B.cone((s * 17, y, 1.4 + q * 2), 1.75, 1.75, 2, red if q % 2 else cream, 14)
            B.cone((s * 17, y, 0), 2.5, 2.3, 1.4, gold, 14); B.cone((s * 17, y, 33.4), 2.0, 3.0, 1.8, gold, 14)
            for q in range(10):                                   # spiral garland with lights
                a = q * .95
                B.box((s * 17 + math.cos(a) * 1.9, y + math.sin(a) * 1.9, 4 + q * 2.6), (1.1, 1.1, .8), leaf, math.degrees(a))
                B.box((s * 17 + math.cos(a + .3) * 2.2, y + math.sin(a + .3) * 2.2, 4.8 + q * 2.6), (.34, .34, .4), P["bulbs"][q % 4])
            if k < 7:
                yy = y + 5.5                                      # stained glass, banners, garland swags
                B.box((s * (W - .3), yy, 19), (.6, 6.2, 20), gold)
                for q in range(6):
                    for c in range(3):
                        B.box((s * (W - .65), yy - 1.8 + c * 1.8, 11.4 + q * 3.0), (.2, 1.6, 2.8),
                              X.m("t_gl%d" % ((q * 2 + c * 3) % 5), ("#ffb84a", "#ff6a4a", "#5fb8ff", "#ffe08a", "#58d08a")[(q * 2 + c * 3) % 5], emit=1.5))
                for q in range(9):
                    u = q / 8
                    B.box((s * 17, y + u * 11, 32 - 4.2 * math.sin(math.pi * u)), (1.0, 1.5, 1.0), leaf)
                    B.box((s * 16.4, y + u * 11, 31.4 - 4.2 * math.sin(math.pi * u)), (.4, .4, .5), P["bulbs"][q % 4])
    B.box((0, Y0 - .5, H / 2), (54, 1, H), red)
    B.box((0, Y1 + .5, H / 2), (54, 1, H), red)
    B.box((0, Y1 - .2, 10), (15, .8, 20), gold); B.box((0, Y1 - .5, 9.5), (12.5, .8, 18.4), X.m("t_door", "#6d3820", .6)); B.box((0, Y1 - .95, 9.5), (.4, .3, 18.4), gold)
    for k in range(5):
        B.box((0, 2 + (k - 2) * 20, H + .3), (54, 1.6, 2.2), gold)
    B.box((0, 2, H + 1), (54, 92, .6), dark)
    for k in range(6):                                            # dais
        B.box((0, -31.0 + 0 - (5 - k) * 0 , .25 + k * .5), (30 - k * 2.0, 22 - k * 1.8, .5), cream if k % 2 else gold)
    B.box((0, -28.5, 3.03), (7.0, 12, .08), X.m("t_carpet", "#c01826", .95))
    for k in range(6):
        B.box((0, -20.2 - k * .9, .30 + k * .5 + .04), (7.0, .95, .5), X.m("t_carpet", "#c01826", .95))
    # the throne
    tz = 3.0
    B.box((0, -35.5, tz + 1.3), (6.0, 5, 2.6), gold); B.box((0, -35.0, tz + 2.75), (4.6, 4.4, .5), X.m("t_vel", "#b3131f", .9))
    B.box((0, -37.6, tz + 7), (6.4, 1.2, 12.5), gold); B.box((0, -36.95, tz + 6.8), (4.6, .3, 9.6), X.m("t_vel", "#b3131f", .9))
    for s in (-1, 1):
        B.box((s * 2.8, -35.3, tz + 4.1), (.9, 4.6, .6), gold); B.box((s * 2.8, -33.3, tz + 2), (.9, .9, 4), gold)
        B.cone((s * 3.2, -37.6, tz + 13), .9, .9, 1.0, gold, 10); B.cone((s * 3.2, -37.6, tz + 14), .9, 0, 3.4, gold, 8)
        X.pine(B, s * 11.5, -33, 2.5, "santa", r, lights=True)
        L = X.Loc(0, 0, 0)
        X.banner(B, L, s * 12.5, Y0 + .4, 26, 6, 20, "santa")
    B.cone((0, -37.6, tz + 13.2), 0, 0, .1, gold, 4)
    B.build()
    st = X.m("t_star", "#ffd960", emit=4.0)
    for k in range(4):
        o = S.box("t_star", (0, Y0 + 1.0, 28), (13 if k % 2 == 0 else 9.5, .7, 1.3), st, bevel=0); o.rotation_euler = (0, math.radians(k * 45), 0)
    C = Batch("chand")
    for y in (-16, 8, 32):
        C.cone((0, y, 25), .12, .12, 19, gold, 6)
        C.cone((0, y, 24), 5.2, 5.2, .5, gold, 16); C.cone((0, y, 27), 2.8, 2.8, .4, gold, 12)
        for k in range(12):
            a = k * math.pi / 6
            C.cone((math.cos(a) * 5, y + math.sin(a) * 5, 24.5), .22, .22, 1.2, cream, 6)
            C.cone((math.cos(a) * 5, y + math.sin(a) * 5, 25.7), .24, 0, .8, P["lamp"], 6)
        S.point((0, y, 21.5), "#ffcf8f", 7200 * lk.get("lights", 1.0), 2.5)
    C.build()
    K.area_light((0, -20, 30), (10, 10), 3800, "#ffe2b0", True, (math.radians(-20), 0, 0))
    S.point((9, 6, 8), "#ffb890", 700, 2.0)
