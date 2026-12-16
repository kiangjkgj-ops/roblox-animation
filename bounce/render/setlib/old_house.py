"""old_house: the abandoned house at the end of Maple Street, at night (saved set; metadata in old_house.json).

Actors on the cracked front path around the origin. Behind them (-y): a dark two-storey wooden house with a porch,
boarded windows, one dim window glow, the front door at (0, -13). Dead trees, a broken fence, a MAPLE ST sign,
a big moon. Look: night.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def _dead_tree(B, x, y, h, bark, rng):
    B.box((x, y, h / 2), (1.0, 1.0, h), bark)
    for k in range(4):
        a = rng.uniform(0, 360)
        z = h * rng.uniform(0.55, 0.95)
        L = rng.uniform(2.5, 4.5)
        r = math.radians(a)
        B.box((x + math.cos(r) * L / 2, y + math.sin(r) * L / 2, z + 0.8), (L, 0.4, 0.4), bark, yaw=a)


def build(rng, lk):
    dead = _noise_mat("dead_grass", "#4d5a32", "#5e5a38", scale=12.0, rough=0.9, bump=0.15, detail=4)
    plane("oh_ground", -900, -900, 900, 900, 0.0, dead)
    path = _noise_mat("oh_path", "#7d7a73", "#5f5c57", scale=8.0, rough=0.85, bump=0.2)
    G = Batch("oh_path")
    G.box((0, -4.0, 0.04), (5.0, 18.0, 0.08), path)
    G.box((0, 14.0, 0.04), (160.0, 9.0, 0.08), S.asphalt_mat())             # Maple Street (behind the camera)
    G.build(shadows=False)
    wood = _noise_mat("oh_wood", "#4a3b31", "#3a2e27", scale=4.0, rough=0.85, bump=0.2)
    trim = mat("oh_trim", "#6b5a4b", 0.8)
    roof = mat("oh_roof", "#2b2a33", 0.8)
    board = mat("oh_board", "#8a6f52", 0.8)
    darkwin = mat("oh_darkwin", "#0d1220", 0.3)
    glow = emit_mat("oh_glow", "#ffb347", 1.4)
    Y0, W, D = -14.0, 30.0, 18.0
    B = Batch("oh_house")
    B.box((0, Y0 - D / 2, 7.0), (W, D, 14.0), wood)                           # two storeys
    B.box((0, Y0 - D / 2, 14.4), (W + 1.5, D + 1.5, 0.8), trim)
    for side in (-1, 1):                                                       # steep roof
        r = S.box("oh_roofside", (side * W / 4, Y0 - D / 2, 18.6), (W / 2 + 2.6, D + 2.0, 0.7), roof, bevel=0)
        r.rotation_euler[1] = side * math.radians(-34)
    B.box((0, Y0 - D / 2, 15.0), (W + 2, D + 2, 0.8), roof)
    B.box((9.0, Y0 - 4.0, 22.0), (2.2, 2.2, 7.0), mat("oh_chimney", "#5a3a32", 0.8))
    # porch
    B.box((0, Y0 + 2.2, 0.6), (16.0, 4.4, 1.2), trim)
    B.box((0, Y0 + 2.4, 7.2), (17.0, 5.0, 0.5), roof)
    for x in (-7.5, -2.6, 2.6, 7.5):
        B.box((x, Y0 + 4.0, 3.9), (0.5, 0.5, 6.2), trim)
    B.box((0, Y0 + 4.9, 0.3), (5.0, 1.2, 0.6), trim)                           # step
    # front door (slightly open crack of light)
    B.box((0, Y0 + 0.15, 4.0), (4.0, 0.3, 6.6), mat("oh_door", "#2d211b", 0.7))
    B.box((0, Y0 + 0.3, 4.0), (4.6, 0.2, 7.2), trim)
    B.box((1.3, Y0 + 0.4, 3.8), (0.3, 0.2, 0.3), mat("oh_knob", "#c9a227", 0.3))
    # windows: boarded, one with a dim glow upstairs
    for (x, z, lit) in ((-9.5, 4.5, False), (9.5, 4.5, False), (-9.5, 10.5, True), (0.0, 10.5, False), (9.5, 10.5, False)):
        B.box((x, Y0 + 0.1, z), (4.0, 0.2, 3.4), glow if lit else darkwin)
        B.box((x, Y0 + 0.25, z), (4.6, 0.2, 0.4), board, yaw=18)
        B.box((x, Y0 + 0.3, z - 0.8), (4.6, 0.2, 0.4), board, yaw=-14)
    B.build()
    # broken fence along the street side
    F = Batch("oh_fence")
    for i in range(-12, 13):
        x = i * 2.0
        if abs(x) < 10.0 or rng.random() < 0.18:
            continue
        lean = rng.uniform(-12, 12)
        b = S.box("oh_picket", (x, 8.0, 1.4), (0.5, 0.25, 2.8), board, bevel=0.03)
        b.rotation_euler[1] = math.radians(lean)
    F.box((-17.0, 8.0, 2.0), (14.0, 0.25, 0.3), board)
    F.box((17.0, 8.0, 2.0), (14.0, 0.25, 0.3), board)
    F.build()
    # dead trees, MAPLE ST sign
    T = Batch("oh_trees")
    bark = mat("oh_bark", "#2e2622", 0.9)
    for (x, y, h) in ((-18.0, -4.0, 14.0), (17.0, -6.0, 12.0), (-30.0, -20.0, 16.0), (32.0, -22.0, 15.0), (-24.0, 6.0, 10.0)):
        _dead_tree(T, x, y, h, bark, rng)
    T.box((-6.5, 10.5, 3.0), (0.3, 0.3, 6.0), mat("oh_pole", "#9aa3ad", 0.4))
    T.box((-6.5, 10.5, 6.2), (4.6, 0.2, 1.0), mat("oh_sign", "#1f7a3a", 0.5))
    T.build()
    K.text("MAPLE ST", (-6.5, 10.65, 6.2), 0.7, "#ffffff", emit=0.4)
    # moon + cold rim light, warm glow from the upstairs window
    moon = S.box("oh_moon", (40.0, -160.0, 70.0), (16.0, 0.5, 16.0), emit_mat("oh_moonmat", "#f3f6ff", 4.0), bevel=0.0)
    S.point((-9.5, Y0 + 2.0, 10.5), "#ffb347", 250.0, 0.6)
    S.point((0.0, 6.0, 12.0), "#9fb4ff", 600.0, 3.0)
    far = Batch("oh_far")
    for i in range(30):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(45, 140)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 0 and abs(x) < 30 + 0.4 * y:
            continue
        _dead_tree(far, x, y, rng.uniform(10, 18), bark, rng)
    far.build()
