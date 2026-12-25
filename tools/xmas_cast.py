"""Builds the cast of "I Fell in Love With the Enemy on Christmas" from the bundled characters.

    python tools/xmas_cast.py            -> assets/avatars_classic/xm_*  and  assets/generated/faces/purple/*

Bodies are the engine's own R6 parts; clothes are painted straight onto the body texture (every texel knows its 3D
place on the body), armour, horns, crowns, coats and weapons are small meshes added as accessories. Noah is NOT
touched: he uses assets/avatars_classic/noah as he is.
"""
import copy
import glob
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "assets", "avatars_classic")
FACES = os.path.join(ROOT, "assets", "generated", "faces")


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


# ------------------------------------------------------------------ accessory meshes (Blender axes: +y = front)

class M:
    def __init__(self, name, part, tint, rough=0.6, metal=0.0, emit=0.0):
        self.d = dict(name=name, part=part, tint=[float(v) for v in rgb(tint)], rough=rough, metal=metal, emit=emit)
        self.v, self.n, self.f = [], [], []

    def _face(self, pts, normals=None):
        o = len(self.v)
        if normals is None:
            a, b, c = (np.array(p, float) for p in pts[:3])
            nn = np.cross(b - a, c - a)
            nn = nn / (np.linalg.norm(nn) or 1)
            normals = [nn] * len(pts)
        for p, q in zip(pts, normals):
            self.v.append([float(x) for x in p])
            self.n.append([float(x) for x in q])
        self.f.append([o + i for i in range(len(pts))])

    def box(self, c, s, rot=(0, 0, 0), taper=1.0):
        """taper: scale of the top (+z) face in x and y."""
        R = euler(rot)
        P = []
        for sx, sy, sz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            k = taper if sz > 0 else 1.0
            P.append(np.array(c) + R @ np.array([sx * s[0] / 2 * k, sy * s[1] / 2 * k, sz * s[2] / 2]))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self._face([P[i] for i in f])
        return self

    def tube(self, pts, radii, sides=10, cap=True, squash=1.0):
        """Swept round tube through pts with per-point radii (horns, chains, poles)."""
        pts = [np.array(p, float) for p in pts]
        rings, up = [], np.array([0.13, 0.31, 0.94])
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            d = d / (np.linalg.norm(d) or 1)
            a = np.cross(d, up); a = a / (np.linalg.norm(a) or 1)
            b = np.cross(d, a)
            up = -b if np.dot(-b, up) > 0 else b
            rings.append([(p + radii[i] * (math.cos(t) * a + squash * math.sin(t) * b), math.cos(t) * a + math.sin(t) * b)
                          for t in (2 * math.pi * k / sides for k in range(sides))])
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(sides):
                k2 = (k + 1) % sides
                q = [r0[k], r0[k2], r1[k2], r1[k]]
                self._face([x[0] for x in q], [x[1] for x in q])
        if cap:
            self._face([x[0] for x in rings[0]][::-1])
            self._face([x[0] for x in rings[-1]])
        return self

    def lathe(self, prof, c=(0, 0, 0), sides=20, sx=1.0, sy=1.0, a0=0.0, a1=360.0):
        """Surface of revolution about z: prof [(r, z)]; sx/sy squash it into an oval."""
        A = [math.radians(a0 + (a1 - a0) * k / sides) for k in range(sides + 1)]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            nz = (r0 - r1); nr = (z1 - z0); L = math.hypot(nz, nr) or 1
            for a, b in zip(A, A[1:]):
                def P(r, z, t): return (c[0] + r * math.cos(t) * sx, c[1] + r * math.sin(t) * sy, c[2] + z)
                def N(t): return (nr / L * math.cos(t), nr / L * math.sin(t), nz / L)
                self._face([P(r0, z0, a), P(r0, z0, b), P(r1, z1, b), P(r1, z1, a)], [N(a), N(b), N(b), N(a)])
        return self

    def ball(self, c, r, sides=12, sz=1.0):
        prof = [(r * math.sin(math.pi * k / 8), -r * sz * math.cos(math.pi * k / 8)) for k in range(9)]
        return self.lathe(prof, c, sides)

    def plate(self, outline, y, th, flip=1):
        """Flat shape in the x-z plane at depth y, th thick (snowflakes, stars, emblems)."""
        f = [(x, y + flip * th / 2, z) for x, z in outline]
        b = [(x, y - flip * th / 2, z) for x, z in outline]
        self._face(f[::-1]); self._face(b)
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            self._face([f[i], f[j], b[j], b[i]])
        return self

    def out(self, idx):
        c = lambda p: [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]      # Blender -> Roblox axes
        d = dict(self.d)
        d.update(id=idx, texture=None, verts=[c(p) for p in self.v], normals=[c(p) for p in self.n],
                 uvs=[[0.5, 0.5]] * len(self.v), faces=self.f)
        return d


