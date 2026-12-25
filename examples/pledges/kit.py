"""Staging helpers for this film: camera shots from world positions, ranks of soldiers, real hand contact, blinking, carried things."""
import json, math, os, sys
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if not os.path.exists(os.path.join(B, "core", "anim.py")):
    B = os.path.join(B, "bounce")
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, walk as W, act as A, sit as SI, jump as J, fall as FL  # noqa: E401
FPS = 24
FACES = os.path.join(os.path.dirname(B), "assets", "generated", "faces")
VAR = json.load(open(os.path.join(FACES, "variants.json")))
RED, PUR, GOLD = "#ff5a3c", "#a950ff", "#ffc561"


def orbit(pos, tgt):
    dx, dy, dz = pos[0] - tgt[0], pos[1] - tgt[1], pos[2] - tgt[2]
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    return d, math.degrees(math.atan2(-dx, dy)), math.degrees(math.asin(dz / d))


def shot(S, t0, t1, a, b=None, ease="linear", roll=(0, 0), fit=None, lim=.93):
    """Camera from a = (pos, target, fov) to b over the shot (never still)."""
    (p, g, f) = a
    d, az, el = orbit(p, g)
    c = S.cut(t0, tx=g[0], ty=g[1], tz=g[2], dist=d, az=az, el=el, fov=f, roll=roll[0])
    if b:
        (p2, g2, f2) = b
        d2, az2, el2 = orbit(p2, g2)
        az2 = az + (az2 - az + 180) % 360 - 180
        c.key(t0, tx=g[0], ty=g[1], tz=g[2], dist=d, az=az, el=el, fov=f, roll=roll[0])
        c.key(t1 + .04, ease=ease, tx=g2[0], ty=g2[1], tz=g2[2], dist=d2, az=az2, el=el2, fov=f2, roll=roll[1])
    if fit:
        S.fits = getattr(S, "fits", []) + [(c, t0, t1, fit, lim)]
    return c


def run_fits(S):
    """Pull a shot back just enough that everyone in `fit` stays inside the tall frame for the whole shot."""
    for c, t0, t1, who, lim in getattr(S, "fits", []):
        def worst(k):
            m = 0
            for i in range(7):
                t = t0 + (t1 - t0) * i / 6
                v = {n: c.ch[n].sample(t) for n in c.NAMES}
                az, el, d = math.radians(v["az"]), math.radians(v["el"]), v["dist"] * k
                f = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))
                p = [v["tx"] - d * f[0], v["ty"] - d * f[1], max(.3, v["tz"] - d * f[2])]
                r = (-math.cos(az), -math.sin(az), 0)
                u = (r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0])
                th = math.tan(math.radians(v["fov"]) / 2)
                for a in who:
                    s = getattr(a, "scale", 1.0)
                    x, y, z = a.value("root.x", t), a.value("root.y", t), a.value("root.z", t)
                    for q, h, e in ((0, 5.5, 1), (1.75, 3.2, 1), (-1.75, 3.2, 1)):
                        w = [x + r[0] * q * s - p[0], y + r[1] * q * s - p[1], z + h * s - p[2]]
                        dp = sum(w[j] * f[j] for j in range(3))
                        if dp < 1: return 9
                        X, Y = sum(w[j] * r[j] for j in range(3)) / dp / th * 16 / 9, sum(w[j] * u[j] for j in range(3)) / dp / th
                        m = max(m, abs(X), abs(Y) * .98)
            return m
        k = 1.0
        while worst(k) > lim and k < 3.2:
            k *= 1.03
        if k > 1:
            ch = c.ch["dist"]
            ch.default *= k
            ch.keys = [(q[0], q[1] * k) + tuple(q[2:]) for q in ch.keys]
        if worst(1.0) > lim + .02:
            print("   fit", S.name, "%.2f" % t0, "x%.2f" % k, "left %.2f" % worst(1.0))


