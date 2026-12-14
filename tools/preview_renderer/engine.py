"""Mini renderer for town-story-engine assets (no Blender): avatars, models, boxes, quads.
World: y up, studs. Camera looks along its forward vector."""
import ctypes, json, math, os
import numpy as np
import cv2
from PIL import Image

REPO = "/home/claude/repo_src/town-story-engine"
A = REPO + "/assets"
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "libraster.so"))
P = ctypes.c_void_p

# ---------------------------------------------------------------- textures
class Tex:
    def __init__(self):
        self.imgs, self.ids = [], {}
        self.buf = None

    def add(self, key, rgba):
        if key in self.ids:
            return self.ids[key]
        rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
        self.ids[key] = len(self.imgs)
        self.imgs.append(rgba)
        self.buf = None
        return self.ids[key]

    def load(self, path):
        if path not in self.ids:
            self.add(path, np.array(Image.open(path).convert("RGBA")))
        return self.ids[path]

    def pack(self):
        if self.buf is None:
            offs, o = [], 0
            for im in self.imgs:
                offs.append(o); o += im.size
            self.buf = np.concatenate([im.ravel() for im in self.imgs] or [np.zeros(4, np.uint8)])
            self.off = np.array(offs, np.int64)
            self.w = np.array([im.shape[1] for im in self.imgs], np.int32)
            self.h = np.array([im.shape[0] for im in self.imgs], np.int32)
        return self.buf, self.off, self.w, self.h

TEX = Tex()

# ---------------------------------------------------------------- math
def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], np.float32)

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], np.float32)

def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], np.float32)

def trans(x, y, z):
    m = np.eye(4, dtype=np.float32); m[:3, 3] = (x, y, z); return m

def scale(s):
    m = np.eye(4, dtype=np.float32); m[0, 0] = m[1, 1] = m[2, 2] = s; return m