def euler(r):
    x, y, z = (math.radians(a) for a in r)
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Z @ Y @ X


def snowflake(m, c, r, th=0.05, w=0.16):
    """Six-armed snowflake (little branches on every arm) centred at c, facing +y."""
    for k in range(3):
        a = k * 60
        m.box(c, (r * 2, th, r * w), (0, a, 0))
    for k in range(6):
        a = math.radians(k * 60)
        for s in (-1, 1):
            p = (c[0] + math.cos(a) * r * 0.62, c[1], c[2] - math.sin(a) * r * 0.62)
            q = np.array([math.cos(a) * r * .16, 0, -math.sin(a) * r * .16])
            m.box(np.array(p) + q * 0.6 + euler((0, k * 60 + s * 52, 0)) @ np.array([r * 0.14, 0, 0]),
                  (r * 0.42, th * 0.9, r * w * 0.8), (0, k * 60 + s * 52, 0))
    m.box(c, (r * .34, th * 1.8, r * .34), (0, 45, 0))
    return m


def star(r, r2=0.45, n=5, c=(0, 0)):
    return [(c[0] + (r if k % 2 == 0 else r * r2) * math.sin(math.pi * k / n),
             c[1] + (r if k % 2 == 0 else r * r2) * math.cos(math.pi * k / n)) for k in range(2 * n)]


def horn_pts(side, base, curve, n=12):
    return [np.array(base) + np.array([side * curve[0](u), curve[1](u), curve[2](u)]) for u in (k / (n - 1) for k in range(n))]


# ------------------------------------------------------------------ body painter

def paint(parts, base_img, fn, size=(2048, 1024)):
    """fn(part, x, y, z, nx, ny, nz, base) -> rgb arrays. Local part coords in Blender axes (x right, y front, z up)."""
    img = np.asarray(base_img.convert("RGB").resize(size), np.float32) / 255
    out = img.copy()
    W, H = size
    done = np.zeros((H, W), bool)
    for pn, p in parts.items():
        if p["texture"] != "body.png":
            continue
        V = np.array([[v[0], -v[2], v[1]] for v in p["verts"]], np.float32)
        UV = np.array(p["uvs"], np.float32) * [W, H]
        for f in p["faces"]:
            for tri in ([f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)):
                a, b, c = UV[tri]
                x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0])) - 2)), int(min(W, np.ceil(max(a[0], b[0], c[0])) + 3))
                y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1])) - 2)), int(min(H, np.ceil(max(a[1], b[1], c[1])) + 3))
                if x1 <= x0 or y1 <= y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(det) < 1e-6:
                    continue
                l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / det
                l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / det
                l2 = 1 - l0 - l1
                eps = 2.2 / max(3.0, math.sqrt(abs(det)))                # bleed ~2 px past the edge
                inside = (l0 > -eps) & (l1 > -eps) & (l2 > -eps)
                core = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
                inside &= core | ~done[y0:y1, x0:x1]
                if not inside.any():
                    continue
                pos = l0[..., None] * V[tri[0]] + l1[..., None] * V[tri[1]] + l2[..., None] * V[tri[2]]
                nn = np.cross(V[tri[1]] - V[tri[0]], V[tri[2]] - V[tri[0]])
                nn = nn / (np.linalg.norm(nn) or 1)
                cen = V[tri].mean(0)
                if np.dot(nn, cen) < 0:
                    nn = -nn
                col = fn(pn, pos[..., 0], pos[..., 1], pos[..., 2], nn, img[y0:y1, x0:x1])
                out[y0:y1, x0:x1][inside] = np.clip(col, 0, 1)[inside]
                done[y0:y1, x0:x1] |= core
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def C(shape, h):
    return np.broadcast_to(rgb(h), shape + (3,)).copy()


def where(c, mask, h):
    c[mask] = rgb(h)
    return c


def folds(x, y, z, amt=0.10, seed=0.0):
    s = np.sin(x * 5.3 + z * 3.1 + seed) * np.sin(z * 4.7 - y * 3 + seed * 1.7) + .5 * np.sin(x * 11 - z * 9 + seed)
    return (1 + amt * s / 1.5)[..., None]


