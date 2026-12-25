"""Building kit for the two Christmas kingdoms (setlib/xmas_*.py): Santa's red-and-gold town, Krampus' dark-purple
one, the wall between them. Everything goes into sets.Batch meshes, so a whole town is a handful of objects."""
import math
import os
import random

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

ART = os.path.join(S.ROOT, "assets", "xmas")
_C = {}


def m(name, color, rough=0.7, emit=0.0):
    k = (name, color)
    if k not in _C:
        _C[k] = emit_mat(name, color, emit) if emit else mat(name, color, rough)
    return _C[k]


def pal(side):
    if side == "santa":
        return dict(walls=[m("s_w%d" % i, c, .75) for i, c in enumerate(("#b4232c", "#c8452f", "#8f1d28", "#e8d3b0", "#a83a2a"))],
                    trim=m("s_trim", "#fff0d6", .6), gold=m("s_gold", "#f2b632", .3), roof=m("s_roof", "#6d1a22", .7),
                    wood=m("s_wood", "#6a3f26", .7), win=m("s_win", "#ffc261", emit=2.6), stone=m("s_stone", "#d8b98c", .8),
                    leaf=m("s_leaf", "#23663f", .8), lamp=m("s_lamp", "#ffd58a", emit=5.0), snow=m("s_snowcap", "#fbf6f4", .55),
                    bulbs=[m("s_b%d" % i, c, emit=3.0) for i, c in enumerate(("#ff4a4a", "#ffd34d", "#4ade80", "#6ec6ff"))])
    return dict(walls=[m("k_w%d" % i, c, .85) for i, c in enumerate(("#3b2b58", "#2d2145", "#4b3669", "#352a4c", "#28203a"))],
                trim=m("k_trim", "#6d52a8", .6), gold=m("k_silver", "#8f86b4", .35), roof=m("k_roof", "#1c1430", .7),
                wood=m("k_wood", "#2a1f2e", .8), win=m("k_win", "#a653ff", emit=2.6), stone=m("k_stone", "#40365a", .85),
                leaf=m("k_leaf", "#2b3a5c", .85), lamp=m("k_lamp", "#c07bff", emit=5.0), snow=m("k_snowcap", "#cdc6ee", .6),
                bulbs=[m("k_b%d" % i, c, emit=3.0) for i, c in enumerate(("#a855ff", "#6d7bff", "#e06bff", "#58d0ff"))])


class Loc:
    """Local frame: L(dx, dy) -> world, with yaw."""
    def __init__(self, x, y, yaw):
        self.x, self.y, self.yaw = x, y, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def __call__(self, dx, dy, z=0.0):
        return (self.x + dx * self.c - dy * self.s, self.y + dx * self.s + dy * self.c, z)


