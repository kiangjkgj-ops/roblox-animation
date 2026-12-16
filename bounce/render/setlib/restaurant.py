"""restaurant: Noah's community restaurant, free meals for anyone in need (saved set; metadata in restaurant.json).

The cafeteria room (serving counter front at y = -5, top z 3.4: "on": "counter"; tables on both sides) dressed as a
restaurant: a big NOAH'S KITCHEN sign over the kitchen, a FREE MEALS FOR EVERYONE banner, warm lights. Look: hall.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat


def build(rng, lk):
    K.cafeteria(rng, lk)
    Y0 = -16.0
    B = Batch("rs_signs")
    B.box((4.0, Y0 + 0.75, 10.2), (16.4, 0.3, 3.8), mat("rs_signbg", "#7a1f2b", 0.5))       # covers the school menu
    B.box((-21.0, Y0 + 0.4, 9.0), (15.0, 0.3, 2.6), mat("rs_banner", "#ffd23f", 0.6))
    B.box((24.0, Y0 + 0.4, 9.0), (12.0, 0.3, 2.6), mat("rs_banner2", "#22b3a4", 0.6))
    for x in (-12.0, 0.0, 12.0):                                                          # warm pendant lamps
        B.box((x, 2.0, 11.6), (0.06, 0.06, 2.8), mat("rs_cord", "#222222", 0.5))
        B.cone((x, 2.0, 9.6), 1.3, 0.4, 1.0, mat("rs_shade", "#ff9a3c", 0.5), sides=14)
    B.build()
    K.text("NOAH'S KITCHEN", (4.0, Y0 + 0.95, 10.9), 1.35, "#ffe8a3", emit=1.2)
    K.text("EVERYONE DESERVES TO EAT", (4.0, Y0 + 0.95, 9.2), 0.7, "#ffffff", emit=0.8)
    K.text("FREE MEALS FOR EVERYONE", (-21.0, Y0 + 0.6, 9.0), 1.0, "#7a1f2b")
    K.text("PAY IT FORWARD", (24.0, Y0 + 0.6, 9.0), 1.0, "#ffffff")
    for x in (-12.0, 0.0, 12.0):
        S.point((x, 2.0, 9.0), "#ffcf8a", 220.0, 0.5)
