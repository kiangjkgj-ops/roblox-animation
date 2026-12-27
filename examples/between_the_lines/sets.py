"""The three places of episode 1: library, classroom, school front. Each function builds everything and returns handles for the shots."""
from bl import *
from bl import _new
rnd = random.Random
BOOK = ["#8c2f2f", "#2f4a7a", "#c08a3a", "#3f6b4f", "#6b3a5c", "#d8c8a0", "#a8542c", "#2c5a62", "#4a2c22", "#b8a078", "#7a1f36", "#5a6a8a", "#94783c", "#3a3048"]
def book_mats(): return [mat(c, .55, .12, 3) for c in BOOK]
def shelf_row(M, r, bm, gold, pages, x0, x1, y, z, h, d, side=1, skip=None):
    """a row of upright books from x0 to x1; spines at y"""
    x = x0
    while x < x1 - .12:
        w = r.uniform(.13, .34); bh = h * r.uniform(.68, .93); dp = d * r.uniform(.72, .95)
        if skip and skip[0] < x + w and x < skip[1]: x = skip[1]; continue
        if r.random() < .05: x += r.uniform(.2, .5); continue
        if r.random() < .06 and x < x1 - 1.0:
            for k in range(r.randint(2, 4)): M.box(r.choice(bm), (x + .45, y - side * dp / 2, z + .09 + k * .19), (.8, dp, .17), r.uniform(-6, 6))
            x += 1.0; continue
        m = r.choice(bm); t = r.uniform(-7, 7) if r.random() < .12 else 0; M.box(m, (x + w / 2, y - side * dp / 2, z + bh / 2), (w * .94, dp, bh), 0, ("Y", t)); M.box(pages, (x + w / 2, y - side * dp / 2 - side * .01, z + bh / 2 + .012), (w * .7, dp * .94, bh), 0, ("Y", t))
        if r.random() < .75:
            for q in ((.16, .80) if r.random() < .6 else (.5,)): M.box(gold, (x + w / 2, y + side * .003, z + bh * q), (w * .95, .012, .035 if r.random() < .6 else .09))
        x += w
def shelf_unit(seed, W=6, Hh=12, rows=6, D=1.1, double=True):
    r = rnd(seed); W2 = W / 2; wd, wt = wood("#7a4527", 2), wood("#8a5130", 0); M, B = Mesh(), Mesh(); bm = book_mats(); g = mat(GOLD, .3, .1, metal=.7); pg = mat("#efe4c8", .8); dd = D * (2 if double else 1)
    for q in (-1, 1): M.box(wd, (q * W2, 0, Hh / 2), (.26, dd + .1, Hh)); M.box(wd, (q * W2, dd / 2 + .06, Hh / 2), (.34, .1, Hh)); M.box(wd, (q * W2, -dd / 2 - .06, Hh / 2), (.34, .1, Hh))
    M.box(wt, (0, 0, Hh + .12), (W + .5, dd + .5, .3)); M.box(wt, (0, 0, Hh + .36), (W + .7, dd + .7, .18)); M.box(wt, (0, 0, .25), (W, dd + .12, .5)); (M.box(wood("#5e3520", 0), (0, 0, Hh / 2), (W, .08, Hh)) if double else M.box(wood("#5e3520", 0), (0, -D / 2, Hh / 2), (W, .08, Hh)))
    st = (Hh - .5) / rows
    for k in range(rows):
        z = .5 + k * st; M.box(wt, (0, 0, z), (W, dd, .12))
        for s in ((1, -1) if double else (1,)): shelf_row(B, r, bm, g, pg, -W2 + .2, W2 - .2, s * (dd / 2 - .10), z + .06, st - .2, D * .85, s)
    return [o.data for o in M.build("shelf", None, .025)] + [o.data for o in B.build("books", None, 0, smooth=False)], (M, B)
def inst(objs, loc, rot=0, parent=None):
    """cheap copies: same meshes, new place"""
    e = empty("i", parent, loc, (0, 0, rot))
    for o in objs:
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = e
    return e
def group(fn):
    """run a builder, return the objects it made"""
    old = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in old]
def leaves(seed, blobs, n, cols, size=.34, squash=.8):
    """foliage: thousands of small leaves on the skin of soft balls"""
    r = rnd(seed); M = Mesh(); ms = [mat(c, .7, .2, 1.2) for c in cols]; core = mat(shade(cols[0], .62), .9, .2)
    for (x, y, z, q) in blobs:
        M.ball(core, (x, y, z), q * .84, 12, (1, 1, squash))
        for _ in range(int(n * q * q)):
            u, v = r.uniform(-1, 1), r.uniform(0, 6.283); s = math.sqrt(1 - u * u); nrm = Vector((s * math.cos(v), s * math.sin(v), u)); p = Vector((x, y, z)) + Vector((nrm.x, nrm.y, nrm.z * squash)) * q * r.uniform(.82, 1.08); a = (nrm + Vector((r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(-.4, .9)))).normalized(); t = a.orthogonal().normalized(); b = a.cross(t); an = r.uniform(0, 6.28); t, b = t * math.cos(an) + b * math.sin(an), b * math.cos(an) - t * math.sin(an); k = size * r.uniform(.6, 1.2)
            M.add(r.choice(ms) if nrm.z > -.3 else ms[0], [p - t * k, p + b * k * .55, p + t * k, p - b * k * .55], [(0, 1, 2, 3)])
    return M.build("leaf", None, 0, smooth=False)
def tree(seed, cols, h=9, s=1.0):
    r = rnd(seed); M = Mesh(); bark = wood("#6a4632", 2, .85, coat=0); M.cyl(bark, (0, 0, 0), (.15, 0, h * .55), .5 * s, .3 * s); bl = [(0, 0, h * .8, 2.6 * s)]
    for k in range(6): a = k * 1.05 + r.uniform(0, .5); q = r.uniform(1.6, 2.6) * s; e = (q * math.cos(a), q * math.sin(a), h * r.uniform(.62, .86)); M.cyl(bark, (.1, 0, h * .42), e, .2 * s, .08 * s); bl.append(e + (r.uniform(1.5, 2.1) * s,))
    return M.build("trunk", None, .02) + leaves(seed, bl, 120, cols, .30 * s)
PINK = ["#d98ca4", "#f2b4c4", "#fbd3da", "#eaa2b6"]; GREEN = ["#4c7a34", "#6c9a3e", "#93b84c", "#5a8a3a"]
def plant(loc, s=1.0, seed=1, pot="#b8623c"):
    M = Mesh(); M.cyl(mat(pot, .6), (0, 0, 0), (0, 0, .9), .42, .58, 18); M.cyl(mat(shade(pot, 1.15), .6), (0, 0, .82), (0, 0, 1.0), .64, .64, 18); M.cyl(mat("#3a261c", .95), (0, 0, .9), (0, 0, 1.01), .5, .5, 14); r = rnd(seed); g = [mat(c, .45, .2, 2) for c in ("#3f7a3a", "#5a9a46", "#2f6434")]
    for k in range(16):
        a, L, up = r.uniform(0, 6.28), r.uniform(1.0, 1.9), r.uniform(.8, 1.9); d = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-d.y, d.x, 0)); vs = []; fs = []
        for i in range(6): u = i / 5; p = d * L * u * .75 + Vector((0, 0, 1 + up * math.sin(u * 2.1))); w = .24 * math.sin(math.pi * min(1, u * .85 + .13)); vs += [p - sd * w, p + sd * w]
        M.add(r.choice(g), vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)])
    for o in M.build("plant", None, .02, loc=loc): o.scale = (s, s, s)
def beam(c, e, w=2.2, k=.10, col="#ffdca0"):
    """a soft shaft of sunlight in the air"""
    m, nt, b = _new("beam"); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); tc = node(nt, "ShaderNodeTexCoord"); sp = node(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sp.inputs[0])
    f = lambda op, a, v=None: (lambda n: ([nt.links.new(q, n.inputs[i]) if hasattr(q, "links") or hasattr(q, "is_linked") else setattr(n.inputs[i], "default_value", q) for i, q in enumerate((a, v)) if q is not None], n.outputs[0])[1])(node(nt, "ShaderNodeMath", operation=op))
    s1 = f("SINE", f("MULTIPLY", sp.outputs[0], math.pi)); s2 = f("SINE", f("MULTIPLY", sp.outputs[1], math.pi)); q = f("MULTIPLY", f("MULTIPLY", f("POWER", s1, 1.5), s2), k)
    e1, t = node(nt, "ShaderNodeEmission"), node(nt, "ShaderNodeBsdfTransparent"); e1.inputs[0].default_value = lin(col); nt.links.new(q, e1.inputs[1]); a = node(nt, "ShaderNodeAddShader"); nt.links.new(e1.outputs[0], a.inputs[0]); nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], o.inputs[0])
    c, e = Vector(c), Vector(e); d = (e - c).normalized(); out = []
    for up in (Vector((0, 0, 1)), Vector((0, 1, 0))):
        s = d.cross(up).normalized() * w / 2; ob = Mesh().quad(m, c - s, c + s, e + s * 1.5, e - s * 1.5).build("beam", None, 0)[0]; out.append(ob)
        for a in ("visible_shadow", "visible_diffuse", "visible_glossy"): setattr(ob, a, False)
    return out, m