class Film:
    """anim.Scene + the film dict of render/xmas_fx.py."""
    def __init__(self, name, t0, t1, set_name, look, stage=None, **film):
        f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        self.base, self.D = f0 / FPS, (f1 - f0) / FPS
        S = self.S = anim.Scene(name, duration=self.D, set_name=set_name)
        S.look = dict(base=look, stage=stage or {})
        self.f = dict(module="pledge_fx", base=self.base, scale={}, hide={}, weapon={}, floor={}, lights=[], crowd=[], items=[], bursts=[], puffs=[], shots=[], mist=[])
        self.f.update(film)
        self.fn_items = []
        S.film = self._bake
        S.flm = self

    def t(self, T):
        return T - self.base

    def look(self, **kw):
        self.S.look.update(kw)

    def actor(self, name, x, y, yaw, face="neutral", scale=1.0, avatar=None, arm=None, z=0.0):
        a = self.S.actor(name, avatar=avatar or name, x=x, y=y, yaw=yaw)
        a.scale = scale
        a.talk = []
        if scale != 1.0:
            self.f["scale"][name] = scale
        if z:
            a.ch["root.z"].default = z
            self.f["floor"][name] = z
        def set_face(t, name):                                          # a later order for the same moment replaces the earlier one
            a.face_keys = sorted([k for k in a.face_keys if abs(k[0] - t) > 1e-6] + [(t, name)])
        a.face = set_face; a.face(0, face)
        a.face_filter = lambda t, cur, a=a: alive_face(a, t + self.base, t, cur)
        if arm is None and "guard" in (avatar or name):
            arm = 62
        if arm:
            a.key(0, {"rarm.swing": arm})
        alive(a, self.base)
        return a

    def hide(self, a, part, t0=-1, t1=1e9):
        self.f["hide"].setdefault(a.name, []).append([part, t0, t1])

    def light(self, pos, color, energy, radius=1.0, on=None, flicker=0):
        self.f["lights"].append(dict(pos=list(pos), color=color, radius=radius, keys=energy if isinstance(energy, list) else [[0, energy]], flicker=flicker, on=on.name if on else None))

    def item(self, model, on, part, loc, rot=(0, 0, 0), t=(-1, 1e9), scale=1.0):
        self.f["items"].append(dict(model=model, on=[on.name, part], loc=list(loc), rot=list(rot), t=list(t), scale=scale))

    def item_fn(self, model, fn, t=(-1, 1e9), scale=1.0):
        """fn(t) -> (x, y, z, rx, ry, rz)"""
        self.fn_items.append((model, fn, t, scale))

    def crowd(self, avs, at, pose, face="angry", scale=1.0, yaw=0.0, jit=.5, poses=None, move=None, faces=None, phases=2):
        """at: [(x, y) or (x, y, yaw)]; avatars alternate."""
        import random
        r = random.Random(len(at) * 7 + int(abs(yaw)) + len(self.f["crowd"]))
        for k, av in enumerate(avs):
            pts = [[p[0] + r.uniform(-jit, jit), p[1] + r.uniform(-jit, jit), (p[2] if len(p) > 2 else yaw) + r.uniform(-5, 5), scale * r.uniform(.96, 1.05)] for p in at[k::len(avs)]]
            if pts:
                c = dict(avatar=av, pose=pose, face=(faces[k % len(faces)] if faces else face), at=pts, phases=phases)
                if poses: c["poses"] = poses
                if move: c["move"] = list(move)
                self.f["crowd"].append(c)

    def sfx(self, t, name, gain=.5, dur=None):
        self.S.effect(t, "sfx", name=name, gain=gain, dur=dur)

    def _bake(self, S, frames, fps):
        for fr in frames:                                   # scaled bodies: feet stay on the floor when kneeling
            for n, s in self.f["scale"].items():
                st = fr["actors"].get(n)
                a = next(q for q in S.actors if q.name == n)
                if st:
                    zb = a.ch["root.z"].default
                    x, y, z = st["loc"]; st["loc"] = (x, y, zb + (z - zb) * s)
        its = []
        for model, fn, w, s in self.fn_items:
            ks = [[i / fps] + [round(float(v), 4) for v in fn(i / fps)] + [s] for i in range(len(frames)) if w[0] <= i / fps < w[1]]
            if ks:
                its.append(dict(model=model, keys=ks, t=list(w)))
        return dict(self.f, items=self.f["items"] + its)


def alive_face(a, T, t, cur):
    """Blinks every 2-4 s and mouth flaps while a.talk says so."""
    v = VAR.get(cur or "", {})
    eyes = "purple" if "luna" in a.avatar or "krampus" in a.avatar or "kguard" in a.avatar or "kcit" in a.avatar else ""
    out = cur
    if v.get("mouth") and any(t0 <= t < t1 for t0, t1 in a.talk) and math.sin(T * 27) + .5 * math.sin(T * 17) > 0:
        out += "_m"
    seed = sum(map(ord, a.name)) % 17 * .37
    if v.get("blink") and not getattr(a, "noblink", False) and (T + seed) % 3.1 < .12:
        out += "_blink"
    d = eyes or "film"
    out = out if os.path.exists(os.path.join(FACES, d, out + ".png")) else cur
    return out if eyes else "film/" + out


