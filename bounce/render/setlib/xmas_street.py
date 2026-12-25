"""xmas_street: a festive street along x with propaganda posters. look["stage"]: {"side": "santa" | "krampus"}.
Walkers go along x at y -1..3; the house row stands at y -14 with a poster wall in front (y -7.4)."""
import math
import random

import sets as S
import xmas_kit as X


def build(rng, lk):
    side = lk.get("stage", {}).get("side", "santa")
    X.ground()
    X.mountains(random.Random(4))
    r = random.Random(21 if side == "santa" else 33)
    P = X.pal(side)
    B = X.Batch("street")
    fn = X.santa_house if side == "santa" else X.krampus_house
    x = -84
    while x < 84:
        fn(B, x, -17 + r.uniform(-1, 1), r.uniform(-3, 3), 1.25, r)
        x += 16.5 if side == "santa" else 14.5
    X.town(side, r, -230, 230, -230, -40, step=26)
    X.town(side, r, -120, 120, 36, 120, step=26)
    (X.santa_castle if side == "santa" else X.krampus_castle)(B, 34 if side == "santa" else -30, -120, 0, 1.1)
    pave = S._noise_mat("pave", "#b9a7a8" if side == "santa" else "#6f6590", "#d6c8c6" if side == "santa" else "#857aa8", scale=30, rough=.8, bump=.2)
    B.box((0, 1.0, .03), (260, 8.0, .06), pave)
    stone = P["stone"]
    B.box((0, -7.9, 3.6), (30.0, .9, 7.2), stone)               # the poster wall
    B.box((0, -7.9, 7.4), (31.0, 1.5, .5), P["snow"]); B.box((0, -7.9, .45), (30.6, 1.5, .9), P["snow"])
    for px in (-15, 15):
        B.box((px, -7.9, 4.2), (1.5, 1.5, 8.4), P["trim"]); B.cone((px, -7.9, 8.4), 1.0, 0, 1.8, P["gold"], 6)
    for px in (-37, -21, 21, 37, 53, -53):
        X.lamp(B, px, -5.4, side, 1.15)
    for px in (-29, 29, 46, -46):
        X.pine(B, px, -6.6, 1.05, side, r, lights=True)
    for px in range(-58, 60, 2):                                # swags of bulbs over the street
        k = (px + 58) / 14.0
        B.box((px, -5.6, 10.8 - 1.5 * abs(math.sin(k * math.pi))), (.34, .34, .42), P["bulbs"][(px // 2) % 4])
    L = X.Loc(0, 0, 0)
    for px in (-24.5, 24.5):
        X.banner(B, L, px, -9.6, 9.5, 3.6, 8.5, side)
    B.build()
    main = "poster_krampus.png" if side == "santa" else "poster_santa.png"
    other = "poster_krampus2.png" if side == "santa" else "poster_santa2.png"
    for i, px in enumerate((-11.2, -5.6, 0, 5.6, 11.2)):
        X.picture("poster", main if i % 2 == 0 else other, (px, -7.38, 3.95), 3.9, 5.5, 0)
    for px in (-21, 21):
        S.point((px, -2.5, 8.5), "#ffc27a" if side == "santa" else "#b070ff", 1500, .8)
    S.point((0, -2.0, 9.5), "#ffd9a0" if side == "santa" else "#b98bff", 900, 1.0)
