"""New places for My Two Fiancees Want Me Dead. Camera convention: people with yaw 0 face +y, the camera looks toward -y, so +x is screen LEFT."""
from sets import *
import sets as S1
INKED = []
def sky(top, bot, y=-150, k=1.4, z=(-30, 330), span=900): return backdrop(top, bot, y=y, k=k, z=z, span=span)
def skyline(mood, y0=-60, n=26, seed=1, spread=150, h=(18, 52), k=None, z=-6):
    """rows of towers with lit windows: one textured block each"""
    r = rnd(seed); ms = [img("bld_%s%d.png" % (mood, i), .8, em=k or dict(night=1.5, dusk=.75, day=.5)[mood]) for i in range(4)]; M = Mesh()
    for i in range(n):
        d = i % 3; w = r.uniform(7, 13); hh = r.uniform(*h) * (1 + .25 * d); x = -spread / 2 + spread * (i + r.random() * .7) / n; y = y0 - d * 16; m = ms[r.randrange(4)]
        M.add(m, [(x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y, z + hh), (x + w / 2, y, z + hh)], [(0, 1, 2, 3)]); [M.add(m, [(x + q * w / 2, y - 6, z), (x + q * w / 2, y, z), (x + q * w / 2, y, z + hh), (x + q * w / 2, y - 6, z + hh)], [(0, 1, 2, 3)]) for q in (-1, 1)]
    for o in M.build("city", None, 0, smooth=False): o.visible_shadow = o.visible_diffuse = False
def car(loc, rot=0, col="#101018", lights=True):
    e = empty("car", None, loc, (0, 0, rot)); M = Mesh(); c = mat(col, .16, .05, coat=1); g = mat("#1c2838", .06, .1, coat=1); ch = mat("#c8ccd6", .2, .05, metal=.9); t = mat("#0c0c10", .8)
    M.box(c, (0, 0, 1.55), (4.2, 11, 1.5)); M.box(c, (0, 4.2, 2.1), (3.9, 2.9, .5)); M.box(c, (0, -.7, 3.35), (3.5, 5.0, .22)); M.poly(g, [(-3.3, 2.3), (2.4, 2.3), (1.5, 3.3), (-2.8, 3.3)], -1.78, 1.78, "yz")
    for q in (-1, 1): [M.box(c, (q * 1.76, y, 2.8), (.12, .22, 1.1)) for y in (-3, -.4, 1.75)]; M.box(ch, (q * 2.12, 0, 1.5), (.06, 10.4, .1)); [M.cyl(t, (q * 1.7, y, .95), (q * 2.2, y, .95), .95, n=20) for y in (-3.4, 3.4)]; [M.cyl(ch, (q * 2.2, y, .95), (q * 2.24, y, .95), .55, n=14) for y in (-3.4, 3.4)]
    M.box(ch, (0, 5.52, 1.55), (1.7, .1, .75)); hl = emit("#fff0c8", 7 if lights else .8); [M.box(hl, (q * 1.45, 5.53, 1.75), (.8, .08, .36)) for q in (-1, 1)]; [M.box(emit("#ff2a22", 4 if lights else .7), (q * 1.45, -5.53, 1.85), (1.0, .08, .3)) for q in (-1, 1)]
    for o in M.build("car", e, .1, 2): ink(o, .03)
    return e
def lamp_post(M, x, y, h=9, warm=6): M.cyl(mat("#22242e", .5, metal=.5), (x, y, 0), (x, y, h), .14, .1); M.cyl(mat("#22242e", .5), (x, y, 0), (x, y, .8), .32, .2); M.cyl(mat("#22242e", .5), (x, y, h + .75), (x, y, h + 1.0), .62, .1); M.ball(emit("#ffd490", warm), (x, y, h + .38), .42, 12)
def pointed(M, m, x, y, z, w, h, d=.2, n=8):
    """a round-topped window or door panel in the x/z plane"""
    M.poly(m, [(x - w / 2, z), (x + w / 2, z)] + [(x + w / 2 * math.cos(math.pi * k / n), z + h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)], y, y + d)
def column(M, m, x, y, h, r=.6, z=0): M.box(m, (x, y, z + .25), (r * 3, r * 3, .5)); M.cyl(m, (x, y, z + .5), (x, y, z + h - .5), r, r * .88, 18); M.cyl(m, (x, y, z + h - .75), (x, y, z + h - .4), r * .9, r * 1.35, 18); M.box(m, (x, y, z + h - .2), (r * 3.1, r * 3.1, .4))
def chandelier(M, x, y, z, s=1.0, n=10, k=9):
    g = mat("#d9a94e", .25, .05, metal=.9); M.cyl(g, (x, y, z), (x, y, z + 6), .06); 
    for r_, dz, m in ((2.2 * s, 0, n), (1.3 * s, .9 * s, n - 3)):
        for i in range(24): a, b = i * math.pi / 12, (i + 1) * math.pi / 12; M.cyl(g, (x + r_ * math.cos(a), y + r_ * math.sin(a), z + dz), (x + r_ * math.cos(b), y + r_ * math.sin(b), z + dz), .07, n=6)
        for i in range(m): a = i * 2 * math.pi / m; p = (x + r_ * math.cos(a), y + r_ * math.sin(a)); M.cyl(mat("#fff6e0", .5), p + (z + dz,), p + (z + dz + .5 * s,), .1 * s, n=8); M.ball(emit("#ffdc96", k), p + (z + dz + .68 * s,), .15 * s, 8, (1, 1, 1.5)); M.cyl(g, (x, y, z + dz + .5), p + (z + dz,), .04, n=5)