def prism(B, L, z, sx, sy, h, material, dx=0.0, dy=0.0):
    """Gable roof: ridge along local x."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for (x, y, zz) in ((-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0), (-sx / 2, 0, h), (sx / 2, 0, h)):
        vs.append(L(dx + x, dy + y, z + zz))
    for f in ((0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)):
        fs.append(tuple(o + i for i in f))


def santa_house(B, x, y, yaw, s, rng, detail=True):
    P, L = pal("santa"), Loc(x, y, yaw)
    w, d, h = rng.uniform(9, 13) * s, rng.uniform(8, 10) * s, rng.uniform(6.5, 11) * s
    wall = rng.choice(P["walls"])
    B.box(L(0, 0, h / 2), (w, d, h), wall, yaw)
    B.box(L(0, 0, .5 * s), (w + .5, d + .5, 1.0 * s), P["stone"], yaw)
    rh = d * rng.uniform(.62, .85)
    prism(B, L, h, w + 1.4 * s, d + 1.8 * s, rh, P["roof"])
    prism(B, L, h + .55 * s, w + 1.7 * s, d + 1.9 * s, rh + .25 * s, P["snow"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(L(sx * w / 2, sy * d / 2, h / 2), (.6 * s, .6 * s, h), P["trim"], yaw)
    cx = rng.choice((-1, 1)) * w * .28
    B.box(L(cx, -d * .18, h + rh * .8), (1.5 * s, 1.5 * s, 3.6 * s), P["stone"], yaw)
    B.box(L(cx, -d * .18, h + rh * .8 + 1.95 * s), (1.9 * s, 1.9 * s, .5 * s), P["snow"], yaw)
    for lv in range(1 if h < 8.5 * s else 2):
        z = (3.4 + lv * 4.2) * s
        for face in (1, -1):
            for wx in (-.3, .3):
                if lv == 0 and face == 1 and wx > 0:
                    continue
                B.box(L(wx * w, face * (d / 2 + .05), z), (2.3 * s, .3, 2.5 * s), P["trim"], yaw)
                B.box(L(wx * w, face * (d / 2 + .16), z), (1.7 * s, .2, 1.9 * s), P["win"], yaw)
                if detail:
                    B.box(L(wx * w, face * (d / 2 + .3), z), (.18 * s, .1, 1.9 * s), P["trim"], yaw)
                    B.box(L(wx * w, face * (d / 2 + .3), z - 1.45 * s), (2.7 * s, .7, .35 * s), P["snow"], yaw)
        for face in (1, -1):
            B.box(L(face * (w / 2 + .1), 0, z), (.2, 1.8 * s, 1.9 * s), P["win"], yaw)
    B.box(L(.3 * w, d / 2 + .1, 2.3 * s), (2.7 * s, .35, 4.7 * s), P["trim"], yaw)
    B.box(L(.3 * w, d / 2 + .25, 2.2 * s), (2.1 * s, .2, 4.3 * s), P["wood"], yaw)
    if detail:
        n = int(w / (.85 * s))
        for k in range(n + 1):                              # coloured bulbs under the eaves
            u = k / n - .5
            B.box(L(u * w * 1.08, d / 2 + .75 * s, h - (.28 + .32 * abs(math.sin(k * 1.05))) * s), (.3 * s, .3 * s, .36 * s), P["bulbs"][k % 4], yaw)
        B.cone(L(.3 * w, d / 2 + .42, 5.5 * s), .0, .0, .01, P["leaf"], 6)


def krampus_house(B, x, y, yaw, s, rng, detail=True):
    P, L = pal("krampus"), Loc(x, y, yaw)
    w, d, h = rng.uniform(7, 10) * s, rng.uniform(7, 9) * s, rng.uniform(9, 16) * s
    wall = rng.choice(P["walls"])
    B.box(L(0, 0, h / 2), (w, d, h), wall, yaw)
    B.box(L(0, 0, .8 * s), (w + .8, d + .8, 1.6 * s), P["stone"], yaw)
    B.box(L(0, 0, h - .3 * s), (w + 1.0, d + 1.0, .7 * s), P["trim"], yaw)
    rot = math.radians(yaw + 45)
    rh = rng.uniform(9, 15) * s
    B.cone(L(0, 0, h), max(w, d) * .78, 0, rh, P["roof"], 4, rot)
    B.cone(L(0, 0, h + rh * .42), max(w, d) * .78 * .60, 0, rh * .62, P["snow"], 4, rot)
    B.cone(L(0, 0, h + rh), .18 * s, .02, 2.6 * s, P["gold"], 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(L(sx * w / 2, sy * d / 2, h / 2 + .6 * s), (1.0 * s, 1.0 * s, h + 1.2 * s), P["stone"], yaw)
            B.cone(L(sx * w / 2, sy * d / 2, h + 1.2 * s), .72 * s, 0, 2.8 * s, P["roof"], 4, rot)
    for lv in range(2 if h < 12.5 * s else 3):
        z = (4.0 + lv * 4.4) * s
        for face in (1, -1):
            for wx in ((-.24, .24) if lv else (-.27,)):
                B.box(L(wx * w, face * (d / 2 + .08), z), (1.3 * s, .22, 2.6 * s), P["win"], yaw)
                B.cone(L(wx * w, face * (d / 2 + .02), z + 1.3 * s), .92 * s, 0, 1.3 * s, P["win"], 4, rot)
            B.box(L(face * (w / 2 + .1), 0, z), (.22, 1.3 * s, 2.6 * s), P["win"], yaw)
    B.box(L(.24 * w, d / 2 + .15, 2.5 * s), (2.5 * s, .4, 5.0 * s), P["trim"], yaw)
    B.box(L(.24 * w, d / 2 + .3, 2.4 * s), (1.9 * s, .3, 4.6 * s), P["wood"], yaw)


def pine(B, x, y, s, side, rng, lights=False):
    P = pal(side)
    B.cone((x, y, 0), .5 * s, .4 * s, 2 * s, P["wood"], 6)
    r0 = rng.uniform(0, 6)
    for i, (r, z0, h) in enumerate(((3.2, 1.5, 4.4), (2.5, 3.9, 4.0), (1.7, 6.2, 3.8))):
        B.cone((x, y, z0 * s), r * s, 0, h * s, P["leaf"], 8, r0 + i * .4)
        B.cone((x, y, (z0 + h * .42) * s), r * .60 * s, 0, h * .62 * s, P["snow"], 8, r0 + i * .4)
        if lights:
            for k in range(7):
                a = r0 + k * .9 + i
                B.box((x + math.cos(a) * r * .86 * s, y + math.sin(a) * r * .86 * s, (z0 + .45) * s), (.28 * s,) * 3, P["bulbs"][k % 4], 45)


def lamp(B, x, y, side, s=1.0):
    P = pal(side)
    if side == "santa":
        r, w = m("cane_r", "#d61f2c", .4), m("cane_w", "#fff7ee", .4)
        for k in range(12):
            B.cone((x, y, k * .6 * s), .22 * s, .22 * s, .6 * s, r if k % 2 else w, 10)
        B.box((x, y, 7.3 * s), (.9 * s, .9 * s, .25 * s), P["gold"])
        B.box((x, y, 7.95 * s), (.7 * s, .7 * s, 1.05 * s), P["lamp"])
        B.cone((x, y, 8.5 * s), .75 * s, 0, .8 * s, P["gold"], 4, math.radians(45))
        B.cone((x, y, 8.75 * s), .5 * s, 0, .6 * s, P["snow"], 4, math.radians(45))
    else:
        B.cone((x, y, 0), .5 * s, .16 * s, 1.2 * s, P["roof"], 6)
        B.cone((x, y, 1.0 * s), .16 * s, .13 * s, 6.4 * s, P["roof"], 6)
        for a in (-1, 1):
            B.cone((x + a * .5 * s, y, 6.6 * s), .14 * s, 0, 2.2 * s, P["gold"], 5)
        B.cone((x, y, 7.0 * s), .10 * s, .48 * s, .9 * s, P["lamp"], 6)
        B.cone((x, y, 7.9 * s), .48 * s, 0, 1.5 * s, P["lamp"], 6)


def banner(B, L, dx, dy, z, w, h, side, facing=1):
    """Hanging cloth with the kingdom's sign (gold star / silver horns)."""
    P = pal(side)
    cloth = m("ban_s", "#c01826", .8) if side == "santa" else m("ban_k", "#46207c", .8)
    B.box(L(dx, dy, z), (w, .16, h), cloth, L.yaw)
    B.box(L(dx, dy, z + h / 2), (w + .5, .3, .3), P["gold"], L.yaw)
    B.box(L(dx, dy, z - h / 2), (w, .2, .35), P["gold"], L.yaw)
    f = facing * .14
    if side == "santa":
        for k in range(2):
            B.box(L(dx, dy + f, z + h * .08), (w * .42, .08, w * .42), P["gold"], L.yaw)
        B.box(L(dx, dy + f, z + h * .08), (w * .16, .1, w * .78), P["gold"], L.yaw)
        B.box(L(dx, dy + f, z + h * .08), (w * .78, .1, w * .16), P["gold"], L.yaw)
    else:
        for sx in (-1, 1):
            for k in range(5):
                a = k / 4
                B.box(L(dx + sx * w * (.12 + .22 * math.sin(a * 2.4)), dy + f, z + h * .02 + a * h * .22), (w * .16 * (1 - .5 * a), .1, h * .08), P["gold"], L.yaw)
        B.box(L(dx, dy + f, z - h * .06), (w * .34, .1, h * .14), P["gold"], L.yaw)