def backdrop(img_or_top, bot, y=None, x=None, k=1.0, z=(-10, 60), span=160):
    """glowing sky behind the windows"""
    m, nt, b = _new("sky"); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); e = node(nt, "ShaderNodeEmission"); g = node(nt, "ShaderNodeSeparateXYZ"); tc = node(nt, "ShaderNodeTexCoord"); nt.links.new(tc.outputs["UV"], g.inputs[0]); nt.links.new(ramp(nt, g.outputs[1], [(0, bot), (.75, img_or_top)]), e.inputs[0]); e.inputs[1].default_value = k; nt.links.new(e.outputs[0], o.inputs[0]); s = span / 2
    ob = Mesh().quad(m, *(((s, y, z[0]), (-s, y, z[0]), (-s, y, z[1]), (s, y, z[1])) if y is not None else ((x, -s, z[0]), (x, s, z[0]), (x, s, z[1]), (x, -s, z[1])))).build("sky", None, 0)[0]; ob.visible_shadow = False; ob.visible_diffuse = False; return e
# ================================================================ LIBRARY
SX, SY, SZ = 4.6, -1.0, 3.62        # the shelf bay with the astronomy book: face at x = SX, centre y, shelf height
def library(weather="rain", hero_gap=True, hide=False):
    """aisle along y; tall windows at y = -25 and along x = -19; the camera usually looks toward -y"""
    rain = weather == "rain"; eve = weather == "eve"; warm = "#ffc27a"
    fl = wood("#8f5a35", 1, .28, .62, .35); wl = mat("#e6d5b4" , .85, .06, .5); tr = wood("#6e3f25", 0); trz = wood("#6e3f25", 2); M = Mesh()
    M.box(fl, (0, -5, -.25), (44, 46, .5)); M.box(wl, (20.3, -5, 8), (.5, 46, 18)); M.box(mat("#d9c7a4", .9, .05, .5), (0, -5, 17.2), (44, 46, .5)); M.box(wl, (0, 17.6, 8), (44, .5, 18))
    for y in range(-24, 18, 7): M.box(tr, (0, y, 16.5), (42, .8, .9))
    for x in (-14, -7, 0, 7, 14): M.box(wood("#6e3f25", 1), (x, -5, 16.7), (.6, 46, .5))
    M.build("room", None, .04)
    def windows(horizontal, at, a0, a1, step, w=4.2, zb=2.6, zt=13.2):
        M = Mesh(); P = (lambda a, d, z: (a, at + d, z)) if horizontal else (lambda a, d, z: (at + d, a, z)); S = (lambda a, d, z: (a, d, z)) if horizontal else (lambda a, d, z: (d, a, z)); sg = 1; a = a0; tz = trz
        M.box(wl, P((a0 + a1) / 2, 0, zb / 2), S(a1 - a0 + 6, .76, zb)); M.box(wl, P((a0 + a1) / 2, 0, (zt + 17) / 2), S(a1 - a0 + 6, .76, 17 - zt)); M.box(tr, P((a0 + a1) / 2, .45, zb), S(a1 - a0 + 5, .9, .26))
        while a <= a1 + .01:
            for q in (-1, 1): M.box(wl, P(a + q * (step / 2 - (step - w) / 4), 0, 8), S((step - w) / 2, .7, 13)); M.box(tz, P(a + q * w / 2, .22, (zb + zt) / 2), S(.32, .5, zt - zb))
            M.box(tr, P(a, .22, zt), S(w + .3, .5, .34)); M.box(tr, P(a, .1, zt - 2.6), S(w, .2, .2))
            for q in (-.5, .5): M.box(tz, P(a + q * w / 1.5, .08, (zb + zt) / 2), S(.13, .16, zt - zb))
            for k in range(1, 4): M.box(tr, P(a, .08, zb + k * 2), S(w, .16, .12))
            a += step
        M.build("win", None, .03)
    windows(True, -25, -17.5, 17.5, 7); windows(False, -19.6, -21, 14, 7)
    if rain: sky = [backdrop("#7f93ae", "#b9c6d2", y=-60, k=1.0), backdrop("#7f93ae", "#b9c6d2", x=-60, k=.9)]
    elif eve: sky = [backdrop("#f6a56a", "#ffd08a", y=-60, k=1.9), backdrop("#f0a070", "#ffcf90", x=-60, k=1.9)]
    else: sky = [backdrop("#8fc3ee", "#ffe6bd", y=-60, k=2.0), backdrop("#8fc3ee", "#ffeac4", x=-60, k=2.2)]
    cols = [shade(c, .72) for c in GREEN] if rain else GREEN; t = tree(3, cols, 13, 1.7); T = [t]
    for k, (x, y, q) in enumerate(((-9, -37, 1), (4, -41, 1.15), (15, -36, .95), (-33, -14, 1.1), (-35, 2, 1), (-31, 12, .9))): e = inst(t, (x, y, -3), k * 70); e.scale = (q,) * 3
    for o in t: o.location.z = -200
    # shelves: two lines along the aisle, more behind
    units = [shelf_unit(k)[0] for k in (11, 12, 13)]; made = [[o for o in bpy.data.objects if o.data in u] for u in units]
    for g in made:
        for o in g: o.location.z = -100
    def put(g, x, y, rot):
        e = empty("sh", None, (x, y, 100 * 0), (0, 0, rot))
        for o in made[g % 3]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = e; c.location.z = 0
    for x0, n0 in ((-SX - 1.1, 0), (-13.6, 2), (13.6, 1)):
        for k, y in enumerate((-13, -7, -1, 5, 11)):
            if hide and x0 == -SX - 1.1 and y == -1: put(n0 + k, -10.2, -1, 0); continue      # an open bay with a divider: two hiding places
            put(n0 + k, x0, y, 90)
    for k, y in enumerate((-13, -7, 5, 11)): put(k + 1, SX + 1.1, y, 90)
    # hero bay (open back) at y = SY, x from SX
    M, B = Mesh(), Mesh(); r = rnd(77); wd, wt = wood("#7a4527", 2), wood("#8a5130", 1); bm = book_mats(); g, pg = mat(GOLD, .3, .1, metal=.7), mat("#efe4c8", .8); xc = SX + 1.1
    for q in (-1, 1): M.box(wd, (xc, SY + q * 3, 6), (2.3, .26, 12)); M.box(wd, (SX - .02, SY + q * 3, 6), (.1, .34, 12))
    M.box(wt, (xc, SY, 12.12), (2.7, 6.5, .3)); M.box(wt, (xc, SY, .25), (2.3, 6, .5)); Z = [.5, 2.1, SZ, 6.0, 7.9, 9.9]
    for z in Z: M.box(wt, (xc, SY, z), (2.2, 6, .12))
    M.build("hero", None, .025); BB = Mesh()
    for i, z in enumerate(Z):
        h = (Z + [12])[i + 1] - z; tmp = Mesh(); gap = ((-2.9, 2.9) if hide else (-.95, .95)) if z == SZ and hero_gap else None; shelf_row(tmp, r, bm, g, pg, -2.8, 2.8, 0, z + .06, min(h - .2, 1.9), 1.0, 1, gap)
        for m, (v, f, u) in tmp.d.items(): BB.add(m, [(SX + .12 - y, SY + x, zz) for x, y, zz in v], f)
        if z != SZ:
            tmp = Mesh(); shelf_row(tmp, r, bm, g, pg, -2.8, 2.8, 0, z + .06, min(h - .2, 1.9), 1.0, 1)
            for m, (v, f, u) in tmp.d.items(): BB.add(m, [(SX + 2.1 + y, SY - x, zz) for x, y, zz in v], f)
    if hero_gap and not hide:
        for y, h, w, t, c in ((-.72, 1.55, .26, 5, 1), (.70, 1.62, .30, -6, 6), (.98, 1.5, .2, 0, 9), (-1.0, 1.7, .22, 0, 3)): BB.box(bm[c], (SX + .62, SY + y, SZ + .06 + h / 2), (1.0, w, h), 0, ("X", t))
    BB.build("herobooks", None, 0, smooth=False)
    # reading corner by the windows
    M = Mesh(); tw = wood("#9a6038", 0, .3)
    M.box(tw, (0, -19.5, 2.5), (9, 3.4, .24)); [M.box(wood("#7a4527", 2), (x, y, 1.2), (.4, .4, 2.4)) for x in (-4, 4) for y in (-20.8, -18.2)]; M.box(tw, (0, -19.5, 2.2), (8.2, 2.8, .3))
    for x in (-2.6, 1.9): M.cyl(mat(GOLD, .25, .1, metal=.9), (x, -19.9, 2.6), (x, -19.9, 3.5), .06); M.cyl(mat(GOLD, .25, .1, metal=.9), (x, -19.9, 2.6), (x, -19.9, 2.7), .32, .28); M.cyl(emit("#ffca7a", 5), (x - .5, -19.9, 3.55), (x + .5, -19.9, 3.55), .09); M.cyl(mat("#1f7a4c", .15, .1, coat=1), (x - .62, -19.9, 3.68), (x + .62, -19.9, 3.68), .27, n=16)
    for x, y, a in ((3.5, -19.6, -20), (-3.8, -19.6, 30)):
        for k in range(3): M.box(bm[(k * 5 + int(x) + 4) % 14], (x + .03 * k, y, 2.7 + k * .2), (1.1, .8, .19), a + k * 9)
    M.box(mat("#8c2f38", .95, .2, 2), (0, -8, .02), (4.6, 30, .06)); [M.box(mat("#d9b36a", .95), (q * 2.05, -8, .035), (.16, 30, .06)) for q in (-1, 1)]
    for y in (-17, -9, -1, 7):                                      # hanging lamps
        for x in (0,): M.cyl(mat("#3a2a20", .5), (x, y, 11.8), (x, y, 16.4), .04, n=8); M.cyl(mat("#c9964a", .3, metal=.8), (x, y, 11.3), (x, y, 11.9), .75, .16, 18); M.ball(emit("#ffd08a", 9), (x, y, 11.2), .34, 12)
    M.cyl(wood("#a06a3c", 2), (-3.1, -9.6, 0), (-4.2, -9.6, 11), .1); M.cyl(wood("#a06a3c", 2), (-3.1, -8.4, 0), (-4.2, -8.4, 11), .1); [M.cyl(wood("#a06a3c", 1), (-3.1 - .1 * z, -9.6, z), (-3.1 - .1 * z, -8.4, z), .07) for z in range(1, 11)]
    M.build("reading", None, .03)
    for i, (x, y) in enumerate(((3.6, -16.7), (-3.7, -16.6), (-17.5, -9), (6.2, -22.8))): plant((x, y, 0), 1.35, i + 3)
    for k, x in enumerate((-2.2, 2.4)):                              # chairs
        M = Mesh(); c = wood("#8a5130", 2); M.box(c, (x, -17, 1.5), (1.6, 1.5, .18)); [M.box(c, (x + a, -17 + b, .75), (.16, .16, 1.5)) for a in (-.7, .7) for b in (-.65, .65)]; [M.box(c, (x, -16.35, z), (1.6, .12, .3)) for z in (2.2, 2.9, 3.6)]; [M.box(c, (x + a, -16.35, 2.6), (.16, .16, 2.4)) for a in (-.75, .75)]; M.build("chair", None, .03)
    # light
    if rain:
        world("#9fb2d0", .75); L = [area((0, -24.3, 8), (0, 0, 3), 30, 10, 2100, "#b4c8e8"), area((-18.8, -4, 8), (0, -4, 3), 34, 10, 1900, "#b4c8e8")]
        for y in (-17, -9, -1, 7): point((0, y, 10.7), 800, warm, .5)
        L.append(area((0, 13, 13), (0, -2, 3), 9, 8, 1300, "#ffd9ae")); L.append(area((12, -1, 14), (8, -1, 2), 5, 10, 300, "#ffd9ae")); su = None
    else:
        world("#ffe9c8", .95); su = sun((71.5, 0, -8), 8.5, "#ffbe74", 1.0); L = [area((0, -24.3, 8), (0, 0, 3), 30, 10, 2600, "#ffdca8"), area((-18.8, -4, 8), (0, -4, 3), 34, 10, 2400, "#ffdca8"), area((0, 13, 13), (0, -2, 3), 10, 8, 2300, "#ffe4c2"), area((11, -1, 14), (9, -1, 2), 5, 10, 900, "#ffdca8")]
        if eve:
            world("#ffd0a0", .62); su.data.energy = 9.5; su.data.color = lin("#ff9440")[:3]; su.rotation_euler = (R(76), 0, R(-6))
            for l, e in zip(L, (1700, 1500, 1500, 700)): l.data.energy = e; l.data.color = lin("#ffc080")[:3]
            for y in (-17, -9, -1): point((0, y, 10.7), 260, warm, .5)
        for x in (-3.5, 3.5): beam((x, -24.4, 12), (x + 2.4, -4, 3.6), 3.0, .17 if eve else .13, "#ffb868" if eve else "#ffdca0")
    return dict(sun=su, sky=sky, lights=L)
