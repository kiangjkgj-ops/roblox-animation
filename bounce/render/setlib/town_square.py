"""town_square: the plaza in the middle of Roblox Town (saved set; metadata in town_square.json).

Actors on the plaza around the origin. Behind them (-y): a fountain and the town hall clock tower (clock face reads
almost midnight). Shops line both sides (bank, car dealer, burger place, fashion shop); lamps, planters, benches.
Works by day and with the "night" look (windows and lamps glow).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def _shop(B, x, y, w, d, h, wall, awning, glow, yaw_front, sign, sign_col):
    """A shop block centred at x, y; its front faces the plaza (front normal = yaw_front: 'x+' or 'x-' or 'y+')."""
    B.box((x, y, h / 2), (w, d, h), wall)
    trim = mat("ts_trim", "#ffffff", 0.5)
    if yaw_front in ("x+", "x-"):
        s = 1 if yaw_front == "x+" else -1
        fx = x + s * (w / 2 + 0.15)
        B.box((fx, y, 3.6), (0.3, d * 0.8, 5.2), glow)                          # big shop window
        B.box((fx + s * 0.2, y, 3.6), (0.2, d * 0.84, 0.3), trim)
        B.box((fx + s * 1.4, y, 6.8), (2.6, d * 0.9, 0.35), awning)            # awning
        B.box((fx + s * 0.1, y, h - 2.0), (0.3, d * 0.8, 2.4), mat("ts_signbg", "#1f2937", 0.5))
        rot = (math.radians(90), 0, math.radians(90 if s > 0 else -90))
        K.text(sign, (fx + s * 0.35, y, h - 2.0), 1.5, sign_col, rot=rot, emit=1.2)
    else:
        fy = y + d / 2 + 0.15
        B.box((x, fy, 3.6), (w * 0.8, 0.3, 5.2), glow)
        B.box((x, fy + 1.4, 6.8), (w * 0.9, 2.6, 0.35), awning)
        B.box((x, fy + 0.1, h - 2.0), (w * 0.8, 0.3, 2.4), mat("ts_signbg", "#1f2937", 0.5))
        K.text(sign, (x, fy + 0.35, h - 2.0), 1.5, sign_col, emit=1.2)


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") == "night"
    plane("ts_grass", -900, -900, 900, 900, -0.02, S.grass_mat())
    tiles = K.checker_mat("ts_tiles", "#d9d4cc", "#c9c2b8", 6.0, rough=0.7)
    G = Batch("ts_ground")
    G.box((0, -6.0, 0.03), (84.0, 64.0, 0.06), tiles)
    G.build(shadows=False)
    road = S.asphalt_mat()
    R = Batch("ts_road")
    R.box((0, 30.0, 0.04), (300.0, 12.0, 0.08), road)                         # road in front (behind the camera)
    R.build(shadows=False)
    glow = emit_mat("ts_window", "#ffe3a0" if night else "#cfeaff", 2.4 if night else 1.2)
    walls = [mat("ts_wall%d" % i, c, 0.75) for i, c in enumerate(("#f4a261", "#e9c46a", "#8ecae6", "#f28482", "#b5e48c", "#cdb4db"))]
    awn = [mat("ts_awn%d" % i, c, 0.6) for i, c in enumerate(("#e63946", "#2a9d8f", "#ffb703", "#7b2cbf"))]
    B = Batch("ts_shops")
    # left side shops (front faces +x), right side (front faces -x)
    _shop(B, -40.0, -16.0, 12, 16, 14, walls[0], awn[0], glow, "x+", "BANK", "#ffd23f")
    _shop(B, -40.0, 4.0, 12, 16, 12, walls[1], awn[1], glow, "x+", "BURGERS", "#ffffff")
    _shop(B, 40.0, -16.0, 12, 16, 13, walls[2], awn[2], glow, "x-", "CAR SHOP", "#ffffff")
    _shop(B, 40.0, 4.0, 12, 16, 15, walls[3], awn[3], glow, "x-", "FASHION", "#ffffff")
    # town hall + clock tower behind the fountain
    hall = mat("ts_hall", "#efe6d8", 0.7)
    roof = mat("ts_roof", "#3d5a80", 0.6)
    Y0 = -40.0
    B.box((0, Y0 - 8, 9.0), (44.0, 16.0, 18.0), hall)
    B.box((0, Y0 - 8, 18.6), (46.0, 18.0, 1.2), roof)
    for k in range(-2, 3):                                                     # columns
        B.box((k * 6.0, Y0 + 0.6, 7.0), (1.4, 1.4, 14.0), mat("ts_col", "#ffffff", 0.5))
    for k in (-3, -1, 1, 3):
        B.box((k * 4.5, Y0 + 0.05, 9.5), (2.6, 0.2, 4.0), glow)
    B.box((0, Y0 - 8, 30.0), (10.0, 10.0, 24.0), hall)                        # tower
    B.box((0, Y0 - 8, 42.6), (11.5, 11.5, 1.2), roof)
    B.cone((0, Y0 - 8, 43.2), 7.6, 0.4, 7.0, roof, sides=4, rot=math.radians(45))
    B.cone((0, Y0 - 2.9, 34.0), 4.2, 4.2, 0.3, mat("ts_clockrim", "#1f2937", 0.4), sides=32, rot=0.0)
    B.build()
    # clock face: a lit disc on the tower front with hands at almost midnight
    face = S.box("ts_clockface", (0, Y0 - 2.75, 34.0), (7.4, 0.12, 7.4), emit_mat("ts_clock", "#fff8e1", 1.6 if night else 1.0), bevel=0.0)
    face.scale = (1, 1, 1)
    hands = Batch("ts_hands")
    dark = mat("ts_hand", "#111827", 0.4)
    hands.box((0, Y0 - 2.6, 35.3), (0.35, 0.12, 2.8), dark)                    # minute hand (12)
    hands.box((-0.25, Y0 - 2.6, 34.8), (0.45, 0.12, 1.8), dark, yaw=0.0)       # hour hand (12)
    for k in range(12):
        a = math.radians(k * 30)
        hands.box((math.sin(a) * 3.2, Y0 - 2.62, 34.0 + math.cos(a) * 3.2), (0.3, 0.1, 0.3), dark)
    hands.build(shadows=False)
    K.text("TOWN HALL", (0, Y0 + 0.2, 16.0), 2.0, "#3d5a80")
    # fountain
    F = Batch("ts_fountain")
    stone = mat("ts_stone", "#b8b2a7", 0.7)
    water = emit_mat("ts_water", "#7fd3ff", 0.6)
    F.cone((0, -16.0, 0.0), 6.5, 6.5, 1.4, stone, sides=24)
    F.cone((0, -16.0, 1.2), 5.8, 5.8, 0.15, water, sides=24)
    F.cone((0, -16.0, 1.3), 1.0, 0.8, 4.0, stone, sides=12)
    F.cone((0, -16.0, 5.2), 2.6, 2.6, 0.5, stone, sides=16)
    F.cone((0, -16.0, 5.6), 2.2, 0.2, 1.4, water, sides=16)
    F.build()
    # planters with round trees, benches, lamps
    P = Batch("ts_planters")
    leaf, trunk = mat("ts_leaf", "#43aa8b", 0.8), mat("ts_trunk", "#7a4a2c", 0.7)
    for x, y in ((-26.0, -24.0), (26.0, -24.0), (-26.0, 14.0), (26.0, 14.0)):
        P.box((x, y, 0.8), (4.0, 4.0, 1.6), mat("ts_planter", "#9c6644", 0.7))
        P.box((x, y, 3.6), (0.8, 0.8, 4.4), trunk)
        P.cone((x, y, 5.0), 3.2, 1.2, 5.0, leaf, sides=8)
    P.build()
    for x in (-30.0, 30.0):
        K.place("lamp", (x, -4.0, 0.05), yaw=90 if x < 0 else -90, scale=0.9, occ=True)
    if night:
        for x in (-30.0, 30.0):
            S.point((x * 0.97, -4.0, 9.0), "#ffd28a", 900.0, 0.6)
        S.point((0, Y0 - 1.0, 34.0), "#fff2c8", 1500.0, 2.0)
    # a few far houses and trees all around, clear of the camera lane (+y)
    far = Batch("ts_far")
    for i in range(26):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(70, 150)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 20 and abs(x) < 40 + 0.4 * y:
            continue
        hgt = rng.uniform(8, 20)
        far.box((x, y, hgt / 2), (rng.uniform(10, 18), rng.uniform(10, 18), hgt), rng.choice(walls))
    far.build()