def flagpole(B, x, y, side, h=13.0):
    P = pal(side)
    B.cone((x, y, 0), .16, .12, h, P["gold"], 6)
    d = 1 if side == "santa" else -1
    cloth = m("ban_s", "#c01826", .8) if side == "santa" else m("ban_k", "#46207c", .8)
    for k in range(6):                                      # waving in steps, blocky like the rest
        B.box((x + d * (.5 + k * .8), y + .25 * math.sin(k * 1.1), h - 1.9 + .08 * k), (.82, .12, 3.4 - .15 * k), cloth, 12 * math.cos(k * 1.1))
    B.box((x + d * 2.1, y + .2, h - 1.8), (1.0, .5, 1.0), P["gold"], 0)


def santa_castle(B, x, y, yaw, s):
    P, L = pal("santa"), Loc(x, y, yaw)
    red, cream = P["walls"][0], P["walls"][3]
    B.box(L(0, 0, 13 * s), (44 * s, 26 * s, 26 * s), red, yaw)
    B.box(L(0, 0, 26.5 * s), (47 * s, 29 * s, 1.6 * s), P["gold"], yaw)
    for k in range(-5, 6):
        B.box(L(k * 4.2 * s, 13.6 * s, 28.2 * s), (2.2 * s, 1.4 * s, 2.6 * s), cream, yaw)
    B.box(L(0, 0, 38 * s), (24 * s, 18 * s, 24 * s), cream, yaw)
    B.box(L(0, 0, 50.4 * s), (26 * s, 20 * s, 1.4 * s), P["gold"], yaw)
    prism(B, L, 51 * s, 27 * s, 21 * s, 13 * s, P["roof"]); prism(B, L, 52 * s, 27.6 * s, 21 * s, 13.4 * s, P["snow"])
    for (dx, dy, r, h) in ((-23, 13, 5.5, 40), (23, 13, 5.5, 40), (-23, -13, 5.5, 46), (23, -13, 5.5, 46), (0, 9, 4.6, 70)):
        for k in range(int(h / 5)):
            B.cone(L(dx * s, dy * s, k * 5 * s), r * s, r * s, 5 * s, red if k % 2 else cream, 14)
        t = int(h / 5) * 5
        B.cone(L(dx * s, dy * s, t * s), r * 1.25 * s, r * 1.25 * s, 1.2 * s, P["gold"], 14)
        B.cone(L(dx * s, dy * s, (t + 1.2) * s), r * 1.05 * s, r * 1.2 * s, 3 * s, P["gold"], 14)
        B.cone(L(dx * s, dy * s, (t + 4.2) * s), r * 1.2 * s, 0, 11 * s, P["gold"], 14)
        B.cone(L(dx * s, dy * s, (t + 9.0) * s), r * .70 * s, 0, 6.6 * s, P["snow"], 14)
        for q in range(3):
            for a in range(6):
                an = math.radians(yaw + a * 60)
                c = L(dx * s, dy * s)
                B.box((c[0] + math.cos(an) * r * s, c[1] + math.sin(an) * r * s, (10 + q * 12) * s), (1.6 * s, 1.6 * s, 3.4 * s), P["win"], yaw + a * 60)
    B.box(L(0, 13.2 * s, 6.5 * s), (10 * s, .8 * s, 13 * s), P["gold"], yaw)
    B.box(L(0, 13.5 * s, 6 * s), (8 * s, .8 * s, 12 * s), P["wood"], yaw)
    for wx in (-17, -11, 11, 17):
        for z in (9, 18):
            B.box(L(wx * s, 13.1 * s, z * s), (2.8 * s, .5 * s, 5 * s), P["win"], yaw)
    for wx in (-7, 7):
        B.box(L(wx * s, 9.2 * s, 39 * s), (3 * s, .5 * s, 8 * s), P["win"], yaw)
        banner(B, L, wx * 2 * s, 13.6 * s, 14 * s, 3.4 * s, 13 * s, "santa")


