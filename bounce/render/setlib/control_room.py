"""control_room: the futuristic secret room under the abandoned house (saved set; metadata in control_room.json).

Room 32 x 24, dark with cyan neon. Back wall (-y): a wall of glowing monitors, each with a citizen's name and bank
balance, a red countdown screen in the middle (TIME REMAINING 00:30) and "purchase" screens (cars, mansions,
clothes). A hologram pad at (-8, -5) (the Mayor's recorded message: put the mayor there), a big free-standing
monitor at (9, -6) that someone can hide behind, a console desk with a big red button at (0, -2.5) (on: "console").
Server racks along the side walls. Look: lab.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

X, Y, H = 16.0, 12.0, 12.0
NAMES = [("TYLER", "$1,000,000"), ("MIA", "$1,000,000"), ("JAX", "$1,000,000"), ("ROSA", "$1,000,000"),
         ("BEN", "$1,000,000"), ("LILY", "$1,000,000"), ("THE MAYOR", "$1,000,000"), ("KAI", "$1,000,000"),
         ("NORA", "$1,000,000"), ("MILO", "$1,000,000"), ("NOAH", "$0.01"), ("ZOE", "$1,000,000")]
BUYS = [("NEW LAMBO", "-$300,000"), ("MANSION", "-$650,000"), ("GOLD SHOES", "-$9,000")]


def build(rng, lk):
    floor = K.checker_mat("cr_floor", "#121826", "#161e2e", 4.0, rough=0.35)
    plane("cr_floor", -X - 20, -Y - 20, X + 20, Y + 20, 0.0, floor)
    G = Batch("cr_grid")
    neon = emit_mat("cr_neon", "#38e1ff", 2.2)
    for k in range(-4, 5):
        G.box((k * 4.0, 0, 0.02), (0.08, 2 * Y, 0.02), neon)
    for k in range(-3, 4):
        G.box((0, k * 4.0, 0.02), (2 * X, 0.08, 0.02), neon)
    G.build(shadows=False)
    wallm = mat("cr_wall", "#1b2333", 0.5)
    panel = mat("cr_panel", "#0b0f18", 0.3)
    screen = emit_mat("cr_screen", "#1565c0", 1.6)
    noah_screen = emit_mat("cr_screen_noah", "#d97706", 1.8)
    red = emit_mat("cr_red", "#ff2d2d", 2.0)

    def back():
        B = Batch("cr_monitors")
        cols, rows = 6, 3
        w, h = 4.2, 2.6
        out_txt = []
        k = 0
        for r in range(rows):
            for c in range(cols):
                x = -12.5 + c * 5.0
                z = 4.0 + r * 3.0
                if r >= 1 and c in (2, 3):                     # the big red countdown screen lives here
                    continue
                B.box((x, -Y + 0.35, z), (w + 0.3, 0.3, h + 0.3), panel)
                nm, bal = NAMES[k % len(NAMES)] if r < 2 or c not in (0, 5) else ("", "")
                if r == 2 and c in (0, 1, 4, 5):
                    nm, bal = BUYS[(c + 1) % 3]
                B.box((x, -Y + 0.5, z), (w, 0.1, h), noah_screen if nm == "NOAH" else screen)
                out_txt.append((nm, bal, x, z))
                k += 1
        B.box((0.0, -Y + 0.35, 8.5), (9.6, 0.3, 5.6), panel)                 # countdown screen
        B.box((0.0, -Y + 0.5, 8.5), (9.2, 0.1, 5.2), mat("cr_black", "#05070c", 0.3))
        B.box((0.0, -Y + 0.55, 10.4), (9.0, 0.05, 0.12), red)
        B.box((0.0, -Y + 0.55, 6.6), (9.0, 0.05, 0.12), red)
        objs = B.build()
        for nm, bal, x, z in out_txt:
            if nm:
                objs.append(K.text(nm, (x, -Y + 0.62, z + 0.5), 0.6, "#ffffff", emit=1.5))
                objs.append(K.text(bal, (x, -Y + 0.62, z - 0.5), 0.62,
                                   "#ffe066" if bal.startswith("$1") else ("#ff6b6b" if bal.startswith("-") else "#ffb347"),
                                   emit=1.8))
        objs.append(K.text("TIME REMAINING", (0.0, -Y + 0.62, 9.6), 0.75, "#ff6b6b", emit=2.0))
        objs.append(K.text("00:30", (0.0, -Y + 0.62, 7.8), 2.2, "#ff2d2d", emit=3.0))
        return objs

    def wall(name, c, size, p, n, extra=None):
        B = Batch(name)
        B.box(c, size, wallm)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def racks(xw, s):
        def fn():
            R = Batch("cr_racks%d" % s)
            for k in range(5):
                y = -9.0 + k * 4.0
                R.box((xw - s * 1.0, y, 4.0), (1.8, 3.2, 8.0), panel)
                for j in range(7):
                    col = rng.choice(("#38e1ff", "#22c55e", "#38e1ff", "#a78bfa"))
                    R.box((xw - s * 1.95, y + rng.uniform(-1.1, 1.1), 1.2 + j * 1.0), (0.08, 0.3, 0.12),
                          emit_mat("cr_led" + col, col, 3.0))
            return R.build()
        return fn

    wall("cr_back", (0, -Y - 0.25, H / 2), (2 * X, 0.5, H), (0, -Y, 0), (0, 1, 0), back)
    wall("cr_left", (-X - 0.25, 0, H / 2), (0.5, 2 * Y, H), (-X, 0, 0), (1, 0, 0), racks(-X, -1))
    wall("cr_right", (X + 0.25, 0, H / 2), (0.5, 2 * Y, H), (X, 0, 0), (-1, 0, 0), racks(X, 1))
    wall("cr_front", (0, Y + 0.25, H / 2), (2 * X, 0.5, H), (0, Y, 0), (0, -1, 0))
    # console desk with the big red button
    D = Batch("cr_console")
    D.box((0.0, -2.5, 1.5), (12.0, 2.2, 3.0), panel)
    D.box((0.0, -2.5, 3.1), (12.4, 2.6, 0.2), mat("cr_desktop", "#273349", 0.3))
    for x in (-4.5, -2.5, 2.5, 4.5):
        D.box((x, -2.9, 3.6), (1.6, 0.1, 1.0), screen)
    D.cone((0.0, -2.3, 3.2), 0.75, 0.75, 0.25, mat("cr_btnbase", "#d1d5db", 0.3), sides=20)
    D.cone((0.0, -2.3, 3.45), 0.55, 0.5, 0.35, red, sides=20)
    D.build()
    # hologram pad for the Mayor's recorded message
    Hh = Batch("cr_holo")
    Hh.cone((-8.0, -5.0, 0.0), 2.4, 2.4, 0.35, panel, sides=24)
    Hh.cone((-8.0, -5.0, 0.35), 2.1, 2.1, 0.06, neon, sides=24)
    Hh.build()
    S.point((-8.0, -5.0, 0.8), "#38e1ff", 260.0, 1.0)
    # big free-standing monitor (someone can step out from behind it)
    M = Batch("cr_bigmon")
    M.box((9.0, -6.0, 0.15), (4.0, 2.0, 0.3), panel)
    M.box((9.0, -6.0, 2.0), (0.6, 0.6, 3.6), panel)
    M.box((9.0, -6.0, 6.0), (7.6, 0.5, 5.2), panel)
    M.box((9.0, -5.7, 6.0), (7.2, 0.1, 4.8), screen)
    M.build()
    K.text("PROJECT KINDNESS", (9.0, -5.6, 7.0), 0.7, "#ffffff", emit=1.5)
    K.text("TEST: 1 / 1 PASSED", (9.0, -5.6, 5.2), 0.55, "#7CFC9A", emit=1.8)
    C = Batch("cr_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 40, 2 * Y + 40, 0.4), mat("cr_ceil", "#0e1420", 0.6))
    for x in (-8.0, 0.0, 8.0):
        C.box((x, 0.0, H - 0.1), (0.3, 18.0, 0.1), neon)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    # screen glow (cyan) + a neutral top key, so faces and clothes keep their colours (QC audit: all-blue cast)
    K.area_light((0.0, -Y + 2.5, 7.0), (24.0, 8.0), 480.0, "#5fb6ff", shadow=False, rot=(math.radians(90), 0, 0))
    K.area_light((0.0, 2.0, H - 0.5), (14.0, 14.0), 650.0, "#f4f6ff", shadow=True, square=False)
    S.point((0.0, -2.0, 4.0), "#ff4040", 60.0, 0.4)