def astro(name="astro", s=1.0):
    """the astronomy book: spine at -y, cover readable from +x side... origin = bottom centre of the spine"""
    e = empty(name); w, d, h = .40, 1.12 * s, 1.55 * s; blue, pg = mat("#1c2654", .45, .15, 3), mat("#f0e4c6", .85); M = Mesh()
    for q in (-1, 1): M.box(blue, (q * (w / 2 - .03), -d / 2, h / 2), (.06, d, h))
    M.box(blue, (0, -.03, h / 2), (w, .07, h)); M.box(pg, (0, -d / 2 - .0, h / 2), (w - .12, d - .1, h - .12)); M.build("astro", e, .015)
    sp = img("spine.png", .4); cv = img("cover.png", .4); plane_img(sp, w * .94, h * .98, e, (0, .012, h / 2), nx=1); plane_img(cv, d * .97, h * .98, e, (w / 2 + .006, -d / 2, h / 2), (0, 0, -90), nx=1); plane_img(cv, d * .97, h * .98, e, (-w / 2 - .006, -d / 2, h / 2), (0, 0, 90), nx=1); return e
def rain_lines(n=260, box=((-18, 18), (-34, -26.5), (0, 16)), seed=3):
    r = rnd(seed); M = Mesh(); m, nt, b = _new("rain"); o = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); e, t, x = node(nt, "ShaderNodeEmission"), node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeMixShader"); e.inputs[0].default_value = lin("#e6f0ff"); e.inputs[1].default_value = 1.3; x.inputs[0].default_value = .5; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); out = []
    H_ = box[2][1] - box[2][0]
    for _ in range(n):
        x_, y, z = [r.uniform(*q) for q in box]; L = r.uniform(.7, 1.6)
        for dz in (0, H_): M.add(m, [(x_ - .016, y, z + dz), (x_ + .016, y, z + dz), (x_ + .10, y, z + L + dz), (x_ + .07, y, z + L + dz)], [(0, 1, 2, 3)])
    ob = M.build("rain", None, 0, smooth=False)[0]; ob.visible_shadow = ob.visible_diffuse = False; return ob, H_
# ================================================================ CLASSROOM
NX, MX, DY = 6.6, 3.1, 0.0         # Noah's and Mira's desks (x), desk line (y)
def desk(x, y, bag=None):
    M = Mesh(); t = wood("#c8935a", 0, .35, coat=.3); st = mat("#8b949c", .35, .08, metal=.7); y0 = y + 1.7
    M.box(t, (x, y0, 2.36), (2.9, 1.9, .14)); M.box(mat("#6f7880", .4, metal=.5), (x, y0, 2.1), (2.5, 1.5, .34)); [M.box(st, (x + a, y0 + b, 1.05), (.13, .13, 2.1)) for a in (-1.25, 1.25) for b in (-.75, .75)]; [M.box(st, (x + a, y0, .12), (.13, 1.6, .13)) for a in (-1.25, 1.25)]
    M.box(t, (x, y - .05, .84), (1.9, 1.7, .13)); [M.box(st, (x + a, y + b, .42), (.12, .12, .84)) for a in (-.85, .85) for b in (-.75, .7)]; [M.box(st, (x + a, y - .78, 1.6), (.12, .12, 1.7)) for a in (-.85, .85)]; M.box(t, (x, y - .72, 2.1), (1.9, .12, .75))
    if bag: M.box(mat(bag, .6, .2), (x - 1.62, y0, 1.35), (.36, 1.1, 1.3)); M.box(mat(shade(bag, .7), .6), (x - 1.62, y0, 1.75), (.42, 1.14, .35)); M.box(mat(GOLD, .3, metal=.8), (x - 1.62, y0 + .59, 1.6), (.12, .04, .12))
    M.build("desk", None, .03)