def krampus_castle(B, x, y, yaw, s):
    P, L = pal("krampus"), Loc(x, y, yaw)
    a45 = math.radians(yaw + 45)
    B.cone(L(0, 0, 0), 34 * s, 28 * s, 24 * s, P["walls"][1], 8, a45)
    B.cone(L(0, 0, 24 * s), 20 * s, 16 * s, 26 * s, P["walls"][0], 8, a45)
    B.cone(L(0, 0, 24 * s), 29.5 * s, 29.5 * s, 1.6 * s, P["trim"], 8, a45)
    B.cone(L(0, 0, 50 * s), 17.5 * s, 17.5 * s, 1.4 * s, P["trim"], 8, a45)
    B.cone(L(0, 0, 51.4 * s), 15 * s, 0, 34 * s, P["roof"], 8, a45)
    B.cone(L(0, 0, 66 * s), 8.7 * s, 0, 20 * s, P["snow"], 8, a45)
    for k in range(6):
        an = math.radians(yaw + k * 60 + 30)
        px, py = L.x + math.cos(an) * 30 * s, L.y + math.sin(an) * 30 * s
        h = (34 + 12 * (k % 2)) * s
        B.cone((px, py, 0), 6 * s, 5 * s, h, P["walls"][k % 3], 6, an)
        B.cone((px, py, h), 7 * s, 0, 20 * s, P["roof"], 6, an)
        B.cone((px, py, h + 9 * s), 3.9 * s, 0, 11.6 * s, P["snow"], 6, an)
        for z in (12, 22, 32):
            for w_ in range(3):
                b = an + (w_ - 1) * .9
                B.box((px + math.cos(b) * 5.2 * s, py + math.sin(b) * 5.2 * s, z * s), (1.4 * s, 1.4 * s, 4 * s), P["win"], math.degrees(b))
    for sx in (-1, 1):                                       # the great horns over the gate
        for k in range(12):
            u = k / 11
            B.cone(L(sx * (12 + 15 * math.sin(u * 2.3)) * s, 17 * s, (46 + 36 * u) * s), 3.2 * (1 - .85 * u) * s, 3.2 * (1 - .85 * (u + .09)) * s, 3.9 * s, P["stone"], 7)
    B.cone(L(0, 15.2 * s, 32 * s), 5 * s, 5 * s, 3 * s, P["win"], 12)
    B.box(L(0, 26.5 * s, 8 * s), (13 * s, 5 * s, 16 * s), P["stone"], yaw)
    B.box(L(0, 29.2 * s, 7 * s), (9 * s, .6 * s, 13 * s), P["win"], yaw)
    for k in range(-2, 3):
        B.box(L(k * 1.9 * s, 29.7 * s, 7 * s), (.5 * s, .5 * s, 13 * s), P["roof"], yaw)