def hexc(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# ---------------------------------------------------------------- meshes
class Mesh:
    """V (n,3) local, F (m,3), UV (n,2) or None, C (m,3) base colours, tex id, mode, emis (m,)"""
    def __init__(self, V, F, C, UV=None, tex=-1, mode=0, emis=None, lit=True):
        self.V = np.asarray(V, np.float32); self.F = np.asarray(F, np.int32)
        self.C = np.broadcast_to(np.asarray(C, np.float32), (len(self.F), 3)).copy()
        self.UV = None if UV is None else np.asarray(UV, np.float32)
        self.tex, self.mode = tex, mode
        self.emis = np.zeros(len(self.F), np.float32) if emis is None else np.broadcast_to(
            np.asarray(emis, np.float32), (len(self.F),)).copy()
        self.lit = lit

def box_mesh(size, color, center=(0, 0, 0), emis=0, tex=-1, uv_face=None):
    """Axis box. uv_face: index of the face (0 +x,1 -x,2 +y,3 -y,4 +z,5 -z) that gets the texture."""
    sx, sy, sz = [s / 2 for s in size]; cx, cy, cz = center
    faces = [((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
             ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
             ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
    V, F, UV = [], [], []
    hs = np.array([sx, sy, sz])
    for k, (n, u, v) in enumerate(faces):
        n, u, v = np.array(n), np.array(u), np.array(v)
        c = np.array(center) + n * hs
        du, dv = u * hs, v * hs
        b = len(V)
        for a, bb, uu, vv in ((-1, -1, 0, 1), (1, -1, 1, 1), (1, 1, 1, 0), (-1, 1, 0, 0)):
            V.append(c + a * du + bb * dv); UV.append((uu, vv))
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    m = Mesh(V, F, color, UV, -1, 0, emis)
    if uv_face is not None:
        m.tex = tex
        m.mode = 1
        # only one face textured: others keep flat by giving them a mode-0 split mesh
        sel = np.zeros(12, bool); sel[uv_face * 2:uv_face * 2 + 2] = True
        m.texmask = sel
    return m

def cyl_mesh(r, h, color, n=16, axis="y", center=(0, 0, 0)):
    V, F = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        V += [(r * math.cos(a), -h / 2, r * math.sin(a)), (r * math.cos(a), h / 2, r * math.sin(a))]
    V += [(0, -h / 2, 0), (0, h / 2, 0)]
    for i in range(n):
        j = (i + 1) % n
        F += [(2 * i, 2 * j, 2 * j + 1), (2 * i, 2 * j + 1, 2 * i + 1), (2 * n, 2 * j, 2 * i), (2 * n + 1, 2 * i + 1, 2 * j + 1)]
    V = np.array(V, np.float32)
    if axis == "x":
        V = V[:, [1, 0, 2]]
    elif axis == "z":
        V = V[:, [0, 2, 1]]
    return Mesh(V + np.array(center, np.float32), F, color)

def merge(meshes):
    """merge flat meshes (no texture) into one"""
    V, F, C, E, o = [], [], [], [], 0
    for m in meshes:
        V.append(m.V); F.append(m.F + o); C.append(m.C); E.append(m.emis); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(F), np.concatenate(C), None, -1, 0, np.concatenate(E))

_MODEL_CACHE = {}
def load_model(mid, gamma=True):
    if mid in _MODEL_CACHE:
        return _MODEL_CACHE[mid]
    z = np.load("%s/models/%s/model.npz" % (A, mid))
    out = []
    for kind in ("solid", "glass", "neon"):
        if kind + "_v" not in z.files:
            continue
        V = z[kind + "_v"][:, [0, 2, 1]] * np.array([1, 1, -1], np.float32)
        C = z[kind + "_c"]
        if gamma:
            C = np.clip(C, 0, 1) ** (1 / 2.2)
        if kind == "glass":
            C = C * 0.6 + np.array([0.55, 0.75, 0.9]) * 0.4
        out.append(Mesh(V, z[kind + "_f"], C, emis=1.0 if kind == "neon" else 0.0))
    m = merge(out)
    _MODEL_CACHE[mid] = m
    return m

# ---------------------------------------------------------------- avatars (R6, repo format)
FACES = A + "/generated/faces_classic"

class Avatar:
    def __init__(self, name=None, colors=None, face=None):
        """name: folder in assets/avatars_classic; or colors={'Head':..,'Torso':..,...} for a plain (noob) avatar."""
        if name:
            d = "%s/avatars_classic/%s" % (A, name)
            self.data = json.load(open(d + "/avatar.json"))
            self.dir = d
        else:
            d = "%s/avatars_classic/red" % A
            self.data = json.load(open(d + "/avatar.json"))
            self.data["accessories"] = []
            self.dir = d
        self.colors = colors
        self.parts = {}
        for pn, p in self.data["parts"].items():
            V = np.array(p["verts"], np.float32); F = np.array(p["faces"], np.int32); UV = np.array(p["uvs"], np.float32)
            if pn == "Head":
                col = colors["Head"] if colors else p["color"]
                tid = TEX.load(face or (d + "/face.png"))
                m = Mesh(V, F, col, UV, tid, 1)
            elif colors:
                m = Mesh(V, F, colors[pn])
            else:
                m = Mesh(V, F, (1, 1, 1), UV, TEX.load(d + "/" + p["texture"]), 2)
            self.parts[pn] = m
        self.acc = []
        for a in self.data["accessories"]:
            tid = TEX.load(self.dir + "/" + a["texture"]) if a.get("texture") else -1
            m = Mesh(a["verts"], a["faces"], a.get("tint", (1, 1, 1)), a["uvs"] if tid >= 0 else None, tid, 2 if tid >= 0 else 0)
            self.acc.append((a["part"], m, a["name"]))
        self.face_default = face or (d + "/face.png")

    def set_face(self, name):
        path = name if name.endswith(".png") else "%s/%s.png" % (FACES, name)
        self.parts["Head"].tex = TEX.load(path)

    def items(self, root, pose):
        """root: 4x4 world matrix at the feet. pose: dict of joint angles (deg):
        larm/rarm/lleg/rleg: swing (x), raise (z); head yaw/nod; torso pitch/roll; hat_lift"""
        g = lambda k: math.radians(pose.get(k, 0.0))
        P = self.data["parts"]
        tor = root @ rot_y(math.pi) @ trans(0, 3, 0) @ rot_x(g("torso.pitch")) @ rot_z(g("torso.roll"))
        out = [(tor, self.parts["Torso"])]
        mats = {"Torso": tor}
        J = {"Left Arm": "larm", "Right Arm": "rarm", "Left Leg": "lleg", "Right Leg": "rleg", "Head": "head"}
        for pn, key in J.items():
            p = P[pn]; c = np.array(p["center"], np.float32); pv = np.array(p["pivot"], np.float32)
            if key == "head":
                R = rot_y(g("head.yaw")) @ rot_x(g("head.nod"))
            else:
                side = -1 if pn.startswith("Left") else 1
                R = rot_z(side * g(key + ".raise")) @ rot_x(g(key + ".swing"))
            M = tor @ trans(*pv) @ R @ trans(*(c - pv))
            mats[pn] = M
            out.append((M, self.parts[pn]))
        for part, m, nm in self.acc:
            M = mats[part]
            if part == "Head" and pose.get("hat_lift") and ("Accessory (MeshPartAccessory)" == nm):
                M = M @ trans(0, pose["hat_lift"], 0) @ rot_z(math.radians(pose.get("hat_spin", 0)))
            out.append((M, m))
        return out

# ---------------------------------------------------------------- camera + frame
class Camera:
    def __init__(self, pos, target, vfov=55.0, roll=0.0):
        self.pos = np.array(pos, np.float32); self.target = np.array(target, np.float32)
        self.vfov = vfov; self.roll = roll

    def basis(self):
        f = self.target - self.pos; f /= np.linalg.norm(f)
        r = np.cross(f, np.array([0, 1, 0], np.float32)); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        if self.roll:
            c, s = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
            r, u = r * c + u * s, -r * s + u * c
        return r, u, f

SUN = np.array([0.45, 0.8, 0.4], np.float32); SUN /= np.linalg.norm(SUN)

class Renderer:
    def __init__(self, W=1080, H=1920, ss=1.5, ground_map=None, gm_origin=(-120, -120), gm_ppu=6):
        self.W, self.H, self.ss = W, H, ss
        self.w, self.h = int(W * ss), int(H * ss)
        self.gm = ground_map  # (H,W,3) uint8 top-down map, x->cols, z->rows
        self.gm_blur = cv2.resize(cv2.resize(ground_map, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA),
                                  (ground_map.shape[1], ground_map.shape[0]), interpolation=cv2.INTER_LINEAR) if ground_map is not None else None
        self.gm_origin, self.gm_ppu = gm_origin, gm_ppu
        self.sky_top = np.array([25, 105, 235], np.float32); self.sky_hor = np.array([150, 205, 255], np.float32)
        self.tint = None

    def background(self, cam, shadows=()):
        w, h = self.w, self.h
        r, u, f = cam.basis()
        fpx = (h / 2) / math.tan(math.radians(cam.vfov / 2))
        q = 8
        gw, gh = w // q + 1, h // q + 1
        xs = (np.arange(gw) * q - w / 2) / fpx; ys = -(np.arange(gh) * q - h / 2) / fpx
        X, Y = np.meshgrid(xs, ys)
        D = f[None, None] + X[..., None] * r[None, None] + Y[..., None] * u[None, None]
        D /= np.linalg.norm(D, axis=2, keepdims=True)
        dy = D[..., 1]
        # sky
        k = np.clip(dy, 0, 1) ** 0.6
        sky = self.sky_hor[None, None] * (1 - k[..., None]) + self.sky_top[None, None] * k[..., None]
        # ground hit
        t = np.where(dy < -1e-4, -cam.pos[1] / np.minimum(dy, -1e-4), 1e5)
        gx = cam.pos[0] + t * D[..., 0]; gz = cam.pos[2] + t * D[..., 2]
        mx = ((gx - self.gm_origin[0]) * self.gm_ppu).astype(np.float32)
        mz = ((gz - self.gm_origin[1]) * self.gm_ppu).astype(np.float32)
        big = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
        MX, MZ, T = big(mx), big(mz), big(np.minimum(t, 2000))
        g1 = cv2.remap(self.gm, MX, MZ, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        g2 = cv2.remap(self.gm_blur, MX, MZ, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        wb = np.clip((T - 25) / 60, 0, 1)[..., None]
        ground = g1 * (1 - wb) + g2 * wb
        fog = (1 - np.exp(-T / 260))[..., None]
        skyb = big(sky[..., 0]), big(sky[..., 1]), big(sky[..., 2])
        skyb = np.stack(skyb, 2)
        ground = ground * (1 - fog) + skyb * fog
        isg = (big((dy < -1e-4).astype(np.float32)) > 0.5)[..., None]
        img = np.where(isg, ground, skyb)
        img = np.clip(img, 0, 255).astype(np.uint8)
        # blob shadows (on ground)
        if shadows:
            ov = img.copy()
            for (x, z, rad) in shadows:
                pts = []
                for i in range(24):
                    a = 2 * math.pi * i / 24
                    p = self.project_pts(cam, np.array([[x + rad * math.cos(a), 0.02, z + rad * 0.8 * math.sin(a)]], np.float32))
                    if p is None: pts = None; break
                    pts.append(p[0])
                if pts:
                    cv2.fillPoly(ov, [np.int32(np.array(pts) * 16)], (0, 0, 0), cv2.LINE_AA, shift=4)
            img = cv2.addWeighted(img, 0.62, ov, 0.38, 0) if True else img
            # only darken where shadows were drawn: blend mask
        return img

    def project_pts(self, cam, Pw):
        r, u, f = cam.basis()
        d = Pw - cam.pos
        xc, yc, zc = d @ r, d @ u, d @ f
        if np.any(zc < 0.2):
            return None
        fpx = (self.h / 2) / math.tan(math.radians(cam.vfov / 2))
        return np.stack([self.w / 2 + fpx * xc / zc, self.h / 2 - fpx * yc / zc], 1)

    def render(self, cam, items, shadows=(), glow=1.0, post=None):
        """items: list of (M 4x4, Mesh)"""
        w, h = self.w, self.h
        bg = self.background(cam, shadows)
        r, u, f = cam.basis()
        fpx = (h / 2) / math.tan(math.radians(cam.vfov / 2))
        recs = []
        for M, m in items:
            if getattr(m, 'cull_near', 0) and np.linalg.norm(M[:3, 3] - cam.pos) < m.cull_near:
                continue
            V = m.V @ M[:3, :3].T + M[:3, 3]
            d = V - cam.pos
            xc, yc, zc = d @ r, d @ u, d @ f
            T = m.F
            z3 = zc[T]
            keep = np.all(z3 > 0.25, axis=1)
            if not keep.any():
                continue
            T = T[keep]
            sx = w / 2 + fpx * xc / np.maximum(zc, 1e-3); sy = h / 2 - fpx * yc / np.maximum(zc, 1e-3)
            # cull fully offscreen
            xs, ys = sx[T], sy[T]
            on = ~((xs.max(1) < 0) | (xs.min(1) > w) | (ys.max(1) < 0) | (ys.min(1) > h))
            T = T[on]
            if not len(T):
                continue
            idx = np.nonzero(keep)[0][on]
            W3 = V[T]
            n = np.cross(W3[:, 1] - W3[:, 0], W3[:, 2] - W3[:, 0])
            n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
            view = W3.mean(1) - cam.pos
            flip = np.sum(n * view, 1) > 0
            n[flip] *= -1
            if m.lit:
                sh = 0.48 + 0.7 * np.clip(n @ SUN, 0, 1) + 0.06 * n[:, 1]
            else:
                sh = np.ones(len(T), np.float32)
            dist = np.linalg.norm(view, axis=1)
            fog = (1 - np.exp(-dist / 260))[:, None]
            C = m.C[idx] * (1 - fog) + (self.sky_hor / 255) * fog
            rec = np.zeros((len(T), 22), np.float32)
            iw = 1.0 / zc[T]
            for k in range(3):
                rec[:, 5 * k] = sx[T[:, k]]; rec[:, 5 * k + 1] = sy[T[:, k]]; rec[:, 5 * k + 2] = iw[:, k]
                if m.UV is not None:
                    rec[:, 5 * k + 3] = m.UV[T[:, k], 0] * iw[:, k]; rec[:, 5 * k + 4] = m.UV[T[:, k], 1] * iw[:, k]
            rec[:, 15:18] = C; rec[:, 18] = sh
            rec[:, 19] = m.tex if m.tex >= 0 else -1
            mode = np.full(len(T), m.mode, np.float32)
            if hasattr(m, "texmask"):
                mode = np.where(m.texmask[idx], m.mode, 0).astype(np.float32)
            rec[:, 20] = mode if m.UV is not None and m.tex >= 0 else 0
            rec[:, 21] = m.emis[idx]
            recs.append(rec)
        rgb = np.ascontiguousarray(bg)
        zb = np.zeros((h, w), np.float32); em = np.zeros((h, w), np.uint8)
        if recs:
            R = np.ascontiguousarray(np.concatenate(recs))
            buf, off, tw, th = TEX.pack()
            lib.raster(R.ctypes.data_as(P), ctypes.c_int(len(R)), ctypes.c_int(w), ctypes.c_int(h),
                       rgb.ctypes.data_as(P), zb.ctypes.data_as(P), em.ctypes.data_as(P),
                       buf.ctypes.data_as(P), off.ctypes.data_as(P), tw.ctypes.data_as(P), th.ctypes.data_as(P))
        img = rgb
        if glow and em.any():
            small = cv2.resize(img * em[..., None], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), 9)
            img = cv2.add(img, cv2.convertScaleAbs(cv2.resize(small, (w, h)), alpha=1.6 * glow))
        img = cv2.resize(img, (self.W, self.H), interpolation=cv2.INTER_AREA)
        if post:
            img = post(img)
        return img
