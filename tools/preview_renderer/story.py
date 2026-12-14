"""The Poor Noob Who Found a Secret ATM: 30 s, 6 story beats, 22 shots."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from world import *

FPS = 30
DUR = 30.0
W, H = 1080, 1920

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return np.asarray(a, np.float32) * (1 - u) + np.asarray(b, np.float32) * u
def place(x, z, yaw=0.0, y=0.0): return trans(x, y, z) @ rot_y(math.radians(yaw))
def yaw_to(src, dst): return math.degrees(math.atan2(dst[0] - src[0], dst[1] - src[1]))

def walk(t, speed=1.0, amp=32):
    s = math.sin(2 * math.pi * t * 1.9 * speed)
    return {"lleg.swing": amp * s, "rleg.swing": -amp * s, "larm.swing": -amp * 0.8 * s, "rarm.swing": amp * 0.8 * s}, 0.12 * abs(s)

def laugh(t, seed=0):
    k = math.sin(2 * math.pi * 4.2 * t + seed)
    return {"torso.pitch": -6 + 9 * k, "head.nod": -14 + 6 * k, "larm.swing": 28, "larm.raise": -12,
            "rarm.swing": 88 + 6 * k, "rarm.raise": 4}, 0.08 * abs(k)

def breathe(t, seed=0):
    return {"torso.pitch": 1.5 * math.sin(2.1 * t + seed), "larm.raise": 3 + 2 * math.sin(2.1 * t + seed),
            "rarm.raise": 3 + 2 * math.sin(2.1 * t + seed + 1)}

def shake(cam, t, amt):
    if amt <= 0:
        return cam
    n = lambda f, p: math.sin(t * f + p) * 0.6 + math.sin(t * f * 2.3 + p * 1.7) * 0.4
    cam.pos = cam.pos + np.array([n(37, 1), n(41, 2), 0], np.float32) * amt
    cam.target = cam.target + np.array([n(33, 3), n(29, 4), 0], np.float32) * amt
    return cam

def merge_pose(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, 0) + v
    return out

# ---------------------------------------------------------------- set-up
print("building set ...")
GROUND = build_ground()
REND = Renderer(W, H, ss=1.5, ground_map=GROUND)
TOWN = Town()
noob = Avatar(colors=NOOB_COLORS, face=FACES + "/sad.png")
mayor = Avatar("mayor")
skye = Avatar("skye")
# the noob's "rich" sunglasses: same shades the rich kid wears
_g = [a for a in skye.acc if "Glasses" in a[2]][0]
GLASSES = _g[1]
atm = ATM()
car = Car()

# ATM placements
ATM_HIDE = place(-14, -29, 90)       # behind the grocery shop, facing +x (toward the alley)
ATM_SLOT = np.array([-14 + 1.15, 2.0, -29], np.float32)
ATM_LAST = (101.0, 2.0)               # where it pops in behind the rich kids (x, z)

MONEY1 = Money(80, 1, ATM_SLOT, 9.2, 1.8, spread=0.8, up=11, out=4, dir=(1, 0, 0))   # burst out of the slot
MONEY2 = Money(110, 2, (-9, 15, -29), 9.6, 3.4, spread=0.3, up=0.1, out=0.5, area=9)  # rain over the noob
MONEY3 = Money(70, 3, (80, 16, 6), 14.4, 9.0, spread=0.3, up=0.1, out=0.5, area=12)   # rain at the mansion

class Twinkles:
    def __init__(self, center, n, radius, color, seed, size=0.35):
        rng = np.random.default_rng(seed)
        self.p = [(np.array(center, np.float32) + rng.normal(0, 1, 3).astype(np.float32) * radius, rng.uniform(0, 6.3), rng.uniform(5, 9)) for _ in range(n)]
        self.m = box_mesh((size, size, size), hexc(color), emis=1)

    def items(self, t, gain=1.0):
        out = []
        for p, ph, f in self.p:
            s = max(0.0, math.sin(t * f + ph)) * gain
            if s > 0.05:
                out.append((trans(*p) @ rot_y(t * 3 + ph) @ rot_x(0.7) @ scale(s), self.m))
        return out

SPARK_ATM = Twinkles((-13.2, 4.5, -29), 26, 2.4, "#9cffc0", 5)
SPARK_NOOB = Twinkles((76, 4, 7), 20, 2.0, "#ffe680", 6, 0.3)
PUFF = box_mesh((1, 1, 1), hexc("#f4f4f4"))
_rng = np.random.default_rng(9)
PUFF_DIRS = [(_rng.normal(0, 1, 3) * np.array([1, 0.7, 1])).astype(np.float32) for _ in range(16)]

def puff_items(t, t0, center):
    u = (t - t0) / 0.7
    if u < 0 or u > 1:
        return []
    out = []
    for d in PUFF_DIRS:
        p = np.array(center, np.float32) + d * (1.2 + 3.5 * eout(u))
        s = 1.6 * math.sin(math.pi * u) + 0.1
        out.append((trans(*p) @ rot_y(float(d[0]) * 3 + u * 2) @ rot_x(float(d[1]) * 2) @ scale(s), PUFF))
    return out

def avatar_items(av, M, pose, face=None, extra=None):
    if face:
        av.set_face(face)
    out = av.items(M, pose)
    if extra:
        out += extra
    return out

def noob_items(M, pose, face, glasses=False, glasses_drop=0.0):
    noob.set_face(face)
    out = noob.items(M, pose)
    if glasses:
        # head matrix = 6th item (Head) in order Torso, LA, RA, LL, RL, Head
        head = out[5][0]
        g = head @ trans(0, -0.52 - glasses_drop, -0.04) @ rot_x(math.radians(-40 * clamp(glasses_drop / 0.6)))
        out.append((g, GLASSES))
    return out

# ---------------------------------------------------------------- beat 1: street (0-3 s)
N1, M1, S1 = (0.0, 1.6), (-2.9, 3.9), (2.9, 4.1)

def street(t):
    items = TOWN.items(sold=False)
    pn, b = {"head.nod": 16, "larm.raise": 2, "rarm.raise": 2, "torso.pitch": 6}, 0
    face_n = "sad" if t < 2.2 else "cry"
    items += noob_items(place(*N1, 0), pn, face_n)
    pm, bm = laugh(t, 0)
    items += avatar_items(mayor, place(*M1, yaw_to(M1, N1), bm), pm, "grin")
    ps, bs = laugh(t, 1.3)
    ps["rarm.swing"], ps["larm.swing"] = 30, 85        # she points with the other hand
    items += avatar_items(skye, place(*S1, yaw_to(S1, N1), bs), ps, "grin")
    return items, [(N1[0], N1[1], 1.3), (M1[0], M1[1], 1.3), (S1[0], S1[1], 1.3)]

# ---------------------------------------------------------------- beat 2: alley + secret ATM (3-8 s)
def noob_path_alley(t):
    """t in absolute seconds 3..8 -> (x, z, yaw, pose, bob, face)"""
    if t < 4.6:                                   # walk down the alley, sad
        u = (t - 3.0) / 1.6
        x, z = 0.0, lerp(1.5, -10.0, u)
        p, b = walk(t, 0.9, 26)
        p.update({"head.nod": 14})
        return x, float(z), 180.0, p, b, "sad"
    if t < 5.4:
        u = (t - 4.6) / 0.8
        x, z = 0.0, float(lerp(-20.0, -26.0, eout(u)))
        p, b = walk(t, 0.9, 26 * (1 - u))
        p.update({"head.nod": 10 * (1 - u)})
        return x, z, 180.0, p, b, "sad"
    if t < 7.0:                                   # notices the glow, turns
        u = clamp((t - 5.4) / 0.35)
        return 0.0, -26.0, 180 + 90 * ease(u), {"head.yaw": 0, "larm.raise": 18 * u, "rarm.raise": 18 * u}, 0, "shock" if u > 0.5 else "sad"
    # shock reaction
    u = clamp((t - 7.0) / 0.25)
    return -1.0, -27.5, 90 + 180, {"larm.raise": 150 * eout(u), "rarm.raise": 150 * eout(u), "head.nod": -10}, 0.35 * math.sin(math.pi * clamp((t - 7.0) / 0.4)), "shock"

def alley(t, atm_on=True):
    items = TOWN.items(sold=False)
    x, z, yaw, p, b, face = noob_path_alley(t)
    items += noob_items(place(x, z, yaw, b), p, face)
    items += atm.items(ATM_HIDE)
    items += SPARK_ATM.items(t, 0.8)
    return items, [(x, z, 1.3)]

# ---------------------------------------------------------------- beat 3: button + money (8-13 s)
NA = (-11.0, -29.0)

def money_scene(t):
    items = TOWN.items(sold=False)
    press = 0.0
    if t < 9.3:
        u = clamp((t - 8.25) / 0.45)
        back = clamp((t - 8.9) / 0.3)
        sw = 70 * eout(u) * (1 - 0.6 * back)
        p = {"rarm.swing": sw, "rarm.raise": -8, "head.nod": 18 * eout(u), "torso.pitch": 8 * eout(u)}
        press = 1.0 if 8.7 < t < 9.05 else 0.0
        face = "worried" if t < 8.7 else "shock"
        bob = 0
    else:                                        # celebrates: hops with arms up
        k = abs(math.sin(2 * math.pi * 1.7 * (t - 9.3)))
        p = {"larm.raise": 150 + 15 * k, "rarm.raise": 150 + 15 * k, "lleg.swing": 15 * k, "rleg.swing": -15 * k, "head.nod": -12}
        bob = 1.1 * k
        face = "grin" if t < 11.0 else "happy"
    yaw = -90 if t < 9.3 else -90 + 180 * eout((t - 9.3) / 0.35)
    items += noob_items(place(NA[0], NA[1], yaw, bob), p, face)
    items += atm.items(ATM_HIDE, press=press)
    items += MONEY1.items(t)
    items += MONEY2.items(t)
    items += SPARK_ATM.items(t, 1.0 if t > 9.2 else 0.5)
    return items, [(NA[0], NA[1], 1.3)]

# ---------------------------------------------------------------- beat 4: car + mansion (13-18 s)
CAR_STOP = 73.0

def car_x(t):
    # drives from x=20 at 13.0 and brakes to CAR_STOP at 14.6
    u = clamp((t - 13.0) / 1.6)
    return 20 + (CAR_STOP - 20) * (1 - (1 - u) ** 2)

def noob_mansion(t):
    """returns items for the noob (in car / jumping out / posing) + shadow"""
    cm = place(car_x(t), 11, 90)
    seat = cm @ trans(-1.1, -0.55, -0.4)
    if t < 14.75:
        wave = math.sin(2 * math.pi * 3 * t)
        p = {"lleg.swing": 90, "rleg.swing": 90, "larm.swing": 55, "rarm.swing": 60 if t < 14.0 else 160,
             "rarm.raise": 0 if t < 14.0 else 20 + 15 * wave}
        return noob_items(seat, p, "smug", glasses=True), None
    # jump out: arc from the seat to the pavement in front of the gate
    land = (78.0, 6.5)
    if t < 15.25:
        u = (t - 14.75) / 0.5
        s0 = seat[:3, 3]
        x = float(lerp(s0[0], land[0], u)); z = float(lerp(s0[2], land[1], u))
        y = float(lerp(s0[1], 0, u)) + 3.0 * math.sin(math.pi * u)
        p = {"lleg.swing": 90 * (1 - u), "rleg.swing": 90 * (1 - u), "larm.raise": 140, "rarm.raise": 140}
        return noob_items(place(x, z, 180 * u + 90 * (1 - u), y), p, "grin", glasses=True), (x, z, 1.2)
    # land, then pose (arms crossed, smug)
    u = clamp((t - 15.25) / 0.2)
    squash = 0.35 * math.sin(math.pi * u) if u < 1 else 0
    if t < 16.2:
        p = {"larm.raise": 150, "rarm.raise": 150, "head.nod": -10}
        face = "grin"
    else:
        v = eout((t - 16.2) / 0.25)
        p = merge_pose({"larm.swing": 75 * v, "rarm.swing": 70 * v, "larm.raise": -55 * v, "rarm.raise": -55 * v,
                        "head.nod": -8, "head.yaw": 8 * math.sin(t * 2)}, breathe(t))
        face = "smug"
    return noob_items(place(land[0], land[1], 0, -squash * 0.3), p, face, glasses=True), (land[0], land[1], 1.3)

def mansion(t, sold=True):
    items = TOWN.items(sold=sold)
    items += car.items(place(car_x(t), 11, 90))
    ni, sh = noob_mansion(t)
    items += ni
    items += MONEY3.items(t)
    shadows = [sh] if sh else []
    return items, shadows

# ---------------------------------------------------------------- beat 5: rich kids shocked (18-24 s)
NOOB_POSE_POS = (78.0, 6.5)
MK, SK = (92.5, 3.0), (95.5, 3.4)

def rich_kids(t, turn=0.0, ending=False):
    out, sh = [], []
    # walking in from the right, stopping at 19.2
    if t < 19.2:
        u = (t - 18.0) / 1.2
        dx = 6 * (1 - u)
        pm, bm = walk(t, 1.0, 28); ps, bs = walk(t + 0.2, 1.0, 28)
        mpos, spos = (MK[0] + dx, MK[1]), (SK[0] + dx, SK[1])
        ym, ys = -90 + 25 * u, -90 + 20 * u
        fm, fs = "talk" if int(t * 8) % 2 else "happy", "happy"
        pm["head.yaw"] = 40 * (1 - u); ps["head.yaw"] = -30 * (1 - u)
        hat = 0
    else:
        mpos, spos = MK, SK
        ym, ys = yaw_to(MK, NOOB_POSE_POS), yaw_to(SK, NOOB_POSE_POS)
        bm = bs = 0
        if not ending:
            s = eout((t - 19.75) / 0.2)
            pm = merge_pose({"larm.raise": 160 * s, "rarm.raise": 160 * s, "head.nod": -10 * s}, breathe(t))
            s2 = eout((t - 21.1) / 0.2) if t > 21.0 else eout((t - 19.9) / 0.3)
            ps = merge_pose({"larm.swing": 120 * s2, "rarm.swing": 120 * s2, "larm.raise": -25 * s2, "rarm.raise": -25 * s2,
                             "head.nod": -8 * s2}, breathe(t, 1))     # hands on cheeks
            fm = "shock" if t > 19.75 else "happy"
            fs = "shock" if t > 19.95 else "happy"
            bs = 0.4 * math.sin(math.pi * clamp((t - 21.1) / 0.35)) if t > 21.1 else 0
        else:
            # ending: they slowly turn round to face the ATM behind them
            ym = ym + (yaw_to(MK, ATM_LAST) - ym) * turn
            ys = ys + (yaw_to(SK, ATM_LAST) - ys) * turn
            pm = merge_pose({"larm.raise": 20, "rarm.raise": 20, "head.nod": -6}, breathe(t))
            ps = merge_pose({"larm.raise": 20, "rarm.raise": 20, "head.nod": -6}, breathe(t, 1))
            fm = fs = "worried" if turn > 0.4 else "smug"
            if t > 28.2:
                fm = fs = "shock"
        hat = 0.0
        if not ending and t > 19.85:          # top hat pops off and comes back down
            v = clamp((t - 19.85) / 0.9)
            hat = 3.2 * math.sin(math.pi * v)
        pm["hat_lift"] = hat; pm["hat_spin"] = 720 * clamp((t - 19.85) / 0.9) if hat else 0
    out += avatar_items(mayor, place(mpos[0], mpos[1], ym, bm), pm, fm)
    out += avatar_items(skye, place(spos[0], spos[1], ys, bs), ps, fs)
    sh += [(mpos[0], mpos[1], 1.3), (spos[0], spos[1], 1.3)]
    return out, sh

def reaction(t):
    items = TOWN.items(sold=True)
    items += car.items(place(CAR_STOP, 11, 90))
    p = merge_pose({"larm.swing": 75, "rarm.swing": 70, "larm.raise": -55, "rarm.raise": -55, "head.nod": -8}, breathe(t))
    if t > 22.4:                                  # waves at them
        w = math.sin(2 * math.pi * 3 * t)
        p = {"rarm.raise": 150 + 20 * w, "larm.swing": 10, "head.yaw": -20}
    items += noob_items(place(*NOOB_POSE_POS, 60 if t > 22.4 else 0), p, "smug", glasses=True)
    ri, rs = rich_kids(t)
    items += ri
    items += MONEY3.items(t)
    return items, rs + [(NOOB_POSE_POS[0], NOOB_POSE_POS[1], 1.3)]

# ---------------------------------------------------------------- beat 6: the ATM comes back (24-30 s)
def atm_last_M(t):
    u = clamp((t - 24.15) / 0.35)
    s = 0.0 if t < 24.15 else (1 + 0.25 * math.sin(math.pi * u) * (1 - u)) * eout(u)
    return place(ATM_LAST[0], ATM_LAST[1], -90) @ scale(max(s, 1e-3)), s

def ending(t):
    items = TOWN.items(sold=True)
    items += car.items(place(CAR_STOP, 11, 90))
    turn = ease((t - 25.5) / 1.1)
    ri, rs = rich_kids(t, turn, ending=True)
    items += ri
    # noob
    if t < 27.25:
        p = merge_pose({"larm.swing": 75, "rarm.swing": 70, "larm.raise": -55, "rarm.raise": -55, "head.nod": -8}, breathe(t))
        face, gd = "smug", 0.0
    else:
        u = eout((t - 27.25) / 0.25)
        p = {"larm.raise": 40 * u, "rarm.raise": 40 * u, "head.nod": -6, "torso.pitch": -6 * u}
        face = "shock"
        gd = 0.9 * clamp((t - 27.35) / 0.3)
    items += noob_items(place(*NOOB_POSE_POS, 45), p, face, glasses=True, glasses_drop=gd)
    M, s = atm_last_M(t)
    if s > 0.01:
        items += atm.items(M, red=True)
    items += puff_items(t, 24.1, (ATM_LAST[0], 3.0, ATM_LAST[1]))
    return items, rs + [(NOOB_POSE_POS[0], NOOB_POSE_POS[1], 1.3)] + ([(ATM_LAST[0], ATM_LAST[1], 2.0)] if s > 0.5 else [])

# ---------------------------------------------------------------- shots
def C(pos, tgt, fov=50, roll=0): return Camera(pos, tgt, fov, roll)

def head(x, z, h=4.4): return (x, h, z)

SHOTS = []
def shot(t0, t1, world, cam, punch=True, fx=None):
    SHOTS.append(dict(t0=t0, t1=t1, world=world, cam=cam, punch=punch, fx=fx))

# 1. hook: push in on the noob being laughed at
shot(0.0, 1.5, street, lambda t, u: shake(C(lerp((0.5, 7.5, 21), (0, 5.4, 13.5), eout(u)), (0, 3.4, 2.4), 52, 6 * (1 - eout(u))), t, 0.05))
shot(1.5, 2.25, street, lambda t, u: C(lerp((-0.4, 5.0, 0.2), (-0.9, 4.9, 0.7), u), (-2.9, 4.2, 3.9), 46))
shot(2.25, 3.0, street, lambda t, u: C(lerp((0.8, 4.0, 8.6), (0.5, 4.1, 7.2), u), (0, 3.9, 1.6), 38))
# 2. alley walk, discovery
shot(3.0, 4.6, alley, lambda t, u: C((1.4, 4.2, float(lerp(1.5, -10, (t - 3) / 1.6)) - 7.0), (0, 3.6, float(lerp(1.5, -10, (t - 3) / 1.6))), 48))
shot(4.6, 5.8, alley, lambda t, u: C(lerp((6, 6.5, -12), (4.5, 5.5, -15), u), (-5, 3.6, -27), 52))
shot(5.8, 7.0, alley, lambda t, u: C(lerp((-4.5, 1.2, -24.0), (-7.4, 2.0, -26.6), eout(u)), (-14, 4.0, -29), 52, -5 * u),
     fx="green")
shot(7.0, 8.0, alley, lambda t, u: shake(C(lerp((-8.0, 4.4, -25.6), (-6.6, 4.4, -26.2), eout(u)), (-1.0, 4.0, -27.5), 44), t, 0.06 * (1 - u)),
     fx="green")
# 3. button, money
shot(8.0, 9.25, money_scene, lambda t, u: C(lerp((-10.0, 5.2, -21.0), (-10.8, 4.8, -22.4), u), (-12.2, 3.6, -29), 46))
shot(9.25, 11.0, money_scene, lambda t, u: shake(C(lerp((-1.5, 6.5, -17), (-3.5, 5.5, -19.5), u), (-11.5, 4.5, -29), 56), t, 0.22 * (1 - u) + 0.05),
     fx="flash")
shot(11.0, 13.0, money_scene, lambda t, u: C((NA[0] + 9.5 * math.cos(-0.6 + 1.2 * u), 2.0, NA[1] + 9.5 * math.sin(-0.6 + 1.2 * u)), (NA[0], 4.6, NA[1]), 56))
# 4. car + mansion
shot(13.0, 14.6, mansion, lambda t, u: C((car_x(t) - 7, 3.2, 23), (car_x(t) - 1, 2.6, 11), 46), fx=None)
shot(14.6, 16.2, mansion, lambda t, u: C(lerp((70, 3.5, 22), (74, 12, 36), ease(u)), lerp((76, 3.5, 7), (78, 9, -22), ease(u)), 55))
shot(16.2, 18.0, mansion, lambda t, u: C(lerp((79.5, 1.6, 14.5), (78.8, 2.4, 12.5), eout(u)), (78, 4.3, 7), 44), fx="gold")
# 5. rich kids react
shot(18.0, 19.6, reaction, lambda t, u: C(lerp((84.5, 4.6, 13.5), (85.5, 4.4, 12.5), u), (float(lerp(97, 94, u)), 3.9, 3), 44))
shot(19.6, 21.0, reaction, lambda t, u: shake(C(lerp((88.4, 4.9, 6.2), (89.4, 4.8, 5.3), eout(u)), (92.5, 4.9, 3.0), 46), t, 0.05),
     fx="zoom")
shot(21.0, 22.4, reaction, lambda t, u: shake(C(lerp((90.8, 4.4, 8.2), (91.6, 4.4, 7.2), eout(u)), (95.5, 4.2, 3.4), 44), t, 0.04),
     fx="zoom")
shot(22.4, 24.0, reaction, lambda t, u: C(lerp((83.5, 7.0, 41), (84.5, 6.5, 38), u), (86, 4.0, 4), 60))
# 6. the ATM comes back
shot(24.0, 25.5, ending, lambda t, u: shake(C(lerp((86.0, 5.0, 15.0), (87.0, 4.8, 13.8), u), (97.5, 4.0, 2.5), 50), t, 0.15 * math.exp(-max(0, t - 24.15) * 4)),
     fx="red")
shot(25.5, 27.0, ending, lambda t, u: C(lerp((103.5, 4.8, 8.5), (102.8, 4.7, 7.6), u), (94, 4.3, 3.0), 46), fx="red")
shot(27.0, 28.3, ending, lambda t, u: shake(C(lerp((80.6, 4.5, 11.0), (80.0, 4.5, 9.9), eout(u)), (78, 4.4, 6.5), 40), t, 0.03), fx="red")
shot(28.3, 30.0, ending, lambda t, u: C(lerp((93.0, 5.0, -1.5), (96.4, 4.45, 1.7), eout(u)), (ATM_LAST[0], 4.4, ATM_LAST[1]), 46), fx="red_end")

# ---------------------------------------------------------------- captions (house style: Fredoka bold, white, black stroke, pop)
LINES = [
    (0.10, 2.95, "This noob was SO poor... the rich kids LAUGHED at him!"),
    (3.05, 5.75, "But behind the old shop... something was GLOWING."),
    (5.85, 7.90, "A SECRET ATM!"),
    (8.05, 9.20, "He pressed ONE button..."),
    (9.30, 12.85, "...and money went EVERYWHERE!"),
    (13.05, 15.55, "He bought a SPORTS CAR..."),
    (15.65, 17.90, "...and a MANSION!"),
    (18.05, 20.40, "The rich kids couldn't believe it."),
    (20.50, 23.85, "Their jaws hit the FLOOR!"),
    (24.05, 26.70, "But then... the ATM came BACK."),
    (26.80, 28.25, "And this time... it was RED."),
]

def _font(sz):
    f = ImageFont.truetype(FRED, sz)
    try:
        f.set_variation_by_axes([700, 100])
    except Exception:
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f

def chunks():
    out = []
    for t0, t1, text in LINES:
        words = text.split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(" ".join(cur)) > 9 or w.endswith(("...", "!", ".")):
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        wts = [sum(len(w) + 3 for w in g) for g in groups]
        tt = t0
        for g, wgt in zip(groups, wts):
            d = (t1 - t0) * wgt / sum(wts)
            out.append((tt, tt + d, " ".join(g)))
            tt += d
    return out

CHUNKS = chunks()
_cap_cache = {}

def cap_img(text):
    if text in _cap_cache:
        return _cap_cache[text]
    words = text.split()
    f = _font(112)
    stroke = 11
    tmp = Image.new("RGBA", (10, 10)); d = ImageDraw.Draw(tmp)
    sp = d.textlength(" ", font=f)
    ws = [d.textlength(w, font=f) for w in words]
    tw = int(sum(ws) + sp * (len(words) - 1)) + stroke * 2 + 20
    th = 170
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh)
    x = stroke + 10
    for w, wd in zip(words, ws):
        hot = (w.strip(".!,").isupper() and len(w.strip(".!,")) > 1) or w.strip(".!,").upper() == "ATM"
        col = (255, 221, 40, 255) if hot else (255, 255, 255, 255)
        shown = w if hot else w.lower()
        ds.text((x + 4, 30 + 8), shown, font=f, fill=(0, 0, 0, 140), stroke_width=stroke, stroke_fill=(0, 0, 0, 140))
        d.text((x, 30), shown, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += wd + sp
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    out = Image.alpha_composite(sh, im)
    arr = np.array(out)
    _cap_cache[text] = arr
    return arr

def paste_rgba(img, rgba, cx, cy, s=1.0, alpha=1.0):
    if s != 1.0:
        rgba = cv2.resize(rgba, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if xb <= xa or yb <= ya:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = src[..., 3:4] / 255 * alpha
    dst = img[ya:yb, xa:xb].astype(np.float32)
    img[ya:yb, xa:xb] = (dst * (1 - a) + src[..., :3] * a).astype(np.uint8)

def draw_caption(img, t):
    for t0, t1, text in CHUNKS:
        if t0 <= t < t1:
            u = (t - t0) / 0.12
            s = 0.7 + 0.42 * eout(u) - 0.12 * clamp((t - t0 - 0.12) / 0.1) if u < 2 else 1.0
            paste_rgba(img, cap_img(text), W / 2, H * 0.64, s)
            return

END_TITLE = None
def end_title():
    global END_TITLE
    if END_TITLE is None:
        f = _font(118)
        im = Image.new("RGBA", (1000, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(["TO BE", "CONTINUED..."]):
            d.text((500, 95 + i * 140), ln, font=f, fill=(255, 60, 60, 255), stroke_width=12, stroke_fill=(0, 0, 0, 255), anchor="mm")
        END_TITLE = np.array(im)
    return END_TITLE

# ---------------------------------------------------------------- post
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)
VIGN = np.clip(1.08 - 0.45 * _r ** 2.2, 0.45, 1.0)[..., None].astype(np.float32)
VIGN_U8 = (VIGN[..., 0] * 255).astype(np.uint8)

def post(img, t, sh, u_local):
    out = img
    fx = sh["fx"]
    if fx == "green":
        out = cv2.addWeighted(out, 0.9, np.full_like(out, (60, 255, 140)), 0.1 * (0.7 + 0.3 * math.sin(t * 8)), 0)
    if fx == "gold":
        out = cv2.addWeighted(out, 0.9, np.full_like(out, (255, 210, 80)), 0.08, 0)
    if fx in ("red", "red_end"):
        a = 0.16 + 0.14 * (0.5 + 0.5 * math.sin(2 * math.pi * 2.2 * t))
        if t < 24.15:
            a = 0
        out = cv2.addWeighted(out, 1 - a, np.full_like(out, (255, 20, 30)), a, 0)
    # vignette (stronger at the end)
    v = VIGN_U8 if fx not in ("red", "red_end") else (np.clip(VIGN[..., 0] ** 1.6, 0, 1) * 255).astype(np.uint8)
    out = cv2.multiply(out, cv2.merge([v, v, v]), scale=1 / 255)
    # zoom punch at the cut
    if sh["punch"] and t - sh["t0"] < 0.16:
        s = 1 + 0.07 * (1 - (t - sh["t0"]) / 0.16)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if fx == "flash" and t - sh["t0"] < 0.25:
        a = 0.85 * (1 - (t - sh["t0"]) / 0.25)
        out = cv2.addWeighted(out, 1 - a, np.full_like(out, 255), a, 0)
    if fx == "zoom" and t - sh["t0"] < 0.3:      # speed-line whoosh: radial blur on entry
        k = 1 - (t - sh["t0"]) / 0.3
        acc = out.astype(np.float32)
        for i in range(1, 4):
            M = cv2.getRotationMatrix2D((W / 2, H * 0.4), 0, 1 + 0.025 * i * k)
            acc += cv2.warpAffine(out, M, (W, H)).astype(np.float32)
        out = (acc / 4).astype(np.uint8)
    out = np.ascontiguousarray(out)
    draw_caption(out, t)
    if fx == "red_end" and t > 28.75:
        u = (t - 28.75) / 0.25
        paste_rgba(out, end_title(), W / 2, H * 0.30, 0.6 + 0.4 * eout(u) if u < 1 else 1.0)
    if t > DUR - 0.12:
        out = (out * ((DUR - t) / 0.12)).astype(np.uint8)
    return out

def frame(i):
    t = i / FPS
    sh = next(s for s in SHOTS if s["t0"] <= t < s["t1"] + 1e-9)
    u = (t - sh["t0"]) / (sh["t1"] - sh["t0"])
    cam = sh["cam"](t, u)
    items, shadows = sh["world"](t)
    img = REND.render(cam, items, shadows=shadows)
    return post(img, t, sh, u)
