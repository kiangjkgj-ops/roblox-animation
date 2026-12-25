"""xmas_house: inside the abandoned wooden house: plank walls, a broken moonlit window, snow drifting through a hole
in the roof, an old bare Christmas tree. Door on the +x wall (screen-left)."""
import math
import random

import sets as S
import sets_school as K
import xmas_kit as X
from sets import Batch, cutaway

WX, WY, H = 13.0, 9.0, 11.0


def build(rng, lk):
    r = random.Random(3)
    X.ground()
    wood = [X.m("hw%d" % i, c, .85) for i, c in enumerate(("#6d4c39", "#5f4132", "#7a5743", "#54392c"))]
    dark, sn = X.m("hw_dark", "#33241f", .9), X.m("hw_snow", "#eef0ff", .6)
    F = Batch("h_floor")
    for k in range(26):
        F.box((-WX + .5 + k, 5, -.08), (.94, 2 * WY + 12, .3), r.choice(wood))
    F.box((0, 5, -.3), (2 * WX + 2, 2 * WY + 12, .2), dark)
    F.build()

    def planks(B, axis, at, skip=None):
        n = int(H / 1.1)
        for k in range(n):
            z = .55 + k * 1.1
            Lh = WX if axis == "x" else WY
            spans = [(-Lh, Lh)]
            if skip and skip[2] < z < skip[3]:
                spans = [(-Lh, skip[0]), (skip[1], Lh)]
            for a, b in spans:
                j = r.uniform(-.06, .06)
                c, s_ = (a + b) / 2, b - a
                B.box((c, at + j, z) if axis == "x" else (at + j, c, z), (s_, .4, 1.05) if axis == "x" else (.4, s_, 1.05), r.choice(wood))

    B = Batch("h_back")
    planks(B, "x", -WY, skip=(-5.6, 0.4, 3.6, 8.2))
    for px in (-WX + .4, -6.0, .8, WX - .4):
        B.box((px, -WY + .35, H / 2), (.7, .5, H), dark)
    B.box((-2.6, -WY + .35, 3.4), (7.4, .8, .5), dark); B.box((-2.6, -WY + .35, 8.4), (7.4, .8, .5), dark)
    B.box((-2.6, -WY + .1, 5.9), (.35, .3, 4.6), dark); B.box((-2.6, -WY + .1, 6.2), (6.0, .3, .35), dark)
    B.box((-2.6, -WY + .5, 3.8), (6.4, 1.0, .35), sn)
    B.box((6.6, -WY + 1.2, 3.2), (5.0, 2.2, 6.4), X.m("h_stone", "#575069", .9))      # cold fireplace
    B.box((6.6, -WY + 2.35, 2.0), (3.0, .2, 3.2), X.m("ah_void", "#0b0a14", .9)); B.box((6.6, -WY + 1.4, 6.6), (6.0, 2.8, .5), dark)
    B.box((6.6, -WY + .9, 9), (3.4, 1.6, 5), X.m("h_stone", "#575069", .9))
    for k, sx in enumerate((-1.4, 0, 1.4)):
        B.box((6.6 + sx, -WY + 2.75, 5.6), (.7, .3, 1.2), X.m("stk%d" % k, ("#7a2630", "#3d5a44", "#7a2630")[k], .9))
    cutaway(B.build(), (0, -WY, 0), (0, 1, 0))
    B = Batch("h_left")
    planks(B, "y", WX, skip=(-1.4, 2.6, 0, 6.6))
    B.box((WX - .2, -1.6, 3.4), (.6, .5, 6.8), dark); B.box((WX - .2, 2.8, 3.4), (.6, .5, 6.8), dark); B.box((WX - .2, .6, 6.9), (.6, 5.0, .5), dark)
    cutaway(B.build(), (WX, 0, 0), (-1, 0, 0))
    B = Batch("h_right"); planks(B, "y", -WX)
    B.box((-WX + 1.2, -3, 1.2), (2.4, 2.4, 2.4), wood[1]); B.box((-WX + 1.4, -.4, .9), (1.8, 1.8, 1.8), wood[2], 20); B.box((-WX + 1.2, -3, 3.2), (1.6, 1.6, 1.6), wood[3], 12)
    cutaway(B.build(), (-WX, 0, 0), (1, 0, 0))
    B = Batch("h_front"); planks(B, "x", WY)
    cutaway(B.build(), (0, WY, 0), (0, -1, 0))
    C = Batch("h_ceil")
    for k in range(26):
        x = -WX + .5 + k
        if 7 <= k <= 11:
            C.box((x, 5.6 + r.uniform(-1, 1), H + .1), (.94, 7.5, .3), r.choice(wood)); C.box((x, -7.6 + r.uniform(-.5, .5), H + .1), (.94, 4, .3), r.choice(wood))
        else:
            C.box((x, 0, H + .1), (.94, 2 * WY + 1, .3), r.choice(wood))
    for y in (-5, 0, 5):
        C.box((0, y, H - .4), (2 * WX, .6, .7), dark)
    cutaway(C.build(), (0, 0, H), (0, 0, -1))
    D = Batch("h_stuff")
    D.cone((-4.0, -5.0, 0), 3.0, .4, 1.1, sn, 12); D.cone((-2.3, -4.2, 0), 1.8, .3, .6, sn, 10)      # drift under the hole
    tx, ty = -9.0, -5.4                                                             # the old tree, a few dead bulbs
    D.cone((tx, ty, 0), .8, .6, .9, wood[0], 8); D.cone((tx, ty, .8), .2, .12, 7.0, dark, 6)
    for i in range(7):
        for k in range(6):
            a = i * .7 + k * 1.05
            L = 2.4 * (1 - i / 7.5)
            for q in range(3):
                D.box((tx + math.cos(a) * L * (q + .6) / 3, ty + math.sin(a) * L * (q + .6) / 3, 1.7 + i * .85 - .12 * q), (L / 3, .14, .14), X.m("deadleaf", "#4d5a44", .9), math.degrees(a))
            if (i + k) % 4 == 0:
                D.cone((tx + math.cos(a) * L * .9, ty + math.sin(a) * L * .9, 1.15 + i * .85), .2, .2, .35, X.m("deadb%d" % (k % 2), ("#8a4a58", "#6a70a8")[k % 2], .4), 8)
    D.box((3.2, -6.5, .5), (2.2, 1.0, 1.0), wood[2], 24); D.box((10.6, -5.6, 1.0), (2.0, 2.0, 2.0), wood[0], 8)
    D.build()
    # night outside the window: sky glow, snow, far purple windows
    O = Batch("h_out")
    for k in range(5):
        X.krampus_house(O, -30 + k * 14, -44 - (k % 2) * 10, 0, 1.0, r)
    O.build()
    # moonlight through the window and the hole, a soft violet bounce, a little warmth near the hearth
    K.area_light((-3.4, -4.6, H + 2.5), (4.5, 4.5), 900.0, "#b7c6ff", True, (0, 0, 0))
    K.area_light((-2.6, -WY - 1.2, 6.2), (6.0, 4.6), 620.0, "#a9b8ff", True, (math.radians(72), 0, 0))
    S.point((7.5, 4.0, 7.5), "#8f7bff", 330, 1.2)
    S.point((-6.5, 6.5, 6.5), "#ffd2b0", 260, 1.2)
