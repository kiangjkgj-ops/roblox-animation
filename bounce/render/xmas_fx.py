"""Per-frame effects for the Christmas film (blender_render "film" hook). bake["film"] keys, all optional:

  base        absolute time of the segment's first frame (snow, aurora and lights stay continuous between segments)
  scale       {actor: body scale}
  hide        {actor: [[name part, t0, t1], ...]}       hide matching accessories (WEAPON, NECKLACE) in a window
  weapon      {actor: [[t, degrees], ...]}              extra weapon tilt; weapons stay upright whatever the arm does
  snow        {"n", "box": [x, y, z], "size", "wind": [vx, vy, vz], "glow"}
  mist        [[x, y, z, width, height, alpha, color], ...]
  aurora      strength 0..1 or [[t, strength], ...]; "aurora_y": distance
  stars       true
  bursts      [{"t", "pos", "color", "n", "speed", "life", "size", "grav"}]        fireworks, impacts
  puffs       [{"t", "pos", "n", "size", "spread", "life", "color", "rise"}]        soft snow dust
  shots       [{"t0", "t1", "p0", "p1", "h", "color", "size"}]                      glowing projectiles with trails
  lights      [{"pos", "color", "radius", "keys": [[t, energy], ...]}]
  crowd       [{"avatar", "pose", "face", "at": [[x, y, yaw, scale], ...]}]          instanced people (cheap armies)
  items       [{"model", "on": [actor, part], "loc", "rot", "t": [t0, t1], "scale"} |
               {"model", "keys": [[t, x, y, z, rx, ry, rz, scale], ...], "t": [t0, t1]}]
  wall_fall   {"t0", "speed" studs/s along the wall, "dur"}
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

G = {}


def lerp_keys(ks, t):
    if not isinstance(ks, (list, tuple)):
        return ks
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); u = u * u * (3 - 2 * u)
            return a[1] + (b[1] - a[1]) * u
    return ks[-1][1]


def _obj(name, me):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    return ob


def soft_mat(S, name, color, strength, alpha=1.0):
    """Billboard material: round, soft-edged, glowing (UV distance from the centre)."""
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    mt["no_haze"] = True
    nt = mt.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    uv = N("ShaderNodeUVMap"); d = N("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (.5, .5, 0)
    L(uv.outputs[0], d.inputs[0])
    mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .12, .5, alpha, 0
    L(d.outputs["Value"], mr.inputs[0])
    em = N("ShaderNodeEmission"); em.inputs[0].default_value = S.hexcol(color); em.inputs[1].default_value = strength
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); out = N("ShaderNodeOutputMaterial")
    L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    mt.surface_render_method = "BLENDED"
    return mt


class Quads:
    """n camera-facing squares in one mesh, moved every frame."""
    def __init__(self, name, n, material):
        self.n = n
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), n))
        me.materials.append(material)
        self.me, self.ob = me, _obj(name, me)

    def set(self, P, r, right, up):
        """P (n,3), r (n,) half sizes."""
        r = np.asarray(r, np.float32)[:, None]
        a, b = right[None] * r, up[None] * r
        V = np.stack([P - a - b, P + a - b, P + a + b, P - a + b], 1).reshape(-1, 3).astype(np.float32)
        self.me.vertices.foreach_set("co", V.ravel())
        self.me.update()


class Shade:
    """Soft ground shadows: one dark multiply quad per body (long, along the sun) plus a contact patch. EEVEE's real shadow
    maps cost half of every frame on a computer without a graphics card and add grain; these are free and steady."""
    def __init__(self, S, n, look):
        sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN" and o.data.energy > 0), None)
        self.dir, self.len = None, 0
        if sun:
            bpy.context.view_layer.update()
            d = -(sun.matrix_world.to_3x3() @ Vector((0, 0, 1)))
            h = math.hypot(d.x, d.y)
            if h > 1e-3:
                self.dir, self.len = (d.x / h, d.y / h), min(7.5, 5.0 * h / max(.05, -d.z))
        self.n = n
        me = bpy.data.meshes.new("shade")
        me.from_pydata([(0, 0, 0)] * (8 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(2 * n)])
        uv = me.uv_layers.new(name="UVMap")
        a = np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)
        uv.data.foreach_set("uv", np.tile(np.concatenate([a, a + np.tile([2, 0], 4).astype(np.float32)]), n))
        mt = bpy.data.materials.new("shade"); mt.use_nodes = True; mt["no_haze"] = True
        nt = mt.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
        u = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(u.outputs[0], sp.inputs[0])

        def m(op, *v, clamp=True):
            q = N("ShaderNodeMath"); q.operation = op; q.use_clamp = clamp
            for i, x in enumerate(v):
                if isinstance(x, (int, float)): q.inputs[i].default_value = x
                else: L(x, q.inputs[i])
            return q.outputs[0]
        patch = m("GREATER_THAN", sp.outputs[0], 1.5)
        x = m("SUBTRACT", sp.outputs[0], m("MULTIPLY", patch, 2.0, clamp=False), clamp=False)
        y = sp.outputs[1]
        ex = m("MULTIPLY", m("MULTIPLY", x, m("SUBTRACT", 1.0, x, clamp=False), clamp=False), 7.0)          # soft sides
        long_ = m("MULTIPLY", m("MULTIPLY", ex, m("MULTIPLY", y, 9.0)), m("SUBTRACT", 1.0, m("POWER", y, 1.7)))
        ey = m("MULTIPLY", m("MULTIPLY", y, m("SUBTRACT", 1.0, y, clamp=False), clamp=False), 7.0)
        pt = m("POWER", m("MULTIPLY", m("MULTIPLY", x, m("SUBTRACT", 1.0, x, clamp=False), clamp=False), m("MULTIPLY", ey, 4.6, clamp=False)), 1.4)
        a = m("ADD", m("MULTIPLY", long_, m("SUBTRACT", 1.0, patch)), m("MULTIPLY", pt, patch))
        mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(m("MULTIPLY", a, .62), mx.inputs[0]); mx.inputs[6].default_value = (1, 1, 1, 1); mx.inputs[7].default_value = (.13, .12, .34, 1)
        tr = N("ShaderNodeBsdfTransparent"); L(mx.outputs[2], tr.inputs[0]); out = N("ShaderNodeOutputMaterial"); L(tr.outputs[0], out.inputs[0])
        mt.surface_render_method = "BLENDED"
        me.materials.append(mt)
        self.me, self.ob = me, _obj("shade", me)

    def set(self, items):
        """items: [(x, y, floor z, scale, yaw)]"""
        V = np.zeros((self.n * 8, 3), np.float32); V[:, 2] = -5
        for k, (x, y, z, s, yaw) in enumerate(items[:self.n]):
            z += .075 + .0004 * (k % 40)
            if self.dir:
                dx, dy = self.dir; w = 1.9 * s; L_ = self.len * s
                V[8 * k:8 * k + 4] = [(x + dy * w, y - dx * w, z), (x - dy * w, y + dx * w, z), (x - dy * w + dx * L_, y + dx * w + dy * L_, z), (x + dy * w + dx * L_, y - dx * w + dy * L_, z)]
            c, q = math.cos(yaw), math.sin(yaw)
            V[8 * k + 4:8 * k + 8] = [(x + (a * c - b * q) * s, y + (a * q + b * c) * s, z + .015) for a, b in ((-2.5, -1.6), (2.5, -1.6), (2.5, 1.6), (-2.5, 1.6))]
        self.me.vertices.foreach_set("co", V.ravel()); self.me.update()


# ------------------------------------------------------------------ carried objects

def model(kind, S):
    import sets as _S
    root = bpy.data.objects.new(kind, None)
    bpy.context.scene.collection.objects.link(root)

    def add(size, loc, col, rot=(0, 0, 0), emit=0.0, rough=.5, metal=0.0, bevel=.03):
        mt = _S.emit_mat("it_" + kind, col, emit) if emit else _S.mat("it_" + kind, col, rough)
        if metal:
            mt.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
        o = _S.box("it_" + kind, loc, size, mt, bevel=min(bevel, min(size) * .3))
        o.rotation_euler = tuple(math.radians(a) for a in rot)
        o.parent = root
        return o
    if kind.startswith("gift"):
        box, rib = {"gift_red": ("#d3202f", "#ffd34d"), "gift_purple": ("#5a2a9c", "#dfe6f5")}[kind]
        add((1.15, 1.15, 1.0), (0, 0, .5), box); add((1.25, 1.25, .28), (0, 0, 1.08), box)
        add((.24, 1.28, 1.24), (0, 0, .62), rib); add((1.28, .24, 1.24), (0, 0, .62), rib)
        for s in (-1, 1):
            add((.42, .16, .28), (s * .25, 0, 1.36), rib, (0, s * 25, 0))
    elif kind.startswith("lantern"):
        c = {"lantern_gold": "#ffc561", "lantern_purple": "#b45cff"}[kind]
        add((.5, .5, .62), (0, 0, -.62), c, emit=7.0); add((.66, .66, .1), (0, 0, -.98), "#1d1822"); add((.66, .66, .1), (0, 0, -.26), "#1d1822")
        for sx in (-1, 1):
            for sy in (-1, 1):
                add((.07, .07, .7), (sx * .28, sy * .28, -.62), "#1d1822")
        add((.06, .06, .3), (0, 0, -.08), "#1d1822")
    elif kind == "necklace":                                 # lies in the x-y plane: flake at the origin, chain behind it
        for k in range(3):
            add((.68, .13, .08), (0, 0, 0), "#e4f1ff", (0, 0, k * 60), rough=.15, metal=.4)
        for k in range(6):
            a = math.radians(k * 60)
            for s in (-1, 1):
                add((.17, .07, .07), (math.cos(a) * .24, math.sin(a) * .24, 0), "#e4f1ff", (0, 0, k * 60 + s * 52), rough=.15, metal=.4)
        add((.15, .15, .14), (0, 0, .03), "#7fd0ff", (0, 0, 45), emit=4.0)
        for k in range(17):
            a = math.radians(-60 + k * 300 / 16)
            add((.13, .05, .045), (.42 * math.sin(a) * 1.0, .72 - .40 * math.cos(a), 0), "#cfd9ea", (0, 0, math.degrees(a)), rough=.2, metal=.8)
    elif kind == "paper":
        import xmas_kit as X
        o = X.picture("paper", "poster_krampus.png", (0, 0, 0), 1.15, 1.6, 0); o.parent = root
        o2 = _S.box("paperback", (0, -.03, 0), (1.15, .03, 1.6), _S.mat("paperb", "#d9c7a0", .9), bevel=0); o2.parent = root
    elif kind == "cocoa":
        add((.42, .42, .5), (0, 0, .25), "#d3202f"); add((.34, .34, .06), (0, 0, .5), "#4a2a1a"); add((.1, .3, .3), (.27, 0, .25), "#d3202f")
    return root


# ------------------------------------------------------------------ setup

def setup(ctx):
    S, film, data = ctx["sets"], ctx["film"], ctx["data"]
    G.clear()
    G["base"] = film.get("base", 0.0)
    G["rigs"] = ctx["rigs"]
    for n, s in (film.get("scale") or {}).items():
        if n in ctx["rigs"]:
            ctx["rigs"][n]["root"].scale = (s, s, s)
    # weapons of named actors
    G["weapons"] = {}
    for n, rig in ctx["rigs"].items():
        w = [o for o in rig["collection"].objects if "_WEAPON" in o.name]
        if w:
            G["weapons"][n] = w
    for mt in bpy.data.materials:                            # actors stay crisp: only new crowd materials get haze
        if not mt.get("hazed"):
            mt["no_haze"] = mt.get("no_haze", True)
    _crowd_setup(ctx)
    S.apply_haze(ctx["look"])
    if film.get("snow"):
        s = film["snow"]
        n = s.get("n", 1200)
        rs = np.random.RandomState(11)
        G["snow"] = dict(q=Quads("snowfall", n, soft_mat(S, "flake", s.get("color", "#ffffff"), s.get("glow", 1.1), .95)), u=rs.rand(n, 3),
                         ph=rs.rand(n) * 6.28, r=s.get("size", .075) * rs.uniform(.55, 1.35, n), sp=rs.uniform(.75, 1.25, n), cfg=s)
    G["mist"] = []
    for k, (x, y, z, w, h, al, col) in enumerate(film.get("mist") or []):
        G["mist"].append(_mist(S, x, y, z, w, h, al, col, k))
    if film.get("aurora"):
        _aurora(S, film)
    if film.get("stars"):
        rs = np.random.RandomState(5)
        q = Quads("stars", 420, soft_mat(S, "starm", "#e8ecff", 1.6))
        a, e = rs.rand(420) * 6.28, np.arcsin(rs.uniform(.08, .97, 420))
        G["stars"] = (q, np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], 1) * 2500, rs.uniform(1.6, 5.2, 420), rs.rand(420) * 6.28)
    G["bursts"] = []
    for k, b in enumerate(film.get("bursts") or []):
        rs = np.random.RandomState(100 + k)
        n = b.get("n", 60)
        d = rs.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
        G["bursts"].append((Quads("burst", n, soft_mat(S, "burst", b["color"], b.get("glow", 6.0))), d * rs.uniform(.55, 1.0, (n, 1)), b))
    G["puffs"] = []
    for k, b in enumerate(film.get("puffs") or []):
        rs = np.random.RandomState(300 + k)
        n = b.get("n", 14)
        a = rs.rand(n) * 6.28
        d = np.stack([np.cos(a), np.sin(a), rs.uniform(.1, .8, n)], 1) * rs.uniform(.4, 1.0, (n, 1))
        G["puffs"].append((Quads("puffq", n, soft_mat(S, "puffq", b.get("color", "#dfe3fa"), .9, b.get("alpha", .5))), d, rs.uniform(.6, 1.3, n), b))
    G["shots"] = []
    for b in film.get("shots") or []:
        n = 26
        G["shots"].append((Quads("shot", n, soft_mat(S, "shot", b["color"], b.get("glow", 9.0))), b))
    G["lights"] = []
    for l in film.get("lights") or []:
        L = S.point(l["pos"], l["color"], 0.0, l.get("radius", .8))
        G["lights"].append((L, l))
    G["items"] = []
    for it in film.get("items") or []:
        r = model(it["model"], S)
        s = it.get("scale", 1.0)
        r.scale = (s, s, s)
        if "on" in it:
            r.parent = ctx["rigs"][it["on"][0]]["joints"][it["on"][1]]
            r.location = it.get("loc", (0, 0, 0))
            r.rotation_mode = "XYZ"
            r.rotation_euler = tuple(math.radians(a) for a in it.get("rot", (0, 0, 0)))
        G["items"].append((r, [o for o in r.children_recursive], it))
    ctx["scene"].eevee.use_shadows = os.environ.get("XM_SHADOWS") == "1"
    G["shade"] = Shade(S, len(ctx["rigs"]) + sum(len(c["at"]) for c in film.get("crowd") or []), ctx["look"])
    if os.environ.get("XM_EXEC"):                            # speed experiments (tools only)
        exec(os.environ["XM_EXEC"], dict(bpy=bpy, ee=bpy.context.scene.eevee, sc=bpy.context.scene, G=G))
    if film.get("wall_fall"):
        import xmas_kit as X
        G["wall"] = [(obs, cx, cy, [tuple(o.location) for o in obs]) for obs, cx, cy in X.WALL_SEGS]


def _mist(S, x, y, z, w, h, al, col, k):
    me = bpy.data.meshes.new("mist")
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
    mt = bpy.data.materials.new("mist"); mt.use_nodes = True; mt["no_haze"] = True
    nt = mt.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    uvn = N("ShaderNodeUVMap"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (w / 26, h / 9, 1); mp.inputs["Location"].default_value = (k * 7.7, k * 3.1, 0)
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3
    L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"])
    sp = N("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sp.inputs[0])

    def mth(op, a, b):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        n.use_clamp = True
        return n.outputs[0]
    top = mth("POWER", mth("SUBTRACT", 1.0, sp.outputs[1]), 1.6)
    ex = mth("MULTIPLY", mth("MULTIPLY", sp.outputs[0], mth("SUBTRACT", 1.0, sp.outputs[0])), 1.0)
    side = mth("MULTIPLY", ex, 6.0)
    a = mth("MULTIPLY", mth("MULTIPLY", mth("MULTIPLY", mth("SUBTRACT", nz.outputs[0], .30), 1.0), 1.0), 1.0)
    a = mth("MULTIPLY", mth("MULTIPLY", a, top), mth("MULTIPLY", side, 1.0))
    n4 = N("ShaderNodeMath"); n4.operation = "MULTIPLY"; L(a, n4.inputs[0]); n4.inputs[1].default_value = al * 3.2; n4.use_clamp = True
    em = N("ShaderNodeEmission"); em.inputs[0].default_value = S.hexcol(col); em.inputs[1].default_value = .85
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); out = N("ShaderNodeOutputMaterial")
    L(n4.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    mt.surface_render_method = "BLENDED"
    me.materials.append(mt)
    ob = _obj("mist", me); ob.location = (x, y, z)
    return ob, mp, k


def _aurora(S, film):
    Y = film.get("aurora_y", -560)
    G["aurora"] = []
    for k, (yy, z0, hh, c0, c1, c2, wx) in enumerate(((Y, 95, 330, "#35ffb0", "#27c9ff", "#8a3cff", 1.0), (Y - 70, 150, 360, "#7dffcf", "#a24dff", "#ff5fc8", 1.35), (Y - 130, 70, 300, "#2affc6", "#4a7dff", "#7a2cff", .8))):
        nx, nz = 150, 2
        vs, fs, uvs = [], [], []
        for i in range(nx + 1):
            u = i / nx
            x = (u - .5) * 1900
            y = yy + 95 * math.sin(u * 9 * wx + k) + 40 * math.sin(u * 23 + k * 2)
            zb = z0 + 34 * math.sin(u * 7 * wx + k * 1.7)
            for j in range(nz + 1):
                vs.append((x, y, zb + hh * j / nz))
        for i in range(nx):
            for j in range(nz):
                a = i * (nz + 1) + j
                fs.append((a, a + nz + 1, a + nz + 2, a + 1))
        me = bpy.data.meshes.new("aurora"); me.from_pydata(vs, [], fs)
        uv = me.uv_layers.new(name="UVMap")
        for lp in me.loops:
            i, j = divmod(lp.vertex_index, nz + 1)
            uv.data[lp.index].uv = (i / nx, j / nz)
        mt = bpy.data.materials.new("aurora"); mt.use_nodes = True; mt["no_haze"] = True
        nt = mt.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
        un = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(un.outputs[0], sp.inputs[0])
        rays = []
        for (sx, det) in ((58.0, 2.0), (9.0, 2.0)):
            mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, .35, 1); L(un.outputs[0], mp.inputs[0])
            nz_ = N("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 1.0; nz_.inputs["Detail"].default_value = det; L(mp.outputs[0], nz_.inputs["Vector"])
            rays.append((mp, nz_))
        r0 = N("ShaderNodeMapRange"); r0.inputs[1].default_value, r0.inputs[2].default_value = .38, .72; L(rays[0][1].outputs[0], r0.inputs[0])
        r1 = N("ShaderNodeMapRange"); r1.inputs[1].default_value, r1.inputs[2].default_value = .40, .62; L(rays[1][1].outputs[0], r1.inputs[0])
        ra = N("ShaderNodeValToRGB"); e = ra.color_ramp.elements
        e[0].position, e[0].color = 0, (0, 0, 0, 1); e[1].position, e[1].color = 1, (0, 0, 0, 1)
        q = e.new(.10); q.color = (1, 1, 1, 1); q = e.new(.32); q.color = (.36, .36, .36, 1); q = e.new(.65); q.color = (.10, .10, .10, 1)
        L(sp.outputs[1], ra.inputs[0])
        cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements
        e[0].color = S.hexcol(c0); e[1].color = S.hexcol(c2); q = e.new(.38); q.color = S.hexcol(c1); L(sp.outputs[1], cr.inputs[0])
        m1 = N("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"; L(r0.outputs[0], m1.inputs[0]); m1.inputs[1].default_value = .75; m1.inputs[2].default_value = .25
        m2 = N("ShaderNodeMath"); m2.operation = "MULTIPLY"; L(m1.outputs[0], m2.inputs[0]); L(r1.outputs[0], m2.inputs[1])
        m3 = N("ShaderNodeMath"); m3.operation = "MULTIPLY"; L(m2.outputs[0], m3.inputs[0]); L(ra.outputs[0], m3.inputs[1])
        st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; L(m3.outputs[0], st.inputs[0]); st.inputs[1].default_value = 1.0
        em = N("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); L(st.outputs[0], em.inputs[1])
        tr = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); out = N("ShaderNodeOutputMaterial")
        L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0])
        mt.surface_render_method = "BLENDED"
        me.materials.append(mt)
        _obj("aurora", me)
        G["aurora"].append((rays, st, k))


# ------------------------------------------------------------------ crowds: posed templates, instanced

POSE = {
    "guard": {"rarm": 62, "larm": 4}, "rest": {"rarm": 14, "larm": 8}, "stand": {"rarm": 3, "larm": 3},
    "cheer": {"rarm": 168, "larm": 160}, "clap": {"rarm": 78, "larm": 78}, "wave": {"rarm": 165, "larm": 4}, "march": {"rarm": 62, "larm": 0},
}


def _crowd_setup(ctx):
    import rbx_import
    G["crowd"] = []
    seen = {}
    for c in ctx["film"].get("crowd") or []:
        for ph in range(c.get("phases", 2)):
            at = c["at"][ph::c.get("phases", 2)]
            if not at:
                continue
            nm = "crowd%d" % len(G["crowd"])
            adir = os.path.join(rbx_import.os.path.dirname(rbx_import.os.path.dirname(os.path.abspath(rbx_import.__file__))), "assets", "avatars_classic", c["avatar"])
            rig = rbx_import.import_avatar(adir, nm)
            col = rig["collection"]
            ctx["scene"].collection.children.unlink(col)
            head = rig["parts"]["Head"]
            img = ctx["face_image"](c.get("face", "smile") if rig["data"].get("eyes") else "film/" + c.get("face", "smile"), rig["data"].get("eyes"))
            if img:
                for sl in head.material_slots:
                    for n in sl.material.node_tree.nodes:
                        if n.type == "TEX_IMAGE":
                            n.image = img
            w = [o for o in col.objects if "_WEAPON" in o.name]
            if c["pose"] in ("cheer", "clap", "wave", "stand"):
                for o in w:
                    o.hide_render = True
            inst = []
            for (x, y, yaw, s) in at:
                e = bpy.data.objects.new("inst", None)
                e.instance_type, e.instance_collection = "COLLECTION", col
                e.location, e.rotation_euler, e.scale = (x, y, 0), (0, 0, math.radians(yaw)), (s, s, s)
                ctx["scene"].collection.objects.link(e)
                inst.append((e, x, y, random.Random(x * 13.1 + y * 7.7).random() * 6.28))
            G["crowd"].append(dict(rig=rig, inst=inst, cfg=c, ph=ph * 1.9 + len(G["crowd"]), weapons=w))


def _weapon_angle(ws, ang):
    M = Matrix.Translation((0, .1, -.92)) @ Matrix.Rotation(math.radians(ang), 4, "X") @ Matrix.Translation((0, -.1, .92))
    for o in ws:
        o.matrix_basis = M


def _crowd_frame(t, T):
    for c in G["crowd"]:
        J, pose, ph = c["rig"]["joints"], c["cfg"]["pose"], c["ph"]
        ks = c["cfg"].get("poses")                             # [[t, pose], ...] switches (e.g. guard -> rest)
        p, prev, tk = dict(POSE[pose]), None, None
        if ks:
            cur = dict(POSE[pose])
            for t0, q in ks:
                u = max(0.0, min(1.0, (t - t0 - .12 * math.sin(ph * 5)) / .45)); u = u * u * (3 - 2 * u)
                cur = {k: cur[k] + (POSE[q][k] - cur[k]) * u for k in cur}
                if u > .5:
                    pose = q
            p = cur
        br = math.sin(T * 1.7 + ph)
        ra, la, lean, turn, lr = p["rarm"], p["larm"], 1.2 * br, 3.0 * math.sin(T * .6 + ph * 2), (0, 0)
        if pose == "cheer":
            ra += 14 * math.sin(T * 9 + ph); la += 14 * math.sin(T * 9 + ph + 1.4)
        elif pose == "clap":
            ra += 3 * math.sin(T * 14 + ph)
        elif pose == "march":
            k = math.sin(T * 6.6)
            lr = (24 * k, -24 * k); la += -22 * k; lean = 3
        J["Torso"].rotation_euler = (math.radians(-lean), 0, 0)
        J["Head"].rotation_euler = (math.radians(lean), 0, math.radians(turn))
        J["Right Arm"].rotation_mode = J["Left Arm"].rotation_mode = "XZY"
        ro = -14 * abs(math.sin(T * 14 + ph)) if pose == "clap" else (-8 if pose == "cheer" else 0)
        J["Right Arm"].rotation_euler = (math.radians(ra), math.radians(-ro), math.radians(18 if pose == "clap" else 0))
        J["Left Arm"].rotation_euler = (math.radians(la), math.radians(ro), math.radians(-18 if pose == "clap" else 0))
        J["Left Leg"].rotation_euler, J["Right Leg"].rotation_euler = (math.radians(lr[0] + lean), 0, 0), (math.radians(lr[1] + lean), 0, 0)
        if c["weapons"]:
            _weapon_angle(c["weapons"], 70 - ra + lean)
        mv = c["cfg"].get("move")                              # marching in: [vx, vy, until t]
        for e, x, y, q in c["inst"]:
            z = 0.0
            if pose == "cheer":
                z = .75 * max(0.0, math.sin(T * 5.2 + q)) ** 1.0
            elif pose == "march":
                z = .06 * abs(math.sin(T * 6.6))
            dx, dy = (mv[0] * (t - mv[2]), mv[1] * (t - mv[2])) if mv and t < mv[2] else (0, 0)
            e.location = (x + dx, y + dy, z)


# ------------------------------------------------------------------ every frame

def frame(ctx, i, fr):
    t = fr["t"]
    T = G["base"] + t
    film, cam = ctx["film"], fr["cam"]
    pos, tgt = np.array(cam["pos"]), np.array(cam["target"])
    f = tgt - pos; f = f / (np.linalg.norm(f) or 1)
    right = np.cross(f, (0, 0, 1)); right /= (np.linalg.norm(right) or 1)
    up = np.cross(right, f)
    # accessories in / out, weapons upright
    for n, wins in (film.get("hide") or {}).items():
        for ob in ctx["rigs"][n]["collection"].objects if n in ctx["rigs"] else ():
            for sub, t0, t1 in wins:
                if sub in ob.name and t0 <= t < t1:
                    ob.hide_render = True
    for n, ws in G["weapons"].items():
        e = fr["actors"][n]["joints"]
        ang = 70 - math.degrees(e["Right Arm"][0]) - math.degrees(e["Torso"][0])
        k = (film.get("weapon") or {}).get(n)
        _weapon_angle(ws, ang + (lerp_keys(k, t) if k else 0))
    if G.get("snow"):
        s, c = G["snow"], G["snow"]["cfg"]
        B = np.array(c.get("box", [46, 46, 30]), float)
        w = np.array(c.get("wind", [1.0, .3, -3.4]))
        cen = pos + f * B[1] * .42
        P = s["u"] * B + w[None] * T * s["sp"][:, None]
        P[:, 0] += .5 * np.sin(T * 1.3 + s["ph"]); P[:, 1] += .5 * np.cos(T * 1.1 + s["ph"])
        P = cen + (P - cen + B / 2) % B - B / 2
        near = np.linalg.norm(P - pos, axis=1)
        s["q"].set(P, np.where(near < 1.6, 0, s["r"]) * np.where(P[:, 2] < .02, 0, 1), right, up)
    for ob, mp, k in G["mist"]:
        mp.inputs["Location"].default_value[0] = k * 7.7 + T * .035 * (1 if k % 2 else -1)
        a = math.atan2(pos[0] - ob.location[0], pos[1] - ob.location[1])
        ob.rotation_euler = (0, 0, -a)
    if G.get("aurora"):
        k_ = lerp_keys(film["aurora"], t)
        for rays, st, k in G["aurora"]:
            rays[0][0].inputs["Location"].default_value[0] = T * .55 + k * 3; rays[1][0].inputs["Location"].default_value[0] = T * .10 + k * 5
            st.inputs[1].default_value = 1.9 * k_ * (1 + .15 * math.sin(T * .9 + k))
    if G.get("stars"):
        q, P, r, ph = G["stars"]
        q.set(P, r * (.75 + .35 * np.sin(T * 2.1 + ph)), right, up)
    for q, d, b in G["bursts"]:
        u = (t - b["t"]) / b.get("life", 1.2)
        q.ob.hide_render = not 0 <= u < 1
        if 0 <= u < 1:
            P = np.array(b["pos"]) + d * b.get("speed", 14) * (1 - (1 - u) ** 2.6) * b.get("life", 1.2) * .5
            P[:, 2] -= b.get("grav", 3.0) * (u * b.get("life", 1.2)) ** 2
            P[:, 2] = np.maximum(P[:, 2], .1)
            q.set(P, np.full(q.n, b.get("size", .3)) * (1 - u) ** .6 * (.7 + .3 * np.sin(np.arange(q.n) * 7 + t * 30)), right, up)
    for q, d, r, b in G["puffs"]:
        L = b.get("life", 1.6); u = (t - b["t"]) / L
        q.ob.hide_render = not 0 <= u < 1
        if 0 <= u < 1:
            P = np.array(b["pos"]) + d * b.get("spread", 4) * (1 - (1 - u) ** 3)
            P[:, 2] += b.get("rise", 1.0) * u
            q.set(P, r * b.get("size", 1.6) * (.35 + .9 * u ** .5) * (1 - u) ** .8, right, up)
    for q, b in G["shots"]:
        u = (t - b["t0"]) / (b["t1"] - b["t0"])
        q.ob.hide_render = not 0 <= u < 1.18
        if not q.ob.hide_render:
            us = np.clip(u - np.arange(q.n) * .0085, 0, 1)
            p0, p1 = np.array(b["p0"], float), np.array(b["p1"], float)
            P = p0 + (p1 - p0) * us[:, None]
            P[:, 2] += 4 * b.get("h", 30) * us * (1 - us)
            r = b.get("size", 1.4) * (1 - np.arange(q.n) / q.n) ** .8
            r = np.where((u - np.arange(q.n) * .0085 > 1) | (u - np.arange(q.n) * .0085 < 0), 0, r)
            q.set(P, r, right, up)
    for L, l in G["lights"]:
        e = lerp_keys(l["keys"], t)
        L.data.energy = e * (1 + l.get("flicker", 0) * math.sin(T * 23) * math.sin(T * 13.7))
        if l.get("on"):
            st = fr["actors"][l["on"]]["loc"]
            L.location = (st[0] + l["pos"][0], st[1] + l["pos"][1], st[2] + l["pos"][2])
    for r, kids, it in G["items"]:
        t0, t1 = it.get("t", (-1, 1e9))
        on = t0 <= t < t1
        for o in kids:
            o.hide_render = not on
        if "keys" in it and on:
            ks = it["keys"]
            a = ks[0]; b = ks[-1]
            if t >= ks[-1][0]: a = b = ks[-1]
            elif t <= ks[0][0]: b = ks[0]
            else:
                for a, b in zip(ks, ks[1:]):
                    if a[0] <= t <= b[0]: break
            u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            v = [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
            r.location = v[:3]; r.rotation_euler = tuple(math.radians(q) for q in v[3:6])
            if len(v) > 6:
                r.scale = (v[6],) * 3
    if G["crowd"]:
        _crowd_frame(t, T)
    sh = []
    for n, st in fr["actors"].items():
        if st.get("vis", True):
            sh.append((st["loc"][0], st["loc"][1], (film.get("floor") or {}).get(n, 0.0), (film.get("scale") or {}).get(n, 1.0), st["yaw"]))
    for c in G["crowd"]:
        for e, *_q in c["inst"]:
            sh.append((e.location.x, e.location.y, 0.0, e.scale.x, e.rotation_euler.z))
    G["shade"].set(sh)
    w = film.get("wall_fall")
    if w:
        for obs, cx, cy, home in G["wall"]:
            t0 = w["t0"] + abs(cy - w.get("y0", -16)) / w.get("speed", 90)
            u = max(0.0, min(1.0, (t - t0) / w.get("dur", 1.5)))
            e = u * u * (1.7 - .7 * u)
            sh = .35 * math.sin(t * 61 + cy) * (1 if 0 < u < 1 else 0) + (.12 * math.sin(t * 57 + cy) if t > w["t0"] - .5 and u == 0 else 0)
            for o, h in zip(obs, home):
                o.location = (h[0] + sh, h[1], h[2] - 40 * e)