def garment(main, trim, belt=None, buckle="#f3c33c", boots="#1c1720", pants=None, hands="#F0CDB4", buttons=None,
            armor=None, seed=0.0, gloves=None, bootcuff=None, hem=True, stripe=None, quilted=False):
    """A winter coat / uniform painter: long sleeves with trim cuffs, collar, front trim, belt, trousers, boots."""
    def fn(pn, x, y, z, n, base):
        sh = x.shape
        c = C(sh, main) * folds(x, y, z, .10, seed)
        front = n[1] > .7
        if quilted and pn != "Torso" or quilted:
            q = (np.abs(((x + z) * 2.2) % 1 - .5) < .045) | (np.abs(((x - z) * 2.2) % 1 - .5) < .045)
            c[q] *= .82
        if pn == "Torso":
            if front:
                where(c, np.abs(x) < .13, trim)
                if buttons:
                    for bz in (.62, .18, -.62):
                        where(c, (x - .27) ** 2 + (z - bz) ** 2 < .0065, buttons)
                        where(c, (x + .27) ** 2 + (z - bz) ** 2 < .0065, buttons)
            where(c, z > .84, trim)
            if armor:
                a = C(sh, armor[0]) * (1 + .12 * z[..., None])
                m = (z > -.35)
                c[m] = a[m]
                where(c, m & (np.abs(z + .35) < .05), armor[1])
                if abs(n[1]) > .7:
                    where(c, m & (np.abs(np.abs(x) - (.62 + .18 * z)) < .035), armor[1])
                    where(c, m & (np.abs(x) < .03), armor[1])
            if belt:
                m = np.abs(z + .52) < .13
                where(c, m, belt)
                if front:
                    where(c, m & (np.abs(x) < .24), buckle)
                    where(c, (np.abs(z + .52) < .06) & (np.abs(x) < .15), belt)
            if hem:
                where(c, z < -.9, trim)
        elif "Arm" in pn:
            if armor:
                where(c, z > .1, armor[0]); where(c, np.abs(z - .1) < .05, armor[1])
            if stripe and abs(n[0]) > .7:
                where(c, np.abs(y) < .09, stripe)
            where(c, (z < -.45), trim)
            where(c, z < -.68, gloves or hands)
        else:
            c = C(sh, pants or main) * folds(x, y, z, .10, seed + 2)
            if stripe and abs(n[0]) > .7:
                where(c, np.abs(y) < .08, stripe)
            b = z < -.15
            bc = C(sh, boots) * folds(x, y, z, .06, 3)
            c[b] = bc[b]
            where(c, np.abs(z + .12) < .10, bootcuff or trim)
            where(c, z < -.9, "#0d0b10")
        return c
    return fn


# ------------------------------------------------------------------ shared kit pieces

def load(n):
    return json.load(open(os.path.join(AV, n, "avatar.json")))


def cape(name, col, trim, L=2.5, w=2.3, inner=None, fur=True):
    """A curved cloak hanging from the shoulders behind the torso, with a hem and a fur collar."""
    a = M(name, "Torso", col, .85)
    rows, cols = 9, 10
    def P(u, v):                                          # u 0..1 across, v 0..1 down
        x = (u - .5) * (w * (.92 + .28 * v))
        y = -.60 - .34 * v - .07 * math.sin(u * math.pi * 5) * (.3 + v) + .16 * (abs(u - .5) * 2) ** 2
        return (x, y, .98 - v * L)
    for d in (0, -.07):
        for i in range(cols):
            for j in range(rows):
                q = [P(i / cols, j / rows), P((i + 1) / cols, j / rows), P((i + 1) / cols, (j + 1) / rows), P(i / cols, (j + 1) / rows)]
                q = [(p[0], p[1] + d, p[2]) for p in q]
                a._face(q if d else q[::-1])
    t = M(name + "Trim", "Torso", trim, .9)
    t.tube([np.array(P(i / 14, 1.0)) + (0, -.035, 0) for i in range(15)], [.13] * 15, 8)
    if fur:
        for s in (-1, 1):
            t.tube([(s * .15, .52, .82), (s * .5, .45, .98), (s * .85, .1, 1.05), (s * .88, -.35, 1.04), (s * .5, -.62, 1.02), (0, -.66, 1.0)],
                   [.14, .2, .23, .24, .24, .24], 10)
    return [a, t]


def coat_skirt(name, col, trim, L=.75, flare=.32, part="Torso"):
    """The coat's lower part: a flared, open-fronted skirt from the waist."""
    a = M(name, part, col, .8)
    b = M(name + "Trim", part, trim, .9)
    def ring(z, g, r=.22):
        pts = []
        hx, hy = 1.03 + g, .53 + g
        for k in range(33):
            t = math.radians(97 + 346 * k / 32)            # open at the front (+y)
            cx, sy = math.cos(t), math.sin(t)
            p = 4.0
            rr = (abs(cx) ** p + abs(sy) ** p) ** (-1 / p)
            pts.append((hx * cx * rr, hy * sy * rr, z))
        return pts
    R0, R1 = ring(-.80, .0), ring(-.80 - L, flare)
    for i in range(32):
        for off in (0, 1):
            q = [R0[i], R0[i + 1], R1[i + 1], R1[i]]
            a._face(q if off else q[::-1])
    b.tube(R1, [.10] * len(R1), 8)
    return [a, b]


