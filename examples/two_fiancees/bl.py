"""Blender building blocks for this film: materials, meshes, ink outlines, the students. Reuses blender/rbx_import.py (real Roblox heads and hair)."""
import bpy, bmesh, math, os, random, sys, json
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "../.."); sys.path.insert(0, os.path.join(ROOT, "blender"))
import rbx_import as RI, art
A = os.path.join(H, "art"); R = math.radians
def lin(h):
    if not isinstance(h, str): return tuple(h[:3]) + (1,)
    return RI.lin([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) + (1,)
M_ = {}
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
def node(nt, t, **k):
    n = nt.nodes.new(t)
    for a, v in k.items(): setattr(n, a, v)
    return n
def ramp(nt, fac, stops):
    n = node(nt, "ShaderNodeValToRGB"); nt.links.new(fac, n.inputs[0]); e = n.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = lin(c)
    return n.outputs[0]
def coords(nt, scale=(1, 1, 1), rot=(0, 0, 0), kind="Object"):
    tc = node(nt, "ShaderNodeTexCoord"); mp = node(nt, "ShaderNodeMapping"); nt.links.new(tc.outputs[kind], mp.inputs[0]); mp.inputs["Scale"].default_value = scale; mp.inputs["Rotation"].default_value = rot; return mp.outputs[0]
def noise(nt, vec, scale=3, detail=3, dist=0):
    n = node(nt, "ShaderNodeTexNoise"); nt.links.new(vec, n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Distortion"].default_value = dist; return n.outputs[0]
def bump(nt, b, h, s, d=.05):
    n = node(nt, "ShaderNodeBump"); n.inputs["Strength"].default_value = s; n.inputs["Distance"].default_value = d; nt.links.new(h, n.inputs["Height"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
def shade(c, k):
    r, g, b = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; f = lambda v: max(0, min(255, int(v * k))); return "#%02x%02x%02x" % (f(r), f(g), f(b))
def mat(c, rough=.6, var=.14, scale=1.6, bmp=0, metal=0, emit=0, name=None, coat=0, spec=.4):
    """hand-painted looking plain colour: soft patches lighter and darker"""
    key = ("m", c, rough, var, scale, bmp, metal, emit, coat)
    if key in M_: return M_[key]
    m, nt, b = _new(name or "m" + c); n = noise(nt, coords(nt), scale, 3)
    nt.links.new(ramp(nt, n, [(.3, shade(c, 1 - var)), (.7, shade(c, 1 + var))]), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = spec
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .15
    if bmp: bump(nt, b, noise(nt, coords(nt), 30, 2), bmp)
    if emit: b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = emit
    M_[key] = m; return m
def emit(c, s):
    key = ("e", c, s)
    if key not in M_:
        m, nt, b = _new("e" + c); e = node(nt, "ShaderNodeEmission"); e.inputs[0].default_value = lin(c); e.inputs[1].default_value = s; nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); M_[key] = m
    return M_[key]
def wood(c="#8a5230", axis=0, rough=.42, plank=0, coat=.15, k=1.0):
    """long grain along one axis; plank > 0 = floor boards of that width"""
    key = ("w", c, axis, rough, plank, coat, k)
    if key in M_: return M_[key]
    m, nt, b = _new("wood"); s = [7, 7, 7]; s[axis] = .55; v = coords(nt, tuple(q * k for q in s)); n = noise(nt, v, 1.3, 4, .6); col = ramp(nt, n, [(.28, shade(c, .58)), (.48, c), (.72, shade(c, 1.32))])
    if plank:
        br = node(nt, "ShaderNodeTexBrick"); br.offset = .37; nt.links.new(coords(nt, (1, 1, 1), (0, 0, R(90) if axis == 1 else 0)), br.inputs["Vector"])
        for i, q in enumerate(((.74,) * 3, (1.22,) * 3)): br.inputs[1 + i].default_value = q + (1,)
        br.inputs["Mortar"].default_value = (.16, .1, .07, 1); br.inputs["Scale"].default_value = 1; br.inputs["Mortar Size"].default_value = .018; br.inputs["Brick Width"].default_value = plank * 7; br.inputs["Row Height"].default_value = plank
        x = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); x.inputs[0].default_value = 1; nt.links.new(col, x.inputs[6]); nt.links.new(br.outputs[0], x.inputs[7]); col = x.outputs[2]; bump(nt, b, br.outputs[1], -.5, .04)
    nt.links.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .22; M_[key] = m; return m
def cloth(c, rib=0, weave=.25, rough=.85):
    """fabric with soft folds; rib > 0 = knitted ribs"""
    key = ("c", c, rib)
    if key in M_: return M_[key]
    m, nt, b = _new("cloth"); n = noise(nt, coords(nt, (1.2, 1.2, 2.6)), 1.5, 2, .8); nt.links.new(ramp(nt, n, [(.28, shade(c, .74)), (.5, c), (.74, shade(c, 1.2))]), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Sheen Weight"].default_value = .25; b.inputs["Specular IOR Level"].default_value = .25
    if rib:
        w = node(nt, "ShaderNodeTexWave", bands_direction="X"); nt.links.new(coords(nt, (1, 1, .06), (0, 0, R(38))), w.inputs["Vector"]); w.inputs["Scale"].default_value = rib; w.inputs["Distortion"].default_value = .6; bump(nt, b, w.outputs[1], .55, .06)
    else: bump(nt, b, n, .35, .22)
    M_[key] = m; return m
def img(path, rough=.7, em=0, alpha=False, uv="UV", clip=False):
    key = ("i", path, rough, em)
    if key in M_: return M_[key]
    m, nt, b = _new(os.path.basename(path)); t = node(nt, "ShaderNodeTexImage"); t.image = bpy.data.images.load(path if os.path.isabs(path) else os.path.join(A, path), check_existing=True); t.interpolation = "Cubic"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if alpha: nt.links.new(t.outputs[1], b.inputs["Alpha"])
    if em: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = em
    M_[key] = m; return m
def link(ob, parent=None, loc=None, rot=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    if loc: ob.location = loc
    if rot: ob.rotation_euler = [R(a) for a in rot]
    return ob
def empty(name="e", parent=None, loc=(0, 0, 0), rot=None): return link(bpy.data.objects.new(name, None), parent, loc, rot)
F6 = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
class Mesh:
    """collects many pieces into one object per material"""
    def __init__(s): s.d = {}
    def add(s, m, vs, fs, uv=None):
        v, f, u = s.d.setdefault(m, ([], [], [])); o = len(v); v += [tuple(q) for q in vs]; f += [tuple(i + o for i in g) for g in fs]; u += uv or [((0, 0), (1, 0), (1, 1), (0, 1))[k % 4] for g in fs for k in range(len(g))]; return s
    def box(s, m, c, z, rot=0, tilt=None):
        """c = centre, z = size"""
        x, y, h = [q / 2 for q in z]; vs = [Vector(p) for p in ((-x, -y, -h), (x, -y, -h), (x, y, -h), (-x, y, -h), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h))]
        if tilt: vs = [Matrix.Rotation(R(tilt[1]), 3, tilt[0]) @ v for v in vs]
        if rot: vs = [Matrix.Rotation(R(rot), 3, "Z") @ v for v in vs]
        return s.add(m, [v + Vector(c) for v in vs], F6)
    def poly(s, m, pts, y0, y1, plane="xz"):
        """flat shape cut from a sheet"""
        n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if area > 0 else pts[::-1]
        P = {"xz": lambda a, b, d: (a, d, b), "yz": lambda a, b, d: (d, a, b), "xy": lambda a, b, d: (a, b, d)}[plane]
        a, b = [P(p[0], p[1], y0) for p in pts], [P(p[0], p[1], y1) for p in pts]; w = 1 if (plane == "xz") == (y1 > y0) else -1
        cap = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]; side = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        fs = cap + side
        if w < 0: fs = [f[::-1] for f in fs]
        return s.add(m, a + b, fs)
    def cyl(s, m, a, b, r0, r1=None, n=14):
        r1 = r0 if r1 is None else r1; a, b = Vector(a), Vector(b); q = (b - a).to_track_quat("Z", "Y"); vs = []
        for p, r in ((a, r0), (b, r1)): vs += [p + q @ Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        return s.add(m, vs, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)])
    def ball(s, m, c, r, n=10, sq=(1, 1, 1)):
        vs = [(c[0], c[1], c[2] + r * sq[2])]; fs = []
        for i in range(1, n // 2 + 1):
            for k in range(n): a, b = math.pi * i / (n // 2 + 1), 2 * math.pi * k / n; vs.append((c[0] + r * sq[0] * math.sin(a) * math.cos(b), c[1] + r * sq[1] * math.sin(a) * math.sin(b), c[2] + r * sq[2] * math.cos(a)))
        vs.append((c[0], c[1], c[2] - r * sq[2])); L = len(vs) - 1; rr = n // 2
        for k in range(n):
            j = (k + 1) % n; fs.append((0, 1 + k, 1 + j)); fs.append((L, 1 + (rr - 1) * n + j, 1 + (rr - 1) * n + k)); fs += [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + j, 1 + i * n + j) for i in range(rr - 1)]
        return s.add(m, vs, fs)
    def quad(s, m, a, b, c, d): return s.add(m, [a, b, c, d], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    def build(s, name="p", parent=None, bevel=.03, seg=2, smooth=True, loc=None, rot=None):
        out = []
        for m, (v, f, u) in s.d.items():
            me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", [c for q in u for c in q]) if len(u) == len(me.loops) else None; me.materials.append(m); ob = link(bpy.data.objects.new(name, me), parent, loc, rot)
            if bevel:
                b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = R(35); b.harden_normals = False
            if smooth:
                me.shade_smooth()
                try: me.set_sharp_from_angle(angle=R(40))
                except Exception: pass
            out.append(ob)
        return out
def plane_img(m, w, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bend=0, nx=12, thick=0):
    """textured sheet standing in x/z, picture readable from +y (its left at +x)"""
    vs, fs, uv = [], [], []
    for j in range(nx + 1):
        for i in range(nx + 1): a, b = i / nx, j / nx; vs.append((w * (.5 - a), bend * math.sin(math.pi * a) * w + bend * .5 * w * (b - .5) ** 2, h * (b - .5)))
    for j in range(nx):
        for i in range(nx): q = (j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i); fs.append(q); uv += [((k % (nx + 1)) / nx, (k // (nx + 1)) / nx) for k in q]
    ob = Mesh().add(m, vs, fs, uv).build("sheet", parent, 0, loc=loc, rot=rot)[0]
    if thick: t = ob.modifiers.new("s", "SOLIDIFY"); t.thickness = thick
    return ob
# ---------------------------------------------------------------- ink outline: a slightly bigger shell seen only from inside
def ink_mat():
    if "ink" in M_: return M_["ink"]
    m, nt, b = _new("ink"); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); g, lp, t, e = node(nt, "ShaderNodeNewGeometry"), node(nt, "ShaderNodeLightPath"), node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeEmission")
    e.inputs[0].default_value = (.018, .009, .01, 1); e.inputs[1].default_value = 1; s = node(nt, "ShaderNodeMath", operation="SUBTRACT"); s.use_clamp = True; nt.links.new(lp.outputs["Is Camera Ray"], s.inputs[0]); nt.links.new(g.outputs["Backfacing"], s.inputs[1])
    x = node(nt, "ShaderNodeMixShader"); nt.links.new(s.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); M_["ink"] = m; return m
def ink(ob, w=.022):
    me = ob.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if "acc" not in ob.name else None; bm.normal_update(); 
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(ink_mat())
    h = link(bpy.data.objects.new("ink_" + ob.name, me), ob.parent); h.matrix_local = ob.matrix_local.copy(); h.location, h.rotation_euler, h.scale = ob.location, ob.rotation_euler, ob.scale
    for md in ob.modifiers:
        if md.type == "BEVEL": q = h.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method, q.angle_limit = md.width, 1, "ANGLE", md.angle_limit
    d = h.modifiers.new("d", "DISPLACE"); d.strength = w; d.mid_level = 0
    for p in me.polygons: p.use_smooth = True
    fl = h.modifiers.new("f", "NODES") if False else None
    me.flip_normals(); d.strength = -w
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"): setattr(h, a, False)
    return h
# ---------------------------------------------------------------- students
NAVY, WHITE, SKIN, CREAM, BURG, GOLD = "#26345f", "#f3efe6", "#f2c4a0", "#f1dfbd", "#7d1f36", "#d9a94e"
def hair_mat(tex, lo, hi):
    m, nt, b = _new("hair"); t = RI._tex_node(nt, tex); bw = node(nt, "ShaderNodeRGBToBW"); nt.links.new(t.outputs[0], bw.inputs[0]); n = noise(nt, coords(nt, (6, 6, .8)), 2.2, 2); mx = node(nt, "ShaderNodeMath", operation="MULTIPLY_ADD"); mx.inputs[1].default_value = 1.6; nt.links.new(bw.outputs[0], mx.inputs[0]); nt.links.new(n, mx.inputs[2]); 
    nt.links.new(ramp(nt, mx.outputs[0], [(.32, shade(lo, .7)), (.55, lo), (.95, hi)]), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .42; b.inputs["Specular IOR Level"].default_value = .5; b.inputs["Coat Weight"].default_value = .2; b.inputs["Coat Roughness"].default_value = .3; return m
class Student:
    """who: noah | mira | (hair avatar, girl?, hair colours, skin)"""
    def __init__(s, name, kind, outline=.022):
        s.name = name; main = kind if isinstance(kind, str) else None
        hair, girl, (lo, hi), skin, *op = dict(noah=("remy", False, ("#050508", "#2b2d3c"), "#f7d3b8"), mira=("nora", True, ("#35201a", "#8a5a3e"), "#f5cbab"), isa=("skye", True, ("#c8933f", "#ffe39a"), "#fbdcc4"), elena=("nora", True, ("#050408", "#2a2440"), "#f9d9c6"), old=("grandma", True, ("#8c8a90", "#e8e6ea"), "#eec4a4"))[main] if main else kind; op = op[0] if op else {}
        s.face_kind = main if main in ("noah", "isa", "elena") else "old" if main == "old" else op.get("face") or ("mira" if girl else "noah"); root = s.root = empty(name + "_root"); J = s.joints = {}; J["Torso"] = empty("t", root, (0, 0, 3)); T = J["Torso"]
        for n, p in (("Head", (0, 0, 1)), ("Left Arm", (-1, 0, .5)), ("Right Arm", (1, 0, .5)), ("Left Leg", (-.5, 0, -1)), ("Right Leg", (.5, 0, -1))): J[n] = empty(n, T, p)
        navy, wh, sk, gold = cloth(NAVY), cloth(WHITE), mat(skin, .55, .05, 1.2), mat(GOLD, .3, .1, metal=.85); lap = cloth("#1b2647"); cream = cloth(CREAM, rib=5.5); rib = cloth("#e6cf a5".replace(" ", ""), rib=11); burg = cloth(BURG); card = girl and main != "isa"; old = main == "old"
        if old: cream, rib, burg = cloth("#6a7a5c", rib=5.5), cloth("#55644a", rib=11), cloth("#b08848")
        if op: navy, lap, burg, card = cloth(op["coat"]), cloth(op.get("lap", op["coat"])), cloth(op.get("tie", "#1a1a20")), False; wh = cloth(op.get("shirt", WHITE))
        if main == "elena": cream, rib = cloth("#4a4058", rib=5.5), cloth("#393046", rib=11)
        O = []; b = lambda M, par, bv=.05, sg=3: O.extend(M.build(name, par, bv, sg))
        # torso
        M = Mesh(); M.box(wh, (0, 0, 0), (2, 1, 2)); b(M, T, .08)
        outer = cream if card else navy; M = Mesh(); L = -1.04 if card else -1.12
        M.box(outer, (0, -.535, (1.02 + L) / 2), (2.14, .07, 1.02 - L))
        for q in (-1, 1): M.box(outer, (q * 1.035, 0, (1.02 + L) / 2), (.07, 1.14, 1.02 - L)); M.box(outer, (q * .78, 0, 1.0), (.58, 1.14, .07))
        b(M, T, .03)
        for q in (-1, 1):
            M = Mesh(); M.poly(outer, [(q * 1.07, 1.03), (q * .5, 1.03), (q * .13, .02), (q * .10, L + .1 if card else -.7), (q * (.10 if card else .30), L), (q * 1.07, L)], .5, .585); b(M, T, .025)
            if card:
                M = Mesh(); M.poly(rib, [(q * .5, 1.03), (q * .64, 1.03), (q * .27, .02), (q * .27, L), (q * .10, L), (q * .10, .02)], .57, .625); M.box(rib, (q * .67, .56, L + .1), (.8, .1, .24)); b(M, T, .025); M = Mesh(); M.box(rib, (q * .62, .60, -.42), (.5, .05, .09)); b(M, T, .02)
            else:
                M = Mesh(); M.poly(lap, [(q * .5, 1.03), (q * .82, .84), (q * .66, .70), (q * .74, .56), (q * .13, -.06)], .575, .65); b(M, T, .02)
                M = Mesh(); M.box(lap, (q * .66, .60, -.52), (.52, .06, .16)); b(M, T, .02)
        M = Mesh()
        for z in ((-.18, -.5, -.82) if card else (-.28, -.58)): M.cyl(gold if not card else mat("#8a5a34", .35, .1), (.185 if card else .2, .56, z), (.185 if card else .2, .66 if card else .625, z), .06, n=14)
        b(M, T, .012, 2)
        if not old and not op: O.append(plane_img(img("crest.png", .6, alpha=True), .34, .39, T, (-.68, .60 if not card else .645, .30 if not card else .28)))
        # collar + neckwear
        M = Mesh()
        for q in (-1, 1): M.poly(wh, [(q * .04, .93), (q * .46, 1.14), (q * .60, .92), (q * .42, .62)] if main != "noah" else [(q * .12, .84), (q * .46, 1.14), (q * .66, .92), (q * .46, .56)], .5, .66 if card else .60)
        M.box(wh, (0, -.1, 1.02), (1.06, .98, .2)); b(M, T, .035)
        if girl:                                                        # big soft bow
            for q in (-1, 1):
                vs, fs = [], []; n, m = 12, 7
                for i in range(m + 1):
                    u = i / m; h, dp = .085 + .20 * math.sin(min(1, u * 1.15) * 1.65), .07 + .11 * math.sin(math.pi * min(1, u * .92 + .06))
                    for k in range(n): a = 2 * math.pi * k / n; vs.append((q * (.05 + .40 * u), .74 + dp * math.cos(a), .66 - .05 * u + h * math.sin(a) * (1 + .12 * math.cos(3 * a))))
                for i in range(m): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)[::q] for k in range(n)]
                fs += [tuple(range(n))[::-q], tuple(range(m * n, m * n + n))[::q]]; b(Mesh().add(burg, vs, fs), T, 0)
                M = Mesh(); M.poly(burg, [(q * .02, .62), (q * .15, .60), (q * .40, .02), (q * .24, .08), (q * .13, -.02)], .66, .72); b(M, T, .015)
            M = Mesh(); M.box(burg, (0, .78, .655), (.17, .2, .22)); b(M, T, .06)
        else:                                                           # loosened tie, hanging a little crooked
            t = empty("tie", T, (.0, 0, .62), (0, 5 if main else 0, 0)); tm = burg if op else img("tie.png", .7); M = Mesh(); M.poly(burg, [(-.15, .14), (.15, .14), (.095, -.13), (-.095, -.13)], .52, .70); b(M, t, .04)
            vs = [(.085, .64, -.11), (-.085, .64, -.11), (-.19, .66, -1.02), (0, .665, -1.24), (.19, .66, -1.02)]; M = Mesh(); M.add(tm, vs + [(x, y - .06, z) for x, y, z in vs], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], [(.65, 1), (.35, 1), (0, .2), (.5, 0), (1, .2)] * 2 + [(.5, .5)] * 20); b(M, t, 0)
        # arms
        for n, q in (("Left Arm", -1), ("Right Arm", 1)):
            M = Mesh(); M.box(outer, (q * .5, 0, -.24), (1.07, 1.07, 1.50)); b(M, J[n], .08); M = Mesh(); M.box(rib if card else lap, (q * .5, 0, -.93), (1.10, 1.10, .17)); M.box(wh, (q * .5, 0, -1.04), (1.02, 1.02, .12)); b(M, J[n], .03); M = Mesh(); M.box(sk, (q * .5, 0, -1.2), (.95, .95, .62)); b(M, J[n], .11, 4)
            if not card:
                M = Mesh(); [M.cyl(gold, (q * (1.03), -.2 + k * .14, -.78), (q * 1.06, -.2 + k * .14, -.78), .045, n=10) for k in range(2)]; b(M, J[n], 0)
        # legs
        leg = cloth(op["leg"]) if "leg" in op else cloth("#23222e") if girl else cloth("#3a3d4c"); shoe = mat(op.get("shoe", "#4a2a1c"), .28, .15, coat=.5)
        for n in ("Left Leg", "Right Leg"):
            M = Mesh(); M.box(leg, (0, 0, -.86), (.985, .97, 1.76)); b(M, J[n], .06); M = Mesh(); M.box(shoe, (0, .06, -1.78), (1.03, 1.13, .36)); b(M, J[n], .10, 3); M = Mesh(); M.box(mat("#1e1512", .7), (0, .06, -1.96), (1.06, 1.17, .09)); b(M, J[n], .02)
        if girl:                                                        # pleated skirt with a gold line
            def ring(z, a, c, amp, n=88):
                o = []
                for k in range(n):
                    t = 2 * math.pi * k / n; cx, sy = math.cos(t), math.sin(t); r = 1 / (abs(cx) ** 6 + abs(sy) ** 6) ** (1 / 6); f = 1 + amp * ((k % 4) / 3 - .5); o.append((a * cx * r * f, c * sy * r * f, z))
                return o
            for m_, z0, z1, off in ((cloth(op.get("skirt", "#5c4038" if old else NAVY)), -.80, op.get("hem", -1.98), 0), (gold, -1.78, -1.83, .012)):
                g = lambda z: (z + .80) / -1.18; a, c = ring(z0, 1.045 + .34 * g(z0) + off, .545 + .34 * g(z0) + off, .02 + .06 * g(z0)), ring(z1, 1.045 + .34 * g(z1) + off, .545 + .34 * g(z1) + off, .02 + .06 * g(z1)); n = len(a); b(Mesh().add(m_, a + c, [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]), T, 0)
        else: M = Mesh(); M.box(mat("#2a1a14", .4), (0, 0, -.98), (2.02, 1.03, .14)); b(M, T, .02)
        # head and hair: the real Roblox meshes
        av = os.path.join(ROOT, "assets/avatars_classic", hair); d = json.load(open(os.path.join(av, "avatar.json"))); hd = d["parts"]["Head"]; col = bpy.context.scene.collection
        hm = RI.head_material(name + "_head", art.face(s.face_kind, "neutral"), [int(skin[i:i + 2], 16) / 255 for i in (1, 3, 5)]); s.face_node = next(n for n in hm.node_tree.nodes if n.type == "TEX_IMAGE"); hb = next(n for n in hm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); hb.inputs["Roughness"].default_value = .55; hb.inputs["Specular IOR Level"].default_value = .3
        ho = RI.make_mesh(name + "_headmesh", hd, hm, col); ho.parent = J["Head"]; ho.location = RI.conv(hd["center"]) - RI.conv(hd["pivot"]); O.append(ho); s.head = ho
        for a in d["accessories"][:1]:
            hr = RI.make_mesh(name + "_acc", a, hair_mat(os.path.join(av, a["texture"]), lo, hi), col); hr.parent = ho; O.append(hr)
            if op.get("dz"): hr.location = (0, .02, op["dz"])
            if main == "noah": hr.location = (0, -.05, .25); hr.scale = (1.05, 1.03, 1.0)
            if main == "isa":                                            # longer: falls over the blazer in front and down the back
                for v in hr.data.vertices:
                    if v.co.z < -.10: v.co.z = -.10 + (v.co.z + .10) * 2.3
                    if v.co.z < -.20: u = min(1, (-.20 - v.co.z) / .34); u = u * u * (3 - 2 * u); v.co.y += ((.36 + .08 * min(1, max(0, -.8 - v.co.z))) if v.co.y > -.12 else -.34) * u
            if main == "elena":                                          # long front locks lie on the cardigan instead of inside it
                for v in hr.data.vertices:
                    if v.co.y > -.15:
                        u = max(0, min(1, (-.20 - v.co.z) / .34)); v.co.y += (.34 + .10 * max(0, min(1, (-.8 - v.co.z) / 1.0))) * u * u * (3 - 2 * u)
            if main == "elena":                                          # soft fringe: thin curved locks
                M = Mesh(); hmt = hr.data.materials[0]
                for x0, x1, z1, w in ((.10, .30, .13, .10), (-.02, .13, .17, .09), (-.12, -.06, .15, .09), (-.22, -.27, .12, .10), (.20, .44, .06, .09), (-.30, -.46, .05, .09), (-.40, -.58, -.02, .13), (.32, .50, .0, .10)):
                    vs, fs = [], []
                    for i in range(9):
                        u = i / 8; x = x0 + (x1 - x0) * u ** 1.5; z0 = .74 - .9 * x0 * x0; z = z0 + (z1 - z0) * u; y = .30 + .40 * math.sin(math.pi * .62 * min(1, u * 1.25)); ww = w * (1 - u ** 2.6) + .004; vs += [(x - ww, y, z), (x, y + .05 * (1 - u), z), (x + ww, y, z), (x, y - .03, z)]
                    for i in range(8): fs += [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for k in range(4)]
                    M.add(hmt, vs, fs)
                b(M, ho, 0); M = Mesh(); M.box(hmt, (0, -.12, .17), (1.225, 1.12, .80)); b(M, ho, .22, 4)
        if main == "isa":                                              # small gold star clip above the fringe
            p = [((.17 if k % 2 == 0 else .075) * math.sin(k * math.pi / 5), (.17 if k % 2 == 0 else .075) * math.cos(k * math.pi / 5)) for k in range(10)]; e = empty("clip", ho, (-.44, .70, .36), (-12, 0, 24)); p = [(x * .72, z * .72) for x, z in p]; b(Mesh().poly(mat("#f2c25a", .25, .05, metal=.7), p, 0, .07), e, .015)
        if old:                                                         # round reading glasses on a gold chain
            gm = mat("#c89a48", .25, .05, metal=.8); M = Mesh()
            for k in (-1, 1):
                for i in range(20): a0, a1 = i * math.pi / 10, (i + 1) * math.pi / 10; M.cyl(gm, (k * .175 + .135 * math.cos(a0), .665, .0 + .135 * math.sin(a0)), (k * .175 + .135 * math.cos(a1), .665, .0 + .135 * math.sin(a1)), .014, n=6)
                M.cyl(gm, (k * .31, .66, .02), (k * .60, .2, .04), .014, n=6)
            M.cyl(gm, (-.05, .675, .02), (.05, .675, .02), .014, n=6); M.build(name, ho, 0)
        if op.get("shades"):
            M = Mesh(); g = mat("#08080b", .12, .05, coat=1); [M.box(g, (k * .22, .635, .085), (.38, .06, .2)) for k in (-1, 1)]; M.box(g, (0, .645, .1), (.16, .05, .05)); [M.box(g, (k * .52, .4, .1), (.26, .5, .05)) for k in (-1, 1)]; b(M, ho, .025)
        s.objs = O
        if outline: s.ink = [ink(o, outline) for o in O if not o.name.startswith("sheet")]
    def headphones(s, col="#e8e4ee", acc="#8a5ae0"):
        e = empty("hp", s.head, (0, 0, .02)); M = Mesh(); c, a_ = mat(col, .35, .05, coat=.4), mat(acc, .4, .05); w = .74 if s.name != "noah" else .82; n = 18
        for i in range(n): p = lambda k: (w * math.cos(math.pi * k / n), 0, .2 + (.80 if s.name != "noah" else .98) * math.sin(math.pi * k / n)); M.cyl(c, p(i), p(i + 1), .065, n=8)
        for k in (-1, 1): M.cyl(c, (k * (w - .04), 0, .04), (k * (w + .13), 0, .04), .27, .24, 18); M.cyl(a_, (k * (w + .12), 0, .04), (k * (w + .15), 0, .04), .17, .17, 16)
        [ink(o, .014) for o in M.build("hp", e, .02)]; return e
    def set_face(s, expr, look=(0, 0), mouth=None, blink=False): s.face_node.image = bpy.data.images.load(art.face(s.face_kind, expr, look, mouth, blink), check_existing=True)
    def pose(s, st, order, f=None):
        s.root.location = st["loc"]; s.root.rotation_euler = (0, 0, st["yaw"])
        for p, e in st["joints"].items(): j = s.joints[p]; j.rotation_mode = order.get(p, "XYZ"); j.rotation_euler = e; f and j.keyframe_insert("rotation_euler", frame=f)
        if f: s.root.keyframe_insert("location", frame=f); s.root.keyframe_insert("rotation_euler", frame=f)
X = dict(shadow=("principal", False, ("#050507", "#0a0a0e"), "#08080c", dict(coat="#08080c", lap="#060609", tie="#060609", leg="#08080c", shoe="#060609", shirt="#08080c", shades=1)), vincent=("principal", False, ("#0c0b0e", "#4a4850"), "#e9bf9e", dict(coat="#17161d", lap="#0b0b10", tie="#5a1220", leg="#17161d", shoe="#0c0a0a", face="vincent")),
    guard=("principal", False, ("#0c0b0e", "#33323a"), "#d9a883", dict(coat="#1c1d24", lap="#101116", tie="#0c0c10", leg="#1c1d24", shoe="#0c0a0a", shades=1)), guard2=("doctor", False, ("#15100e", "#3c2c24"), "#9a6a48", dict(coat="#1c1d24", lap="#101116", tie="#0c0c10", leg="#1c1d24", shoe="#0c0a0a", shades=1)),
    gent=("teacher", False, ("#8a868c", "#e6e2e6"), "#f0c8a8", dict(coat="#2c2a36", lap="#1a1922", tie="#c9a24a", leg="#2c2a36", shoe="#0c0a0a")), gent2=("jax", False, ("#6a4422", "#b98448"), "#f2c8a6", dict(coat="#5a1f30", lap="#3c1220", tie="#e6dcc8", leg="#2a2430", shoe="#0c0a0a")), gent3=("kai", False, ("#141014", "#3c3038"), "#8a5a3c", dict(coat="#e9e2d2", lap="#cfc4ac", tie="#1c1c24", leg="#26242c", shoe="#0c0a0a")),
    lady=("mom", True, ("#7a3420", "#c86a40"), "#f6cdb0", dict(coat="#1f5a4a", tie="#d9b45a", skirt="#1f5a4a", hem=-2.7)), lady2=("tess", True, ("#241418", "#5a3440"), "#e8b48c", dict(coat="#8c2440", tie="#e8c878", skirt="#8c2440", hem=-2.7)), lady3=("skye", True, ("#8a6a3a", "#e8cf98"), "#f6d4bc", dict(coat="#38509a", tie="#e6e0f0", skirt="#38509a", hem=-2.7)),
    moretti=("wilson_suit", False, ("#8c8a90", "#f0eef2"), "#f2caa8", dict(coat="#efe6d2", lap="#d8c9a4", tie="#c9a24a", leg="#efe6d2", shoe="#3a2418", dz=-.15)), volkov=("gary", False, ("#1a1412", "#4a3a34"), "#e2b392", dict(coat="#3a1116", lap="#1c080b", tie="#0c0c10", leg="#1c1418", shoe="#0c0a0a", dz=-.15)))
BG = [("kai", False, ("#1c1412", "#4a342a"), "#8a5a3c"), ("lily", True, ("#8a5c30", "#d8a860"), SKIN), ("jax", False, ("#7a5230", "#c89858"), SKIN), ("mia", True, ("#17121a", "#3e3444"), "#e8b48c"), ("theo", True, ("#241612", "#5a3c2c"), "#7a4c32"), ("tess", True, ("#5a2418", "#a8563a"), SKIN), ("milo", False, ("#1a1210", "#40302a"), "#6e4630"), ("mom", True, ("#4a2e20", "#8a6044"), "#f0c6a4"), ("ben", False, ("#3a2418", "#7a5238"), "#e2ae84"), ("rosa", True, ("#141014", "#38303a"), "#c08a60")]
def setup(w=540, h=960, spp=16, look="AgX - Medium High Contrast", exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); M_.clear(); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "FAST"; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 1; c.transparent_max_bounces = 14; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.fps = 30; s.render.use_persistent_data = True; s.view_settings.view_transform = "AgX"
    try: s.view_settings.look = look
    except Exception as e: print(e)
    s.view_settings.exposure = exposure; s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 15; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; c.use_fast_gi = True; c.fast_gi_method = "REPLACE"; c.ao_bounces_render = 1; s.world.light_settings.distance = 6
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(cam); s.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_start = .05; cam.data.clip_end = 2000; cam.rotation_mode = "QUATERNION"; return s, cam
def world(c, k):
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = lin(c); b.inputs[1].default_value = k
def sun(rot, e, c="#ffd9a0", ang=1.5): l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = lin(c)[:3]; l.angle = R(ang); return link(bpy.data.objects.new("sun", l), rot=rot)
def area(loc, tgt, w, h, e, c="#fff2dc", cam=False):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = w, h; l.energy = e; l.color = lin(c)[:3]; o = link(bpy.data.objects.new("a", l), loc=loc); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y"); o.visible_camera = cam; return o
def point(loc, e, c="#ffc070", r=.3): l = bpy.data.lights.new("p", "POINT"); l.energy = e; l.color = lin(c)[:3]; l.shadow_soft_size = r; return link(bpy.data.objects.new("p", l), loc=loc)
def aim(cam, pos, tgt, fov, focus=None, fstop=0, roll=0):
    from mathutils import Euler
    cam.location = pos; cam.rotation_quaternion = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y") @ Euler((0, 0, R(roll))).to_quaternion(); cam.data.angle = R(fov); cam.data.dof.use_dof = bool(fstop)
    if fstop: cam.data.dof.focus_distance = focus or (Vector(tgt) - Vector(pos)).length; cam.data.dof.aperture_fstop = fstop
if __name__ == "__main__":
    import time
    s, cam = setup(900, 900, 24); world("#cfe0f0", .7); sun((50, 0, 150), 4.0)
    Mesh().box(mat("#d8c4a4"), (0, 0, -.5), (60, 60, 1)).build(bevel=0)
    n, m = Student("noah", "noah"), Student("mira", "mira"); k1, k2, k3 = Student("k1", BG[0]), Student("k2", BG[1]), Student("k3", BG[5])
    n.root.location = (1.9, 0, 0); m.root.location = (-1.9, 0, 0); m.root.rotation_euler = (0, 0, R(-22)); n.root.rotation_euler = (0, 0, R(18)); m.set_face("smug", (.5, 0)); n.set_face("deadpan", (-.6, 0))
    for i, k in enumerate((k1, k2, k3)): k.root.location = (5 - i * 5, -5, 0)
    aim(cam, (0, 13, 4.6), (0, 0, 3.2), 34); s.render.filepath = "/tmp/claude-0/s/317569253960/scratchpad/ref/chars.png"; t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time() - t)
