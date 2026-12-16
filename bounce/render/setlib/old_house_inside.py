"""old_house_inside: the dusty living room of the abandoned house, at night (saved set; old_house_inside.json).

A room 28 x 20 studs. Back wall (-y): the locked BASEMENT door at x = 6 (doorway x 4.2..7.8, a door_leaf prop goes
in it: pos [4.2, -9.4, 0], hinge on its left edge; a stairwell with a faint cyan glow behind). A sheet-covered sofa
and a side table (vase goes on it: "on": "side_table") on the left, a dusty bookcase, cobwebs, a hanging bulb.
Floor creaks (wood). Look: spooky.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

X, Y, H = 14.0, 10.0, 11.0
DOOR_X0, DOOR_X1, DOOR_H = 4.2, 7.8, 5.8


def build(rng, lk):
    planks = _noise_mat("oh_planks", "#6b4a33", "#563a28", scale=6.0, rough=0.75, bump=0.2, detail=3)
    plane("ohi_floor", -X - 20, -Y - 20, X + 20, Y + 20, 0.0, planks)
    paper = _noise_mat("oh_paper", "#5d7360", "#4b5e4e", scale=3.0, rough=0.9, bump=0.05)
    trim = mat("ohi_trim", "#3b2a20", 0.8)
    web = mat("ohi_web", "#d8dde6", 0.9)

    def wall(name, pieces, p, n, extra=None):
        B = Batch(name)
        for c, s in pieces:
            B.box(c, s, paper)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    # back wall with the basement doorway cut out
    yb = -Y - 0.25
    back = [(((-X + DOOR_X0) / 2, yb, H / 2), (DOOR_X0 + X, 0.5, H)),
            (((DOOR_X1 + X) / 2, yb, H / 2), (X - DOOR_X1, 0.5, H)),
            (((DOOR_X0 + DOOR_X1) / 2, yb, (DOOR_H + H) / 2), (DOOR_X1 - DOOR_X0, 0.5, H - DOOR_H))]

    def back_dressing():
        D = Batch("ohi_back")
        cx = (DOOR_X0 + DOOR_X1) / 2
        D.box((DOOR_X0 - 0.3, -Y + 0.05, DOOR_H / 2), (0.6, 0.5, DOOR_H), trim)            # door frame
        D.box((DOOR_X1 + 0.3, -Y + 0.05, DOOR_H / 2), (0.6, 0.5, DOOR_H), trim)
        D.box((cx, -Y + 0.05, DOOR_H + 0.3), (DOOR_X1 - DOOR_X0 + 1.2, 0.5, 0.6), trim)
        D.box((cx, -Y + 0.2, DOOR_H + 1.2), (3.6, 0.2, 0.9), mat("ohi_plaque", "#2a2a2a", 0.5))
        # stairwell behind the door: dark, steps going down, cyan glow from below
        D.box((cx, -Y - 3.5, -0.2), (DOOR_X1 - DOOR_X0, 6.0, 0.4), mat("ohi_void", "#05070c", 0.9))
        for k in range(5):
            D.box((cx, -Y - 1.0 - k * 1.1, -0.4 - k * 0.7), (DOOR_X1 - DOOR_X0 - 0.2, 1.1, 0.4), mat("ohi_step", "#241a14", 0.9))
        D.box((cx, -Y - 6.6, 2.5), (DOOR_X1 - DOOR_X0, 0.3, 8.0), emit_mat("ohi_cyan", "#38e1ff", 0.9))
        D.box((cx, -Y - 3.5, DOOR_H + 0.2), (DOOR_X1 - DOOR_X0 + 0.4, 6.4, 0.4), mat("ohi_void", "#05070c", 0.9))
        for side in (-1, 1):
            D.box((cx + side * (DOOR_X1 - DOOR_X0) / 2 + side * 0.2, -Y - 3.5, 2.6), (0.4, 6.4, 6.0), mat("ohi_void", "#05070c", 0.9))
        # a crooked painting and a dusty clock on the back wall
        D.box((-6.0, -Y + 0.1, 6.5), (4.6, 0.2, 3.4), mat("ohi_frame", "#7a5a2c", 0.6), yaw=0)
        D.box((-6.0, -Y + 0.2, 6.5), (4.0, 0.1, 2.8), mat("ohi_paint", "#3b4f6b", 0.8))
        D.box((-11.5, -Y + 0.8, 3.5), (2.0, 1.2, 7.0), mat("ohi_clock", "#4a2f1f", 0.6))
        D.box((-11.5, -Y + 1.45, 5.6), (1.2, 0.1, 1.2), mat("ohi_clockface", "#d9cfb0", 0.6))
        return D.build()

    wall("ohi_back", back, (0, -Y, 0), (0, 1, 0), back_dressing)
    K.text("BASEMENT", ((DOOR_X0 + DOOR_X1) / 2, -Y + 0.35, DOOR_H + 1.2), 0.55, "#d9cfb0")
    # golden lock that glows (the key fits here)
    S.box("ohi_lock", (DOOR_X1 - 0.7, -Y + 0.75, 2.9), (0.45, 0.2, 0.6), emit_mat("ohi_gold", "#ffcc33", 1.6), bevel=0.02)

    def left_dressing():
        L = Batch("ohi_left")
        L.box((-X + 1.0, -2.0, 4.5), (1.6, 7.0, 9.0), mat("ohi_bookcase", "#3f2a1c", 0.7))
        for k in range(4):
            for j in range(6):
                L.box((-X + 1.9, -4.8 + j * 1.1, 1.4 + k * 2.1), (0.2, 0.8, 1.5), rng.choice(
                    [mat("ohi_book%d" % i, c, 0.8) for i, c in enumerate(("#6b2d2d", "#2d4a6b", "#5a6b2d", "#6b5a2d"))]))
        return L.build()

    wall("ohi_left", [((-X - 0.25, 0, H / 2), (0.5, 2 * Y, H))], (-X, 0, 0), (1, 0, 0), left_dressing)

    def right_dressing():
        R = Batch("ohi_right")
        R.box((X - 0.1, 2.0, 6.0), (0.2, 5.0, 4.0), emit_mat("ohi_moonwin", "#8fa8ff", 0.9))   # moonlit window
        R.box((X - 0.2, 2.0, 6.0), (0.25, 5.4, 0.3), trim)
        R.box((X - 0.3, 2.0, 6.0), (0.3, 5.6, 0.4), mat("ohi_board", "#8a6f52", 0.8), yaw=0)
        return R.build()

    wall("ohi_right", [((X + 0.25, 0, H / 2), (0.5, 2 * Y, H))], (X, 0, 0), (-1, 0, 0), right_dressing)
    wall("ohi_front", [((0, Y + 0.25, H / 2), (2 * X, 0.5, H))], (0, Y, 0), (0, -1, 0))
    # furniture: sheet-covered sofa, side table, armchair, rug
    F = Batch("ohi_furniture")
    sheet = mat("ohi_sheet", "#d8d4c8", 0.95)
    F.box((-7.0, -6.6, 1.3), (7.0, 3.0, 2.6), sheet)
    F.box((-7.0, -7.9, 3.0), (7.0, 0.8, 2.4), sheet)
    F.box((-2.0, -6.6, 1.25), (2.0, 2.0, 2.5), mat("ohi_table", "#4a2f1f", 0.6))            # side table (top z 2.5)
    F.box((9.5, -4.0, 1.4), (3.2, 3.2, 2.8), sheet)
    F.cone((0.0, 0.0, 0.0), 5.5, 5.5, 0.05, mat("ohi_rug", "#5a2b2b", 0.95), sides=6, rot=0.0)
    for (x, y, z, L, a) in ((-X + 0.5, -Y + 0.5, H - 0.6, 3.0, 45), (X - 0.5, -Y + 0.5, H - 0.6, 3.0, -45),
                            (X - 0.5, Y - 0.5, H - 0.6, 2.4, 45)):
        F.box((x, y, z), (L, 0.05, 0.05), web, yaw=a)
        F.box((x, y, z - 0.5), (L * 0.7, 0.05, 0.05), web, yaw=a + 15)
    F.build()
    C = Batch("ohi_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 40, 2 * Y + 40, 0.4), mat("ohi_ceil", "#3a3330", 0.9))
    C.box((0.0, -1.0, H - 1.2), (0.08, 0.08, 2.4), mat("ohi_cord", "#111111", 0.5))
    C.cone((0.0, -1.0, H - 2.7), 0.45, 0.45, 0.7, emit_mat("ohi_bulb", "#ffd08a", 3.0), sides=10)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    S.point((0.0, -1.0, H - 3.0), "#ffc777", 380.0 * lk.get("lights", 1.0), 0.3)
    K.area_light((X - 1.0, 2.0, 6.0), (5.0, 4.0), 260.0, "#9fb4ff", shadow=True, rot=(0, math.radians(-90), 0))
    S.point(((DOOR_X0 + DOOR_X1) / 2, -Y - 2.0, 1.5), "#38e1ff", 120.0, 0.8)