def pauldrons(name, col, trim, r=.62):
    out = []
    for part, s in (("Left Arm", -1), ("Right Arm", 1)):
        a = M(name, part, col, .35, .6)
        prof = [(r * math.cos(t), r * .75 * math.sin(t)) for t in (math.radians(k * 15) for k in range(7))]
        a.lathe(prof, (s * .08, 0, .72), 18)
        b = M(name + "Rim", part, trim, .3, .8)
        b.tube([(s * .08 + r * math.cos(t), r * math.sin(t), .72) for t in (2 * math.pi * k / 20 for k in range(21))], [.06] * 21, 8, cap=False)
        out += [a, b]
    return out


def spear(kind):
    """Weapon in the right hand; vertical when the arm is swung 70 deg forward (see film.py ARM_HOLD)."""
    th = 70
    R = euler((-(90 - 90 + th), 0, 0))
    hand = np.array([0, .1, -.92])
    def T(p):
        return hand + R @ np.array(p, float)
    out = []
    def box(m, c, s, r=(0, 0, 0), taper=1.0):
        # world box in weapon space -> rotate into the arm frame
        n0 = len(m.v); m.box(c, s, r, taper)
        for i in range(n0, len(m.v)):
            m.v[i] = [float(q) for q in T(m.v[i])]; m.n[i] = [float(q) for q in R @ np.array(m.n[i])]
    def tube(m, pts, rad, sides=10):
        n0 = len(m.v); m.tube(pts, rad, sides)
        for i in range(n0, len(m.v)):
            m.v[i] = [float(q) for q in T(m.v[i])]; m.n[i] = [float(q) for q in R @ np.array(m.n[i])]
    if kind == "candy":                                    # candy-cane lance with a golden star point
        r, w = M("WEAPONr", "Right Arm", "#d61f2c", .35), M("WEAPONw", "Right Arm", "#fff7ee", .35)
        for k in range(16):
            tube(r if k % 2 else w, [(0, 0, -2.0 + k * .4), (0, 0, -2.0 + k * .4 + .4)], [.09, .09])
        g = M("WEAPONg", "Right Arm", "#ffce3a", .25, .8)
        tube(g, [(0, 0, 4.35), (0, 0, 4.6), (0, 0, 5.7)], [.22, .3, .01], 6)
        tube(g, [(0, 0, 4.2), (0, 0, 4.4)], [.2, .2])
        out = [r, w, g]
    elif kind == "fork":                                   # iron trident with glowing tips
        i = M("WEAPONi", "Right Arm", "#2b2735", .4, .7)
        tube(i, [(0, 0, -2.0), (0, 0, 4.4)], [.09, .09])
        e = M("WEAPONe", "Right Arm", "#a855ff", .4, 0, 2.2)
        for s in (-1, 0, 1):
            tube(i, [(0, 0, 4.1), (s * .42, 0, 4.35), (s * .46, 0, 5.0)], [.08, .08, .07])
            tube(e, [(s * .46, 0, 5.0), (s * .46, 0, 5.65)], [.10, .005], 6)
        out = [i, e]
    elif kind == "sword":                                  # Santa's royal broadsword
        b = M("WEAPONb", "Right Arm", "#e9f1ff", .15, .85)
        box(b, (0, 0, 2.35), (.42, .1, 3.5)); box(b, (0, 0, 4.35), (.42, .1, .55), (0, 0, 0), .05)
        g = M("WEAPONg", "Right Arm", "#ffc52e", .22, .85)
        box(g, (0, 0, .5), (1.35, .24, .22)); box(g, (0, 0, -.55), (.3, .3, .26)); box(g, (0, 0, 2.2), (.09, .13, 3.0))
        r = M("WEAPONr", "Right Arm", "#c2182b", .5)
        tube(r, [(0, 0, -.5), (0, 0, .42)], [.12, .12]); box(r, (0, .13, .5), (.2, .06, .2), (0, 45, 0))
        out = [b, g, r]
    elif kind == "axe":                                    # Krampus' great double axe
        i = M("WEAPONi", "Right Arm", "#1f1b29", .4, .7)
        tube(i, [(0, 0, -1.6), (0, 0, 4.0)], [.12, .12])
        s_ = M("WEAPONs", "Right Arm", "#6f6a86", .25, .85)
        for s in (-1, 1):
            for k in range(6):
                a0, a1 = -52 + k * 104 / 6, -52 + (k + 1) * 104 / 6
                def p(a, rr): return (s * rr * math.cos(math.radians(a)), 0, 3.2 + rr * math.sin(math.radians(a)))
                q = [p(a0, .25), p(a0, 1.25), p(a1, 1.25), p(a1, .25)]
                for th_ in (-.07, .07):
                    f = [T((x, th_, z)) for x, _, z in q]
                    s_._face(f if (th_ > 0) == (s < 0) else f[::-1])
                e0 = [T((*q[1][:1], t, q[1][2])) for t in (-.07, .07)] + [T((*q[2][:1], t, q[2][2])) for t in (.07, -.07)]
                s_._face(e0)
        e = M("WEAPONe", "Right Arm", "#a855ff", .4, 0, 2.4)
        box(e, (0, 0, 3.2), (.3, .3, .3), (0, 45, 0)); tube(e, [(0, 0, 4.0), (0, 0, 4.6)], [.13, .01], 6)
        out = [i, s_, e]
    return out