def alive(a, base):
    ph = sum(map(ord, a.name)) % 31 * .7

    @a.layer
    def _l(ac, t):
        T = t + base
        br = math.sin(T * 1.9 + ph)
        return {"torso.pitch": .7 * br, "head.nod": -.7 * br + .8 * math.sin(T * .9 + ph), "head.turn": 1.3 * math.sin(T * .7 + ph * 2),
                "head.tilt": 1.0 * math.sin(T * .53 + ph), "larm.swing": 1.4 * math.sin(T * 1.5 + ph), "rarm.swing": 1.2 * math.sin(T * 1.4 + ph + 1),
                "legs.swing": .7 * br}


def P(a, t, dur, ease="smooth", face=None, **p):
    """a.move with python-friendly names: rarm_swing=90"""
    if face:
        a.face(t, face)
    return a.move(t, dur, {k.replace("_", ".", 1): v for k, v in p.items()}, ease=ease)


def slide(a, pts, bob=0):
    """Exact path: [(t, x, y[, yaw])]"""
    for q in pts:
        a.key(q[0], {"root.x": q[1], "root.y": q[2], **({"root.yaw": q[3]} if len(q) > 3 else {})}, "linear")
    a.spring["root.yaw"] = None


def stride(a, t0, t1, v, amp=38, arms=30, lean=8, arm_mask="lr", hold=None):
    """Leg cycle matched to ground speed v (studs/s) for exact paths: feet do not skate. One step covers 4 sin(amp)."""
    d = 2 * 2.0 * math.sin(math.radians(amp))
    w = math.pi * v / d

    @a.layer
    def _g(ac, t):
        if t < t0 - .1 or t > t1 + .15:
            return {}
        e = min(1, max(0, (t - t0 + .1) / .15)) * min(1, max(0, (t1 + .15 - t) / .2))
        ph = w * (t - t0)
        tri = 2 / math.pi * math.asin(math.sin(ph)) if amp < 34 else .65 * math.sin(ph) + .35 * 2 / math.pi * math.asin(math.sin(ph))
        th = math.radians(abs(amp * tri * e)); gz = 2 * math.cos(th) + .5 * math.sin(th) - 2      # hips drop with the split: the lowest foot corner stays on the snow
        o = {"lleg.swing": amp * tri * e, "rleg.swing": -amp * tri * e, "torso.pitch": lean * e, "head.nod": -lean * .6 * e,
             "root.z": gz + (.05 if amp > 34 else .02) * abs(math.cos(ph)) * e, "torso.twist": 3 * tri * e}
        if "l" in arm_mask: o["larm.swing"] = -arms * tri * e
        if "r" in arm_mask: o["rarm.swing"] = arms * tri * e
        return o
    k = max(1, int((t1 - t0) * w / math.pi))
    for i in range(k + 1):
        a.event(t0 + i * math.pi / w, "step", gait="run" if amp > 34 else "walk")


# ------------------------------------------------------------------ hands

HAND = {"l": (-.5, 0, -1.4), "r": (.5, 0, -1.4)}
SHO = {"l": (-1.0, 0, .5), "r": (1.0, 0, .5)}


def _plain_world(a, t):
    keep = a.__dict__.pop("sample", None)
    if getattr(a, "_orig", None):
        a.sample = a._orig[0]
    w = a.world(t)
    a.__dict__.pop("sample", None)
    if keep:
        a.sample = keep
    return w


def frame_of(a, t):
    w = _plain_world(a, t)
    s = getattr(a, "scale", 1.0)
    c, si = math.cos(w["yaw"]), math.sin(w["yaw"])
    T = anim._euler(w["eul"]["Torso"])
    zb = a.ch["root.z"].default
    loc = (w["loc"][0], w["loc"][1], zb + (w["loc"][2] - zb) * s)

    def out(v):                                        # torso-space vector -> world direction
        q = anim._mv(T, v)
        return (q[0] * c - q[1] * si, q[0] * si + q[1] * c, q[2])

    def inv(d):
        q = (d[0] * c + d[1] * si, -d[0] * si + d[1] * c, d[2])
        return tuple(sum(T[k][i] * q[k] for k in range(3)) for i in range(3))
    return loc, s, out, inv, w


def shoulder(a, side, t):
    loc, s, out, inv, w = frame_of(a, t)
    q = out(SHO[side])
    return tuple(loc[i] + s * (q[i] + (3.0 if i == 2 else 0)) for i in range(3))


def hand(a, side, t):
    """World position of the hand (end of the arm) including any reaching."""
    loc, s, out, inv, _ = frame_of(a, t)
    w = a.world(t)
    M = anim.joint_matrix({"l": "Left Arm", "r": "Right Arm"}[side], w["eul"][{"l": "Left Arm", "r": "Right Arm"}[side]])
    q = out(tuple(SHO[side][i] + anim._mv(M, HAND[side])[i] for i in range(3)))
    return tuple(loc[i] + s * (q[i] + (3.0 if i == 2 else 0)) for i in range(3))