def pencils(x, y, seed=0, z=2.44):
    r = rnd(seed); M = Mesh(); M.box(mat(["#c8554a", "#3f6f9a", "#e0a848", "#4f8a62"][seed % 4], .7, .15), (x, y, z + .10), (1.0, .32, .2), r.uniform(-20, 20)); c = ["#e8b83a", "#3a78b0", "#d0463e"]
    for k in range(2): a = r.uniform(0, 180); d = Vector((math.cos(R(a)), math.sin(R(a)), 0)) * .45; p = Vector((x + .2 + k * .2, y - .45 - .2 * k, z + .04)); M.cyl(mat(c[(k + seed) % 3], .4), p - d, p + d, .035, n=6); M.cyl(mat("#efd2a4", .6), p + d, p + d * 1.22, .035, .006, 6)
    M.build("pen", None, .02)
def classroom(mood="day", skip=()):
    """students face +y; windows on x = +10; lockers and notice board on the back wall y = -13"""
    M = Mesh(); fl = wood("#c08a56", 1, .25, .55, .45); wl = mat("#f3e7cb", .85, .05, .4); wa = wood("#a86f42", 2, .45); wf = mat("#f4efe2", .5, .04); al = mat("#c9ced2", .3, metal=.6)
    M.box(fl, (-3, 0, -.25), (28, 34, .5)); M.box(wl, (-3, -13.3, 6), (28, .5, 13)); M.box(wl, (-16.6, 0, 6), (.5, 34, 13)); M.box(mat("#f6f0e2", .9, .03), (-3, 0, 11.6), (28, 34, .4)); M.box(wa, (-3, -13.0, 1.6), (27, .12, 3.2)); M.box(wa, (-3, -12.95, 3.25), (27, .24, .2)); M.box(wl, (-3, 15.5, 6), (28, .5, 13))
    for y in (-9, -3, 3, 9): M.box(mat("#e6dcc6", .8), (-3, y, 11.2), (27, .5, .5)); M.box(emit("#fff2d8", 1.6), (-3, y + 3, 11.3), (9, .5, .12)); M.box(wf, (-3, y + 3, 11.38), (9.4, .9, .1))
    # windows
    M.box(wl, (10.3, 0, 1.25), (.6, 34, 2.5)); M.box(wl, (10.3, 0, 11), (.6, 34, 1.6)); M.box(wood("#b07a4a", 1), (9.9, 0, 2.55), (.9, 32, .2))
    for y in range(-14, 16, 4): M.box(wl if y % 8 else wl, (10.3, y, 6), (.6, .5, 8)); 
    for y in range(-12, 16, 4): M.box(wf, (10.2, y, 6.4), (.18, .16, 7.6)); M.box(wf, (10.2, y, 7.9), (.18, 3.6, .16)); [M.box(wf, (10.2, y + q * 1.72, 6.4), (.2, .16, 7.6)) for q in (-1, 1)]; M.box(wf, (10.2, y, 2.75), (.2, 3.6, .18)); M.box(wf, (10.2, y, 10.1), (.2, 3.6, .18))
    # back: lockers, notice board, clock, posters
    lk = [mat(c, .45, .1) for c in ("#7f9db4", "#8aa8bd", "#7694ac")]; r = rnd(5)
    for i in range(14):
        for j in range(2): x = 9.0 - i * 1.55; M.box(lk[(i * 2 + j * 3) % 3], (x, -12.3, 1.35 + j * 2.4), (1.46, 1.2, 2.3)); [M.box(mat("#4c6476", .6), (x, -11.68, 1.9 + j * 2.4 + k * .14), (.7, .03, .05)) for k in range(3)]; M.box(al, (x - .5, -11.66, 1.25 + j * 2.4), (.10, .10, .3)); M.box(mat("#fbf6e6", .7), (x, -11.68, 1.55 + j * 2.4), (.4, .03, .16))
    M.box(wood("#a86f42", 0), (-1.5, -12.3, 5.02), (21.8, 1.4, .16)); M.box(wood("#8a5633", 0), (.5, -13.0, 8.0), (11.4, .14, 3.9)); M.box(mat("#b98d5a", .95, .15, 5), (.5, -12.94, 8.0), (11, .12, 3.5))
    for k in range(9): c = ["#fbf4df", "#f4d9a0", "#cfe3ea", "#f0c4b8", "#d9e8c4"][k % 5]; x = 5.2 - k * 1.17; w = r.uniform(.8, 1.0); M.box(mat(c, .8, .04), (x, -12.85, 7.2 + (k % 2) * 1.35), (w, .03, 1.15), 0, ("Y", r.uniform(-4, 4))); [M.box(mat("#8a8078", .8), (x, -12.83, 7.0 + (k % 2) * 1.35 + q * .16), (w * .7, .02, .03)) for q in range(4)]; M.ball(mat("#d0463e", .3), (x, -12.8, 7.7 + (k % 2) * 1.35), .06, 8)
    for x, m in ((-3.6, "#c8554a"), (-5.6, "#e0a848"), (4.6, "#4f8a62"), (8, "#3f6f9a")): M.box(mat(m, .7, .15), (x, -12.3, 5.45), (1.3, .8, .7), r.uniform(-15, 15))
    M.ball(mat("#4d86b8", .3, .5, 3), (2.4, -12.3, 6.0), .55, 16); M.cyl(mat(GOLD, .3, metal=.8), (2.4, -12.3, 5.1), (2.4, -12.3, 5.5), .3, .08)
    M.build("room", None, .025)
    for nm, x, z in (("astro", -7.4, 8), ("fest", -10, 8.1), ("music", 8.0, 8.1)): plane_img(img("poster_%s.png" % nm, .5), 2.1, 2.97, None, (x, -12.98, z))
    cl = empty("clock", None, (-12.6, -12.9, 9)); M = Mesh(); M.cyl(mat("#3a3036", .4), (0, 0, 0), (0, .16, 0), .95, n=28); M.build("c", cl, .03); plane_img(img("clock.png", .4), 1.36, 1.36, cl, (0, .19, 0), nx=1)
    # curtains
    cm = mat("#fdf6e8", .9, .04); 
    for y in (-13.4, -5.6, 2.4, 10.4):
        vs = []; n = 26
        for i in range(n + 1): a = i / n * 1.7; vs += [(9.72 + .13 * math.sin(i * 1.9), y + a, 10.2), (9.70 + .2 * math.sin(i * 1.9 + .4), y + a * .82, 2.9)]
        Mesh().add(cm, vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]).build("curt", None, 0)
    # desks
    for i, x in enumerate((NX, MX, -2.6, -7.2, -11.8)):
        for j, y in enumerate((-8.4, -4.2, DY, 4.6)):
            if j == 3 and x in (NX, MX) or (i, j) in skip: continue
            desk(x, y, ["#7a3a34", "#2f4a6a", "#5a4632", None, "#3f6b4f"][(i * 3 + j) % 5])
            if not (y == DY and x in (NX, MX)): pencils(x + .5, y + 1.9, i + j)
    M = Mesh()
    for x, y, s in ((MX, -4.2, 1), (-2.6, DY, 2), (NX, -4.2, 3), (-7.2, -4.2, 4)): bm = book_mats(); [M.box(bm[(s * 3 + k) % 14], (x - .7, y + 1.7, 2.5 + k * .17), (1.0, .75, .16), s * 11 + k * 7) for k in range(3)]
    M.box(wood("#8a5633", 0), (-2, 15.2, 6.3), (17.6, .2, 7.6)); M.box(wood("#a86f42", 0), (-2, 14.8, 2.5), (17.6, .7, .16)); [M.box(mat(c, .8), (-6 + k * .9, 14.8, 2.63), (.5, .1, .1)) for k, c in enumerate(("#ffffff", "#f6d97a", "#f2a0a0"))]; M.box(wood("#b07a4a", 0), (-2, 12.2, 1.9), (4.2, 1.7, 3.8)); bpl = plane_img(img("board.png", .8), 17, 7.2, None, (-2, 15.05, 6.35), (0, 0, 180), nx=1)
    M.build("bk", None, .015); plant((9.4, -11, 2.65), .8, 5); plant((9.4, 5.9, 2.65), .62, 8, "#d8c8a8")
    # outside
    backdrop(*dict(day=("#8cc4f0", "#fff0cc"), cool=("#a9b8cc", "#d4dce6"), sunset=("#e88a6a", "#ffd07a"))[mood], x=60, k=dict(day=2.3, cool=1.2, sunset=2.1)[mood]); t = tree(5, PINK, 12, 1.6)
    for k, (x, y, q) in enumerate(((17.5, -9, 1), (19, 0, 1.1), (18, 9, 1), (27, -17, 1.2), (28, 5, 1.2))): e = inst(t, (x, y, -3.2), k * 77); e.scale = (q,) * 3
    for o in t: o.location.z = -200
    wk, wc, sr, se, sc, (a1, a2, a3), ac, bk, bc = dict(day=("#ffe8c8", .7, (52, 0, 118), 6.5, "#ffc684", (1500, 620, 420), ("#ffe2b4", "#fff0da", "#ffeed6"), .05, "#ffdca0"),
        cool=("#b8c6e0", .62, (48, 0, 112), 1.2, "#cfdcf0", (1500, 420, 300), ("#c6d6f2", "#dfe6f4", "#d6deee"), .015, "#d8e4ff"),
        sunset=("#ffbe92", .42, (70, 0, 104), 9.5, "#ff8a3c", (1500, 230, 170), ("#ffb878", "#ffd2a8", "#ffc8a0"), .11, "#ffac5c"))[mood]
    world(wk, wc); sun(sr, se, sc, 1.3); area((9.4, 0, 6.4), (-4, 0, 2), 28, 7, a1, ac[0]); area((-4, 11, 10.8), (0, -2, 3), 14, 6, a2, ac[1]); area((-12, -2, 10.8), (-2, -4, 2), 8, 14, a3, ac[2])
    for y in (-8, -4, 0, 4): beam((9.8, y, 9.4), (-.5 if mood != "sunset" else -4, y - 1.5, -.5 if mood != "sunset" else 2), 2.4, bk, bc)