def ground(warm_x=None):
    """Snow everywhere; warm-tinted on Santa's side, violet on Krampus' (split at x = warm_x, soft over 20 studs)."""
    sn = _noise_mat("snow", "#e6ecfb", "#ffffff", scale=9.0, rough=.6, bump=.35, detail=6)
    ob = plane("snow", -1400, -1400, 1400, 1400, 0.0, sn)
    if warm_x is None:
        return ob
    nt = sn.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = warm_x - 14, warm_x + 14
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[0], mr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = S.hexcol("#cfc3f2"); mx.inputs[7].default_value = S.hexcol("#fff0e4")
    ml = nt.nodes.new("ShaderNodeMix"); ml.data_type = "RGBA"; ml.blend_type = "MULTIPLY"; ml.inputs[0].default_value = 1
    nt.links.new(src, ml.inputs[6]); nt.links.new(mx.outputs[2], ml.inputs[7]); nt.links.new(ml.outputs[2], b.inputs["Base Color"])
    return ob


def mountains(rng, r0=620, n=34):
    B = Batch("mountains")
    rock, cap = m("mt_rock", "#4a4a78", .9), m("mt_cap", "#dfe3fa", .7)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-.08, .08)
        r, R, h = r0 + rng.uniform(0, 160), rng.uniform(90, 150), rng.uniform(90, 210)
        rot = rng.uniform(0, 6)
        B.cone((math.cos(a) * r, math.sin(a) * r, -5), R, 0, h, rock, 7, rot)
        B.cone((math.cos(a) * r, math.sin(a) * r, h * .52), R * .47, 0, h * .47, cap, 7, rot)
    B.build(shadows=False)


WALL_SEGS = []      # [(objects, centre x, centre y)] so the film can bring the wall down piece by piece