def solve(side, d):
    """(swing, raise) that aims the hand along the torso-space direction d (hand offset included)."""
    h = HAND[side]
    L = math.sqrt(sum(v * v for v in h)); n = math.sqrt(sum(v * v for v in d)) or 1
    d = [v / n * L for v in d]
    # XZY: v = Ry(b) Rx(a) h  ->  y = -hz sin a;  (x, z) = the pair (hx, hz cos a) turned by b
    hx, hz = h[0], h[2]
    a0 = math.asin(max(-1.0, min(1.0, -d[1] / hz)))
    best = None
    for a in (a0, math.pi - a0):
        k = hz * math.cos(a)
        b = math.atan2(d[0], d[2]) - math.atan2(hx, k)
        b = (b + math.pi) % (2 * math.pi) - math.pi
        if best is None or abs(b) < abs(best[1]) - 1e-6:
            best = (a, b)
    return math.degrees(best[0]), math.degrees(best[1]) * (1 if side == "l" else -1)


def reach(a, side, target, t0, t1, ramp=.18):
    """Aim one hand at target(t) (world) between t0 and t1; replaces the arm's own motion."""
    if not getattr(a, "_orig", None):
        a._orig = (a.sample,)
        a._reach = []
        cls = a._orig[0]

        def smp(t, a=a, cls=cls):
            out = cls(t)
            for sd, tg, q0, q1, rp in a._reach:
                if t < q0 or t > q1:
                    continue
                e = min(1.0, (t - q0) / rp if q0 > 0 else 1.0, (q1 - t) / rp if q1 < a._dur else 1.0)
                e = e * e * (3 - 2 * e)
                loc, s, _, inv, _w = frame_of(a, t)
                sh = shoulder(a, sd, t)
                g = tg(t)
                sw, ra = solve(sd, inv(tuple(g[i] - sh[i] for i in range(3))))
                g_ = {"l": "larm", "r": "rarm"}[sd]
                for c, v in ((".swing", sw), (".raise", ra), (".twist", 0.0)):
                    cur = out[g_ + c]
                    if c == ".swing":
                        v = cur + (v - cur + 180) % 360 - 180
                    out[g_ + c] = cur + (v - cur) * e
            return out
        a.sample = smp
    a._reach.append((side, target, t0, t1, ramp))


def clasp(F, a, sa, b, sb, t0, t1, drop=None, fwd=0.0, ramp=.2):
    """Hands of a and b meet and stay together (checked by check_hands)."""
    a._dur = b._dur = F.D

    def meet(t):
        p, q = shoulder(a, sa, t), shoulder(b, sb, t)
        d = math.dist(p, q)
        ra, rb = 1.487 * getattr(a, "scale", 1.0), 1.487 * getattr(b, "scale", 1.0)
        u = max(.02, min(.98, (d * d + ra * ra - rb * rb) / (2 * d * d)))
        m = [p[i] + (q[i] - p[i]) * u for i in range(3)]
        h2 = max(0.0, min(ra * ra - (u * d) ** 2, rb * rb - ((1 - u) * d) ** 2))
        h = math.sqrt(h2) * .985
        # hang below the shoulder line, swung a little toward where they face
        fa = a.forward(t)
        k = math.radians(fwd(t) if callable(fwd) else fwd)
        ax = [(q[i] - p[i]) / d for i in range(3)]
        v = [fa[0] * math.sin(k), fa[1] * math.sin(k), -math.cos(k)]
        dt = sum(v[i] * ax[i] for i in range(3)); v = [v[i] - dt * ax[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in v)) or 1
        m = [m[i] + v[i] / n * h for i in range(3)]
        return m, ax

    def off(sign, k_):
        def g(t):
            m, ax = meet(t)
            return tuple(m[i] + sign * .40 * k_ * ax[i] for i in range(3))
        return g
    reach(a, sa, off(-1, getattr(a, 'scale', 1.0)), t0, t1, ramp)
    reach(b, sb, off(1, getattr(b, 'scale', 1.0)), t0, t1, ramp)
    F.S.contacts = getattr(F.S, "contacts", []) + [((a.name, b.name), t0, t1)]
    F.S.clasps = getattr(F.S, "clasps", []) + [(a, sa, b, sb, t0 + ramp, t1 - (ramp if t1 < F.D else 0))]


def check_hands(S):
    worst = 0
    for a, sa, b, sb, t0, t1 in getattr(S, "clasps", []):
        n = max(2, int((min(t1, S.duration) - t0) * 12))
        for i in range(n + 1):
            t = t0 + (min(t1, S.duration - .001) - t0) * i / n
            worst = max(worst, math.dist(hand(a, sa, t), hand(b, sb, t)))
    return worst
