"""The town set: ground map, buildings, props (ATM, car, money) and the cast."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from engine import *

FONT = A + "/fonts/Montserrat-900.ttf"
FRED = A + "/fonts/Fredoka-var.ttf"

# ---------------------------------------------------------------- ground map  (x -120..120, z -120..120, 6 px/stud)
PPU = 6
def tile(path, size_studs, ppu=PPU):
    im = cv2.imread(path)[..., ::-1]
    n = int(size_studs * ppu)
    return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)

def build_ground():
    N = 240 * PPU
    grass = tile(A + "/textures/grass_col.jpg", 16)
    grass = (grass.astype(np.float32) * np.array([0.85, 1.05, 0.7])).clip(0, 255).astype(np.uint8)
    conc = tile(A + "/textures/concrete_col.jpg", 10)
    asph = tile(A + "/textures/asphalt_col.jpg", 12)
    rep = lambda t: np.tile(t, (N // t.shape[0] + 1, N // t.shape[1] + 1, 1))[:N, :N]
    G, C, S = rep(grass), rep(conc), rep(asph)
    S = (S.astype(np.float32) * 0.7).astype(np.uint8)
    img = G.copy()
    X = lambda x: int((x + 120) * PPU)
    def rect(x0, z0, x1, z1, src):
        img[X(z0):X(z1), X(x0):X(x1)] = src[X(z0):X(z1), X(x0):X(x1)]
    rect(-120, 6, 120, 22, S)          # main road (z 6..22) in front of everything
    rect(-120, -2, 120, 6, C)          # sidewalk
    rect(-120, 22, 120, 28, C)         # far sidewalk
    rect(-6, -40, 6, -2, C)            # alley between shops (x -6..6) going back to z -40
    rect(-30, -46, 30, -40, C)         # back lot
    rect(70, -40, 86, 6, C)            # mansion driveway
    # road lines
    for x in range(-120, 120, 8):
        img[X(13.8):X(14.2), X(x):X(x + 4)] = (240, 220, 60)
    # sidewalk seams
    for x in range(-120, 120, 5):
        img[X(-2):X(6), X(x):X(x) + 2] = (img[X(-2):X(6), X(x):X(x) + 2] * 0.75).astype(np.uint8)
    return np.ascontiguousarray(img)

# ---------------------------------------------------------------- text textures
def text_tex(key, lines, size=(512, 256), bg=(20, 24, 30, 255), fg=(80, 255, 120, 255), fsize=90, font=FONT):
    im = Image.new("RGBA", size, bg)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font, fsize)
    total = len(lines) * fsize * 1.1
    y = (size[1] - total) / 2
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((size[0] - w) / 2, y), ln, font=f, fill=fg)
        y += fsize * 1.1
    return TEX.add(key, np.array(im))

def bill_tex():
    im = Image.new("RGBA", (256, 128), (60, 150, 70, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 247, 119), outline=(200, 240, 190, 255), width=6)
    d.ellipse((90, 26, 166, 102), fill=(150, 210, 150, 255))
    f = ImageFont.truetype(FONT, 64)
    d.text((128, 64), "$", font=f, fill=(30, 90, 40, 255), anchor="mm")
    f2 = ImageFont.truetype(FONT, 28)
    d.text((30, 64), "100", font=f2, fill=(220, 255, 210, 255), anchor="lm")
    d.text((226, 64), "100", font=f2, fill=(220, 255, 210, 255), anchor="rm")
    return TEX.add("bill", np.array(im))

def sign_tex(key, text, bg, fg, size=(512, 128), fsize=80):
    return text_tex(key, [text], size, bg, fg, fsize, FRED)

# ---------------------------------------------------------------- props
def tex_quad(w, h, tid, mode=1, emis=0.0, color=(1, 1, 1)):
    V = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    UV = [(0, 1), (1, 1), (1, 0), (0, 0)]
    return Mesh(V, [(0, 1, 2), (0, 2, 3)], color, UV, tid, mode, emis)

class ATM:
    """Chunky Roblox ATM: body, screen (swappable texture), keypad, glowing trim."""
    def __init__(self):
        dark = hexc("#2b2f3a"); trim = hexc("#38f28a")
        parts = [box_mesh((3.2, 6.4, 2.2), dark, (0, 3.2, 0)),
                 box_mesh((3.6, 0.4, 2.6), hexc("#1b1e26"), (0, 6.6, 0)),
                 box_mesh((2.6, 0.5, 1.0), hexc("#555c6b"), (0, 2.6, 1.3)),       # keypad shelf
                 box_mesh((1.6, 0.18, 0.1), hexc("#111111"), (0, 2.0, 1.12)),      # cash slot
                 box_mesh((0.12, 6.4, 0.12), trim, (-1.62, 3.2, 1.12), emis=1),
                 box_mesh((0.12, 6.4, 0.12), trim, (1.62, 3.2, 1.12), emis=1),
                 box_mesh((3.3, 0.12, 0.12), trim, (0, 6.42, 1.12), emis=1)]
        keys = []
        for i in range(3):
            for j in range(3):
                keys.append(box_mesh((0.45, 0.12, 0.3), hexc("#d9dde6"), (-0.6 + 0.6 * i, 2.9, 1.05 + 0.32 * j - 0.3)))
        self.button = box_mesh((0.7, 0.2, 0.4), hexc("#ff3b3b"), (0, 2.95, 1.6))
        self.body = merge(parts + keys)
        self.screen_green = text_tex("atm_green", ["$ $ $", "FREE", "MONEY"], (512, 384), (10, 40, 20, 255), (90, 255, 140, 255), 96)
        self.screen_red = text_tex("atm_red", ["WARNING!", "PAYBACK", "TIME"], (512, 384), (60, 0, 0, 255), (255, 60, 60, 255), 84)
        self.screen = tex_quad(2.4, 1.8, self.screen_green, 1, 1.0)
        self.sign = tex_quad(3.2, 0.8, sign_tex("atm_sign", "ATM", (20, 20, 20, 255), (90, 255, 140, 255)), 1, 1.0)

    def items(self, M, red=False, press=0.0):
        self.screen.tex = self.screen_red if red else self.screen_green
        col = hexc("#ff2a2a") if red else hexc("#38f28a")
        for i in (4, 5, 6):
            pass
        out = [(M, self.body), (M @ trans(0, 4.4, 1.11), self.screen), (M @ trans(0, 7.25, 0.9), self.sign),
               (M @ trans(0, -0.12 * press, 0), self.button)]
        return out

class Car:
    """Low, wide Roblox sports car."""
    def __init__(self, color="#ff2d3c"):
        c = hexc(color); blk = hexc("#15161a"); gl = hexc("#8fd3ff")
        parts = [box_mesh((5.0, 1.2, 10.0), c, (0, 1.3, 0)),
                 box_mesh((4.3, 0.9, 0.12), gl, (0, 2.35, 1.45)),         # windshield (convertible)
                 box_mesh((4.6, 0.5, 1.2), hexc("#2a2a30"), (0, 2.0, -0.6)),  # seats
                 box_mesh((5.2, 0.4, 0.6), blk, (0, 0.9, 5.0)),          # bumper
                 box_mesh((5.2, 0.4, 0.6), blk, (0, 0.9, -5.0)),
                 box_mesh((4.8, 0.25, 1.0), blk, (0, 2.6, -4.6)),        # spoiler
                 box_mesh((0.3, 0.7, 0.3), blk, (-1.8, 2.2, -4.6)), box_mesh((0.3, 0.7, 0.3), blk, (1.8, 2.2, -4.6)),
                 box_mesh((1.0, 0.4, 0.1), hexc("#fff6c8"), (-1.8, 1.5, 5.02), emis=1),
                 box_mesh((1.0, 0.4, 0.1), hexc("#fff6c8"), (1.8, 1.5, 5.02), emis=1),
                 box_mesh((1.0, 0.35, 0.1), hexc("#ff4040"), (-1.8, 1.5, -5.02), emis=1),
                 box_mesh((1.0, 0.35, 0.1), hexc("#ff4040"), (1.8, 1.5, -5.02), emis=1)]
        for sx in (-2.55, 2.55):
            for sz in (-3.2, 3.2):
                parts.append(cyl_mesh(1.0, 0.8, blk, 14, "x", (sx, 1.0, sz)))
                parts.append(cyl_mesh(0.55, 0.85, hexc("#c9ccd4"), 10, "x", (sx, 1.0, sz)))
        self.mesh = merge(parts)

    def items(self, M):
        return [(M, self.mesh)]

class Money:
    """Bill particles. dir: horizontal launch direction; area: random start offset radius (rain)."""
    def __init__(self, n, seed, origin, t0, dur, spread=1.0, up=12.0, out=6.0, dir=(0, 0, 1), area=0.0):
        rng = np.random.default_rng(seed)
        self.q = tex_quad(1.6, 0.8, bill_tex(), 1)
        self.q.cull_near = 3.0
        d = np.array(dir, np.float32); d /= (np.linalg.norm(d) + 1e-9)
        perp = np.array([-d[2], 0, d[0]], np.float32)
        self.parts = []
        for i in range(n):
            ts = t0 + rng.uniform(0, dur)
            v = perp * rng.normal(0, 4 * spread) + d * rng.uniform(out * 0.3, out)
            v[1] = rng.uniform(up * 0.6, up * 1.3)
            p0 = np.array(origin, np.float32) + np.array([rng.uniform(-area, area), rng.uniform(0, area * 0.3), rng.uniform(-area, area)], np.float32)
            self.parts.append((p0, v.astype(np.float32), rng.uniform(0, 6.28, 3), rng.uniform(4, 12, 3), ts))

    def items(self, t):
        out = []
        for p0, v, a0, w, ts in self.parts:
            dt = t - ts
            if dt < 0:
                continue
            ta = max(v[1], 0) / 18.0
            if dt < ta:
                y = p0[1] + v[1] * dt - 9.0 * dt * dt
                hx = dt
            else:
                y = p0[1] + v[1] * ta - 9.0 * ta * ta - 3.0 * (dt - ta)
                hx = ta + 0.35 * (dt - ta)
            x = p0[0] + v[0] * hx + 0.5 * math.sin(dt * 3 + a0[0])
            z = p0[2] + v[2] * hx + 0.5 * math.cos(dt * 2.6 + a0[1])
            if y < 0.06:
                M = trans(x, 0.06, z) @ rot_y(a0[1]) @ rot_x(-math.pi / 2)
            else:
                M = trans(x, y, z) @ rot_y(a0[0] + w[0] * dt) @ rot_x(a0[1] + w[1] * dt) @ rot_z(a0[2] + w[2] * dt * 0.3)
            out.append((M, self.q))
        return out

# ---------------------------------------------------------------- town layout
class Town:
    def __init__(self):
        self.shop = load_model("8881398029")      # Small House (shops)
        self.mansion = load_model("8990504731")   # Main House -> mansion
        self.lamp = load_model("15077974482")
        self.bush = load_model("5003870763")
        self.trash = load_model("9523877223")
        self.vend = load_model("10904552162")
        self.fence = load_model("115166383514065")
        self.flower = load_model("1353190583")
        self.mail = load_model("16368315268")
        self.shop_sign = tex_quad(10, 2.2, sign_tex("shop1", "GROCERY", (200, 40, 40, 255), (255, 255, 255, 255)), 1)
        self.shop_sign2 = tex_quad(10, 2.2, sign_tex("shop2", "PIZZA", (240, 170, 30, 255), (255, 255, 255, 255)), 1)
        # gold gate pillars for the mansion
        gold = hexc("#f2c230")
        self.gate = merge([box_mesh((1.6, 6, 1.6), gold, (-8, 3, 0)), box_mesh((1.6, 6, 1.6), gold, (8, 3, 0)),
                           box_mesh((2.0, 0.6, 2.0), gold, (-8, 6.3, 0)), box_mesh((2.0, 0.6, 2.0), gold, (8, 6.3, 0))])
        self.mansion_sign = tex_quad(8, 1.6, sign_tex("mansion", "NOOB MANSION", (30, 30, 30, 255), (255, 210, 60, 255), (768, 128), 76), 1, 1.0)
        self.sold = tex_quad(3.4, 1.7, sign_tex("sold", "SOLD!", (230, 30, 40, 255), (255, 255, 255, 255), (384, 192), 110), 1)

    def items(self, sold=True):
        out = []
        # shops either side of the alley (front faces +z toward the street)
        for x, sign in ((-23, self.shop_sign), (23, self.shop_sign2)):
            out.append((trans(x, 0, -12) @ rot_y(math.pi), self.shop))
            out.append((trans(x, 13.5, -1.6), sign))
        for x in (-44, -8, 8, 44):
            out.append((trans(x, 0, 4.5) @ rot_y(math.pi / 2), self.lamp))
        out.append((trans(-38, 0, -1), self.bush)); out.append((trans(36, 0, -1), self.flower))
        out.append((trans(10, 0, 1.0), self.vend))
        out.append((trans(-11, 0, 0.5), self.trash))
        out.append((trans(-30, 0, 2.5), self.mail))
        # back lot behind the shops: fences
        for x in (-22, 22):
            out.append((trans(x, 0, -44), self.fence))
        out.append((trans(4, 0, -38), self.trash))
        # mansion district (east)
        out.append((trans(78, 0, -42) @ rot_y(math.pi / 2), self.mansion))
        out.append((trans(78, 0, 4.5), self.gate))
        out.append((trans(78, 7.2, 4.5), self.mansion_sign))
        if sold:
            out.append((trans(66, 2.2, 3.5) @ rot_y(0.25), self.sold))
        return out

# ---------------------------------------------------------------- cast
NOOB_COLORS = {"Head": hexc("#f5cd30"), "Torso": hexc("#0d69ac"), "Left Arm": hexc("#f5cd30"),
               "Right Arm": hexc("#f5cd30"), "Left Leg": hexc("#a4bd47"), "Right Leg": hexc("#a4bd47")}