# ================================================================ SCHOOL FRONT
def school():
    M = Mesh(); cr, cd, wh, rf = mat("#f1dfba", .85, .07, .35), mat("#d9bf92", .85, .08, .4), mat("#fbf4e4", .6, .04), mat("#8a4a3c", .7, .15); gl = mat("#5f86a6", .08, .25, .25, spec=.8); lit = emit("#ffcf86", 1.7); br = mat("#b5694a", .85, .2, 1.5); r = rnd(8)
    # main block x -34..34, front face y = 0, four floors
    FH = 5.4; M.box(cr, (0, -7, 11.2), (68, 14, 22.4)); M.box(br, (0, .06, 1.4), (68.3, .3, 2.8)); M.box(wh, (0, -7, 22.7), (69.2, 15.2, .7)); M.box(cd, (0, -7, 23.3), (68.6, 14.6, .5))
    for f in range(4):
        z = 1.0 + f * FH; M.box(wh, (0, .14, z + 4.75), (68.4, .5, .42)) if f < 3 else None
        for k in range(15):
            x = -31.5 + k * 4.5
            if abs(x) < 5: continue
            hero = f == 2 and k == 9; g = lit if hero or r.random() < .2 else gl; M.box(g, (x, .02, z + 2.6), (3.5, .12, 2.9)); [M.box(wh, (x + q, .16, z + 2.6), (.14, .16, 2.9)) for q in (-1.75, 0, 1.75)]; [M.box(wh, (x, .16, z + 2.6 + q), (3.6, .16, .14)) for q in (-1.45, .55, 1.45)]; M.box(cd, (x, .32, z + 1.05), (3.9, .5, .2)); M.box(mat("#fff4de", .9), (x - 1.15 + .3 * (k % 2), .09, z + 2.7), (.8, .05, 2.7)) if g is not gl or r.random() < .5 else None
        for k in range(16): x = -33.7 + k * 4.5; M.box(cd, (x, .2, 11.6), (.5, .5, 21.6)) if f == 0 and abs(x) > 5 else None
    # centre with clock and entrance
    M.box(wh, (0, .5, 13.5), (10.4, 2.4, 27)); M.box(cr, (0, 1.75, 14.2), (8.8, .3, 22)); M.box(rf, (0, .2, 27.4), (12, 4.4, .7))
    for i in range(6): M.box(rf, (0, .2, 28 + i * .55), (11 - i * 1.7, 3.8 - i * .55, .58))
    for f in (1, 2, 3): [(M.box(gl, (x, 1.86, 3.4 + f * FH), (2.1, .1, 3.2)), M.box(wh, (x, 1.98, 3.4 + f * FH), (.12, .12, 3.2)), M.box(wh, (x, 1.98, 3.4 + f * FH + .5), (2.1, .12, .12))) for x in (-2.7, 0, 2.7)]
    M.cyl(mat(GOLD, .3, metal=.7), (0, 1.9, 24.4), (0, 2.15, 24.4), 1.85, n=32)
    M.box(wh, (0, 5, 5.0), (13, 7.4, .7)); M.box(rf, (0, 5, 5.5), (13.6, 8, .35)); [M.cyl(wh, (x, 7.8, 0), (x, 7.8, 4.8), .38, n=16) for x in (-5.4, -1.9, 1.9, 5.4)]; M.box(emit("#ffd894", 1.5), (0, 1.95, 2.3), (7.4, .1, 3.8)); [M.box(wood("#7a4527", 2), (x, 2.05, 2.3), (.24, .2, 3.9)) for x in (-3.7, -1.85, 0, 1.85, 3.7)]; [M.box(mat("#cfc4b0", .8), (0, 7.8 + k * .8, .5 - k * .16), (14 + k, 2, .2)) for k in range(3)]
    for x in range(-33, 34, 3): M.box(wh, (x, -.4, 24.3), (.12, .12, 1.6))
    for z in (24.2, 25.0): M.box(wh, (0, -.4, z), (67, .1, .1))
    # side wing
    M.box(cr, (-38, 12, 8.6), (12, 40, 17.2)); M.box(wh, (-38, 12, 17.5), (13, 41, .6)); [(M.box(gl, (-31.95, -4 + k * 4.4, 3.4 + f * FH), (.1, 3.2, 2.8)), M.box(wh, (-31.85, -4 + k * 4.4, 3.4 + f * FH), (.14, .14, 2.8)), M.box(wh, (-31.85, -4 + k * 4.4, 3.9 + f * FH), (.14, 3.2, .14))) for k in range(8) for f in range(3)]
    # ground
    M.box(mat("#86a84e", .95, .22, .5), (0, 40, -.3), (170, 130, .5)); 
    pv = [mat(c, .85, .14, 2) for c in ("#dcc4a0", "#cfb18a", "#e6d2b0", "#c9a47c")]
    for i in range(-4, 4):
        for j in range(28): M.box(pv[r.randrange(4)], (i * 1.55 + .78 + (.39 if j % 2 else -.39), 10.5 + j * 2.0, 0), (1.49, 1.93, .16))
    M.box(pv[1], (0, 12, -.03), (58, 7.4, .12)); [M.box(wh, (q * 6.9, 40, .12), (.4, 54, .4)) for q in (-1, 1)]
    # gate
    for q in (-1, 1): M.box(br, (q * 8.2, 66, 2.6), (2, 2, 5.2)); M.box(wh, (q * 8.2, 66, 5.4), (2.5, 2.5, .45)); M.ball(emit("#ffdf9e", 3), (q * 8.2, 66, 6.2), .6, 14); M.box(br, (q * 30, 66, 1.3), (42, .9, 2.6)); M.box(wh, (q * 30, 66, 2.75), (42, 1.2, .3))
    for q in (-1, 1):                                               # benches and lamps
        for y in (24, 40, 54): M.box(wood("#a86f42", 1), (q * 9, y, 1.0), (1.2, 4.4, .16)); M.box(wood("#a86f42", 1), (q * 9.6, y, 1.9), (.14, 4.4, .9)); [M.box(mat("#3c3c44", .5, metal=.5), (q * 9.1, y + a, .5), (1, .2, 1)) for a in (-1.7, 1.7)]
        for y in (18, 33, 48): M.cyl(mat("#3c3c44", .5, metal=.5), (q * 7.9, y, 0), (q * 7.9, y, 5.6), .12); M.ball(emit("#ffe0a0", 3), (q * 7.9, y, 6), .45, 14)
    for q in (-1, 1): leafy = [(q * (12 + k * 2.1), 5.2, .9, 1.35) for k in range(10)]; leaves(int(q) + 20, leafy, 60, GREEN, .26)
    fc = ["#e86a6a", "#f6c04c", "#fbf2e4", "#d87ab0"]
    for q in (-1, 1):
        for k in range(150): x, y = q * r.uniform(7.6, 8.6) + 0, r.uniform(14, 62); M.ball(mat(fc[k % 4], .7), (q * r.uniform(12, 30), 6.8 + r.uniform(0, 1.3), .5 + r.uniform(0, .25)), .18, 6)
    M.build("school", None, .05, 1); plane_img(img("clock.png", .5), 2.75, 2.75, None, (0, 2.2, 24.4), nx=1)
    t1, t2 = tree(5, PINK, 10, 1.45), tree(9, PINK, 9, 1.3); g = tree(4, GREEN, 11, 1.7)
    for k in range(5): inst(t1 if k % 2 else t2, (-13.5, 17 + k * 11, 0), k * 80); inst(t2 if k % 2 else t1, (13.5, 17 + k * 11, 0), k * 50 + 20)
    for k in range(18): inst(g, (-90 + k * 10.5, -26 - (k * 7 % 13), -1), k * 67)
    for k in range(6): inst(g, (28 + k * 9, 14 + (k * 17 % 40), 0), k * 40); inst(g, (-52 - k * 6, 20 + (k * 13 % 40), 0), k * 35)
    for q in (t1, t2, g):
        for o in q: o.location.z = -200
    # far town and hills
    M = Mesh()
    for k in range(120): x, y = r.uniform(-200, 200), -r.uniform(55, 170); h = r.uniform(5, 16); M.box(mat(["#e8d6b8", "#d8b898", "#c9c4c0", "#efe0c8"][k % 4], .9), (x, y, h / 2 - 3), (r.uniform(8, 14), 9, h), r.uniform(-20, 20)); M.box(mat(["#a8584a", "#7a6a70", "#8a5a48"][k % 3], .9), (x, y, h - 2.6), (r.uniform(9, 14), 10, .9))
    for k in range(13): M.ball(emit(["#c3b4c6", "#d3bfc6", "#b4adc6"][k % 3], .8), (-360 + k * 60, -330 - (k * 37 % 50), -40), 78 + (k * 29 % 30), 40, (1.9, .6, 1))
    M.build("town", None, 0)
    # sunrise sky
    w = bpy.context.scene.world; nt = w.node_tree; b = nt.nodes["Background"]; tc = node(nt, "ShaderNodeTexCoord"); sp = node(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); mp = node(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.4, 1.4, 6); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); n = noise(nt, mp.outputs[0], 2.2, 6, .3); base = ramp(nt, sp.outputs[2], [(0, "#ffd9a0"), (.10, "#ffc9a4"), (.26, "#d9bcd0"), (.55, "#8fb4e0"), (1, "#5a8cc8")]); cl = ramp(nt, n, [(.50, "#000000"), (.64, "#ffffff")]); x = node(nt, "ShaderNodeMix", data_type="RGBA"); q = node(nt, "ShaderNodeMath", operation="MULTIPLY"); q.inputs[1].default_value = .75; nt.links.new(cl, q.inputs[0]); nt.links.new(q.outputs[0], x.inputs[0]); nt.links.new(base, x.inputs[6]); x.inputs[7].default_value = lin("#fff0dc"); nt.links.new(x.outputs[2], b.inputs[0]); b.inputs[1].default_value = .95
    sun((64, 0, 128), 5.2, "#ffb46a", 1.6)