def wall_segment(cx, cy, L_, H, T, axis, rng, torches=True, santa_dir=1):
    """One piece of the great wall. axis "y": runs along y (Santa's side = +x). axis "x": runs along x (Santa = +y)."""
    B = Batch("wallseg")
    st = [m("wl%d" % i, c, .85) for i, c in enumerate(("#5d6079", "#6b6e88", "#4f526b", "#747790"))]
    snow, iron = m("wl_snow", "#eef1ff", .6), m("wl_iron", "#26242f", .5)
    def bx(u, v, z, su, sv, sz, mt):                          # u along the wall, v across it
        if axis == "y":
            B.box((cx + v, cy + u, z), (sv, su, sz), mt)
        else:
            B.box((cx + u, cy + v, z), (su, sv, sz), mt)
    bx(0, 0, H / 2, L_, T, H, st[0])
    rows = int(H / 4)
    for side in (-1, 1):
        for r in range(rows):
            n = int(L_ / 5.4)
            for k in range(n):
                if rng.random() < .30:
                    continue
                u = -L_ / 2 + (k + .5) * L_ / n + (1.2 if r % 2 else -1.2)
                if abs(u) > L_ / 2 - 2.0:
                    continue
                bx(u, side * T / 2, r * 4 + 2, L_ / n - .5, rng.uniform(.3, .9), 3.4, rng.choice(st[1:]))
    bx(-L_ / 2 + 1.2, 0, H / 2 + 1.4, 2.4, T + 2.0, H + 2.8, st[2])   # buttress tower
    bx(-L_ / 2 + 1.2, 0, H + 3.1, 3.2, T + 2.8, .8, snow)
    for k in range(int(L_ / 4)):                              # battlements with snow
        u = -L_ / 2 + 4.2 + k * 4
        if u < L_ / 2 - 1:
            for side in (-1, 1):
                bx(u, side * (T / 2 - .6), H + 1.1, 2.0, 1.2, 2.2, st[1])
                bx(u, side * (T / 2 - .6), H + 2.35, 2.2, 1.4, .4, snow)
    bx(0, 0, H + .25, L_, T - 1.6, .5, snow)
    for k in range(int(L_ / 5)):
        u = -L_ / 2 + 3 + k * 5
        for side in (-1, 1):
            bx(u, side * (T / 2 + .5), .5, 5.4, 2.0, 1.2 + rng.uniform(0, .8), snow)
    if torches:
        for side, kind in ((santa_dir, "santa"), (-santa_dir, "krampus")):
            P = pal(kind)
            bx(2, side * (T / 2 + .9), 12, .5, 1.6, .5, iron)
            bx(2, side * (T / 2 + 1.7), 12.9, .9, .9, 1.5, P["lamp"])
            cl = m("ban_s", "#c01826", .8) if kind == "santa" else m("ban_k", "#46207c", .8)
            if rng.random() < .8:
                bx(-2.6, side * (T / 2 + .75), 20, 4.0, .25, 13, cl)
                bx(-2.6, side * (T / 2 + .9), 20.5, 1.8, .2, 1.8, P["gold"]); bx(-2.6, side * (T / 2 + .95), 20.5, .7, .2, 3.2, P["gold"])
                bx(-2.6, side * (T / 2 + .95), 26.6, 4.6, .4, .4, P["gold"])
    obs = B.build()
    WALL_SEGS.append((obs, cx, cy))
    return obs