# ================================================================ STREET (sunset or night)
def street(mood="night", cars=()):
    """walk along y on the pavement x = 0; shops on -x side... the wall face is x = -3.4 (screen right when looking at -y); the road is +x"""
    nt = mood == "night"; r = rnd(12); M = Mesh(); pv = [mat(c, .55 if nt else .85, .12, 2, coat=.35 if nt else 0) for c in (("#4a4c64", "#54566e", "#444660") if nt else ("#c4a48c", "#b89680", "#d0b098"))]; rd = mat("#22232e" if nt else "#6a5c60", .3 if nt else .8, .15, 1, coat=.6 if nt else 0); wh = mat("#c8c4d0" if nt else "#f0e0c8", .7)
    M.box(rd, (11, 0, -.3), (15, 150, .4)); [M.box(wh, (11, y, -.09), (.3, 3, .02)) for y in range(-70, 70, 7)]
    for i in range(3):
        for j in range(-34, 24): M.box(pv[(i * 7 + j * 3) % 3], (-2.2 + i * 2.2, j * 2.0, -.1), (2.14, 1.94, .2))
    M.box(wh, (3.5, 0, -.08), (.35, 150, .28)); wins = emit("#ffc873", 2.4 if nt else 1.0); dark = mat("#26304a" if nt else "#8a9ab4", .1, .1, coat=1); br = [mat(c, .85, .25, 1.4) for c in (("#5a3440", "#3c4460", "#5c4a44", "#44344e") if nt else ("#c87a5c", "#d8b088", "#b88a90", "#c89a70"))]; aw = ["#9a3040", "#2f6a78", "#b8842c", "#5c3f7a"]
    for k in range(10):
        y = 30 - k * 9.6; b = br[k % 4]; h = r.uniform(15, 25); M.box(b, (-7.6, y, h / 2), (8, 9.5, h)); M.box(wh, (-3.55, y, 5.6), (.3, 9.4, .35)); M.box(wh, (-3.55, y, h), (.7, 9.7, .5))
        M.box(wins if k % 3 != 1 else dark, (-3.52, y + .9, 2.9), (.1, 5.4, 3.4)); [M.box(mat("#1c1a22", .5), (-3.46, y + .9 + a, 2.9), (.14, .16, 3.5)) for a in (-2.7, 0, 2.7)]; M.box(mat("#3a2420", .5), (-3.5, y - 3.2, 2.2), (.14, 1.9, 4.4)); M.box(wins, (-3.42, y - 3.2, 3.1), (.06, 1.2, 1.6))
        for s_ in range(6): M.box(mat(aw[k % 4] if s_ % 2 else "#efe4d0", .8), (-2.7, y + .9 - 2.6 + s_ * 1.04, 5.0), (1.8, 1.04, .12), 0, ("Y", -20))
        for f in range(1, int(h // 5)):
            for a in (-2.8, 0, 2.8): lit = r.random() < (.45 if nt else .25); M.box(wins if lit else dark, (-3.54, y + a, 3.2 + f * 4.7), (.1, 1.6, 2.4)); M.box(wh, (-3.48, y + a, 2.0 + f * 4.7), (.3, 2.0, .16)); M.box(wh, (-3.47, y + a, 3.2 + f * 4.7), (.1, .1, 2.4))
    for k in range(9):                                              # far side of the road
        y = 34 - k * 11; h = r.uniform(14, 28); M.box(br[(k + 2) % 4], (24, y, h / 2), (9, 10.6, h)); [M.box(wins if r.random() < .4 else dark, (19.45, y + a, 3 + f * 4.6), (.1, 1.8, 2.5)) for f in range(int(h // 5)) for a in (-3, 0, 3)]
    for y in range(-50, 32, 14): lamp_post(M, 2.9, y, 9, 9 if nt else 1.5)
    for y in (-27, -13, 15): M.box(mat("#2c4a3c", .6), (2.6, y + 5, .5), (1.3, 3.2, 1.0)); [M.ball(mat(["#3c6a44", "#4c7a4c"][k % 2], .8, .2), (2.6, y + 3.8 + k * .8, 1.25), .62, 9) for k in range(4)]
    M.build("street", None, .03)
    if nt:
        sky("#0c1030", "#3a2c5c", k=.9); skyline("night", -78, 22, 3, 120); world("#36427a", .95); sun((38, 0, 35), .9, "#8ea4ff", 3); [point((2.9, y, 8.6), 700, "#ffb860", .5) for y in (-13, 1, 15)]; [area((-3.1, y, 3.2), (4, y, 1), 5, 3, 230, "#ffc070") for y in (2.3, 11.5, -7.5)]
    else: sky("#6a5a9a", "#ffb070", k=1.35); skyline("dusk", -78, 22, 3, 120); world("#ffc49a", .7); sun((66, 0, 150), 4.6, "#ff9c50", 1.5)
    for c in cars: car(*c)
def shopfront(y=0):
    """the window that breaks: a frame round a hole at x = -3.3; glass pieces are separate objects"""
    M = Mesh(); f = mat("#1c1a22", .4); [M.box(f, (-3.3, y + a, 3), (.4, .26, 4.4)) for a in (-2.9, 2.9)]; [M.box(f, (-3.3, y, z), (.4, 6, .26)) for z in (.9, 5.1)]; M.box(emit("#ffcf82", 3.0), (-3.42, y, 3), (.05, 5.7, 4.1)); [M.box(mat(c, .6), (-3.3 + .02, y - 2.1 + k * .85, 1.5), (.3, .6, .9)) for k, c in enumerate(("#c8554a", "#e0a848", "#4f8a62", "#3f6f9a", "#d87ab0", "#e8d6b8"))]; M.build("shop", None, .03); plane_img(img("sign_shop.png", .5, em=1.6), 6, 1.1, None, (-3.15, y, 5.95), (0, 0, -90), nx=1)
def shards(y=0, n=46, seed=2):
    r = rnd(seed); m = mat("#cfe6fa", .04, .02, coat=1); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = lin("#b8dcff"); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1; out = []
    for k in range(n):
        s = r.uniform(.12, .55); a = r.uniform(0, 6.28); p = [(s * math.cos(a + q) * r.uniform(.6, 1), s * math.sin(a + q) * r.uniform(.6, 1)) for q in (0, 2.1, 4.2)]; o = Mesh().poly(m, p, -.015, .015).build("shard", None, 0, smooth=False)[0]; y0, z0 = y + r.uniform(-2.7, 2.7), r.uniform(1.1, 4.9); out.append((o, Vector((-3.1, y0, z0)), Vector((r.uniform(5, 15), (y0 - y) * r.uniform(.6, 2.2), r.uniform(-1, 7))), [r.uniform(-14, 14) for _ in range(3)]))
    return out
# ================================================================ BLACKWOOD (gothic, black stone, amber windows)
def mansion(mood="dusk"):
    """front door at the origin, facing +y"""
    M = Mesh(); st, tr, rf = mat("#3a3a48", .8, .2, .8), mat("#1c1c26", .5, .1), mat("#16182a", .6, .15); lit = emit("#ffb54e", 3.2); gd = mat(GOLD, .3, metal=.8); gr = mat("#24382c" if mood == "night" else "#3e5238", .95, .25, .5)
    M.box(gr, (0, 30, -.3), (160, 120, .5)); M.box(mat("#8a7c74", .8, .2, 1.5), (0, 34, -.02), (9, 70, .14)); [M.box(mat("#5c5458", .7), (q * 4.8, 34, .1), (.5, 70, .4)) for q in (-1, 1)]
    M.box(st, (0, -8, 9), (46, 16, 18)); M.box(st, (0, -5, 12), (16, 14, 24)); [M.box(st, (q * 21, -4, 13), (9, 12, 26)) for q in (-1, 1)]
    for x, y, w, z in ((-21, -4, 6.6, 26), (21, -4, 6.6, 26), (0, -5, 9.6, 24)): M.add(rf, [(x - w, y - w, z), (x + w, y - w, z), (x + w, y + w, z), (x - w, y + w, z), (x, y, z + w * 1.9)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); M.cyl(gd, (x, y, z + w * 1.85), (x, y, z + w * 1.9 + 2.6), .12, .02)
    M.box(tr, (0, -8, 18.2), (47.5, 17.5, .7)); [M.box(tr, (x, .2, 9), (.8, .8, 18)) for x in (-15.6, -8.6, 8.6, 15.6)]
    for x in (-12.1, 12.1):
        for z in (3, 10.5): pointed(M, tr, x, .02, z - .3, 4.4, 6.6, .2); pointed(M, lit, x, .16, z, 3.6, 6, .12); [M.box(tr, (x + a, .32, z + 2.9), (.16, .12, 5.9)) for a in (-.9, 0, .9)]; [M.box(tr, (x, .32, z + b), (3.6, .12, .16)) for b in (1.8, 3.6)]
    for q in (-1, 1):
        for z in (4, 12, 19.5): pointed(M, tr, q * 21, 2.02, z - .3, 3.6, 5.4, .2); pointed(M, lit, q * 21, 2.16, z, 2.9, 4.8, .12); M.box(tr, (q * 21, 2.32, z + 2.4), (.16, .12, 4.8)); M.box(tr, (q * 21, 2.32, z + 2.2), (2.9, .12, .16))
    pointed(M, tr, 0, 2.02, 1.0, 7.4, 9.6, .5); pointed(M, wood("#4a2a1c", 2), 0, 2.4, 1.0, 6, 8.6, .2); M.box(gd, (0, 2.66, 5), (.12, .06, 8)); [M.ball(gd, (q * .5, 2.75, 4.6), .2, 10) for q in (-1, 1)]; pointed(M, lit, 0, 2.02, 13.4, 5.4, 8, .2); [M.box(tr, (a, 2.26, 17.2), (.18, .1, 7.6)) for a in (-1.35, 0, 1.35)]; [M.box(tr, (0, 2.26, 13.4 + b), (5.4, .1, .18)) for b in (2.2, 4.4)]
    for k in range(4): M.box(mat("#5c5a66", .7, .15), (0, 5.6 - k * .9, .15 + k * .25), (12 - k * .8, 5 - k * .9, .3))
    for q in (-1, 1):
        for y in (12, 24, 36): M.box(st, (q * 7, y, 1.1), (1.3, 1.3, 2.2)); M.box(tr, (q * 7, y, 2.3), (1.6, 1.6, .25)); M.ball(emit("#ffc46a", 9), (q * 7, y, 2.95), .5, 12)
        for y in range(8, 60, 4): M.box(mat("#2c4632", .9, .25), (q * 9.6, y, 1.2), (2.2, 3.9, 2.4))
        M.box(st, (q * 9.5, 50, 4.5), (3, 3, 9)); M.box(tr, (q * 9.5, 50, 9.2), (3.7, 3.7, .5)); M.ball(emit("#ffc46a", 7), (q * 9.5, 50, 10.2), .8, 14); [M.cyl(tr, (q * (1.0 + k * .9), 50, 0), (q * (1.0 + k * .9), 50, 8.6 - .25 * abs(k - 8) * .6), .1, n=8) for k in range(8)]
    M.build("mansion", None, .06, 1); [car((q * 12.6, 21, 0), 180 + q * 6) for q in ()]
    sky(*(("#0b0f2c", "#3c2a56") if mood == "night" else ("#33285c", "#e8825c")), k=1.1); skyline("night" if mood == "night" else "dusk", -90, 20, 7, 200, (14, 34)); world("#2c3260" if mood == "night" else "#8a6a90", .75); sun((58, 0, 150), 1.3 if mood == "night" else 2.8, "#93a6ff" if mood == "night" else "#ff9a68", 2); [point((q * 5.4, y, 3.6), 420, "#ffb85c", .5) for q in (-1, 1) for y in (12, 24)]; point((0, 7, 8), 900, "#ffb85c", .8)
def tower():
    """the Blackwood tower over the city at dusk"""
    M = Mesh(); dk, gd = mat("#20202c", .35, .15, 1, coat=.4), mat(GOLD, .3, .1, metal=.85); r = rnd(5); lit, off = emit("#ffc46a", 2.2), mat("#2c3448", .12, coat=1)
    for w, z0, z1 in ((22, -40, 6), (18, 6, 22), (13, 22, 32)):
        M.box(dk, (0, -8, (z0 + z1) / 2), (w, 14, z1 - z0)); M.box(gd, (0, -8, z1), (w + .8, 14.8, .4)); [M.box(gd, (-w / 2 + k * w / 4, -.9, (z0 + z1) / 2), (.22, .3, z1 - z0)) for k in range(5)]
        [M.box(lit if r.random() < .55 else off, (-w / 2 + (k + .5) * w / 8, -.98, z), (w / 8 * .6, .12, 1.5)) for k in range(8) for z in range(max(-14, int(z0)) + 2, int(z1) - (4 if z0 == 6 else 0), 3)]
    for q_ in (-1, 1): M.cyl(gd, (q_ * 5, -4, 32), (q_ * 5, -4, 38), .3, .04)
    M.cyl(gd, (0, -8, 32), (0, -8, 46), .5, .05); M.build("tower", None, .05, 1); plane_img(img("sign_black.png", .4, em=1.7), 16.5, 3.2, None, (0, -.6, 19.4), nx=1)
    sky("#2a2460", "#ff8e62", k=1.25); skyline("dusk", -44, 34, 6, 210, (26, 58), .95, -46); skyline("dusk", -14, 12, 9, 170, (18, 34), .9, -46); world("#a07898", .8); sun((60, 0, 150), 3.0, "#ff9a68", 2); area((0, 30, 10), (0, 0, 14), 20, 10, 5200, "#ffc0a0")
def dining(cand=(3.6,), boost=1.0):
    """long table along y; the boss sits at y = -9 facing +y, the far seat is y = +9"""
    M = Mesh(); wd, wz, wl = wood("#3c2018", 0, .35, coat=.4), wood("#3c2018", 2, .4, coat=.3), mat("#4a1822", .9, .15, 1.2); gd = mat(GOLD, .3, .1, metal=.85); fl = [mat("#1c1a20", .15, .1, coat=.7), mat("#cbbfa8", .15, .1, coat=.7)]
    for i in range(-5, 6):
        for j in range(-6, 8): M.box(fl[(i + j) % 2], (i * 3, j * 3, -.1), (3, 3, .2))
    M.box(mat("#7a1a2a", .95, .2, 2), (0, 1, .03), (8.6, 28, .06)); [M.box(gd, (q * 4, 1, .05), (.2, 28, .05)) for q in (-1, 1)]
    for y, s_ in ((-15.5, 1), (22, -1)): M.box(wl, (0, y, 8), (34, .4, 17)); M.box(wd, (0, y + s_ * .25, 2), (34, .2, 4)); M.box(gd, (0, y + s_ * .32, 4.05), (34, .16, .16))
    for q in (-1, 1): M.box(wl, (q * 16, 3, 8), (.4, 38, 17)); M.box(wd, (q * 15.75, 3, 2), (.2, 38, 4)); [M.box(wz, (q * 15.6, y, 8), (.6, 1, 16)) for y in (-12, -4, 4, 12)]
    M.box(mat("#241014", .9), (0, 3, 16.2), (34, 38, .4)); [M.box(wd, (0, y, 15.8), (33, .8, .8)) for y in (-10, -2, 6, 14)]
    # fireplace and painting behind the boss
    M.box(mat("#16141a", .3, .15, coat=.4), (0, -14.8, 3.4), (9, 1.6, 6.8)); M.box(mat("#050406", .9), (0, -13.95, 2.5), (5.4, .2, 4.4)); M.box(gd, (0, -13.9, 6.9), (10, 2, .3)); [M.ball(emit(c, 11), (x, -13.6, z), q, 10, (1, .5, 1.7)) for x, z, q, c in ((-.9, 1.0, .5, "#ff7a1e"), (0, 1.25, .75, "#ffa032"), (.9, .95, .5, "#ff6a18"), (.3, .9, .4, "#ffd060"))]; M.box(gd, (0, -15.1, 11), (6.4, .3, 5.8)); plane_img(img("painting.png", .6), 5.6, 5.0, None, (0, -14.9, 11), nx=1); M.poly(gd, [(0, 1.7), (1.5, .8), (1.1, -1.1), (0, -1.9), (-1.1, -1.1), (-1.5, .8)], -14.86, -14.78) if 0 else None
    for q in (-1, 1): M.box(mat("#1b2030", .1, coat=1), (q * 10.2, -15.2, 8), (4.4, .1, 9)); [M.box(cloth("#5c1220"), (q * 10.2 + a, -14.9 + .1 * (k % 2), 8), (.42, .3, 11)) for k, a in enumerate((-3, -2.6, -2.2, 2.2, 2.6, 3))]; M.box(emit("#28407c", .9), (q * 10.2, -15.12, 8), (4, .05, 8.6)); [M.box(gd, (q * 10.2 + a, -15.05, 8), (.12, .08, 8.8)) for a in (-1, 1)]
    for q in (-1, 1): column(M, mat("#26222c", .25, .3, 1.2, coat=.5), q * 6.6, -14, 15.6, .7)
    # table and chairs
    M.box(wd, (0, 0, 2.75), (5, 17.4, .3)); M.box(gd, (0, 0, 2.58), (5.05, 17.45, .08)); [M.box(wz, (x, y, 1.3), (.6, .6, 2.6)) for x in (-1.8, 1.8) for y in (-7.4, 0, 7.4)]; M.box(cloth("#8c1c30"), (0, 0, 2.915), (1.7, 17.5, .03))
    for y in cand: M.cyl(gd, (0, y, 2.9), (0, y, 3.5), .3, .1); [M.cyl(gd, (0, y, 3.4), (x, y, 3.9), .06) for x in (-.7, .7)]; [(M.cyl(mat("#fff4de", .5), (x, y, 3.9), (x, y, 4.7), .1), M.ball(emit("#ffcf7a", 14), (x, y, 4.88), .12, 8, (1, 1, 1.7))) for x in (-.7, 0, .7)]
    for y, s_ in ((-9.6, 1), (9.6, -1)): ch = cloth("#7a1828"); M.box(wz, (0, y, .7), (2.4, 1.9, .3)); M.box(ch, (0, y, .95), (2.2, 1.7, .22)); M.box(wz, (0, y - s_ * 1.0, 3.5), (2.7, .3, 6.2)); M.box(ch, (0, y - s_ * .83, 3.7), (2.1, .1, 4.8)); [M.ball(gd, (x, y - s_ * 1.0, 6.75), .2, 10) for x in (-1.3, 1.3)]; [M.box(wz, (x, y + a, .3), (.24, .24, .8)) for x in (-1, 1) for a in (-.7, .7)]
    for q in (-1, 1):
        for y in (-5, -1.6, 1.8, 5.2): M.box(wz, (q * 3.6, y, .9), (1.7, 1.7, .25)); M.box(wz, (q * 4.4, y, 2.6), (.22, 1.7, 3.4)); M.cyl(mat("#f4ecdc", .2, coat=.5), (q * 1.75, y, 2.92), (q * 1.75, y, 2.97), .6, n=20); M.cyl(mat("#e6e8f0", .05, coat=1), (q * 1.5, y + .9, 2.92), (q * 1.5, y + .9, 3.6), .05, .16, 10)
    chandelier(M, 0, -2.5, 10.4, 1.4); chandelier(M, 0, 7, 10.4, 1.4); M.build("dining", None, .04)
    world("#5a3a48", 1.0); area((0, -2, 12), (0, -4, 2), 8, 14, 1900, "#ffc888"); area((0, 6, 12), (0, 9, 2), 8, 8, 900, "#ffc888"); area((0, -2.5, 8), (0, -9.6, 4), 5, 3, 420, "#ffd9ac"); area((0, 3, 8), (0, 9.6, 4), 5, 3, 420, "#ffd9ac"); point((0, -12.6, 2.6), 420, "#ff8c3c", .7); [point((0, y, 5.2), 160, "#ffc070", .3) for y in cand]; area((-13, 0, 9), (0, 0, 3), 8, 8, 330, "#6a80d0")
def vault():
    M = Mesh(); st = mat("#4c5060", .35, .1, metal=.6); M.box(mat("#2a2c38", .25, coat=.5), (0, 0, -.2), (40, 40, .4)); M.box(st, (0, -11, 8), (40, 1, 17)); [M.box(st, (q * 12, 0, 8), (1, 30, 17)) for q in (-1, 1)]; [M.box(mat("#2c2e3a", .4), (x, -10.4, 8), (.4, .3, 17)) for x in range(-12, 13, 4)]; r = rnd(3); g = mat("#f0b43a", .18, .1, metal=1.0); g2 = mat("#ffd46a", .2, .1, metal=1.0); m, w = mat("#6fa86a", .8, .12), mat("#f0ead8", .7)
    for q in (-1, 1): [M.cyl(mat("#767c90", .25, metal=.9), (0, -10.4, 9), (0, -10.0, 9), 4.4, n=36) if q > 0 else None, M.cyl(mat("#20222c", .4, metal=.7), (0, -10.1, 9), (0, -9.8, 9), 3.2, n=30) if q > 0 else None]; [M.cyl(g, (0, -9.6, 9), (2.6 * math.cos(a), -9.6, 9 + 2.6 * math.sin(a)), .16) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)]
    for cx, cy, n in ((-5.4, -4, 7), (5.4, -4, 7), (-7.6, 1.4, 4), (7.6, 1.4, 4), (0, -7.4, 8)):
        for z in range(n):
            for i in range(n - z): M.box(g if (i + z) % 2 else g2, (cx + (i - (n - z - 1) / 2) * 1.02, cy + r.uniform(-.06, .06), .26 + z * .52), (.94, 2.3, .48), r.uniform(-2, 2))
    for k in range(34): x = r.choice((-1, 1)) * r.uniform(2.6, 8); y = r.uniform(.5, 5); h = r.randint(1, 5); [(M.box(m, (x, y, .16 + z * .3), (1.5, .75, .28), k * 40 + z * 5), M.box(w, (x, y, .16 + z * .3), (.32, .78, .29), k * 40 + z * 5)) for z in range(h)]
    M.build("vault", None, .03); world("#6a6070", 1.1); area((0, 5, 13), (0, -3, 2), 9, 6, 3000, "#ffe6b0"); point((0, -6, 8), 500, "#ffc860", .6)
# ================================================================ MORETTI (white marble, gold, blue sky)
def palace():
    M = Mesh(); wh, cr, gd = mat("#f6efe2", .5, .08, .6), mat("#e2d3b8", .6, .1, .7), mat("#e0b04e", .25, .05, metal=.85); gl = mat("#6fa0cc", .06, .2, .4, coat=1); wt = mat("#5cb8dc", .05, .2, 1.5, coat=1); gr = mat("#7ca850", .95, .2, .6)
    M.box(gr, (0, 30, -.3), (170, 130, .5)); M.box(mat("#eadfca", .7, .1, 2), (0, 30, 0), (18, 70, .14)); M.box(wh, (0, -7, 8), (58, 14, 16)); M.box(cr, (0, -7, 16.4), (60, 15.6, .9)); M.box(cr, (0, .1, 8.2), (58.4, .4, .5)); [M.box(wh, (x, .4, 17.6), (.3, .3, 1.8)) for x in range(-28, 29, 1) if x % 2 == 0]; M.box(cr, (0, .4, 18.5), (58, .6, .25))
    for x in range(-26, 27, 4):
        if abs(x) < 9: continue
        for z in (1.4, 9.4): pointed(M, cr, x, .02, z - .2, 2.9, 5.8, .2); pointed(M, gl, x, .16, z, 2.3, 5.3, .1); M.box(gd, (x, .3, z + 2.4), (.1, .08, 4.8)); M.box(gd, (x, .3, z + 2.4), (2.3, .08, .1))
    M.box(wh, (0, 0, 8), (17, 5, 16)); [column(M, wh, x, 5.2, 14.4, .75, .6) for x in (-7.2, -4.3, 4.3, 7.2)]; M.box(cr, (0, 4.4, 15.6), (18, 5.4, 1.2)); M.poly(wh, [(-9.2, 16.2), (9.2, 16.2), (0, 20.8)], 2.2, 7); M.poly(gd, [(-1.5, 17.0), (1.5, 17.0), (1.5, 18.4), (0, 19.4), (-1.5, 18.4)], 7, 7.15); pointed(M, gd, 0, 2.52, .6, 5.8, 10, .16); pointed(M, wood("#7a4a2a", 2), 0, 2.7, .6, 5, 9.4, .1)
    M.cyl(cr, (0, -7, 16.5), (0, -7, 21), 7, n=36); [M.ball(gd, (0, -7, 21), 7, 36, (1, 1, .9))]; M.cyl(gd, (0, -7, 27), (0, -7, 31), .3, .04); [M.box(cr, (0, 7.5 - k * .7, .1 + k * .17), (17 - k, 3, .2)) for k in range(4)]
    for r_, z0, z1 in ((5.2, 0, 1.3), (2.6, 1.3, 3.8), (1.4, 3.8, 5.6)): M.cyl(wh, (0, 24, z0), (0, 24, z0 + .3 if z0 else z1), r_ if not z0 else .5, r_ if not z0 else .4, 32); M.cyl(wh, (0, 24, z1 - .35), (0, 24, z1), r_ * .8, r_, 36); M.cyl(wt, (0, 24, z1), (0, 24, z1 + .04), r_ * .9, n=32)
    ww = emit("#d8f2ff", 1.2); [[M.ball(ww, (rr * u * math.cos(a), 24 + rr * u * math.sin(a), z0 + 1.6 * u * (1.3 - u) * 2 - 3.4 * u * u), .09, 5) for u in [i / 7 for i in range(8)]] for a in [k * math.pi / 6 for k in range(12)] for rr, z0 in ((2.4, 5.7), (4.4, 3.7))]
    for q in (-1, 1):
        for y in range(10, 60, 7): M.cyl(wh, (q * 11, y, 0), (q * 11, y, 1.2), .8, 1.0, 14); [M.ball(mat("#4f8a3e", .9, .25), (q * 11, y, z), s_, 14) for z, s_ in ((2.1, 1.2), (3.9, .9), (5.3, .62))]
        M.box(mat("#5a9444", .9, .25), (q * 14.5, 32, .7), (3, 54, 1.4)); [M.ball(mat(["#f4f0ea", "#f2b8c4", "#e86a7a"][k % 3], .7), (q * (13.1 + (k % 5) * .7), 6 + k * .66, 1.5), .27, 6) for k in range(80)]
    M.build("palace", None, .05, 1); sky("#5ea8ec", "#fff0cc", k=2.1); skyline("day", -110, 16, 4, 240, (12, 26)); world("#dbeaff", .85); sun((50, 0, 140), 5.6, "#ffdca4", 1.2)
def ballroom():
    M = Mesh(); wh, gd = mat("#f4ead8", .4, .06), mat("#e0b04e", .25, .05, metal=.85); fl = [mat("#f2e8d8", .1, .1, coat=.8), mat("#caa874", .1, .1, coat=.8)]
    [M.add(fl[(i + j) % 2], [(i * 2.6 - 1.3, j * 2.6 - 1.3, 0), (i * 2.6 + 1.3, j * 2.6 - 1.3, 0), (i * 2.6 + 1.3, j * 2.6 + 1.3, 0), (i * 2.6 - 1.3, j * 2.6 + 1.3, 0)], [(0, 1, 2, 3)]) for i in range(-6, 7) for j in range(-6, 7)]; M.box(wh, (0, -15, 9), (34, .5, 19)); [M.box(wh, (q * 16, 0, 9), (.5, 34, 19)) for q in (-1, 1)]; M.box(mat("#fbf4e6", .8), (0, 0, 18), (34, 34, .5))
    for x in (-12, -6, 0, 6, 12): pointed(M, gd, x, -14.72, 1.2, 4.2, 11.4, .15); pointed(M, emit("#ffe9b8", 1.5), x, -14.56, 1.4, 3.6, 10.9, .06); [M.box(gd, (x + a, -14.45, 6.5), (.1, .08, 10.4)) for a in (-.6, .6)]; [M.box(gd, (x, -14.45, z), (3.5, .08, .1)) for z in (4, 7, 10)]
    for x in (-9, -3, 3, 9): column(M, wh, x, -13.6, 17.4, .55); [M.box(cloth("#2f5fa8"), (x + a, -13.95, 13.8), (.9, .2, 4)) for a in (-1.1, 1.1)]
    M.box(gd, (0, -14.4, 15), (34, .5, .4)); chandelier(M, 0, -4, 10.8, 1.9, 14, 10); [chandelier(M, x, -7, 12, 1.0) for x in (-8, 8)]
    for x, y in ((-7.5, -6), (7.5, -7)): M.cyl(wh, (x, y, 0), (x, y, 2.9), 1.6, 1.7, 26); M.cyl(cloth("#fbf4ea"), (x, y, 2.7), (x, y, 2.95), 1.8, n=26); [M.cyl(mat("#f6e6b0", .05, coat=1), (x + .5 * math.cos(k), y + .5 * math.sin(k), 2.95), (x + .5 * math.cos(k), y + .5 * math.sin(k), 3.6), .05, .13, 8) for k in range(6)]
    M.build("ball", None, .04); world("#fff0d0", .8); area((0, 4, 16), (0, -5, 2), 14, 10, 1900, "#ffe6b4"); area((0, -13.6, 7), (0, 0, 3), 28, 9, 700, "#ffe0a0")
def hotel():
    M = Mesh(); gd = mat("#e0b04e", .25, .05, metal=.85); wl = mat("#e6d4b4", .6, .1); lit = emit("#ffd27e", 2.4); r = rnd(6); dk = mat("#2a3454", .1, coat=1); wh = mat("#fff6e4", .5)
    M.box(mat("#2a2834", .3, .1, coat=.6), (0, 20, -.2), (120, 70, .4)); M.box(mat("#a82038", .9, .15, 2), (0, 13, .04), (5, 24, .1))
    for w, z0, z1 in ((26, 0, 10), (20, 10, 34), (13, 34, 46)):
        M.box(wl, (0, -8, (z0 + z1) / 2), (w, 16, z1 - z0)); M.box(gd, (0, -8, z1 + .2), (w + 1, 17, .5)); [M.box(wh, (x, .1, (z0 + z1) / 2), (.4, .5, z1 - z0)) for x in [-w / 2 + .2 + k * (w - .4) / 6 for k in range(7)]]
        if z0: [M.box(lit if r.random() < .72 else dk, (-w / 2 + (k + .5) * w / 6, .06, z), (w / 6 * .55, .12, 2.1)) for k in range(6) for z in range(int(z0) + 2, int(z1), 4)]
    for x in (-10, -6, 6, 10): pointed(M, gd, x, .06, .4, 3.2, 8, .16); pointed(M, lit, x, .2, .5, 2.6, 7.5, .1)
    M.box(gd, (0, 4, 7.6), (11, 8, .5)); [M.box(emit("#fff0c0", 12), (-5 + k * .8, 8.02, 7.6), (.3, .1, .3)) for k in range(13)]; [column(M, wh, x, 7.4, 7.4, .4) for x in (-4.8, 4.8)]; M.box(lit, (0, .1, 3.4), (5.4, .16, 6.4)); [M.box(gd, (a, .24, 3.4), (.14, .1, 6.4)) for a in (-2.7, -.9, .9, 2.7)]
    for q in (-1, 1): [(M.cyl(gd, (q * 3.4, y, 0), (q * 3.4, y, 1.7), .08), M.ball(gd, (q * 3.4, y, 1.8), .16, 8)) for y in (10, 14, 18, 22)]; [M.cyl(emit("#ffe2a0", .55), (q * 13, 2, 0), (q * (24 + k * 9), -20, 70), .3, 2.4, 14) for k in ()]
    M.build("hotel", None, .04, 1); plane_img(img("sign_grand.png", .4, em=1.6), 17, 3.2, None, (0, .7, 12.4), nx=1); sky("#141440", "#8a4470", k=1.1); skyline("night", -60, 22, 9, 170, (16, 44)); world("#4a3c6c", .7); sun((50, 0, 150), 1.6, "#a8a4ff", 3); area((0, 10, 6.9), (0, 10, 0), 9, 6, 700, "#ffdc98"); area((0, 26, 3), (0, 0, 20), 20, 6, 3600, "#ffc878")
def chess(x, y, z, s=1.0):
    """board with its pieces; returns the white queen"""
    M = Mesh(); a, b = mat("#f4e6c8", .3, .06, coat=.4), mat("#6a3c26", .3, .1, coat=.4); W_, B_ = mat("#fdf6e4", .2, .03, coat=.6), mat("#262030", .2, .05, coat=.6); q = .34 * s; M.box(wood("#4a2818", 0, .3), (x, y, z + .08), (q * 9, q * 9, .16)); P_ = lambda i, j: (x + (i - 3.5) * q, y + (j - 3.5) * q)
    [M.box(a if (i + j) % 2 else b, P_(i, j) + (z + .17,), (q, q, .03)) for i in range(8) for j in range(8)]
    def pc(m, i, j, h): px, py = P_(i, j); M.cyl(m, (px, py, z + .18), (px, py, z + .25), .13 * s, .11 * s, 14); M.cyl(m, (px, py, z + .25), (px, py, z + .18 + h * .75), .08 * s, .045 * s, 12); M.ball(m, (px, py, z + .18 + h * .86), .085 * s, 10); h > .5 * s and M.cyl(m, (px, py, z + .18 + h * .9), (px, py, z + .18 + h * 1.12), .07 * s, .1 * s, 8)
    for i, j, h in ((0, 6, .34), (1, 6, .34), (3, 5, .34), (5, 6, .34), (7, 6, .34), (6, 7, .62), (0, 7, .44), (4, 4, .34), (2, 5, .46)): pc(B_, i, j, h * s)
    for i, j, h in ((0, 1, .34), (2, 1, .34), (5, 1, .34), (6, 1, .34), (3, 3, .34), (7, 0, .44), (5, 2, .46)): pc(W_, i, j, h * s)
    M.build("board", None, .01); e = empty("queen", None, P_(4, 5) + (z + .18,)); f = empty("king", None, P_(4, 7) + (z + .18,))
    for m, o, h in ((W_, e, .74), (B_, f, .8)):
        M = Mesh(); M.cyl(m, (0, 0, 0), (0, 0, .09), .15 * s, .12 * s, 16); M.cyl(m, (0, 0, .09), (0, 0, h * .72 * s), .09 * s, .055 * s, 14); M.cyl(m, (0, 0, h * .72 * s), (0, 0, h * .92 * s), .06 * s, .12 * s, 12); M.ball(mat(GOLD, .25, metal=.8), (0, 0, h * s), .06 * s, 10); [ink(k, .008) for k in M.build("pc", o, .006)]
    return e, f
# ================================================================ VOLKOV (black concrete, red light, snow)
def fortress():
    M = Mesh(); cn, dk, rd = mat("#34343e", .85, .22, .5), mat("#17171e", .6, .1), emit("#ff2a30", 5); lit = emit("#ff8a48", 1.6); st = mat("#4a4a56", .4, metal=.6); sn = mat("#8a90a8", .8, .1)
    M.box(mat("#24242e", .35, .15, .8, coat=.5), (0, 30, -.3), (170, 120, .5)); M.box(cn, (0, -10, 8), (46, 18, 16)); M.box(dk, (0, -.9, 15.4), (47, .6, 1.8)); [M.box(cn, (q * 17, -8, 15), (11, 20, 30)) for q in (-1, 1)]; M.box(cn, (0, -14, 20), (13, 12, 40)); M.box(rd, (0, -7.9, 38.6), (13.2, .2, .3)); [M.box(rd, (q * 17, 2.1, 29.2), (11.2, .2, .3)) for q in (-1, 1)]
    for q in (-1, 1): [M.box(lit if (k * 5 + int(q)) % 3 else dk, (q * 17 + a, 2.06, 5 + k * 4.4), (.9, .12, 3)) for k in range(5) for a in (-3.4, 0, 3.4)]; [M.box(dk, (q * 17 + a, 2.3, 15), (.7, .7, 30)) for a in (-5.2, -1.7, 1.7, 5.2)]
    [M.box(lit if k % 3 else dk, (a, -7.95, 20 + k * 4), (1.2, .12, 2.2)) for k in range(4) for a in (-3.6, 0, 3.6)]; M.box(dk, (0, -.8, 5), (14, .6, 10)); M.box(st, (0, -.4, 4.4), (10, .4, 8.4)); [M.box(dk, (0, -.15, .8 + k * 1.1), (9.6, .1, .14)) for k in range(8)]; M.box(rd, (0, -.3, 9.1), (12, .2, .22))
    for q in (-1, 1): M.box(cloth("#8a141e"), (q * 9.2, -.4, 8.6), (3, .14, 10)); M.poly(mat("#e8e0e0", .7), [(q * 9.2, 11.2), (q * 9.2 + .95, 9.4), (q * 9.2 + .4, 8.6), (q * 9.2, 7.0), (q * 9.2 - .4, 8.6), (q * 9.2 - .95, 9.4)], -.3, -.2); M.cyl(dk, (q * 6.4, 5, 0), (q * 6.4, 5, 1.4), .8, .6, 8); [M.ball(emit(c, 10), (q * 6.4 + dx, 5, 1.6 + dz), s_, 9, (1, 1, 1.7)) for dx, dz, s_, c in ((0, .4, .5, "#ff8a2a"), (.2, .1, .4, "#ff5a1e"), (-.2, .2, .3, "#ffd070"))]
    M.build("fort", None, .05, 1); sky("#0a0a16", "#5c1c28", k=1.0); skyline("night", -90, 18, 11, 200, (10, 30), .7); world("#48405c", 1.2); sun((46, 0, 145), 3.4, "#a8b0e8", 3); [point((q * 6.4, 5.6, 3.2), 700, "#ff7a30", .5) for q in (-1, 1)]; area((0, 14, 16), (0, 2, 3), 14, 6, 2600, "#ff6a5a"); area((0, 34, 9), (0, 14, 3), 12, 5, 2200, "#c8c4ff")
def volkov_dinner():
    """long black table along x; the family sits behind it at y = 0 facing +y"""
    M = Mesh(); cn, dk, rd = mat("#3c3a46", .8, .2, .5), wood("#1e1618", 0, .25, coat=.6), cloth("#7a1420"); st = mat("#8a8e9c", .25, metal=.9)
    M.box(mat("#1a1820", .2, .1, coat=.6), (0, 0, -.2), (40, 34, .4)); M.box(cn, (0, -8, 8), (40, .6, 17)); [M.box(mat("#2a2832", .8, .15), (x, -7.5, 8), (1.6, .8, 17)) for x in range(-16, 17, 8)]; [M.box(rd, (x, -7.55, 8.6), (3.4, .2, 11)) for x in (-12, -4, 4, 12)]; [M.poly(mat("#d8ccc8", .7), [(x, 11.5), (x + 1, 9.6), (x + .4, 8.8), (x, 7), (x - .4, 8.8), (x - 1, 9.6)], -7.42, -7.34) for x in (-12, -4, 4, 12)]
    M.box(dk, (0, 2.6, 2.6), (22, 3.2, .34)); [M.box(dk, (x, 2.6, 1.2), (.8, 2.4, 2.4)) for x in (-8, 0, 8)]; [(M.box(dk, (x, 0, .8), (1.9, 1.7, .22)), M.box(dk, (x, -.95, 3.4), (2.1, .24, 5.6)), M.box(rd, (x, -.8, 3.6), (1.6, .1, 4.4))) for x in (-8.8, -4.4, 0, 4.4, 8.8)]
    for x in (-8.8, -4.4, 0, 4.4, 8.8): M.cyl(mat("#e6e4ec", .2, coat=.6), (x, 2.6, 2.78), (x, 2.6, 2.84), .72, n=22); M.ball(mat("#8a4a2c", .4, .2), (x, 2.6, 2.95), .3, 10, (1.2, .8, .6)); [M.box(st, (x + a, 2.6, 2.79), (.07, .8, .03)) for a in (-.95, .95)]; M.cyl(mat("#9a2030", .05, coat=1), (x + .9, 1.6, 2.78), (x + .9, 1.6, 3.5), .06, .17, 10)
    for x in (-6.6, -2.2, 2.2, 6.6): [(M.cyl(st, (x + a, 2.9, 2.78), (x + a, 2.9, 3.5), .05), M.ball(emit("#ffb060", 14), (x + a, 2.9, 3.68), .11, 8, (1, 1, 1.7))) for a in (-.24, .24)]
    M.box(mat("#1c1a20", .8), (0, 0, 14), (40, 34, .4)); M.build("vdin", None, .03); world("#4c3a50", 1.0); area((0, 7, 9), (0, 0, 4), 16, 4, 4200, "#ffb890"); area((0, -5, 12), (0, -7.5, 6), 26, 3, 500, "#ff5a48"); [point((x, 3.4, 4.6), 60, "#ffa050", .3) for x in (-6.6, -2.2, 2.2, 6.6)]
def gallery():
    """the old painting hangs at y = -4; returns the two halves"""
    M = Mesh(); wl = mat("#3a2a4a", .9, .2, 1.0); gd = mat("#d9a94e", .3, .15, metal=.85); M.box(wl, (0, -4.4, 7), (40, .5, 18)); M.box(wood("#3c2018", 0), (0, -4.05, 1.4), (40, .2, 2.8)); M.box(gd, (0, -4.0, 2.85), (40, .2, .14)); M.box(mat("#1e1820", .2, coat=.5), (0, 4, -.2), (40, 20, .4)); M.box(mat("#120e14", .9), (0, -4.1, 7.4), (9.4, .06, 6.6))
    for q in (-1, 1): M.box(gd, (q * 4.95, -3.9, 7.4), (.55, .5, 7.8)); M.box(gd, (0, -3.9, 7.4 + q * 3.6), (10.4, .5, .55)); [M.ball(gd, (q * 4.95, -3.7, 7.4 + z), .5, 12) for z in (-3.6, 3.6)]; M.cyl(gd, (q * 8, -4, 6), (q * 8, -3.3, 6.4), .1); M.ball(emit("#ffc468", 9), (q * 8, -3.2, 6.9), .3, 10, (1, 1, 1.5))
    M.build("gal", None, .05); H_ = []
    for k in "lr": e = empty("half" + k, None, (0, -3.96 + (.06 if k == "r" else 0), 7.4)); plane_img(img("torn_%s.png" % k, .6, alpha=True), 9.4, 6.5, e, (0, 0, 0), nx=2); H_.append(e)
    world("#6a5478", 1.1); area((0, 6, 11), (0, -4, 7), 8, 4, 1900, "#ffdca8"); [point((q * 8, -2.4, 7), 160, "#ffb050", .4) for q in (-1, 1)]; return H_
# ================================================================ ROOFTOP (golden afternoon)
def rooftop(gold=0):
    """fence and city at y = -9; ledge to sit on: y = -7, top z = 1.5; the door house is at y = +14, x = -9"""
    M = Mesh(); fl = [mat(c, .85, .12, 1.4) for c in ("#cbb49c", "#d6c0a6", "#c2a890")]; wl, wh = mat("#e8d2b4", .8, .1, .7), mat("#f6ecd8", .6); me = mat("#6c8a92", .4, .05, metal=.6)
    [M.box(fl[(i * 5 + j * 3) % 3], (i * 3 + 1.5, j * 3, -.1), (2.94, 2.94, .2)) for i in range(-7, 7) for j in range(-4, 9)]; M.box(wl, (0, -8.6, .5), (44, .9, 1.8)); M.box(wh, (0, -8.6, 1.45), (44, 1.2, .18)); M.box(wl, (0, -6.95, .7), (9, 1.5, 1.4)); M.box(wh, (0, -6.95, 1.45), (9.3, 1.8, .14))
    for x in range(-20, 21, 4): M.cyl(me, (x, -8.6, 1.5), (x, -8.6, 5.6), .1, n=8)
    [M.cyl(me, (-22, -8.6, z), (22, -8.6, z), .08, n=8) for z in (3.0, 4.3, 5.6)]; M.box(wl, (-12, -3, 3.6), (7, 7, 7.4)); M.box(wh, (-12, -3, 7.5), (7.8, 7.8, .4)); M.box(me, (-8.45, -2.4, 2.7), (.14, 2.8, 5.4)); M.box(emit("#fff0c8", .9), (-8.38, -2.4, 4), (.06, 1.4, 1.4)); [M.box(mat("#a8b0b4", .5, metal=.4), (13, -3 + k * 3.4, 1.3), (2.8, 2.6, 2.6)) for k in range(2)]; [M.cyl(mat("#5c666c", .5), (13, -3 + k * 3.4, 2.62), (13, -3 + k * 3.4, 2.7), 1.0, n=20) for k in range(2)]; M.cyl(wh, (12, -7, 6), (12, -7, 11), 2, n=20); [M.cyl(me, (12 + a, -7 + b, 0), (12 + a, -7 + b, 6), .12) for a in (-1.3, 1.3) for b in (-1.3, 1.3)]
    M.box(wood("#a86f42", 0), (5.6, 1.6, 1.2), (4.4, 1.4, .18)); [M.box(me, (5.6 + a, 1.6, .6), (.2, 1.2, 1.2)) for a in (-1.8, 1.8)]; M.build("roof", None, .04); [plant((x, -6.4, 0), 1.2, k) for k, x in enumerate((-6.8, 6.8))]
    sky("#7a8cc8", "#ffc47a", k=1.9) if not gold else sky("#8a6aa8", "#ff9a54", k=1.9); skyline("dusk", -48, 30, 5, 170, (14, 40), .9, -26); M = Mesh(); M.ball(emit("#fff0c0", 12), (-15, -140, 20), 7, 28); [M.ball(emit(c, 1.5), (x, -130, z), 6, 14, (2.6, .4, .5)) for x, z, c in ((34, 42, "#ffe0c0"), (44, 39, "#ffd2b0"), (26, 40, "#fff0dc"), (-46, 52, "#ffd8b8"), (-36, 50, "#ffe8d0"))]; [setattr(o, "visible_diffuse", False) for o in M.build("sunball", None, 0)]
    world("#ffd2a8" if not gold else "#ffb890", .8); sun((64, 0, 158), 4.2, "#ffc080", 1.3); sun((66, 0, -14), 3.2, "#ff9c50", 1.4)
# ================================================================ INSIDE THE CAR (night)
def cabin():
    """back seat at y = 0 facing +y; passengers x = +1.7 (window on +x) and x = -1.7"""
    M = Mesh(); lt, dk, tr = mat("#3a2a2c", .45, .1, 2, coat=.3), mat("#14141a", .6), mat("#8a8e9c", .3, metal=.8); M.box(dk, (0, 1, -.1), (8, 9, .3)); M.box(lt, (0, 0, .8), (7.2, 2.6, 1.2)); M.box(lt, (0, -1.5, 3), (7.2, .7, 4.8)); [M.box(mat("#241a1c", .6), (x, -1.12, 3), (.08, .06, 4.4)) for x in (-2.4, 0, 2.4)]; [M.box(lt, (x, -1.35, 5.9), (1.7, .6, 1.2)) for x in (-1.7, 1.7)]; M.box(dk, (0, 1, 7.6), (8, 9, .3))
    for q in (-1, 1): M.box(lt, (q * 3.85, 1, 1.6), (.4, 8, 3.2)); M.box(dk, (q * 3.85, 1, 6.7), (.4, 8, 1.8)); M.box(dk, (q * 3.85, -2.2, 4.5), (.4, 2, 4)); M.box(dk, (q * 3.85, 3.2, 4.5), (.4, .5, 4)); M.box(tr, (q * 3.62, 1, 3.15), (.1, 7, .12))
    M.box(dk, (0, -2.2, 6.6), (8, .4, 2)); M.build("cabin", None, .06); G = []; m = emit("#ffc070", 4); m2 = emit("#6aa0ff", 2.5); M = Mesh(); r = rnd(4)
    for k in range(60): z, y, q = r.uniform(3, 7), -60 + k * 3, r.choice((-1, 1)); M.ball(m if k % 3 else m2, (q * r.uniform(9, 22), y, z), r.uniform(.25, .8), 9)
    e = empty("lights"); [setattr(o, "parent", e) for o in M.build("bokeh", None, 0)]; [backdrop("#0c1030", "#2c2450", x=x, k=.8, span=120) for x in (-40, 40)]; world("#343c6c", 1.0); area((3.3, 2.4, 5), (0, 0, 3.4), 2.4, 3, 170, "#8aa4ff"); L = point((2.6, 3.4, 6.4), 0, "#ffb860", .5); area((0, 6, 5.4), (0, 0, 3.6), 4, 2, 230, "#c8b8e8"); return e, L
# ================================================================ ELENA'S ROOM (night, violet)
def elena_room():
    """desk along x at y = 1.6 (top z = 2.6); she stands behind it at y = 0 facing +y; the window is at y = -6"""
    M = Mesh(); wl, wd = mat("#3c3560", .9, .15, .8), wood("#4a3442", 0, .4); r = rnd(8); dk = mat("#1e1a2c", .6)
    M.box(wood("#4a3440", 0, .4, .5, .4), (0, 0, -.2), (26, 18, .4)); M.box(wl, (0, -6.4, 6.5), (26, .4, 13.4)); [M.box(wl, (q * 11, 0, 6.5), (.4, 18, 13.4)) for q in (-1, 1)]; M.box(dk, (0, 0, 13), (26, 18, .3)); M.box(emit("#1c2458", .9), (1, -6.15, 7), (9, .05, 6.6)); [M.box(dk, (1 + a, -6.05, 7), (.24, .2, 6.8)) for a in (-4.5, -1.5, 1.5, 4.5)]; [M.box(dk, (1, -6.05, z), (9.2, .2, .24)) for z in (3.7, 7.4, 10.3)]
    for k in range(9): h = r.uniform(1.4, 4.6); M.box(mat("#141838", .9), (-3 + k * 1.0, -6.12, 3.7 + h / 2), (.95, .04, h)); [M.box(emit("#ffc46a", 3), (-3.25 + k * 1.0 + .22 * i, -6.09, 4.0 + .42 * j), (.1, .02, .16)) for i in range(3) for j in range(int(h / .42)) if r.random() < .5]
    M.ball(emit("#fff0d0", 4), (3.6, -6.1, 9.2), .55, 18, (1, .1, 1)); [M.box(cloth("#5c3c86"), (1 + q * (4.8 + k * .32), -5.7 + .14 * (k % 2), 7), (.34, .22, 8)) for q in (-1, 1) for k in range(4)]; [M.ball(emit(["#c89aff", "#ff9ad0", "#9ab4ff"][k % 3], 8), (-10 + k * .62, -5.9, 11.4 - .6 * abs(math.sin(k * .5))), .1, 8) for k in range(33)]
    M.box(wd, (0, 1.9, 2.5), (9, 2.8, .2)); [M.box(wd, (x, 1.9, 1.2), (.25, 2.6, 2.4)) for x in (-4.3, 4.3)]; M.cyl(dk, (3.6, 1.6, 2.6), (3.6, 1.6, 2.75), .45); M.cyl(dk, (3.6, 1.6, 2.7), (3.2, 1.6, 4.3), .06); M.cyl(mat("#8a5ae0", .4), (3.2, 1.6, 4.1), (3.0, 1.6, 4.7), .55, .2, 16); M.ball(emit("#ffd8a0", 8), (3.2, 1.6, 4.1), .22, 10); bm = [mat(c, .6, .1) for c in ("#6a3f8a", "#2f3f6a", "#8a3a5a", "#c8b8a0")]; [M.box(bm[k % 4], (-3.6, 1.4, 2.7 + k * .2), (1.3, .9, .18), k * 9) for k in range(4)]
    M.box(wd, (-8.5, -4.6, 1.2), (4.6, 3.4, 2.4)); M.box(cloth("#7a5aa8"), (-8.5, -4.6, 2.6), (4.7, 3.5, .7)); M.box(wd, (7.8, -5.6, 3.8), (3.6, 1.2, 7.6)); [M.box(bm[(k * 3 + j) % 4], (6.4 + k * .32, -4.96, 1.2 + j * 2.2), (.26, .5, 1.5)) for k in range(9) for j in range(3)]
    M.build("room", None, .04); [plane_img(img("poster_%s.png" % n, .6), 2.0, 2.8, None, (x, -6.14, 8)) for n, x in (("music", -5.6), ("astro", -8.2))]; world("#4a3c7c", .95); point((3.0, 2.2, 4.4), 260, "#ffb46a", .35); area((1, -5.4, 7), (0, 1, 3), 8, 6, 380, "#7a8cff"); area((-3, 7, 8), (0, 0, 4), 4, 3, 230, "#d8a8ff"); area((5, 6, 6), (0, 0, 4), 3, 3, 130, "#ffcaa0")
# ================================================================ PROPS
def sandwich(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, s=1.0):
    e = empty("sandwich", parent, loc, rot); e.scale = (s,) * 3; T = [(-.5, -.3), (.5, -.3), (0, .52)]; M = Mesh(); br, cr = mat("#f8e6c0", .9, .1), mat("#c88a4c", .8, .1)
    for z in (0, .3): M.poly(cr, T, z, z + .15, "xy"); M.poly(br, [(x * .86, y * .86 + .01) for x, y in T], z - .006, z + .156, "xy")
    M.poly(mat("#8cc04c", .7, .2), [(x * 1.08, y * 1.08) for x, y in T], .15, .19, "xy"); M.poly(mat("#e88a7a", .5, .1), [(x * 1.0, y * 1.0) for x, y in T], .19, .25, "xy"); M.poly(mat("#ffd24a", .5), [(x * 1.05, y * 1.05) for x, y in T], .25, .30, "xy"); [ink(o, .014) for o in M.build("sw", e, .02)]; return e
def phone(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, on=True):
    e = empty("phone", parent, loc, rot); e.scale = (s,) * 3; M = Mesh(); M.box(mat("#16161c", .25, coat=.6), (0, -.03, 0), (.66, .08, 1.28)); [ink(o, .012) for o in M.build("ph", e, .05, 3)]; sc = plane_img(img("phone.png", .2, em=1.5), .6, 1.2, e, (0, .016, 0), nx=1); return e, sc
def folder(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, col="#a8243a", open_=True):
    e = empty("folder", parent, loc, rot); e.scale = (s,) * 3; M = Mesh(); c = mat(col, .7, .1); M.box(c, (0, -.03, 0), (1.5, .04, 1.94)); open_ is True and M.box(c, (1.53, -.03, 0), (1.5, .04, 1.94)); M.box(c, (-.4, -.03, 1.0), (.5, .04, .16)); [ink(o, .014) for o in M.build("fd", e, .01)]; plane_img(img("file.png", .75, em=.05), 1.36, 1.8, e, (0, .0, 0), nx=1) if open_ else plane_img(img("file.png", .75), .01, .01, e, (0, -.02, 0), nx=1); return e
def photo(n, loc, rot=(90, 0, 0), s=1.0): e = empty("photo", None, loc, rot); e.scale = (s,) * 3; plane_img(img("photo_%s.png" % n, .5), 1.2, 1.5, e, nx=1); return e