# ================================================================ CAFETERIA
def carton(kind="choc", parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """little milk carton, label on +y and -y, origin = bottom centre"""
    e = empty("milk", parent, loc, rot); e.scale = (s,) * 3; M = Mesh(); w, h = .33, .86; c = mat(dict(choc="#7a4c32", straw="#e88096", plain="#5a96c8")[kind], .4, .05); wh = mat("#fbf3e4", .5, .03)
    M.box(wh, (0, 0, h / 2), (w * 2, w * 2, h)); M.add(c, [(-w, -w, h), (w, -w, h), (w, w, h), (-w, w, h), (-w, 0, h + .3), (w, 0, h + .3)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]); M.box(c, (0, 0, h + .36), (w * 2, .06, .16)); O = M.build("milk", e, .015)
    im = img("carton_%s.png" % kind, .45)
    for y, a in ((w + .006, 0), (-w - .006, 180)): plane_img(im, w * 1.96, h * .98, e, (0, y, h / 2), (0, 0, a), nx=1)
    for x, a in ((w + .006, -90), (-w - .006, 90)): plane_img(im, w * 1.96, h * .98, e, (x, 0, h / 2), (0, 0, a), nx=1)
    for o in O: ink(o, .012)
    return e
def tray(x, y, z, seed=0, rot=0):
    M = Mesh(); r = rnd(seed); c = Vector((x, y, z)); M.box(mat(["#c8745a", "#5f8f8a", "#d9a850"][seed % 3], .5), c + Vector((0, 0, .05)), (1.7, 1.15, .09), rot); q = lambda a, b, h=0: tuple(c + Matrix.Rotation(R(rot), 3, "Z") @ Vector((a, b, .1 + h))); wh = mat("#fdf8ee", .25, .03, coat=.5)
    M.cyl(wh, q(-.38, 0), q(-.38, 0, .1), .26, .42, 18); M.ball(mat("#fff8ea", .8, .06), q(-.5, .05, .12), .24, 10, (1, 1, .6)); M.ball(mat("#b06a2c", .4, .2), q(-.24, -.04, .1), .24, 10, (1, 1, .45)); M.cyl(mat("#7a2f2a", .35), q(.38, .24), q(.38, .24, .2), .16, .22, 14); M.cyl(mat("#d9b070", .3), q(.38, .24, .2), q(.38, .24, .21), .19, .19, 14); M.cyl(mat("#a8d8ee", .1, coat=1), q(.55, -.25), q(.55, -.25, .42), .12, .14, 12); M.box(mat("#e8dcc0", .5), q(.1, -.44, .02), (.9, .05, .04), rot + 4)
    M.build("tray", None, .015)
def cafeteria(front=False):
    """the drinks cooler stands at the origin (shelf z = 3.0, open toward +y); the hall lies behind the students at +y"""
    M = Mesh(); fl = mat("#e6d3b2", .35, .1, .4, coat=.3); wl = mat("#f6ead0", .85, .05, .4); wa = mat("#6fa08e", .5, .08); wd = wood("#b87f4c", 0); st = mat("#8b949c", .35, .08, metal=.7); wh = mat("#eef2f2", .35, .03); r = rnd(6)
    M.box(fl, (0, 14, -.25), (44, 46, .5)); [M.box(mat("#d2b88e", .4, .1), (x, y, .003), (1.96, 1.96, .01)) for x in range(-20, 21, 2) for y in range(2, 34, 2) if (x + y) % 4 == 0]
    M.box(wl, (0, 36.5, 7), (44, .5, 15)); M.box(wa, (0, 36.2, 1.7), (44, .2, 3.4)); M.box(wl, (-20.4, 14, 7), (.5, 46, 15)); M.box(mat("#fbf3e2", .9), (0, 14, 13.6), (44, 46, .4)); front and (M.box(wl, (0, -3.2, 7), (44, .5, 15)), M.box(wa, (0, -2.92, 1.7), (44, .06, 3.4)))
    for y in range(4, 36, 6): M.box(wd, (0, y, 13.1), (44, .7, .7)); [(M.cyl(mat("#3a3a40", .5), (x, y, 10.4), (x, y, 13), .04, n=6), M.cyl(mat("#d98a4a", .4, .08), (x, y, 9.7), (x, y, 10.5), .85, .2, 18), M.ball(emit("#ffe2a8", 6), (x, y, 9.75), .32, 10)) for x in (-9, 0, 9)]
    # sunny window wall at +x
    M.box(wl, (20.4, 14, 1.2), (.5, 46, 2.4)); M.box(wl, (20.4, 14, 12.4), (.5, 46, 2.4))
    for y in range(-6, 38, 5): M.box(wl, (20.4, y, 7), (.5, .8, 9)); M.box(wd, (20.2, y + 2.5, 6.8), (.2, .18, 9)); [M.box(wd, (20.2, y + 2.5, z), (.2, 4.4, .18)) for z in (2.5, 8.2, 11.1)]
    # long tables and stools
    for i, x in enumerate((-8.5, 0, 8.5)):
        for j, y in enumerate((9.5, 17, 24.5)):
            if front and x == 0 and j < 2: continue
            M.box(wood("#cf9c64", 0, .35, coat=.3), (x, y, 2.4), (6.4, 2.6, .18)); [M.box(st, (x + a, y, 1.2), (.2, 1.8, 2.3)) for a in (-2.6, 2.6)]
            for a in (-1.7, 1.7):
                for b in (-2.2, 2.2): M.cyl(mat(["#c8745a", "#6fa08e", "#d9a850"][(i + j) % 3], .45), (x + a, y + b, 1.3), (x + a, y + b, 1.46), .7, n=18); M.cyl(st, (x + a, y + b, 0), (x + a, y + b, 1.3), .09); M.cyl(st, (x + a, y + b, 0), (x + a, y + b, .08), .5, n=16)
                tray(x + a, y - .55, 2.5, i * 3 + j, 0); tray(x + a, y + .55, 2.5, i + j + 1, 180)
    M.build("hall", None, .03)
    for k, x in enumerate((-15.5, -12.2, 12.6, 15.9)):                  # drinks machines on the back wall
        M = Mesh(); M.box(mat(("#a83a32", "#2f5f94")[k % 2], .4, coat=.3), (x, 35.2, 3.6), (3, 1.9, 7.2)); M.build("vend", None, .1); plane_img(img("vend_%s.png" % "ab"[k % 2], .35, em=.35), 2.8, 7.0, None, (x, 34.22, 3.65), (0, 0, 180), nx=1)
    for nm, x in (("fest", -6), ("music", 0), ("read", 6)): plane_img(img("poster_%s.png" % nm, .5), 2.6, 3.7, None, (x, 36.05, 7), (0, 0, 180))
    for x, y, q in ((-18.5, 33.5, 1.7), (18.4, 33.5, 1.7), (-18.4, 6, 1.6), (18.4, 5, 1.5)): plant((x, y, 0), q, int(x) % 7)
    # the cooler
    M = Mesh(); fr = mat("#dfe6e8", .3, .03, metal=.2); 
    if not front:
        for q in (-1, 1): M.box(fr, (q * 2.9, .1, 4), (.4, 2.4, 9))
        for z in (3.0, 5.75): M.box(fr, (0, .1, z - .07), (5.6, 2.2, .14)); M.box(emit("#eaf6ff", 2.2), (0, .9, z - .2), (5.2, .1, .06))
        for x in (-2.2, -1.45, 1.45, 2.2): pass
    else:
        M.box(fr, (0, -1.6, 3.8), (6.4, 2.2, 7.6)); M.box(mat("#33505a", .3), (0, -.6, 4.2), (5.6, .5, 6)); M.box(mat("#b8443c", .4), (0, -.42, 7.0), (5.9, .2, .9)); [M.box(fr, (0, -.45, z), (5.6, .8, .1)) for z in (1.6, 3.0, 4.6)]
        M.box(wood("#8a5633", 0), (-9.2, -2.7, 7.2), (8.6, .2, 4.6)); M.box(wh, (9.5, -1.8, 1.6), (10, 2.2, 3.2)); M.box(fr, (9.5, -1.8, 3.25), (10.3, 2.4, .14))
    M.build("cooler", None, .04)
    if front:
        plane_img(img("menu.png", .7), 8, 4, None, (-9.2, -2.55, 7.2), nx=1); [tray(6.4 + k * 2.1, -1.7, 3.3, k) for k in range(4)]
        for j, z in enumerate((1.65, 4.65)): [carton(("straw", "plain")[(i + j) % 2], None, (-2.2 + i * .88, -.42, z), (0, 0, r.uniform(-8, 8)), .95) for i in range(6)]
    else:
        pass
        for i in range(7): carton(("plain", "straw", "straw")[i % 3], None, (-2.25 + i * .75, .3, 5.75), (0, 0, 8 * (i % 3)))
    backdrop("#8cc4f0", "#fff4d8", x=60, k=2.3); t = tree(5, GREEN, 12, 1.6)
    for k, (x, y, q) in enumerate(((28, 4, 1), (30, 14, 1.15), (28, 25, 1), (36, 33, 1.2))): e = inst(t, (x, y, -3), k * 77); e.scale = (q,) * 3
    for o in t: o.location.z = -200
    world("#fff0d8", .8); sun((54, 0, 122), 5.5, "#ffd296", 1.3); area((19.6, 14, 7), (0, 12, 2), 40, 8, 2600, "#ffeacb"); area((0, 16, 13), (0, 12, 2), 26, 20, 1900, "#fff2de"); area((-1, 9 if front else 1.6, 8 if front else 8.4), (0, 4 if not front else 0, 3.6), 6, 3, 520 if front else 330, "#fff0dc")
    if not front: area((0, -1.5, 5.4), (0, 4, 4.2), 5, 1.4, 120, "#eef7ff")
    [beam((19.8, y, 10.5), (8, y - 2, 0), 3, .05) for y in (6, 14, 22)]
# ================================================================ MIRA'S BEDROOM (evening)
def bedroom():
    """bed along x with the headboard at x = -5; Mira sits against it facing +x; camera from +x/+y"""
    M = Mesh(); wl = mat("#8f86ae", .9, .06, .4); wd = wood("#8a5a38", 0); wz = wood("#8a5a38", 2); fl = wood("#7a4c30", 0, .4, .5, .4); sh = cloth("#f0dccb"); du = cloth("#b98aa4"); r = rnd(9)
    M.box(fl, (0, 2, -.25), (24, 20, .5)); M.box(wl, (-6.2, 2, 6), (.4, 20, 13)); M.box(wl, (0, -5.2, 6), (24, .4, 13)); M.box(mat("#d9cfe0", .9), (0, 2, 12), (24, 20, .3)); M.box(mat("#f2e6ea", .6), (0, -4.95, .4), (24, .1, .8))
    M.box(wz, (-5.8, 0, 2.6), (.4, 6.4, 5.2)); M.box(wd, (0, 0, .8), (11.4, 6.2, .9)); M.box(sh, (0, 0, 1.55), (11, 6, .8)); M.build("bedroom", None, .06)
    M = Mesh(); M.box(du, (3.2, 0, 1.95), (5.0, 6.5, .5)); M.box(sh, (.75, 0, 2.2), (.9, 6.5, .22)); M.box(du, (-.75, .3, 2.3), (3.7, 4.6, 1.5)); M.build("duvet", None, .28, 4); M = Mesh(); [M.box(cloth(c), (-5.2 + .15 * k, y, 3.0), (.9, 2.6, 1.8), 0, ("Y", -14)) for k, (y, c) in enumerate(((-1.6, "#f6e9dc"), (1.6, "#e6b7bf")))]; M.build("pillow", None, .3, 5)
    M = Mesh(); M.box(wd, (-4.6, -3.95, 1.5), (2.2, 2.2, 3.0)); M.box(wood("#a8734a", 0), (-4.6, -3.95, 3.06), (2.5, 2.5, .16)); [M.box(wood("#a8734a", 1), (-3.45, -3.95, z), (.1, 1.9, 1.1)) for z in (.9, 2.2)]; [M.ball(mat(GOLD, .3, metal=.8), (-3.36, -3.95, z), .1, 8) for z in (.9, 2.2)]; bm = book_mats(); [M.box(bm[k * 3], (-4.0, -4.5, 3.24 + k * .2), (1.1, .8, .19), k * 12) for k in range(3)]
    M.cyl(mat("#e8dccb", .4), (-4.7, -3.9, 3.1), (-4.7, -3.9, 3.9), .34, .16, 18); M.cyl(emit("#ffcf88", 3.2), (-4.7, -3.9, 3.95), (-4.7, -3.9, 5.1), .85, .55, 22); M.build("stand", None, .04)
    # night window with moon, curtains, fairy lights, shelf, desk
    M = Mesh(); M.box(emit("#1c2a5c", .9), (1.4, -5.0, 7), (4.6, .06, 5)); [M.box(mat("#fbf4ec", .5), (1.4 + a, -4.9, 7), (.2, .24, 5.2)) for a in (-2.3, 0, 2.3)]; [M.box(mat("#fbf4ec", .5), (1.4, -4.9, z), (4.8, .24, .2)) for z in (4.5, 7, 9.5)]; M.ball(emit("#fff2c8", 3), (2.6, -5.0, 8.4), .5, 16, (1, .1, 1)); [M.ball(emit("#ffffff", 3), (r.uniform(-.7, 3.5), -4.95, r.uniform(4.8, 9.3)), .035, 6) for _ in range(26)]
    for q in (-1, 1): [M.box(cloth("#e6b7bf"), (1.4 + q * (2.5 + k * .28), -4.65 + .12 * (k % 2), 7), (.3, .2, 6.2)) for k in range(4)]
    for k in range(24): x = -5.6 + k * .5; M.ball(emit(["#ffd98a", "#ffb8a0", "#fff0c0"][k % 3], 7), (x, -4.75, 10.6 - .7 * abs(math.sin(k * .53))), .09, 8)
    for k, y in enumerate((-3.4, -1.0, 1.4)): pass
    M.box(wd, (-5.7, .2, 7.4), (.9, 5.4, .16)); 
    for k in range(12): M.box(bm[(k * 5) % 14], (-5.7, -2.1 + k * .27, 7.48 + (.62 + .1 * (k % 3))), (.75, .24, 1.25 + .2 * (k % 3)))
    M.ball(mat("#c79a6a", .9, .15, 3), (-5.6, 2.0, 7.95), .45, 14); M.ball(mat("#c79a6a", .9, .15, 3), (-5.55, 2.0, 8.55), .34, 14); [M.ball(mat("#c79a6a", .9), (-5.55, 2.0 + q * .26, 8.85), .13, 10) for q in (-1, 1)]; [M.ball(mat("#241a18", .3), (-5.24, 2.0 + q * .12, 8.6), .04, 8) for q in (-1, 1)]
    M.box(wd, (7.6, -3.6, 2.6), (6, 2.6, .18)); [M.box(wz, (7.6 + a, -3.6, 1.3), (.2, 2.2, 2.6)) for a in (-2.8, 2.8)]; [M.box(bm[(k * 3 + 1) % 14], (6.2 + .04 * k, -3.6, 2.8 + k * .2), (1.4, 1, .19), k * 8) for k in range(5)]; M.build("deco", None, .03)
    for i, x in enumerate((-3.6, -1.9)): plane_img(img("poster_%s.png" % ("astro", "read")[i], .6), 1.5, 2.1, None, (x, -4.96, 7.2))
    plane_img(img("exam_mira.png", .75), .9, 1.26, None, (5.4, -4.96, 6.2), (0, 0, 0)); plane_img(img("exam_mira.png", .75), .9, 1.26, None, (6.6, -4.96, 6.5), (0, 4, 0)); plant((10, -3.6, 0), 1.4, 4); 
    M = Mesh(); M.cyl(mat("#e6cdb8", .95, .12, 3), (1, 5.4, 0), (1, 5.4, .1), 3.2, n=40); M.build("rug", None, .03)
    world("#3a3c68", .5); point((-4.4, -3.4, 5.7), 210, "#ffb868", .5); point((-1.5, 3.8, 6.0), 110, "#ffc080", .6); area((3, 6, 8.5), (-3, 0, 3.5), 4, 4, 200, "#ffcfa0"); area((1.4, -4.4, 7), (0, 1, 2.5), 4.4, 4.6, 160, "#7f98e0"); area((-4, 0, 11.4), (-1, 1, 2), 5, 5, 90, "#ffd0b0")
# ================================================================ INSIDE THEIR HEADS
def mind(who="noah"):
    """a giant chalkboard floating in a daydream; the thinker is tiny. board face at y = 0 toward +y"""
    n = who == "noah"; a, b, c = ("#152a44", "#3f88a0", "#ffe08a") if n else ("#3a1a48", "#c8648c", "#ffd6a0"); M = Mesh(); fr = wood("#9a6038", 0); fz = wood("#9a6038", 2); r = rnd(3)
    backdrop(b, a, y=-24, k=.85, z=(-20, 34), span=90); M.cyl(wood("#8a5230", 0, .35, .5, .5), (0, 6, -.6), (0, 6, 0), 13, n=48); M.cyl(mat(GOLD, .3, metal=.7), (0, 6, -.5), (0, 6, -.12), 13.12, n=48)
    for q in (-1, 1): M.box(fz, (q * 5.25, -.1, 5.6), (.5, .5, 10.8)); M.box(fz, (q * 4.4, -.6, .9), (.4, 2.6, .4))
    for z in (.7, 10.9): M.box(fr, (0, -.1, z), (11, .5, .5))
    M.box(fr, (0, .3, .95), (10, .7, .14)); [M.box(mat(k, .8), (-3 + i * 1.1, .4, 1.1), (.8, .2, .18), 6 * i) for i, k in enumerate(("#ffffff", "#f6d97a", "#f2a0a0", "#a8dcf2"))]; M.box(mat("#d8d0c4", .9), (3.2, .4, 1.2), (1.3, .5, .4))
    bm = book_mats(); [M.box(bm[(k * 3 + 2) % 14], (-6.6 + .15 * (k % 2), 2.6, .3 + k * .58), (3.4, 2.4, .54), k * 9 - 10) for k in range(5)]; [M.box(mat("#efe4c8", .8), (-6.6 + .15 * (k % 2), 2.66, .3 + k * .58), (3.3, 2.42, .40), k * 9 - 10) for k in range(5)]
    d = Vector((.24, -.1, 1)).normalized(); p = Vector((6.2, 2.4, 0)); M.cyl(mat("#f0b43c", .35, .05, coat=.5), p + d * 1.2, p + d * 9, .42, n=6); M.cyl(mat("#efd2a4", .6), p + d * 1.2, p + d * .25, .42, .1, 6); M.cyl(mat("#2a2628", .5), p + d * .25, p, .1, .01, 6); M.cyl(mat("#c9ced2", .3, metal=.7), p + d * 9, p + d * 9.6, .43, n=12); M.cyl(mat("#e88a96", .7), p + d * 9.6, p + d * 10.3, .42, n=12)
    M.build("stage", None, .04); plane_img(img("plan_%s.png" % who, .85, em=.22), 10.1, 10.1, None, (0, .17, 5.8), nx=1)
    M = Mesh(); em = [emit(q, 3) for q in (c, "#ffffff")]
    for _ in range(70): x, y, z = r.uniform(-16, 16), r.uniform(-20, -4), r.uniform(-3, 24); M.ball(em[r.randrange(2)], (x, y, z), r.uniform(.03, .11), 6)
    M.build("spark", None, 0); world(a, .9); area((-3, 12, 15), (0, 2, 3), 5, 5, 1500, "#fff0d0"); area((9, 8, 8), (0, 2, 3), 4, 4, 420, b); area((-10, 4, 6), (0, 3, 3), 3, 5, 300, c)
def pencil(parent, loc, rot, s=1.0):
    e = empty("pencil", parent, loc, rot); M = Mesh(); M.cyl(mat("#f0b43c", .35, .05, coat=.5), (0, 0, .16), (0, 0, 1.15), .055, n=8); M.cyl(mat("#efd2a4", .6), (0, 0, .16), (0, 0, .04), .055, .014, 8); M.cyl(mat("#2a2628", .5), (0, 0, .04), (0, 0, 0), .014, .002, 8); M.cyl(mat("#e88a96", .7), (0, 0, 1.15), (0, 0, 1.28), .056, n=10); O = M.build("pencil", e, 0); [ink(o, .012) for o in O]; e.scale = (s,) * 3; return e
def notebook(cover="#8c3f58", parent=None):
    """closed notebook lying flat, origin centre"""
    e = empty("nb", parent); M = Mesh(); M.box(mat(cover, .5, .08), (0, 0, .11), (1.0, 1.35, .04)); M.box(mat(cover, .5, .08), (0, 0, -.02), (1.0, 1.35, .04)); M.box(mat("#f6efdc", .8), (.01, 0, .045), (.95, 1.3, .10)); M.box(mat(cover, .5, .08), (-.49, 0, .045), (.05, 1.35, .16)); M.box(mat("#f6efdc", .7), (.05, .2, .132), (.55, .34, .01)); M.box(mat("#f2c25a", .3, metal=.6), (.05, -.35, .132), (.2, .2, .012), 45); O = M.build("nb", e, .015); [ink(o, .012) for o in O]; return e
if __name__ == "__main__":
    import time; which = sys.argv[1]; t = time.time(); s, cam = setup(540, 960, 24); 
    if which == "lib": library("rain"); rain_lines(); b = astro(); b.location = (SX, SY, SZ + .06); b.rotation_euler = (0, 0, R(90)); n = Student("noah", "noah"); n.root.location = (.4, -4, 0); n.set_face("think", (.5, -.3)); aim(cam, (-1.2, 7.5, 5.2), (.3, -6, 4.6), 52)
    if which == "libsun": library("sun"); b = astro(); b.location = (SX, SY, SZ + .06); b.rotation_euler = (0, 0, R(90)); n = Student("noah", "noah"); n.root.location = (2.2, SY, 0); n.root.rotation_euler = (0, 0, R(-60)); n.set_face("happy", (.5, 0)); aim(cam, (-1.6, 5.5, 4.6), (2.4, -1.6, 4.0), 48)
    if which == "class":
        classroom(); n, m = Student("noah", "noah"), Student("mira", "mira")
        for p, x, f, a in ((n, NX, "deadpan", 14), (m, MX, "smug", -18)): p.root.location = (x, DY, -.6); p.root.rotation_euler = (0, 0, R(a)); p.set_face(f, (.5 if p is m else -.5, 0)); [setattr(p.joints[q], "rotation_euler", (R(90), 0, 0)) for q in ("Left Leg", "Right Leg")]; [setattr(p.joints[q], "rotation_euler", (R(42), 0, 0)) for q in ("Left Arm", "Right Arm")]
        for i, (x, y) in enumerate(((NX, -4.2), (MX, -4.2), (-2.6, DY), (-2.6, -4.2), (-7.2, DY), (MX, -8.4), (-7.2, -8.4))): k = Student("k%d" % i, BG[i]); k.root.location = (x, y, -.6); [setattr(k.joints[q], "rotation_euler", (R(90), 0, 0)) for q in ("Left Leg", "Right Leg")]
        aim(cam, (3.2, 10.5, 5.2), (4.1, -1, 3.5), 50)
    if which == "school": school(); aim(cam, (17, 78, 34), (2, 4, 10.5), 42)
    print("BUILD", time.time() - t); s.render.filepath = "/tmp/claude-0/s/317569253960/scratchpad/ref/set_%s.png" % which; t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time() - t)