def picture(name, img, loc, w, h, yaw=0.0, glow=0.0):
    """A picture on a thin board facing local +y (posters, storybook pages). img: file in assets/xmas."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(1, 0, 3, 2)])
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:                                      # seen from +y, +x is on the left: mirror u
        v = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = (.5 - v.x / w, .5 + v.z / h)
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(ART, img), check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .9
    if glow:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    me.materials.append(mt)
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(yaw))
    return ob


def big_tree(x, y, s, lit=True):
    """The giant Christmas tree: stacked boughs, garlands of lights, baubles, a glowing star."""
    B = Batch("bigtree")
    rng = random.Random(5)
    leaf, leaf2, sn = m("bt_leaf", "#1f6a3c", .8), m("bt_leaf2", "#2a7d49", .8), m("bt_snow", "#f4f7ff", .6)
    gold, red, blue, vio = m("bt_gold", "#ffc83a", .25), m("bt_red", "#d81f35", .3), m("bt_blue", "#5fb4ff", .3), m("bt_vio", "#9a4dff", .3)
    bulbs = [m("bt_l%d" % i, c, emit=5.0) for i, c in enumerate(("#ffd76a", "#ff6a5a", "#b06bff", "#6fe0ff", "#fff0c0"))]
    B.cone((x, y, 0), 2.4 * s, 1.8 * s, 7 * s, m("bt_trunk", "#5a3822", .8), 10)
    n = 9
    for i in range(n):
        u = i / (n - 1)
        r, z, h = (15.5 * (1 - u) ** .9 + 2.2) * s, (4.5 + 34 * u) * s, 8.2 * s * (1 - .25 * u)
        B.cone((x, y, z), r, r * .28, h, leaf if i % 2 else leaf2, 14, i * .3)
        for k in range(14):                                  # drooping bough tips, some with snow
            a = i * .3 + 2 * math.pi * k / 14
            px, py = x + math.cos(a) * r * .97, y + math.sin(a) * r * .97
            B.box((px, py, z + .1 * s), (2.4 * s * (1 - .5 * u), 2.4 * s * (1 - .5 * u), 1.2 * s), leaf2 if k % 2 else leaf, math.degrees(a))
            B.box((px, py, z + .8 * s), (1.9 * s * (1 - .5 * u), 1.9 * s * (1 - .5 * u), .35 * s), sn, math.degrees(a))
        nb = max(6, int(26 * (1 - u) + 5))
        for k in range(nb):
            a = 2 * math.pi * k / nb + i
            q = r * .80
            B.cone((x + math.cos(a) * q, y + math.sin(a) * q, z + (1.55 + .5 * math.sin(k * 1.3)) * s), .30 * s, .30 * s, .5 * s, bulbs[k % 5], 6)
            if k % 3 == 0:
                rr = r * .66
                c = (x + math.cos(a + .1) * rr, y + math.sin(a + .1) * rr, z + 3.0 * s)
                mt = rng.choice((gold, red, blue, vio))
                B.cone(c, .3 * s, .85 * s, .5 * s, mt, 10); B.cone((c[0], c[1], c[2] + .5 * s), .85 * s, .85 * s, .5 * s, mt, 10); B.cone((c[0], c[1], c[2] + s), .85 * s, .3 * s, .5 * s, mt, 10)
    B.build()
    top = (x, y, 47.5 * s)
    st = m("bt_star", "#ffdf70", emit=7.0)
    for k in range(3):
        o = S.box("bt_star", top, (6.0 * s if k == 0 else 4.6 * s, .9 * s, 1.1 * s), st, bevel=0)
        o.rotation_euler = (0, math.radians(k * 60 + 30), 0)
    if lit:
        for (dx, dz, c, e) in ((9, 8, "#ffcf80", 5200), (-9, 8, "#c58bff", 4200), (0, 30, "#ffd890", 9000)):
            S.point((x + dx * s, y + 16 * s, dz * s), c, e * s, 2.5)
    return top


def town(side, rng, x0, x1, y0, y1, step=25.0, s=1.0, keep=None, detail_y=-60):
    """Rows of houses, pines and lamps between x0..x1, y0..y1. keep(x, y) -> True leaves the spot free."""
    B = Batch("town_" + side)
    fn = santa_house if side == "santa" else krampus_house
    y = y0
    while y < y1:
        x = x0 + rng.uniform(0, step * .4)
        while x < x1:
            px, py = x + rng.uniform(-3, 3), y + rng.uniform(-3, 3)
            if not (keep and keep(px, py)):
                yaw = rng.choice((0, 0, 90, -90, 180)) + rng.uniform(-7, 7)
                fn(B, px, py, yaw, s * rng.uniform(.9, 1.3), rng, detail=py > detail_y)
                if rng.random() < .55:
                    pine(B, px + step * .5, py + rng.uniform(-6, 6), rng.uniform(1.0, 1.8), side, rng, lights=rng.random() < .3)
                if rng.random() < .5:
                    lamp(B, px + step * .45, py + step * .4, side, 1.0)
            x += step
        y += step
    B.build()