def horns(name, col, size=1.0, spread=1.0, base=(.38, .12, .50), style="curl", tip=None):
    out = []
    a = M(name, "Head", col, .45)
    for s in (-1, 1):
        if style == "curl":                                # small, curving out, up and slightly in
            cv = (lambda u: spread * (.34 * math.sin(u * 2.5)), lambda u: .10 * u - .22 * u * u, lambda u: .78 * u)
        else:                                              # king: sweep out, back, and up like a goat's
            cv = (lambda u: spread * (1.05 * math.sin(u * 2.35)), lambda u: -.55 * math.sin(u * 2.2), lambda u: 1.75 * u ** 1.15)
        pts = [np.array(base) * (s, 1, 1) + np.array([s * cv[0](u), cv[1](u), cv[2](u)]) * size for u in (k / 13 for k in range(14))]
        r0 = .155 if style == "curl" else .27
        rad = [size * (r0 * (1 - k / 13) ** .8 + .006) * (1 + (.09 if k % 2 else 0)) for k in range(14)]
        a.tube(pts, rad, 10)
    out.append(a)
    return out


def scarf(col, col2):
    a = M("Scarf", "Torso", col, .95)
    n = 25
    a.tube([(.74 * math.cos(t), .1 + .62 * math.sin(t), 1.02 + .04 * math.sin(3 * t)) for t in (2 * math.pi * k / (n - 1) for k in range(n))], [.19] * n, 8, cap=False)
    a.box((.42, .68, .45), (.36, .14, 1.0), (0, 6, 0))
    b = M("ScarfEnd", "Torso", col2, .95)
    for k in range(3):
        b.box((.42 - .035 * k, .69, .70 - k * .3), (.38, .15, .11), (0, 6, 0))
    return [a, b]


def necklace(big=False):
    """The silver snowflake necklace. Named NECKLACE so the film can take it off."""
    c = M("NECKLACEc", "Torso", "#e6edf8", .2, .8)
    pts = [(.46 * math.cos(t), .56 + .02 * math.sin(t), .60 + .46 * math.sin(t)) for t in (math.radians(a) for a in range(165, 376, 14))]
    c.tube(pts, [.035] * len(pts), 6)
    s = M("NECKLACEs", "Torso", "#dfeeff", .15, .5, .55)
    snowflake(s, (0, .64, .02), .30, .07, .2)
    g = M("NECKLACEg", "Torso", "#7fd0ff", .1, 0, 2.0)
    g.box((0, .69, .02), (.12, .06, .12), (0, 45, 0))
    return [c, s, g]


def hair_tint(a, tint):
    a = copy.deepcopy(a)
    a["tint"] = [float(v) for v in rgb(tint)]
    return a


def gray_texture(src, dst, lo=.35, hi=1.05):
    """Hair texture -> neutral grey strands, so any tint colours it cleanly."""
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im, np.float32) / 255
    l = a[..., :3].mean(-1)
    m = a[..., 3] > .1
    p0, p1 = np.percentile(l[m], [3, 97])
    l = lo + (hi - lo) * np.clip((l - p0) / max(1e-3, p1 - p0), 0, 1)
    o = np.concatenate([np.repeat(np.clip(l, 0, 1)[..., None], 3, -1), a[..., 3:]], -1)
    Image.fromarray((o * 255).astype(np.uint8)).save(dst)


def build(name, base, skin, painter, extra=(), keep=None, hair=None, eyes=None):
    """base: bundled character the body parts come from. keep: accessory ids kept as they are. hair: (character,
    accessory id, tint). extra: meshes. eyes: "purple" = glowing purple eyes."""
    src, dst = os.path.join(AV, base), os.path.join(AV, name)
    d = load(base)
    os.makedirs(dst, exist_ok=True)
    d["name"] = name
    if skin:
        d["parts"]["Head"]["color"] = [float(v) for v in rgb(skin)]
    if painter:
        paint(d["parts"], Image.open(os.path.join(src, "body.png")), painter).save(os.path.join(dst, "body.png"))
    else:
        shutil.copy(os.path.join(src, "body.png"), dst)
    shutil.copy(os.path.join(src, "face.png"), dst)
    acc = []
    for a in d["accessories"]:
        if keep and a["id"] in keep:
            acc.append(a)
            if a["texture"]:
                shutil.copy(os.path.join(src, a["texture"]), dst)
    for h in ([hair] if isinstance(hair, tuple) else hair or []):
        a = next(x for x in load(h[0])["accessories"] if x["id"] == h[1])
        a = hair_tint(a, h[2])
        gray_texture(os.path.join(AV, h[0], a["texture"]), os.path.join(dst, a["texture"]))
        acc.append(a)
    d["accessories"] = acc + [m.out(900000 + i) for i, m in enumerate(extra)]
    if eyes:
        d["eyes"] = eyes
    json.dump(d, open(os.path.join(dst, "avatar.json"), "w"), separators=(",", ":"))
    print("built", name, len(d["accessories"]), "accessories")


# ------------------------------------------------------------------ purple eyes

def purple_faces():
    """Copies of every face with big glowing purple irises (and soft lashes) for the people of Krampus' kingdom."""
    from scipy import ndimage as ND
    out = os.path.join(FACES, "purple")
    os.makedirs(out, exist_ok=True)
    n = 0
    for f in sorted(glob.glob(os.path.join(FACES, "*.png"))):
        im = Image.open(f).convert("RGBA")
        a = np.asarray(im).astype(np.float32) / 255
        dark = (a[..., 3] > .6) & (a[..., :3].max(-1) < .25)
        white = (a[..., 3] > .6) & (a[..., :3].min(-1) > .85)
        lab, k = ND.label(dark)
        H, W = dark.shape
        yy, xx = np.mgrid[0:H, 0:W]
        fill = ND.binary_fill_holes(white | (a[..., 3] > .6))
        for i, sl in enumerate(ND.find_objects(lab), 1):
            m = lab[sl] == i
            h, w = m.shape
            area = m.sum()
            if h > W * .10 or w > W * .10 or area < 12 or abs(h - w) > .45 * max(h, w) or area < .6 * h * w * .785:
                continue
            cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
            r = W * .070
            ring = white & (np.hypot(xx - cx, yy - cy) < r * 1.45)
            if ring.sum() < 200 or cy > H * .62:
                continue
            dist = np.hypot(xx - cx, yy - cy)
            whole = ND.binary_fill_holes(ND.binary_dilation(ring, iterations=1) | (dist < max(h, w)))
            iris = (dist < r) & (white | (lab == i))
            u = np.clip(dist / r, 0, 1)[..., None]
            col = rgb("#c98bff") * (1 - u) + rgb("#6c1fe0") * u
            col = np.where(u > .86, rgb("#4a0f9c"), col)
            col = np.where((dist < r * .40)[..., None], rgb("#1a0538"), col)
            hl = np.hypot(xx - (cx - r * .34), yy - (cy - r * .38)) < r * .27
            col = np.where(hl[..., None], 1.0, col)
            a[iris, :3] = col[iris]
            n += 1
        Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(out, os.path.basename(f)))
    print("purple faces: irises drawn", n)


# ------------------------------------------------------------------ the cast

def crown(col, gem, z=.52, r=.70, points=8, h=.55, name="Crown"):
    a = M(name, "Head", col, .25, .85)
    a.lathe([(r, 0), (r, .28), (r - .07, .28), (r - .07, 0), (r, 0)], (0, 0, z), 28)
    for k in range(points):
        t = 2 * math.pi * k / points + math.pi / 2
        a.tube([(r * .965 * math.cos(t), r * .965 * math.sin(t), z + .2), (r * 1.02 * math.cos(t), r * 1.02 * math.sin(t), z + .28 + h)], [.15, .02], 6)
        a.ball((r * 1.02 * math.cos(t), r * 1.02 * math.sin(t), z + .30 + h), .065, 8)
    g = M(name + "Gem", "Head", gem, .2, 0, .8)
    for k in range(points):
        t = 2 * math.pi * k / points + math.pi / 2
        g.ball((r * 1.0 * math.cos(t), r * 1.0 * math.sin(t), z + .15), .075, 8)
    return [a, g]


def main():
    purple_faces()
    PAL, DUSK = "#EAD3E2", "#B9A3C6"                       # Krampus' people: pale lilac and dusky skin
    # ---- Luna
    fur = "#cdbfe6"
    hood = M("CoatCollar", "Torso", fur, .95)
    hood.tube([(-.3, .56, .72), (-.62, .5, .92), (-.86, .1, 1.02), (-.8, -.45, 1.02), (0, -.62, 1.0), (.8, -.45, 1.02), (.86, .1, 1.02), (.62, .5, .92), (.3, .56, .72)],
              [.12, .17, .2, .21, .21, .21, .2, .17, .12], 10)
    cuffs = []
    for p in ("Left Arm", "Right Arm"):
        c = M("Cuff", p, fur, .95)
        c.tube([(.60 * math.copysign(min(1, abs(math.cos(t)) ** .5), math.cos(t)), .60 * math.copysign(min(1, abs(math.sin(t)) ** .5), math.sin(t)), -.55) for t in (2 * math.pi * k / 24 for k in range(25))], [.12] * 25, 8, cap=False)
        cuffs.append(c)
    luna_paint = garment("#4b2380", fur, belt="#241038", buckle="#dfe6f5", boots="#2a1838", pants="#2b1c44", hands=PAL,
                         buttons="#dfe6f5", seed=1.0, bootcuff=fur)
    build("xm_luna", "nora", PAL, luna_paint, extra=[hood] + cuffs + coat_skirt("Coat", "#4b2380", fur, .72, .34) +
          horns("Horns", "#8f7ab0", 1.0, 1.0) + necklace(), hair=("nora", 10154313766, "#3a2a52"), eyes="purple")
    # ---- King Santa
    gold, red = "#ffc52e", "#b3131f"
    santa_paint = garment(red, "#fdf6ea", belt="#3a1a10", buckle=gold, boots="#20140f", pants="#8f0f1a", hands="#2a1a14",
                          buttons=gold, stripe=gold, seed=2, bootcuff="#fdf6ea")
    vel = M("CrownCap", "Head", red, .8); vel.ball((0, 0, .66), .62, 16, .85)
    chest = M("RoyalStar", "Torso", gold, .25, .85); chest.plate(star(.30, .45, 8, (0, .28)), .54, .08)
    fc = M("RoyalFur", "Head", "#fdf6ea", .95); fc.tube([(.70 * math.cos(t), .70 * math.sin(t), .50) for t in (2 * math.pi * k / 24 for k in range(25))], [.13] * 25, 8, cap=False)
    wh = M("WhiteHair", "Head", "#f4f1ec", .95)
    wh.lathe([(.60, -.62), (.70, -.50), (.735, -.1), (.72, .42), (.55, .60)], (0, -.02, 0), 22, a0=148, a1=392)
    build("xm_santa", "santa", None, santa_paint, keep={9343077757},
          extra=[vel, fc, chest, wh] + crown(gold, "#e11d48", .56, .70, 8, .42) + cape("Cape", "#9c0f1c", "#fdf6ea", 2.75, 2.5) +
          pauldrons("Pauldron", gold, "#fff0b8") + coat_skirt("Robe", red, "#fdf6ea", .85, .3) + spear("sword"))
    # ---- King Krampus
    iron, glow = "#2c2838", "#a855ff"
    kr_paint = garment("#241f30", "#4a4060", belt="#120f18", buckle="#8b5cf6", boots="#14111b", pants="#1d1928", hands="#15121b",
                       armor=("#3a3549", "#7c5cc0"), seed=3, bootcuff="#574c70")
    kc = M("KChest", "Torso", glow, .3, 0, 2.0); kc.plate([(0, .52), (.17, .28), (0, .02), (-.17, .28)], .55, .09)
    build("xm_krampus", "gary", "#8d7a9d", kr_paint,
          extra=[kc] + crown("#4b4460", glow, .54, .72, 9, .32, "IronCrown") + horns("KingHorns", "#2a2230", 1.0, 1.0, (.48, .05, .5), "king") +
          cape("Cloak", "#2a1744", "#6d6288", 2.75, 2.6) + pauldrons("KPauldron", iron, "#8b6fd0", .7) +
          coat_skirt("Tassets", "#2d2739", "#7c5cc0", .7, .26) + spear("axe"),
          hair=[("gary", 74671705389941, "#3a3148"), ("gary", 17844708555, "#3a3148")], eyes="purple")
    # ---- soldiers
    for i, (skin, body) in enumerate((("#F2C6A8", "kai"), ("#8D5B3E", "ben"))):
        g = garment("#c01826", "#fff3e0", belt="#f3c33c", buckle="#fff3e0", boots="#17120f", pants="#fbf3e6", hands="#fff3e0",
                    armor=(("#f0b429", "#b3131f") if i == 0 else ("#c01826", "#f0b429")), stripe="#f0b429", seed=i, bootcuff="#f0b429")
        hel = M("Helm", "Head", "#c01826", .5); hel.lathe([(.70, 0), (.72, .9), (.74, 1.0), (0, 1.02)], (0, 0, .12), 20)
        hg = M("HelmGold", "Head", "#ffc52e", .25, .85)
        hg.lathe([(.74, 0), (.76, .2), (.70, .2)], (0, 0, .10), 20); hg.lathe([(.75, 0), (.77, .13), (.70, .13)], (0, 0, .98), 20)
        hg.plate(star(.25, .45, 5, (0, .68)), .74, .08)
        plume = M("Plume", "Head", "#ffffff", .95); plume.ball((0, 0, 1.42), .24, 10, 1.5)
        build("xm_sguard_" + "ab"[i], body, skin, g, extra=[hel, hg, plume] + pauldrons("SP", "#f0b429", "#fff0b8", .58) + spear("candy"))
        k = garment("#231d33", "#51447a", belt="#120e1c", buckle="#a855ff", boots="#14101d", pants="#2b2340", hands="#17131f",
                    armor=(("#3b3450", "#8b5cf6") if i == 0 else ("#2a2438", "#5b3fa0")), seed=5 + i, bootcuff="#51447a")
        kh = M("KHelm", "Head", "#3b3450", .35, .7)
        kh.lathe([(.71, 0), (.71, .22), (.60, .52), (.30, .74), (0, .80)], (0, 0, .28), 16)
        kh.box((0, .70, .16), (.16, .1, .55)); kh.box((0, .67, .36), (1.1, .12, .12))
        for s in (-1, 1): kh.box((s * .66, .12, -.02), (.12, .7, .62))
        build("xm_kguard_" + "ab"[i], body, (PAL, "#8d7a9d")[i], k,
              extra=[kh] + horns("HelmHorns", "#c9bfe0", .95, 1.5, (.55, .05, .52)) + pauldrons("KP", "#2c2838", "#8b5cf6", .6) + spear("fork"), eyes="purple")
    # ---- citizens of Santa's town: red, green and gold coats, scarves, their own hair
    SC = [("mia", None, "#c8202f", "#fff3e0", 6794704014, "#2f8f4e", "#ffd34d", "#3a2a22"),
          ("ben", None, "#1f7a45", "#fff3e0", None, "#c8202f", "#fff3e0", "#5a3a22"),
          ("lily", None, "#e2a21f", "#fff8ea", 76933646020995, "#c8202f", "#fff3e0", "#7a1420"),
          ("remy", None, "#a3161f", "#ffd34d", 139952763739095, "#1f7a45", "#ffd34d", "#2d2320"),
          ("grandma", None, "#8f1b2a", "#fff3e0", None, "#e2a21f", "#fff3e0", "#4a2b20")]
    for i, (b, _, main_, trim, hid, s1, s2, pants) in enumerate(SC):
        d = load(b)
        sk = "#%02x%02x%02x" % tuple(int(255 * v) for v in d["parts"]["Head"]["color"])
        build("xm_scit_%d" % (i + 1), b, None, garment(main_, trim, belt="#3a2216", buckle="#ffc52e", boots="#3a2216", pants=pants, hands=sk, seed=i),
              extra=scarf(s1, s2) + (coat_skirt("Coat", main_, trim, .6, .28) if i in (0, 2, 4) else []), keep={a["id"] for a in d["accessories"]})
    # ---- citizens of Krampus' kingdom: hooded purple and teal wools, silver, horns, glowing eyes
    KC = [("theo", PAL, "#3d2a66", "#a99bd0", ("theo", 106533599599015, "#2a2036"), "#6d4bb0", "#d9d0f0"),
          ("rosa", DUSK, "#1f4a5a", "#9ad0d8", ("rosa", 112754742554681, "#d5cfe4"), "#3d2a66", "#a99bd0"),
          ("kai", PAL, "#54305f", "#d3a8dc", ("kai", 78195816190825, "#4a2f70"), "#1f4a5a", "#9ad0d8"),
          ("zoe", DUSK, "#2f3466", "#aab4f0", ("zoe", 82563746282309, "#7a5ab8"), "#8a3f86", "#f0c8ec")]
    for i, (b, sk, main_, trim, hair, s1, s2) in enumerate(KC):
        build("xm_kcit_%d" % (i + 1), b, sk, garment(main_, trim, belt="#17121f", buckle="#cfd6ea", boots="#1d1728", pants="#241d33", hands=sk, seed=i + 7),
              extra=scarf(s1, s2) + horns("Horns", ("#c9bfe0", "#5a4a70")[i % 2], (.85, 1.0, .75, .7)[i], 1.0) +
              (coat_skirt("Coat", main_, trim, .6, .28) if i in (1, 3) else []), hair=hair, eyes="purple")
    # ---- Santa's lost daughter (the flashback): white and gold, the first owner of the necklace
    build("xm_daughter", "lily", "#F6D9C4", garment("#f7efe2", "#ffc52e", belt="#b3131f", buckle="#ffc52e", boots="#8f1b2a", pants="#fff8ea", hands="#F6D9C4", seed=4),
          extra=coat_skirt("Dress", "#f7efe2", "#ffc52e", .72, .34) + crown("#ffd76a", "#7fd0ff", .62, .60, 6, .18, "Tiara") + necklace(),
          hair=("lily", 76933646020995, "#ffe0a0"))


if __name__ == "__main__":
    main()
