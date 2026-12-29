"""My Two Fiancees Want Me Dead, episode 1: every shot, pose, look and camera move. Times are seconds of the finished film."""
import os, sys, math, random, json
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "../../bounce"); sys.path[:0] = [H, os.path.join(H, "../pledges")]
import kit; from kit import P, slide, stride, reach; import anim
FPS = 30
# voice line -> start in the film. Swap audio/vo/ID.wav + words.json + vo.json to change a voice; pictures follow these times
VO0 = dict(n1a=.35, n1b=2.8, s1=8.15, n1c=9.95, n1d=13.15, v1=17.1, n2a=19.95, v2=22.5, n2b=26.15, v3=28.35, n2c=29.4, n3a=30.7, n3b=34.45, n3c=37.05, n3d=39.55, n3e=42.35, n3f=45.2, i1=49.2, s2=51.75, e1=54.1, i2=55.75, e2=57.15, n4=59.0, e3=65.5, n5a=67.45, n5b=69.9, e4=72.7, n5c=74.0, e5=78.95, n5d=80.4, n6a=83.2, n6b=92.8, n6c=95.2, n6d=98.4, i3=104.3, i4=113.7, e6=115.45, n8a=116.35, n8b=120.75)
W_ = json.load(open(os.path.join(H, "audio/words.json"))); DUR = json.load(open(os.path.join(H, "audio/vo.json"))); NAR = {l["id"] for l in json.load(open(os.path.join(H, "audio/lines.json"))) if l.get("nar")}
def dur(i): d = DUR[i]; return d["dur"] if isinstance(d, dict) else d
# the shots are staged on the clock of the temporary voices (VO0, vo_temp.json); tmap() turns that clock into the finished film's, so the pictures always follow the real voices
D0 = json.load(open(os.path.join(H, "audio/vo_temp.json"))); KN = [(0.0, 0.0)]
for i_, t_ in sorted(VO0.items(), key=lambda q: q[1]):
    (o0, n0) = KN[-1]; gap = max(0, t_ - o0); a_ = n0 + gap * (.8 if t_ < 87 and gap > .3 else 1); KN += [(max(t_, o0 + 1e-6), a_), (max(t_, o0 + 1e-6) + D0[i_], a_ + dur(i_))]
KN.append((KN[-1][0] + 100, KN[-1][1] + 100))
def tmap(t):
    k = max(0, min(len(KN) - 2, sum(t >= q[0] for q in KN) - 1)); (a, b), (c, d) = KN[k], KN[k + 1]; return b + (t - a) * (d - b) / (c - a)
VO = {i_: tmap(t_ + 1e-5) for i_, t_ in VO0.items()}
def words(i): q = W_[i]; return [(w[0], VO[i] + w[1], VO[i] + (q[k + 1][1] if k + 1 < len(q) else dur(i))) for k, w in enumerate(q)]
PLAN = [("A_cafe", 0), ("A_city", 2.7), ("A_boss", 4.05), ("A_vault", 5.6), ("A_bump", 7.25), ("A_exist", 9.9), ("A_pick", 12.6),
    ("B_walk", 14.4), ("B_gate", 15.6), ("B_vin1", 17.0), ("B_wide", 18.3), ("B_noah1", 19.85), ("B_photos", 22.35), ("B_vin2", 24.25), ("B_noah2", 26.05), ("B_no", 28.1), ("B_unf", 29.2),
    ("C_pal", 30.6), ("C_ball", 31.8), ("C_hotel", 33.0), ("C_lib", 34.35), ("C_queen", 35.85), ("C_fort", 36.95), ("C_guards", 38.3), ("C_din", 39.5), ("C_head", 40.75), ("C_tear", 42.25), ("C_fix", 45.05),
    ("D_sleep", 47.3), ("D_isa", 48.95), ("D_student", 51.15), ("D_bag", 53.55), ("D_gl1", 55.65), ("D_gl2", 57.02), ("D_ref", 58.85), ("D_boys", 60.85), ("D_dead", 62.3),
    ("E_door", 63.6), ("E_elena", 65.4), ("E_both", 67.35), ("E_laugh", 68.7), ("E_ask", 69.8), ("E_quiet", 71.95), ("E_over", 73.85), ("E_diff", 76.1), ("E_weird", 78.7), ("E_thanks", 80.2), ("E_share", 81.45),
    ("F_walk", 83.1), ("F_smile", 85.2), ("F_shatter", 87.2), ("F_freeze", 88.2), ("F_shadow", 89.1), ("F_chaos", 90.15), ("F_rush", 91.4), ("F_hands", 92.6), ("F_guard", 94.0), ("F_n1", 95.1), ("F_n2", 98.25),
    ("G_lib", 100.8), ("G_phone", 102.1), ("G_int", 103.25), ("G_room", 105.4), ("G_ph2", 106.55), ("G_file", 107.6), ("G_look", 109.2), ("G_mem", 110.3), ("G_tear", 111.25), ("G_isa", 112.35),
    ("H_isa", 113.55), ("H_sit", 115.1), ("H_sigh", 116.25), ("H_both", 118.15), ("H_smile", 120.6), ("X_title", 121.75), ("END", 126.0)]
NAMES = [n for n, _ in PLAN[:-1]]; CUTS0 = [t for _, t in PLAN]; CUTS = [round(tmap(t) * FPS) / FPS for t in CUTS0]; LEN0 = {n: CUTS0[i + 1] - CUTS0[i] for i, n in enumerate(NAMES)}; SHOTS = {n: (CUTS[i], CUTS[i + 1]) for i, n in enumerate(NAMES)}; STRETCH = {n: (b - a) / LEN0[n] for n, (a, b) in SHOTS.items()}; at = lambda n, d=0: SHOTS[n][0] + d * STRETCH[n]; D = CUTS[-1]; DRAW = [n for n in NAMES if n not in ("G_mem", "X_title")]
ease = lambda u: u * u * (3 - 2 * u)
class Cam:
    """keys: (t, pos, target, fov, focus point or None, f-stop, roll)"""
    def __init__(s, *k): s.k = k
    def at(s, t, hand=.014):
        k = s.k; i = max(0, min(len(k) - 2, sum(t >= q[0] for q in k) - 1)); a, b = k[i], k[min(i + 1, len(k) - 1)]; u = 0 if b[0] == a[0] else max(0, min(1, (t - a[0]) / (b[0] - a[0]))); u = u if len(k) == 2 else ease(u)
        L = lambda p, q: tuple(x + (y - x) * u for x, y in zip(p, q)); w = lambda f, p: hand * (math.sin(t * f + p) + .5 * math.sin(t * f * 2.3 + p * 2))
        pos = L(a[1], b[1]); tg = L(a[2], b[2]); fo = L(a[4] or a[2], b[4] or b[2]); pos = (pos[0] + w(1.3, 0), pos[1] + w(1.1, 1), pos[2] + w(1.7, 2))
        return pos, tg, a[3] + (b[3] - a[3]) * u, math.dist(pos, fo), a[5] + (b[5] - a[5]) * u, a[6] + (b[6] - a[6]) * u
def K(t, pos, tgt, fov, focus=None, fs=0, roll=0): return (t, pos, tgt, fov, focus, fs, roll)
class Shot:
    def __init__(s, name): s.name = name; s.D = LEN0[name]; s.k = STRETCH[name]; s.t0 = SHOTS[name][0]; s.S = anim.Scene(name, duration=s.D); s.A = {}; s.hooks = []; s.kind = {}
    def actor(s, n, x, y, yaw, kind=None, face="neutral", look=(0, 0), sit=None, z=0):
        a = s.S.actor(n, x=x, y=y, yaw=yaw); s.kind[n] = kind or n; a.f = [(-1, face, look, None)]; a.talk = []; a._dur = s.D; kit.alive(a, s.t0); s.A[n] = a
        if sit is not None: a.key(0, {"root.ground": 0, "root.z": sit, "legs.swing": 90})
        elif z: a.ch["root.z"].default = z
        return a
    def face(s, a, t, e, look=(0, 0), m=None): a.f = sorted([q for q in a.f if abs(q[0] - t) > 1e-6] + [(t, e, look, m)], key=lambda q: q[0])
    def face_at(s, a, t):
        q = [q for q in a.f if q[0] <= t][-1]; T = t * s.k + s.t0; m = q[3]
        for w0, w1 in a.talk:
            if w0 - .03 <= T < w1: m = ("t1", "t2", "t1", None)[int((T - w0) / .085) % 4]
        sd = sum(map(ord, a.name)) % 17 * .37; return q[1], q[2], m, (T + sd) % 2.9 < .12 and not getattr(a, "noblink", 0)
SITZ = -.6
def pose_desk(a, t=0): a.key(t, {"arms.swing": 52, "arms.twist": 14})
def classmates(s, n, skip=(), look=None):
    import sets; Q = [(sets.NX, -4.2), (sets.MX, -4.2), (-2.6, 0), (-2.6, -4.2), (-7.2, 0), (sets.MX, -8.4), (-7.2, -8.4), (sets.NX, -8.4), (-11.8, -4.2)]
    for i, (x, y) in enumerate(Q[:n]):
        if i in skip: continue
        a = s.actor("c%d" % i, x, y, (i * 37 % 40) - 20, kind=("bg", i), face=("happy", "neutral", "soft", "curious")[i % 4], look=(.4 * (-1) ** i, .1), sit=SITZ); pose_desk(a); a.key(0, {"head.turn": (i * 53 % 50) - 25}); a.move(s.D * .4, .5, {"head.turn": (i * 31 % 50) - 25, "rarm.swing": 52 + 25 * (i % 3 == 0)})
def lunchbox(st, loc, rot=0):
    e = st.empty("lunch", None, loc, (0, 0, rot)); e.scale = (.85,) * 3; M = st.Mesh(); g = st.mat("#d9a94e", .3, .05, metal=.8); M.box(st.mat("#1f3f78", .3, .05, coat=.5), (0, 0, .2), (1.15, .8, .4)); M.box(st.mat("#2b56a0", .3, .05, coat=.5), (0, 0, .43), (1.2, .85, .1)); M.box(g, (0, 0, .24), (1.17, .82, .04))
    w = st.mat("#fbf6ec", .7, .05); M.box(w, (0, 0, .49), (.2, .87, .03)); M.box(w, (0, 0, .49), (1.22, .2, .03)); st_o = M.build("lunch", e, .05, 3)
    M = st.Mesh(); M.ball(w, (-.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (0, 0, .57), .1, 8); st_o += M.build("bow", e, 0); [__import__("bl").ink(o, .016) for o in st_o]; return e
def bag(st, loc, rot=0):
    e = st.empty("bag", None, loc, (0, 0, rot)); e.scale = (.7,) * 3; M = st.Mesh(); c = st.mat("#2a2433", .6, .1); d = st.mat("#1a1622", .6, .1); g = st.mat("#c9ced8", .3, .05, metal=.8)
    M.box(c, (0, 0, .42), (1.5, .62, .84)); M.box(d, (0, .1, .62), (1.54, .5, .46)); [M.box(g, (x, .37, .44), (.14, .05, .16)) for x in (-.4, .4)]; M.box(d, (0, 0, .98), (.6, .1, .08)); [M.box(d, (x, 0, .9), (.08, .1, .18)) for x in (-.28, .28)]
    o = M.build("bag", e, .06, 3); M = st.Mesh(); M.ball(st.mat("#a06be8", .4, .05), (.62, .42, .5), .13, 10); o += M.build("charm", e, 0); [__import__("bl").ink(q, .016) for q in o]; return e

# ---------------------------------------------------------------- helpers
R = math.radians
def say(s, a, *ids):
    for i in ids: a.talk += [(x, y) for _, x, y in words(i)]
def cam(s, p0, t0, f0, p1=None, t1=None, f1=None, foc=None, fs=0, r=(0, 0)): s.cam = Cam(K(0, p0, t0, f0, foc, fs, r[0]), K(s.D, p1 or p0, t1 or t0, f1 or f0, foc, fs, r[1]))
def cu(s, x, y, ang=0, d=(5.8, 5.2), z=4.6, tz=4.3, fov=40, dx=0, fs=0, r=(0, 0), lift=0):
    """close-up of someone standing at x, y; ang = camera swing in degrees round them from +y toward +x"""
    q = lambda k: (x + k * math.sin(R(ang)), y + k * math.cos(R(ang)), z + lift); cam(s, q(d[0]), (x + dx, y, tz), fov, q(d[1]), (x + dx, y, tz + .05), fov, (x, y + .4, tz + .3), fs, r)
def shake(a, amp=1.0, t0=0, t1=99, f=61): a.layer(lambda _, t: {"larm.swing": amp * math.sin(t * f), "rarm.swing": amp * math.sin(t * f * 1.1 + 1), "head.tilt": .35 * amp * math.sin(t * f * .9)} if t0 <= t < t1 else {})
def giggle(a, t0=0, t1=99, k=1.0): a.layer(lambda _, t: {"root.z": .05 * k * abs(math.sin(t * 15)), "head.nod": 3 * k * math.sin(t * 30), "torso.pitch": 2 * k * math.sin(t * 15)} if t0 <= t < t1 else {})
def crowd(s, L, face="laugh"):
    """L = (kind number, x, y, yaw, seated height or None)"""
    for k, (b, x, y, w, z) in enumerate(L):
        a = s.actor("m%d" % k, x, y, w, kind=("bg", b), face=(face, "happy", face, "curious")[k % 4] if face == "laugh" else face, sit=z); a.key(0, {"arms.swing": 40 if z is not None else 8, "arms.twist": 12, "head.turn": (k * 41 % 40) - 20, "head.nod": -4})
        if face == "laugh": giggle(a, k % 3 * .2, 99, .8); a.layer(lambda _, t, p=k: {"rarm.swing": 14 * math.sin(t * 5 + p), "head.turn": 7 * math.sin(t * 2.1 + p * 2)})
def satchel(s, st, n):
    e = st.empty("satchel", s.rig[n].joints["Torso"], (0, 0, 0)); M = st.Mesh(); c, d = st.mat("#5a3a2a", .6, .12), st.mat("#3a241a", .6, .1); M.box(c, (0, -.98, .0), (1.6, .8, 1.8)); M.box(d, (0, -1.3, .2), (1.3, .3, .9)); [M.box(d, (q * .72, .1, 1.09), (.24, 1.36, .07)) for q in (-1, 1)]; [M.box(d, (q * .72, .69, .45), (.24, .07, 1.3)) for q in (-1, 1)]; [__import__("bl").ink(o, .016) for o in M.build("satchel", e, .06, 3)]
def hand(s, n, side="Right"): return s.rig[n].joints[side + " Arm"]
def swing(s, e, f): s.hooks.append(lambda t: f(e, t)); f(e, 0)
U = lambda t, a, d: max(0, min(1, (t - a) / d))
def key(st, x, y, col="#ffe2b8", e=240, z=7, dy=6, dx=-2): st.area((x + dx, y + dy, z), (x, y, 4.2), 3, 3, e, col)
# ================================================================ 1  THE BIGGEST LOSER
SIDE = [(2, 6.8, 14.8, 0, -.04), (5, 10.2, 14.8, 0, -.04), (8, 6.8, 19.2, 180, -.04), (3, -6.8, 14.8, 10, -.04), (6, -10.2, 14.8, 0, -.04)]
def A_cafe(s, st):
    st.cafeteria(front=True); n = s.actor("noah", 1.7, 22.3, 0, face="deadpan", look=(0, .3), sit=-.04); n.key(0, {"arms.swing": 62, "arms.twist": 16, "head.nod": 5}); n.move(1.5, .4, {"head.nod": 12, "torso.pitch": 5}); s.face(n, 1.45, "sad", (0, .7))
    crowd(s, SIDE + [(0, 5.6, 9.5, -30, None), (1, 3.8, 8.6, 25, None), (9, -3.4, 10.5, -25, None), (4, -5.2, 9.8, 30, None)]); r = s.actor("run", 0, 0, 0, kind=("bg", 7), face="laugh"); slide(r, [(0, 4.6, 18.4, 90), (s.D, -9, 18.4, 90)]); stride(r, 0, s.D, 5.2, amp=36); st.area((1.7, 31, 8), (1.7, 22, 4), 5, 4, 700, "#ffe8c4")
    cam(s, (.2, 34.4, 9.2), (1.0, 18, 4.6), 52, (1.3, 30.2, 5.1), (1.6, 21.5, 3.7), 46, (1.7, 22.5, 4.4), 2.4, (4, 0))
def A_city(s, st):
    st.tower(); cam(s, (20, 52, 2), (0, -4, 12), 54, (10, 58, 14), (0, -4, 15), 54, r=(-4, 0))
def A_boss(s, st):
    st.mansion("night"); v = s.actor("vincent", 0, 17, 0, kind=("x", "vincent"), face="boss", look=(0, .1)); g = [s.actor("g%d" % i, x, y, 0, kind=("x", k)) for i, (x, y, k) in enumerate(((3, 14.6, "guard"), (-3, 14.6, "guard2"), (5.6, 12.2, "guard2"), (-5.6, 12.2, "guard")))]
    for a in [v] + g: x, y = a.ch["root.x"].default if hasattr(a.ch["root.x"], "default") else 0, 0
    for a, (x, y) in zip([v] + g, ((0, 17), (3, 14.6), (-3, 14.6), (5.6, 12.2), (-5.6, 12.2))): slide(a, [(0, x, y), (s.D, x, y + 3.6 * s.D)]); stride(a, 0, s.D, 3.6, amp=26, arms=16, lean=2)
    st.area((0, 31, 7), (0, 20, 4), 8, 4, 2000, "#ffd0b0"); cam(s, (1.4, 30.5, 1.7), (0, 18, 4.4), 46, (.6, 34.0, 2.1), (0, 22, 4.3), 46, r=(3, 0))
def A_vault(s, st):
    st.vault(); n = s.actor("noah", 0, 1, 0, face="deadpan"); n.key(0, {"arms.swing": 4}); n.move(.75, .3, {"arms.raise": 28, "arms.swing": 22, "head.tilt": 9}); s.face(n, .8, "smug", (0, 0)); key(st, 0, 1, "#ffe8b8", 330); r = random.Random(2); M = []
    for k in range(26): e = st.empty("bill"); m = st.Mesh(); m.box(st.mat("#7cba72", .8, .1), (0, 0, 0), (1.0, .02, .46)); m.box(st.mat("#f0ead8", .8), (0, 0, 0), (.24, .03, .24)); m.build("bill", e, 0); M.append((e, r.uniform(-5, 5), r.uniform(-3, 5.4), r.uniform(4, 13), r.uniform(0, 6)))
    def f(t):
        for e, x, y, z, p in M: e.location = (x + .5 * math.sin(t * 3 + p), y, max(.1, z - 2.6 * t)); e.rotation_euler = (t * 2.3 + p, t * 1.7 + p, p)
    s.hooks.append(f); cam(s, (2.4, 9.8, 3.4), (0, -.5, 4.6), 52, (-.6, 9.2, 4.6), (0, -.5, 4.5), 52)
CX, CY = 0, 13
def mess(st, n=1):
    st.tray(CX + .5, CY + 2.9, .02, 3, 24); M = st.Mesh(); M.build("x", None) if 0 else None
def group(s): crowd(s, SIDE[:3] + [(3, -6.8, 14.8, 10, -.04), (0, 3.7, 5.4, -28, None), (1, 1.9, 4.4, 5, None), (9, -3.6, 5.8, 22, None), (6, -5.6, 5.0, -10, None)])
def A_bump(s, st):
    st.cafeteria(front=True); group(s); n = s.actor("noah", CX, CY, 0, face="deadpan", look=(0, .5)); n.key(0, {"arms.swing": 62, "arms.twist": 10}); q = .48; n.move(q, .12, {"torso.twist": 24, "torso.roll": -10, "root.x": CX - .45, "arms.swing": 82, "head.turn": -14}); n.move(q + .5, .4, {"torso.twist": 0, "torso.roll": 0, "arms.swing": 40, "head.turn": 12, "head.nod": 16}); s.face(n, q, "shock", (0, .3)); s.face(n, q + .75, "sad", (.2, .9))
    b = s.actor("bully", 0, 0, 0, kind=("bg", 2), face="laugh", look=(-.3, 0)); slide(b, [(0, 6.4, CY + .1, 90), (q, 1.55, CY + .1, 90), (q + .12, 1.75, CY + .3, 75), (q + .4, 2.3, CY + 1.0, 28)]); stride(b, 0, q, 9.6, amp=36); s.face(b, q + .1, "curious", (-.6, .1)); s.face(b, q + .6, "happy", (-.7, 0)); b.move(q + .5, .25, {"rarm.swing": 34, "rarm.raise": 24, "rarm.twist": -10, "head.tilt": -9}); b.move(1.9, .4, {"rarm.swing": 5, "rarm.raise": 4}); say(s, b, "s1")
    e = st.empty("tr"); M = st.Mesh(); M.box(st.mat("#d86a4c", .4, .05, coat=.3), (0, 0, 0), (2.1, 1.3, .1)); [M.box(st.mat("#c25a3e", .4), (0, k * .62, .07), (2.1, .08, .12)) for k in (-1, 1)]; M.build("tr", e, .03); w = st.sandwich((0, 0, 0), s=.95); c = st.empty("cup"); M = st.Mesh(); M.cyl(st.mat("#5aa0d8", .3, coat=.5), (0, 0, 0), (0, 0, .6), .2, .24, 16); M.build("cup", c, .02)
    def f(t):
        u = max(0, t - q - .05); g = lambda z, vz: max(0, z + vz * u - 9 * u * u)
        if u == 0: X, Y = CX, CY + 1.7; e.location = (X, Y, 2.75); w.location = (X + .4, Y, 2.83); c.location = (X - .6, Y, 2.83); e.rotation_euler = w.rotation_euler = c.rotation_euler = (0, 0, 0); return
        v = min(u, .75); fl = 1 if g(2.75, 2.6) > 0 else 0; k = min(1, u / .74); e.location = (CX - .4 * k, CY + 1.7 + 1.2 * k, g(2.75, 2.6) + .07); e.rotation_euler = (6.283 * k, .8 * math.sin(math.pi * k), .5 * k); w.location = (CX + .4 + .9 * k, CY + 1.7 + 1.9 * k, g(2.83, 4.0) + .02 if u < 1.0 else .02); w.rotation_euler = ((9.42 * min(1, u / .84)) if u < .84 else 9.42, 0, 2.0 * k); w.location.z += .45 if u >= .3 else 0; c.location = (CX - .9 - 1.2 * k, CY + 1.9 + 1.4 * k, g(2.83, 3.2) + .24); c.rotation_euler = (1.57 * k, 3 * k, 1.1 * k)
    s.hooks.append(f); key(st, CX, CY, "#ffe8c4", 420, 8, 7); cam(s, (-1.0, CY + 9.6, 4.6), (.3, CY, 3.3), 50, (-.5, CY + 9.2, 4.6), (.75, CY + .3, 3.1), 51, (.4, CY + .4, 4.3), 3.0, (-2, 1))
def A_exist(s, st):
    st.cafeteria(front=True); group(s); n = s.actor("noah", CX, CY, 0, face="sad", look=(0, .9)); n.key(0, {"arms.swing": 6, "head.nod": 20, "torso.pitch": 5}); n.move(.8, .35, {"head.nod": 0, "torso.pitch": 0}); s.face(n, .9, "blank", (0, 0)); n.move(1.75, .5, {"torso.pitch": 7, "head.nod": 6, "head.tilt": 7, "arms.swing": -3}); s.face(n, 1.8, "sad", (0, .2)); w = st.sandwich((.35, CY + 3.3, .06), (0, 0, 40), s=1.2)
    for k, x in enumerate((-9, 9)): a = s.actor("w%d" % k, 0, 0, 0, kind=("bg", (7, 8)[k]), face="laugh"); slide(a, [(0, x, CY - 1.9 - k, 90 * (1 if x > 0 else -1)), (s.D, -x * .5, CY - 1.9 - k, 90 * (1 if x > 0 else -1))]); stride(a, 0, s.D, 13.5 / s.D, amp=30)
    key(st, CX, CY, "#ffe8c4", 420, 8, 7); cam(s, (.7, CY + 9.4, 1.9), (.1, CY, 2.75), 50, (.4, CY + 8.6, 2.1), (.1, CY, 2.75), 50, (0, CY + .5, 4.4), 3.2)
def A_pick(s, st):
    st.cafeteria(front=True); group(s); n = s.actor("noah", CX, CY, -6, face="deadpan", look=(-.2, .4)); n.key(0, {"root.ground": 0, "root.z": -1.9, "rarm.swing": 95, "rarm.twist": 16, "rarm.raise": 4, "head.nod": 14}); n.move(.16, .3, {"root.z": 0, "head.nod": 2, "rarm.swing": 98}); s.face(n, 1.25, "smug", (0, 0)); say(s, n, "n1d"); n.move(1.3, .25, {"head.tilt": 9})
    s.late = lambda: st.sandwich((.3, .5, -1.25), (-90, 0, 180), hand(s, "noah"), .95); key(st, CX, CY, "#ffe8c4", 420); cu(s, CX, CY, -10, (8.0, 7.2), 4.6, 3.95, 44, dx=.62)
# ================================================================ 2  MY FATHER'S BRILLIANT IDEA
def B_walk(s, st):
    st.street("dusk"); n = s.actor("noah", 0, 0, 0, face="deadpan", look=(0, .5)); v = 3.4; slide(n, [(0, 0, 0), (s.D, 0, v * s.D)]); stride(n, 0, s.D, v, amp=30, arms=8, lean=5); s.late = lambda: satchel(s, st, "noah"); cam(s, (2.5, 13.4, 3.6), (-.3, 0, 4.0), 48, (2.0, 16.2, 3.6), (-.3, 4, 4.0), 48, r=(2, 0)); st.area((2, 18, 7), (0, 3, 4), 4, 4, 600, "#ffc890")
def B_gate(s, st):
    st.mansion("night"); n = s.actor("noah", 0, 24, 180, face="deadpan"); v = 3.4; slide(n, [(0, 0, 27, 180), (s.D, 0, 27 - v * s.D, 180)]); stride(n, 0, s.D, v, amp=28, arms=8); s.late = lambda: satchel(s, st, "noah")
    for k in range(8): q = -1 if k % 2 else 1; a = s.actor("g%d" % k, q * 3.7, 12 + (k // 2) * 6.4, q * 62, kind=("x", "guard" if k % 3 else "guard2")); a.key(0, {"arms.swing": 5}); a.move(.25 + .1 * (3 - k // 2), .3, {"torso.pitch": 26, "head.nod": 14})
    [st.area((q * 7, 40, 7), (0, 26, 3), 5, 4, 900, "#ffd0a0") for q in (-1, 1)]; cam(s, (1.6, 44, 3.2), (0, 6, 8.2), 50, (.8, 41, 5.2), (0, 6, 9), 50)
def boss(s, face="boss", **k): v = s.actor("vincent", 0, -9.6, 0, kind=("x", "vincent"), face=face, sit=-.45, **k); v.key(0, {"arms.swing": 62, "arms.twist": 30, "head.nod": 2}); return v
def heir(s, face="nervous", **k): n = s.actor("noah", 0, 9.6, 180, face=face, sit=-.45, **k); n.key(0, {"arms.swing": 40, "arms.twist": 14}); return n
def gu(s): [s.actor("g%d" % i, x, -12.2, 0, kind=("x", q)).key(0, {"arms.swing": 18, "arms.twist": 30}) for i, (x, q) in enumerate(((5.2, "guard"), (-5.2, "guard2")))]
def B_vin1(s, st): st.dining(()); v = boss(s); gu(s); say(s, v, "v1"); v.move(.35, .3, {"head.nod": 7, "torso.pitch": 5}); cu(s, 0, -9.6, 8, (8.2, 6.9), 4.3, 4.0, 44)
def B_wide(s, st): st.dining(()); v = boss(s); gu(s); say(s, v, "v1"); cam(s, (.5, 5.0, 4.9), (0, -9.6, 4.6), 50, (.2, 8.3, 5.3), (0, -9.6, 5.0), 50)
def N2(s, st, face="nervous"): st.dining((-3.6,)); return heir(s, face)
def B_noah1(s, st): n = N2(s, st, "sad"); say(s, n, "n2a"); n.move(.5, .3, {"arms.raise": 26, "arms.swing": 58, "head.tilt": 8}); n.move(1.5, .4, {"arms.raise": 0, "arms.swing": 36, "head.nod": 14, "torso.pitch": 7}); s.face(n, 1.55, "sad", (.3, .7)); cu(s, 0, 9.6, 172, (6.6, 5.8), 4.3, 3.95, 44)
def B_photos(s, st):
    st.dining(()); v = boss(s); v.key(0, {"rarm.swing": 70, "larm.swing": 70}); v.move(.1, .25, {"arms.swing": 86, "torso.pitch": 16}); a, b = st.photo("isa", (0, 0, 0), s=1.0), st.photo("elena", (0, 0, 0), s=1.0)
    def f(t):
        for e, x, t0, r, z in ((a, .7, .12, 8, 2.96), (b, -.7, .62, -7, 2.99)): u = 1 - (1 - U(t, t0, .55)) ** 3; e.location = (x * (.3 + .7 * u), -7 + 10.6 * u, z); e.rotation_euler = (R(90), 0, R(r + 150 * (1 - u)))
    s.hooks.append(f); st.area((0, 7, 8), (0, 3.5, 3), 3, 3, 260, "#ffe0b8"); cam(s, (.3, 9.4, 7.4), (0, 1.8, 3.0), 42, (.1, 8.6, 7.7), (0, 3.2, 2.9), 40)
def B_vin2(s, st): st.dining(()); v = boss(s); gu(s); say(s, v, "v2"); v.move(.1, .3, {"rarm.swing": 88, "rarm.twist": 10, "torso.pitch": 8}); v.move(1.15, .35, {"rarm.swing": 62, "rarm.twist": 30, "head.tilt": -5}); s.face(v, 1.2, "bosssmile"); cu(s, 0, -9.6, -10, (7.4, 6.4), 4.4, 4.05, 42)
def B_noah2(s, st): n = N2(s, st); say(s, n, "n2b"); s.face(n, 1.85, "nervous", (0, 0), "smile"); n.move(.8, .3, {"arms.raise": 22, "arms.swing": 40, "head.tilt": 7}); n.move(1.5, .3, {"arms.raise": 0, "head.tilt": -9, "torso.pitch": -4}); s.face(n, .9, "think", (.5, -.4)); cu(s, 0, 9.6, 188, (6.4, 5.6), 4.5, 3.95, 42)
def B_no(s, st): st.dining(()); v = boss(s, noblink=1) if 0 else boss(s); v.noblink = 1; say(s, v, "v3"); cu(s, 0, -9.6, 0, (4.6, 4.0), 4.0, 4.0, 34)
def B_unf(s, st): n = N2(s, st, "deadpan"); n.key(0, {"arms.swing": 30}); say(s, n, "n2c"); n.move(.15, .45, {"root.z": -.85, "torso.pitch": 4, "head.nod": 8}); s.face(n, 1.0, "blank", (0, 0)); cu(s, 0, 9.6, 180, (7.2, 7.0), 3.9, 3.6, 40)
# ================================================================ 3  THE TWO DYNASTIES
def C_pal(s, st): st.palace(); cam(s, (6.5, 52, 2.4), (0, 0, 13), 54, (3.5, 46, 6.5), (0, 0, 10.5), 54, r=(-4, 0))
def C_ball(s, st):
    st.ballroom(); L = (("gent", 3.2, -1.5, 40), ("lady", 5.1, .2, 78), ("gent2", -3.4, -2, -30), ("lady2", -5.2, -.4, -75), ("gent3", 1.2, -5.5, 20), ("lady3", -1.1, -5.4, -22), ("gent", 7.5, -5, 0), ("lady2", -7.6, -5, 10))
    for k, (q, x, y, w) in enumerate(L): a = s.actor("p%d" % k, x, y, w, kind=("x", q), face=("happy", "smug", "laugh", "sweet")[k % 4]); a.key(0, {"rarm.swing": 70, "rarm.twist": 12}); a.layer(lambda _, t, p=k: {"head.nod": 4 * math.sin(t * 4 + p), "torso.twist": 5 * math.sin(t * 2.2 + p)})
    i = s.actor("isa", 0, 2.5, 0, face="smug", look=(0, 0)); v = 1.8; slide(i, [(0, 0, 1.6), (s.D, 0, 1.6 + v * s.D)]); stride(i, 0, s.D, v, amp=20, arms=9, lean=0); cam(s, (2.6, 15, 9.6), (0, -2, 6.8), 52, (.6, 13.4, 5.0), (0, -.5, 4.7), 50); key(st, 0, 3, "#ffeccc", 420)
def C_hotel(s, st): st.hotel(); cam(s, (7, 36, 2.6), (0, 0, 9), 56, (3, 40, 3.0), (0, 0, 21), 56, r=(3, -2))
def night(h):
    h["sun"].data.energy = 0; [setattr(l.data, "energy", l.data.energy * .5) for l in h["lights"]]
    import sets2 as st; m = st.emit("#101a44", .55); M = st.Mesh(); M.box(m, (0, -24.86, 8), (42, .05, 10.8)); M.box(m, (-18.86, -5, 8), (.05, 42, 10.8)); r = random.Random(3); [M.ball(st.emit("#dfe6ff", 5), (r.uniform(-16, 16), -24.8, r.uniform(5, 13)), .035, 5) for _ in range(60)]; M.ball(st.emit("#fff2d8", 4), (3.4, -24.82, 10.4), .62, 18, (1, .05, 1)); M.build("nightsky", None, 0)
def studytable(s, st, who, face, w="sun", board=1):
    h = st.library(w); import bpy; w == "eve" and night(h); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("chair")]; a = s.actor(who, 0, -22.2, 0, face=face, look=(0, .6), sit=-.35); a.key(0, {"arms.swing": 58, "arms.twist": 20, "head.nod": 8, "torso.pitch": 6}); M = st.Mesh(); m = st.wood("#9a6038", 0, .3); M.box(m, (0, -18.7, 2.51), (8.4, 5.4, .24)); c = st.wood("#6a3c24", 2); v = st.cloth("#2f4f8a"); M.box(c, (0, -22.3, .95), (2.1, 1.8, .2)); M.box(c, (0, -23.25, 3.2), (2.4, .2, 4.8)); M.box(v, (0, -23.12, 3.3), (1.9, .1, 3.9)); M.build("top", None, .03); q = st.chess(0, -20.0, 2.63, 1.3) if board else None; st.area((-1.5, -13, 7.4), (0, -21, 3.6), 3, 3, 430, "#ffe2b8" if w != "eve" else "#ffd0a0"); return a, q
def C_lib(s, st):
    i, (q, k) = studytable(s, st, "isa", "think"); i.move(.35, .3, {"rarm.swing": 74, "rarm.twist": 12, "torso.pitch": 11}); i.move(1.05, .3, {"head.nod": -2, "head.tilt": -6, "rarm.swing": 58}); s.face(i, 1.05, "smug", (0, 0)); cam(s, (-3.2, -13.6, 7.2), (.2, -21.6, 4.9), 50, (-1.4, -14.8, 5.4), (0, -21.6, 4.1), 46)
def C_queen(s, st):
    i, (q, k) = studytable(s, st, "isa", "scheme"); i.key(0, {"head.nod": 10}); a, b = tuple(q.location), tuple(k.location)
    def f(t): u = ease(U(t, .1, .35)); q.location = (a[0], a[1] + .62 * u, a[2] + .35 * math.sin(math.pi * u)); w = U(t, .44, .3) ** 2; k.rotation_euler = (R(-86 * w), 0, R(25 * w)); k.location = (b[0], b[1] + .06 * w, b[2] + .1 * w)
    s.hooks.append(f); cam(s, (1.5, -15.5, 5.2), (.15, -20.0, 3.2), 42, (1.0, -16.0, 4.9), (.15, -20.0, 3.25), 41, (.2, -19.2, 2.9), 2.0)
def C_fort(s, st): st.fortress(); c = [st.car((q * 9.5, 22, 0), 180 - q * 14) for q in (-1, 1)]; m = st.car((0, 40, 0), 180); s.hooks.append(lambda t: setattr(m, "location", (0, 44 - 24 * ease(U(t, 0, 1.6)), 0))); st.area((0, 34, 9), (0, 20, 1), 12, 6, 1500, "#b8b4e8"); cam(s, (5, 50, 9.5), (0, 0, 14), 54, (3, 46, 5.4), (0, 0, 12), 54, r=(-3, 0))
def C_guards(s, st):
    st.fortress(); [st.car((9.2, 13 + k * 6, 0), 90 + 4 * k) for k in range(2)]
    for k in range(5): a = s.actor("g%d" % k, 3.2 - k * 1.05, 24 - k * 3.6, 10, kind=("x", "guard2" if k % 2 else "guard")); a.key(0, {"arms.swing": 3}); a.move(.28 + k * .07, .1, {"torso.pitch": -5, "head.nod": -5})
    st.area((-2, 36, 8), (1, 20, 3), 8, 5, 4200, "#ffd8c4"); cam(s, (-4.2, 35.4, 3.0), (1.2, 21, 4.2), 48, (-3.4, 33.6, 3.6), (1.4, 21, 4.3), 46, r=(-4, 0))
def fam(s, e_face="narrow"):
    e = s.actor("elena", 0, 0, 0, face=e_face, look=(.6, .2), sit=-.45); e.key(0, {"arms.swing": 40, "arms.twist": 10}); s.late = lambda: s.rig["elena"].headphones("#1c1826", "#a06be8")
    for n, x, k, w in (("vo", 4.4, "volkov", 22), ("v2", -4.4, "gent3", -22), ("v3", 8.8, "lady2", 30), ("v4", -8.8, "guard2", -30)): a = s.actor(n, x, 0, w, kind=("x", k), face="glare" if k != "gent3" else "annoyed", look=(-.7 if x > 0 else .7, 0), sit=-.45); a.key(0, {"arms.swing": 46, "head.turn": w * 1.1})
    return e
def C_din(s, st): st.volkov_dinner(); e = fam(s); e.layer(lambda _, t: {"head.nod": 6 * math.sin(t * 13)}); s.A["vo"].layer(lambda _, t: {"rarm.swing": 26 * abs(math.sin(t * 9)) if t > .4 else 0}); cam(s, (0, 19.0, 7.4), (0, 0, 5.4), 50, (0, 15.5, 6.2), (0, 0, 4.9), 50)
def C_head(s, st): st.volkov_dinner(); e = fam(s, "annoyed"); e.move(.15, .2, {"rarm.swing": 128, "rarm.twist": -6, "head.turn": -10}); s.face(e, .5, "closed", (0, 0), "smirk"); e.move(.75, .3, {"rarm.swing": 45, "torso.pitch": -8, "head.nod": -8}); e.layer(lambda _, t: {"head.nod": 5 * math.sin(t * 13)} if t > .6 else {}); key(st, 0, 0, "#ffc8a8", 120, 6, 5); cu(s, 0, 0, 6, (7.0, 6.0), 4.6, 4.1, 42)
def halves(s, L, t0, d=.45, g=1.15):
    def f(t): u = 1 - (1 - U(t, t0, d)) ** 3; [setattr(e, "location", ((g * u) * q, e.location.y, 7.4 - .25 * u)) or setattr(e, "rotation_euler", (0, R(5.0 * u * q), 0)) for e, q in zip(L, (1, -1))]
    s.hooks.append(f); f(0)
def C_tear(s, st): L = st.gallery(); halves(s, L, 1.25); cam(s, (1.5, 11.5, 6.6), (0, -4, 7.3), 44, (0, 9.6, 7.0), (0, -4, 7.2), 44, r=(-2, 1))
def C_fix(s, st): L = st.gallery(); halves(s, L, -1, .1); n = s.actor("noah", 0, 1.2, 0, face="blank"); n.move(.55, .3, {"arms.raise": 34, "arms.swing": 40, "arms.twist": -14, "head.tilt": 10}); s.face(n, .6, "nervous", (.4, -.3)); n.move(1.55, .4, {"arms.raise": 0, "arms.swing": 0, "head.nod": 14, "head.tilt": 0, "torso.pitch": 7}); s.face(n, 1.55, "deadpan", (0, 0)); key(st, 0, 1.2, "#ffe2c0", 300); cam(s, (0, 9.6, 5.2), (0, 0, 5.0), 48, (0, 8.6, 5.0), (0, 0, 4.8), 47)
# ================================================================ 4  THE SCHOOL'S BIGGEST SCANDAL
X = 6.6
def base(s, st):
    st.classroom(); classmates(s, 9, skip=(1, 0), look=1)
    n = s.actor("noah", st.NX, 0, 0, face="nervous", look=(0, .15), sit=SITZ); pose_desk(n); n.key(0, {"arms.swing": 58, "arms.twist": 16, "head.nod": -4, "torso.pitch": -5}); lunchbox(st, (st.NX + .72, 1.85, 2.44), 10); bag(st, (st.NX - .74, 1.65, 2.44), -14)
def D_sleep(s, st):
    st.classroom(); classmates(s, 9, skip=(0, 1)); n = s.actor("noah", X, 0, 0, face="asleep", sit=SITZ); n.noblink = 1; n.key(0, {"arms.swing": 66, "arms.twist": 24, "torso.pitch": 13, "head.nod": 7, "head.tilt": 24, "head.turn": 6}); n.layer(lambda _, t: {"torso.pitch": 2 * math.sin(t * 4)}); b = lunchbox(st, (0, 0, 2.44), 6); u = lambda t: ease(U(t, .75, .4)); s.hooks.append(lambda t: setattr(b, "location", (X + 3.0 - 2.05 * u(t), 2.15, 2.44 + .5 * (1 - u(t)))))
    i = s.actor("isa", X + 4.2, 2.0, 90, face="smug", look=(0, .5)); i.move(.45, .45, {"root.x": X + 3.05, "arms.swing": 62, "torso.pitch": 12}); st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc"); cam(s, (X + .1, 8.8, 4.2), (X + .7, 0, 3.5), 44, (X + .4, 8.0, 4.2), (X + .8, 0, 3.5), 44)
def D_isa(s, st):
    base(s, st); n = s.A["noah"]; n.f = [(-1, "blank", (.6, -.3), None)]; n.key(0, {"head.turn": -20, "head.nod": -8}); s.face(n, .9, "flush", (.6, -.3)); i = s.actor("isa", X + 1.75, -1.0, 14, face="sweet", look=(.2, .1), z=.25); i.key(0, {"torso.pitch": 9, "head.tilt": -9, "arms.swing": 12, "arms.twist": 26}); say(s, i, "i1"); i.move(1.2, .3, {"head.tilt": 6, "rarm.swing": 44, "rarm.twist": 20}); s.face(i, 1.95, "smug", (.7, .1)); st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc"); cam(s, (X - .6, 7.8, 4.9), (X + 1.0, -.6, 4.2), 42, (X - .1, 7.0, 4.9), (X + 1.1, -.6, 4.3), 41)
def D_student(s, st):
    st.classroom(); classmates(s, 9, skip=(2,)); [setattr(a, "f", [(-1, "shock", (0, 0), None)]) or setattr(a, "noblink", 1) for a in s.A.values()]; b = s.actor("st", .25, 2.6, -22, kind=("bg", 0), face="blank", look=(-.4, 0)); b.move(.55, .14, {"torso.pitch": -10, "rarm.swing": 92, "rarm.raise": 8, "larm.raise": 30}); s.face(b, .55, "shock", (-.4, 0)); b.move(1.75, .12, {"torso.pitch": 14, "rarm.swing": 98}); s.face(b, 1.7, "horror", (-.4, 0)); say(s, b, "s2"); shake(b, 2, .6); st.area((-.6, 10.4, 7), (.3, 2.4, 4), 4, 3, 420, "#fff0dc"); s.cam = Cam(K(0, (-1.0, 12.4, 5.0), (.6, 1.4, 4.0), 48), K(.55, (-1.0, 12.2, 5.0), (.6, 1.4, 4.0), 48), K(.75, (-.7, 9.6, 4.8), (.4, 2.4, 4.1), 44, None, 0, -4), K(s.D, (-.6, 9.0, 4.8), (.4, 2.4, 4.1), 43, None, 0, -5))
def D_bag(s, st):
    st.classroom(); classmates(s, 9, skip=(0, 1)); n = s.actor("noah", X, 0, 0, face="flush", look=(.5, 0), sit=SITZ); pose_desk(n); lunchbox(st, (X + .72, 1.85, 2.44), 10); q = .3; n.move(q, .1, {"torso.pitch": -14, "arms.raise": 24, "arms.swing": 74, "head.nod": -10}); s.face(n, q, "shock", (-.4, .2)); n.move(1.0, .4, {"torso.pitch": -5, "arms.raise": 0, "arms.swing": 58, "head.turn": 16, "head.nod": -6}); s.face(n, 1.2, "nervous", (-.7, -.3))
    e = s.actor("elena", X - 1.8, -.95, -14, face="annoyed", look=(-.5, .2), z=.25); e.key(0, {"rarm.swing": 96, "torso.pitch": 2}); e.move(q - .1, .12, {"rarm.swing": 48, "torso.pitch": 14}); e.move(.62, .3, {"torso.pitch": 6, "rarm.swing": 6, "larm.swing": 34, "larm.twist": 40, "head.tilt": 8}); say(s, e, "e1"); s.face(e, 1.95, "smug", (-.6, .1)); b = bag(st, (0, 0, 0), -14); s.hooks.append(lambda t: setattr(b, "location", (X - .74, 1.65, 2.44 + 1.9 * (1 - U(t, q - .16, .16) ** 2) + .16 * math.sin(math.pi * U(t, q, .14))))); st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc"); cam(s, (X + .7, 8.2, 4.8), (X - .85, -.4, 3.8), 43, (X + .3, 7.3, 4.8), (X - .95, -.4, 4.0), 42)
def D_gl1(s, st): base(s, st); n = s.A["noah"]; i = s.actor("isa", X + 1.75, -1.0, 24, face="glare", look=(.6, 0), z=.25); i.key(0, {"torso.pitch": 6, "arms.swing": -6, "arms.raise": 16, "head.nod": 2}); say(s, i, "i2"); i.move(.85, .2, {"head.nod": -7, "torso.pitch": 0}); cu(s, X + 1.75, -1.0, 7, (5.6, 4.9), 4.7, 4.5, 40, r=(-5, -5), fs=2.2)
def D_gl2(s, st): base(s, st); e = s.actor("elena", X - 1.75, -1.0, -24, face="deadpan", look=(-.6, 0), z=.25); e.key(0, {"torso.pitch": -4, "head.nod": -6, "arms.swing": -6, "arms.raise": 14}); say(s, e, "e2"); s.face(e, .12, "smug", (-.6, 0)); e.move(1.2, .25, {"head.tilt": 10, "torso.pitch": 7}); s.face(e, 1.32, "glare", (-.6, 0)); cu(s, X - 1.75, -1.0, -7, (5.6, 4.9), 4.7, 4.5, 40, r=(5, 5), fs=2.2)
def D_ref(s, st, w=1.75, y=-1.12):
    base(s, st); i = s.actor("isa", X + w, y, 14, face="smug", look=(.75, .1), z=.25); i.key(0, {"torso.pitch": 7, "larm.swing": 6, "larm.raise": 6, "rarm.swing": 6, "head.turn": 2, "head.tilt": -8, "head.nod": 3}); e = s.actor("elena", X - w, y, -14, face="annoyed", look=(-.75, .1), z=.25); e.key(0, {"torso.pitch": 7, "larm.swing": 6, "rarm.swing": -10, "rarm.raise": 14, "head.turn": -2, "head.tilt": 8, "head.nod": 3}); shake(s.A["noah"], .9); i.move(.9, .3, {"torso.pitch": 13}); e.move(1.0, .3, {"torso.pitch": 13}); st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc"); cam(s, (X - .3, 10.2, 4.8), (X, 0, 3.9), 48, (X - .2, 9.5, 4.8), (X, 0, 3.9), 47, (X, .4, 4.2), 3.2)
def D_boys(s, st):
    st.classroom(); L = ((2, 2.4, 0, 0), (0, .15, .3, 0), (6, -2.1, 0, 0), (0, 1.5, -2.8, 0), (2, -.9, -2.9, 0)); import bpy
    for k, (b, x, y, w) in enumerate(L): a = s.actor("b%d" % k, x - .2, y + 6, w, kind=("bg", b), face=("horror", "shock", "blank", "furious", "glare", "horror", "glare")[k], look=(0, 0)); a.noblink = 1; a.key(0, {"arms.swing": (12, 100, 4, 60, 5, 5, 5)[k], "arms.twist": (0, -14, 0, 24, 0, 0, 0)[k], "torso.pitch": 6, "head.nod": 2}); shake(a, 1.6 if k in (0, 3) else .4); a.move(.5, .3, {"torso.pitch": 13, "head.tilt": 7 * (-1) ** k})
    st.area((0, 15, 8), (0, 6, 4), 5, 4, 700, "#fff0dc"); cam(s, (0, 14.2, 6.1), (.1, 5, 4.2), 55, (0, 13.2, 5.9), (.1, 5, 4.3), 54)
def D_dead(s, st): base(s, st); n = s.A["noah"]; n.f = [(-1, "nervous", (0, 0), None)]; n.noblink = 1; n.move(.3, .7, {"root.z": -1.35, "head.nod": 2, "torso.pitch": 3, "arms.swing": 96, "arms.twist": 10}); shake(n, 1.4); s.face(n, .75, "blank", (0, 0)); cam(s, (X, 8.0, 4.3), (X, 0, 3.7), 40, (X, 6.6, 4.1), (X, 0, 3.4), 38, (X, .5, 3.8), 2.4)
# ================================================================ 5  SOMETHING REAL
RY, EX, NO = -6.75, 2.06, -2.06
def pair(s, st, ef="soft", nf="soft", el=(0, 0), nl=(0, 0), g=0):
    st.rooftop(g); e = s.actor("elena", EX, RY, 10, face=ef, look=el, sit=.06); n = s.actor("noah", NO, RY, -10, face=nf, look=nl, sit=.06); e.key(0, {"arms.swing": 28, "arms.twist": 10}); n.key(0, {"arms.swing": 28, "arms.twist": 10}); key(st, 0, RY, "#ffd8a4", 420, 7, 8); return e, n
def E_door(s, st): st.rooftop(); e = s.actor("elena", EX, RY, 20, face="neutral", look=(-.4, 0), sit=.06); e.key(0, {"arms.swing": 24, "head.turn": -30}); n = s.actor("noah", 0, 0, -90, face="nervous"); slide(n, [(0, -6.4, -2.6, -90), (1.1, -2.9, -3.2, -80), (1.35, -2.7, -3.2, -30)]); stride(n, 0, 1.1, 3.2, amp=30, arms=24); s.face(n, .95, "relief", (0, 0)); s.face(n, 1.3, "curious", (.5, 0)); n.move(1.0, .3, {"torso.pitch": 9, "head.nod": 6}); key(st, -2, -5, "#ffd8a4", 420, 7, 8); cam(s, (-1.4, 9.4, 6.6), (-.9, -5, 4.7), 54, (-.4, 9.0, 5.6), (-.3, -5, 4.4), 54)
def E_elena(s, st): st.rooftop(); e = s.actor("elena", EX, RY, 24, face="deadpan", look=(-.7, 0), sit=.06); e.key(0, {"arms.swing": 28, "head.turn": -34}); e.move(.12, .35, {"head.turn": 12, "head.tilt": 6}); s.face(e, .25, "smug", (.3, 0)); say(s, e, "e3"); e.move(1.2, .25, {"torso.pitch": 5, "head.tilt": 11}); key(st, EX, RY, "#ffd8a4", 330); cu(s, EX, RY, -14, (7.4, 6.6), 4.9, 4.25, 42, dx=-.3)
def E_both(s, st): e, n = pair(s, st, "smug", "nervous", (.6, 0), (-.3, -.3)); say(s, n, "n5a"); n.move(.15, .3, {"arms.raise": 14, "head.tilt": 9, "head.nod": 6}); cu(s, NO, RY, 16, (7.0, 6.4), 4.9, 4.2, 43, dx=.4)
def E_laugh(s, st): e, n = pair(s, st, "laugh", "shy", (0, 0), (-.4, 0)); giggle(e, 0, 99, 1.2); e.move(.05, .25, {"torso.pitch": -8, "head.nod": -8, "rarm.swing": 44, "rarm.twist": 30}); n.move(.4, .3, {"head.turn": 14}); cu(s, EX, RY, -10, (7.6, 7.2), 4.9, 4.2, 45, dx=-.3)
def E_ask(s, st): e, n = pair(s, st, "happy", "soft", (.5, 0), (0, .5)); say(s, n, "n5b"); n.move(.1, .5, {"head.nod": 10, "torso.pitch": 6}); n.move(1.45, .35, {"head.nod": -2, "head.turn": 12}); s.face(n, 1.5, "sad", (-.3, 0)); s.face(e, 1.6, "curious", (.5, .2)); cam(s, (.9, 5.6, 5.3), (0, RY, 4.3), 47, (.4, 4.7, 5.1), (0, RY, 4.3), 46)
def E_quiet(s, st): e, n = pair(s, st, "neutral", "soft", (.4, .1), (-.4, 0), 1); e.move(.15, .5, {"head.nod": 8, "torso.pitch": 8}); s.face(e, .3, "sad", (0, .8)); say(s, e, "e4"); s.face(e, 1.45, "sad", (-.4, .1)); e.move(1.35, .4, {"head.nod": 4, "head.turn": -16}); cu(s, EX, RY, -4, (6.4, 5.4), 4.6, 4.3, 40, fs=2.4)
def E_over(s, st): e, n = pair(s, st, "curious", "soft", (.5, 0), (-.6, -.2), 1); n.key(0, {"head.turn": -16, "head.nod": -4, "head.tilt": 4}); say(s, n, "n5c"); n.move(1.0, .4, {"head.nod": 4, "head.turn": 0}); cu(s, NO, RY, -14, (7.0, 6.0), 4.5, 4.35, 42, dx=-.3)
def E_diff(s, st): e, n = pair(s, st, "neutral", "soft", (.6, 0), (0, .3), 1); e.key(0, {"head.turn": 14}); s.face(e, .7, "curious", (.6, 0)); s.face(e, 1.55, "tender", (.6, 0)); e.move(1.5, .5, {"head.tilt": 8, "torso.pitch": 4}); say(s, n, "n5c"); n.key(0, {"head.turn": -12}); cam(s, (-.6, 3.4, 4.9), (1.45, RY, 4.3), 41, (.3, 2.0, 4.8), (1.8, RY, 4.35), 39, (EX, RY + .5, 4.6), 2.2)
def E_weird(s, st): e, n = pair(s, st, "soft", "curious", (.5, 0), (-.5, 0), 1); say(s, e, "e5"); s.face(e, .2, "shy", (.5, 0)); s.face(e, 1.25, "smug", (.5, 0)); e.move(.15, .3, {"head.tilt": 10}); e.move(.9, .16, {"larm.swing": 52, "larm.raise": 40, "larm.twist": 0}); n.move(1.0, .12, {"torso.roll": -9, "head.tilt": -9}); cam(s, (.5, 5.6, 5.2), (0, RY, 4.3), 48, (.3, 4.9, 5.2), (0, RY, 4.3), 48)
def E_thanks(s, st): e, n = pair(s, st, "smug", "deadpan", (.5, 0), (0, 0), 1); say(s, n, "n5d"); n.move(.75, .3, {"arms.raise": 20, "arms.swing": 44, "head.tilt": 8}); s.face(n, .95, "happy", (0, 0), "smile"); cu(s, NO, RY, 8, (6.6, 6.0), 4.8, 4.25, 41, fs=2.6)
def E_share(s, st): e, n = pair(s, st, "laugh", "laugh", g=1); giggle(e, 0, 99, 1.1); giggle(n, .1, 99, 1.0); e.move(.1, .3, {"head.tilt": -9, "torso.roll": 5}); n.move(.15, .3, {"head.tilt": 9, "torso.roll": -5}); cam(s, (.2, 4.0, 4.8), (0, RY, 4.4), 46, (0, 8.4, 6.4), (0, RY, 5.4), 49)
# ================================================================ 6  THE ASSASSINATION ATTEMPT
def nwalk(s, st, y0, v=2.6, face="soft", hp=True):
    n = s.actor("noah", 0, y0, 0, face=face, look=(0, .1)); slide(n, [(0, 0, y0), (s.D, 0, y0 + v * s.D)]); stride(n, 0, s.D, v, amp=26, arms=12, lean=2); s.late = lambda: (satchel(s, st, "noah"), hp and s.rig["noah"].headphones()); return n
def F_walk(s, st): st.street("night"); n = nwalk(s, st, -9); n.layer(lambda _, t: {"head.nod": 4 * math.sin(t * 9)}); st.area((1.5, 7, 7), (0, -4, 4), 4, 4, 420, "#ffcf98"); cam(s, (2.4, 6.5, 6.8), (-.2, -9, 4.6), 50, (1.6, 7.0, 4.2), (-.2, -4, 4.2), 48)
def F_smile(s, st): st.street("night"); n = nwalk(s, st, -4, 2.2); s.face(n, .8, "tender", (0, .1)); s.face(n, 1.45, "happy", (0, 0), "smile"); n.layer(lambda _, t: {"head.nod": 4 * math.sin(t * 9)}); L = st.area((1.5, 5, 6), (0, -3, 4.3), 3, 3, 190, "#ffd0a0"); cam(s, (.8, 3.0, 4.6), (0, -4, 4.4), 38, (.3, 6.4, 4.6), (0, .4, 4.4), 36)
GY = 2.1
def F_shatter(s, st):
    st.street("night"); st.shopfront(GY); G = st.shards(GY); n = s.actor("noah", .4, GY - 1.2, 0, face="soft"); s.late = lambda: (satchel(s, st, "noah"), s.rig["noah"].headphones()); q = .2; n.move(q, .12, {"torso.roll": -16, "torso.twist": -20, "root.x": .9, "arms.raise": 42, "arms.swing": 70, "head.turn": 20, "head.nod": 10}); s.face(n, q, "horror", (0, 0)); n.noblink = 1
    def f(t):
        u = max(0, t - q) * .62
        for o, p, v, w in G: o.hide_render = u <= 0; o.location = (p.x + v.x * u, p.y + v.y * u, max(.03, p.z + v.z * u - 9 * u * u)); o.rotation_euler = tuple(k * u for k in w)
    s.hooks.append(f); f(0); st.area((1.5, 11, 7), (0, 2, 4), 4, 4, 420, "#ffd8b0"); cam(s, (2.6, 11.6, 3.0), (-.4, GY - .6, 3.7), 52, (2.2, 10.6, 2.8), (-.2, GY - .6, 3.7), 52, r=(-5, 3))
def F_freeze(s, st): st.street("night"); n = s.actor("noah", 0, 0, 0, face="horror"); n.noblink = 1; s.late = lambda: (satchel(s, st, "noah"), s.rig["noah"].headphones()); n.key(0, {"arms.swing": 16, "arms.raise": 10}); shake(n, .8); s.face(n, .45, "shock", (-.7, 0)); st.area((1.5, 7, 6.5), (0, 0, 4.4), 3, 3, 230, "#c8d0ff"); cu(s, 0, 0, 6, (6.4, 4.3), 4.6, 4.5, 38)
def F_shadow(s, st):
    st.street("night"); a = s.actor("sh", 0, 0, 0, kind=("x", "shadow"), face="blank"); slide(a, [(0, -1.9, -16, -90), (.3, -1.9, -16, -90), (s.D, 4.6, -17.5, -100)]); stride(a, .3, s.D, 8.9, amp=42, arms=40, lean=16); st.area((2, -26, 6), (1, -14, 3), 8, 6, 1500, "#7c90ff"); cam(s, (1.6, -2.5, 3.2), (-.9, -16, 3.6), 46, (1.4, -4.0, 3.2), (3.0, -16, 3.6), 46, r=(4, -2))
def F_chaos(s, st):
    st.street("night"); c = st.car((10, 0, 0), 0); s.hooks.append(lambda t: (setattr(c, "location", (6.6 - .3 * ease(U(t, 0, .4)), -16 + 15.0 * (1 - (1 - U(t, 0, .45)) ** 2), 0)), setattr(c, "rotation_euler", (0, 0, R(-24 * ease(U(t, .15, .35))))))); n = s.actor("noah", -.6, 3.0, -20, face="horror", look=(.5, 0)); n.key(0, {"arms.raise": 24, "arms.swing": 52, "torso.pitch": -5}); shake(n, 1.5); s.late = lambda: satchel(s, st, "noah")
    for k, (x0, y0, x1, y1, w) in enumerate(((4.4, -2.5, 1.5, 1.7, -30), (3.6, -7, -2.2, 1.0, -10))): a = s.actor("g%d" % k, x0, y0, 0, kind=("x", ("guard", "guard2")[k])); d = math.dist((x0, y0), (x1, y1)); slide(a, [(0, x0, y0, 0), (.35, x0, y0, 30 * (1 - k)), (.95, x1, y1, w)]); stride(a, .35, .95, d / .6, amp=42, lean=14); a.move(.9, .15, {"rarm.swing": 88, "rarm.raise": 18})
    st.area((0, 12, 8), (0, 1, 3), 6, 4, 900, "#d0d4ff"); cam(s, (.2, 14.4, 3.4), (.7, 0, 3.4), 54, (.3, 13.4, 3.2), (.1, 0, 3.6), 52, r=(4, -3))
def F_rush(s, st):
    st.street("night"); v = 6.4
    for a, x, y, am in ((s.actor("noah", 0, 0, 0, face="horror"), 0, -1.4, 40), (s.actor("g0", 0, 0, 0, kind=("x", "guard")), 2.15, -1.9, 40), (s.actor("g1", 0, 0, 0, kind=("x", "guard2")), -2.15, -1.7, 40), (s.actor("g2", 0, 0, 0, kind=("x", "guard")), .9, -5.0, 40)): slide(a, [(0, x, y - 3, 0), (s.D, x, y - 3 + v * s.D, 0)]); stride(a, 0, s.D, v, amp=am, arms=30 if a.name == "g2" else 14, lean=10)
    s.A["g0"].key(0, {"larm.raise": 6, "larm.swing": -8}); s.A["g1"].key(0, {"rarm.raise": 6, "rarm.swing": -8}); s.late = lambda: satchel(s, st, "noah"); st.car((8.6, -13, 0), -10); st.area((0, 14, 8), (0, 2, 4), 6, 4, 1000, "#d0d4ff"); cam(s, (.9, 8.4, 2.6), (0, -3.5, 4.2), 50, (.6, 14.2, 2.8), (0, 3.0, 4.2), 50, r=(-5, 4))
def car_(s, st, face="hurt", gx=True, look=(0, .3)):
    e, L = st.cabin(); n = s.actor("noah", 1.7, .1, 0, face=face, look=look, sit=.0); n.key(0, {"arms.swing": 34, "arms.twist": 16, "head.nod": 8}); s.late = lambda: s.rig["noah"].headphones() if 0 else None
    if gx: g = s.actor("g", -1.7, .1, 0, kind=("x", "guard"), sit=0); g.key(0, {"arms.swing": 24}); g.noblink = 1
    s.hooks.append(lambda t: (setattr(e, "location", (0, -((t + s.t0) * 26 % 60), 0)), setattr(L.data, "energy", 170 * max(0, math.sin((t + s.t0) * 5.2)) ** 6))); n.layer(lambda _, t: {"root.z": .02 * math.sin(t * 9)}); return n
def F_hands(s, st): n = car_(s, st, "horror", look=(0, .9)); n.key(0, {"arms.swing": 66, "arms.twist": 20, "head.nod": 16}); shake(n, 2.2, f=70); say(s, n, "n6b"); s.face(n, .5, "hurt", (0, .2)); n.move(.4, .4, {"head.nod": 0, "arms.swing": 44}); s.cam = Cam(K(0, (1.7, 6.0, 5.6), (1.7, 1.0, 2.7), 40), K(.35, (1.7, 5.9, 5.6), (1.7, 1.0, 2.7), 40), K(.8, (1.0, 6.0, 4.6), (1.6, 0, 4.2), 40), K(s.D, (1.0, 5.6, 4.6), (1.6, 0, 4.3), 39))
def F_guard(s, st): n = car_(s, st, "hurt", look=(-.7, 0)); n.key(0, {"head.turn": 24}); shake(n, 1.2, f=70); g = s.A["g"]; g.move(.5, .25, {"head.turn": -9}); cam(s, (-1.4, 6.6, 4.5), (-1.0, 0, 4.2), 42, (-1.4, 6.2, 4.5), (-1.0, 0, 4.2), 42)
def F_n1(s, st): n = car_(s, st, "sad", look=(.5, 0)); n.key(0, {"head.turn": -22, "head.nod": 3}); shake(n, .8, f=70); s.face(n, 2.1, "hurt", (0, .5)); n.move(2.0, .5, {"head.turn": 0, "head.nod": 12}); cam(s, (.2, 7.4, 4.6), (1.2, 0, 4.1), 44, (.7, 5.9, 4.5), (1.6, 0, 4.2), 40)
def F_n2(s, st): n = car_(s, st, "blank", look=(0, .1)); n.key(0, {"arms.swing": 30}); s.face(n, .9, "hurt", (0, .3)); s.face(n, 1.7, "closed", (0, 0), "small"); n.move(1.6, .5, {"head.nod": 14, "head.tilt": 7}); cam(s, (1.7, 5.6, 4.5), (1.7, 0, 4.3), 38, (1.7, 4.5, 4.5), (1.7, 0, 4.4), 36)
# ================================================================ 7  TWO SECRET CONTRACTS
def G_lib(s, st): i, q = studytable(s, st, "isa", "neutral", "eve", 0); p, sc = st.phone(None, (1.0, -19.3, 2.68), (90, 0, -10), 1.1); i.key(0, {"arms.swing": 66, "arms.twist": 22, "head.nod": 12}); s.late = lambda: obook(s, st, i); s.hooks.append(lambda t: setattr(sc, "hide_render", t < .85)); gl = st.point((1.0, -19.1, 3.2), 0, "#9ab0ff", .3); s.hooks.append(lambda t: setattr(gl.data, "energy", 40 * U(t, .85, .1))); s.face(i, 1.0, "neutral", (.6, .7)); cam(s, (-3.6, -12.2, 6.8), (0, -21.6, 4.4), 48, (-2.2, -13.4, 5.6), (.1, -21.6, 4.0), 46)
def obook(s, st, a, t0=None):
    e = st.empty("ob", s.rig[a.name].joints["Torso"], (0, 1.75, .28), (-34, 0, 0)); H_ = []; bl_, pg = st.mat("#5c1420", .45, .15, 3), st.mat("#f0e4c6", .85)
    for q in (-1, 1): h = st.empty("h", e); M = st.Mesh(); M.box(bl_, (q * .6, -.05, 0), (1.2, .06, 1.7)); M.box(pg, (q * .57, .03, 0), (1.1, .12, 1.56)); [__import__("bl").ink(o, .012) for o in M.build("ob", h, .015)]; H_.append((h, q))
    def f(t): u = ease(U(t, t0, .55)) if t0 is not None else 0; [setattr(h, "rotation_euler", (0, 0, R(q * (12 + 74 * u)))) for h, q in H_]
    s.hooks.append(f); f(0); return e
def insert(s, st, who):
    M = st.Mesh(); dark = who == "isa"; M.box(st.wood("#8a5434" if dark else "#4a3442", 0, .3), (0, 0, -.12), (9, 7, .2)); M.build("t", None, .02); st.world("#4a3428" if dark else "#3a2f66", .8); st.area((-2, 1, 4), (0, 0, 0), 2, 2, 60 if dark else 45, "#ffc88c" if dark else "#c8a0ff"); p, sc = st.phone(None, (0, 0, .06), (90, 0, 4), 1.6); s.hooks.append(lambda t: setattr(p, "location", (.012 * math.sin(t * 90) * (t < .4), 0, .06)))
    if dark: M = st.Mesh(); g = st.mat("#e0b04e", .3, metal=.8); M.box(st.mat("#5c1420", .5, .1), (-1.5, .1, .12), (1.3, 2, .22), 12); M.cyl(st.mat("#fdf6e4", .2, coat=.6), (1.25, -.5, 0), (1.25, -.5, .1), .22, .2, 18); M.cyl(st.mat("#fdf6e4", .2, coat=.6), (1.25, -.5, .1), (1.25, -.5, .7), .14, .08, 16); M.ball(g, (1.25, -.5, .8), .12, 12); M.build("bk", None, .03)
    else: st.pencils(-1.3, .4, 3, .0); M = st.Mesh(); M.box(st.mat("#a8243a", .7, .1), (1.75, .3, .02), (1.7, 2.2, .06), -14); M.build("fl", None, .02)
    st.point((0, .2, 1.4), 9, "#a8b8ff", .4); cam(s, (.2, 2.4, 4.6), (0, .05, 0), 38, (.1, 1.9, 3.7), (0, .02, 0), 37, r=(-4, 0))
def G_phone(s, st): insert(s, st, "isa")
def G_int(s, st): i, q = studytable(s, st, "isa", "neutral", "eve", 0); i.key(0, {"arms.swing": 66, "arms.twist": 22, "head.nod": 10}); s.late = lambda: obook(s, st, i, .15); i.move(.15, .5, {"arms.twist": 34, "head.nod": 0}); s.face(i, .2, "blank", (.5, .5)); s.face(i, .8, "neutral", (0, 0)); say(s, i, "i3"); s.face(i, 1.7, "scheme", (0, 0), "smirk"); i.move(1.5, .4, {"head.tilt": -8, "head.nod": 4}); cam(s, (-1.0, -14.6, 4.6), (0, -22, 4.0), 40, (-.5, -16.2, 4.5), (0, -22, 4.2), 38)
def G_room(s, st): st.elena_room(); e = s.actor("elena", 0, -1.6, 16, face="sad", look=(0, .5)); e.key(0, {"arms.swing": 6, "head.nod": 8}); st.area((-2, 7, 7), (0, -1.6, 4.2), 3, 3, 260, "#d8b8ff"); p, sc = st.phone(None, (.9, 2.1, 2.66), (90, 0, 8), 1.1); s.hooks.append(lambda t: setattr(sc, "hide_render", t < .55)); gl = st.point((.9, 2.3, 3.3), 0, "#9ab0ff", .3); s.hooks.append(lambda t: setattr(gl.data, "energy", 60 * U(t, .55, .1))); s.face(e, .65, "curious", (.4, .6)); e.move(.65, .25, {"head.turn": -12, "torso.pitch": 5}); cam(s, (-2.8, 9.8, 6.2), (.4, -1.5, 4.9), 48, (-1.8, 8.8, 5.6), (.3, -1.5, 4.5), 46)
def G_ph2(s, st): insert(s, st, "elena")
def G_file(s, st): st.elena_room(); f = st.folder(None, (0, 1.7, 2.66), (90, 0, 3), 1.05); st.area((-1, 4, 6.5), (0, 1.7, 2.6), 2, 2, 90, "#ffd8b8"); s.cam = Cam(K(0, (.3, 4.6, 5.9), (0, 1.75, 2.6), 33, None, 0, -5), K(.55, (.3, 4.5, 5.8), (0, 1.75, 2.6), 32, None, 0, -4), K(s.D, (.1, 4.2, 5.7), (0, 1.8, 2.6), 31))
def hold(s, st, a, n, i=0): e = st.empty("ph", s.rig[a.name].joints["Torso"], (0, 1.55, .02), (0, 0, 0)); st.plane_img(st.img("p_noah.png", .8), .9, .95, e, (0, .02, 0), (52, 0, 0) if 0 else (0, 0, 0)); st.plane_img(st.mat("#f8f4ea", .85), 1.05, 1.2, e, (0, 0, -.04)); e.rotation_euler = (R(44), 0, R(180)); return e
def EL(s, st, face, look=(0, .7)): st.elena_room(); e = s.actor("elena", 0, -.2, 0, face=face, look=look); e.key(0, {"arms.swing": 60, "arms.twist": 24, "head.nod": 14}); s.late = lambda: hold(s, st, e, "noah"); return e
def G_look(s, st): e = EL(s, st, "sad"); s.face(e, .55, "hurt", (0, .8)); e.move(.5, .4, {"head.tilt": 6}); cu(s, 0, -.2, -8, (6.4, 5.4), 4.7, 4.2, 40)
def G_tear(s, st): e = EL(s, st, "teary", (0, .6)); s.face(e, 0, "teary", (0, .6), "small"); e.move(.35, .4, {"head.nod": 4, "torso.pitch": -3}); s.face(e, .5, "hurt", (.5, .1)); cu(s, 0, -.2, 4, (4.9, 4.3), 4.6, 4.45, 36)
def G_isa(s, st): i, q = studytable(s, st, "isa", "blank", "eve", 0); i.key(0, {"larm.swing": 88, "larm.raise": 6, "rarm.swing": 40, "head.nod": 2, "head.tilt": -5}); s.face(i, .7, "scheme", (.2, 0), "smirk"); f = st.folder(None, (-1.12, -19.9, 3.62), (-6, 0, 5), 1.0, open_="solo"); cam(s, (.4, -12.0, 4.6), (-.6, -21, 4.0), 40, (.2, -12.9, 4.5), (-.55, -21, 4.05), 39)
# ================================================================ 8  THE CLIFFHANGER
def H_isa(s, st): st.classroom(); classmates(s, 9, skip=(0, 1)); i = s.actor("isa", X + .6, -1.0, 0, face="sweet", look=(0, 0)); i.key(0, {"arms.swing": -8, "arms.raise": 4}); say(s, i, "i4"); i.move(.1, .4, {"head.tilt": -10}); i.move(.95, .3, {"head.tilt": 6, "torso.pitch": 7}); st.area((X, 6, 7.5), (X, -1, 4), 4, 3, 420, "#fff0dc"); cu(s, X + .6, -1.0, -8, (7.6, 6.6), 4.8, 4.15, 42)
def chair(st, loc, rot=0):
    e = st.empty("chr", None, loc, (0, 0, rot)); M = st.Mesh(); t, m = st.wood("#c8935a", 0, .35, coat=.3), st.mat("#8b949c", .35, .08, metal=.7); M.box(t, (0, 0, .84), (1.9, 1.7, .13)); [M.box(m, (a, b, .42), (.12, .12, .84)) for a in (-.85, .85) for b in (-.75, .7)]; [M.box(m, (a, -.78, 1.6), (.12, .12, 1.7)) for a in (-.85, .85)]; M.box(t, (0, -.72, 2.1), (1.9, .12, .75)); [__import__("bl").ink(o, .014) for o in M.build("chr", e, .03)]; return e
def H_sit(s, st): st.classroom(); classmates(s, 9, skip=(2,)); e = s.actor("elena", -1.3, 5.2, -24, face="deadpan", look=(-.2, 0)); c = chair(st, (0, 0, 0), -20); s.hooks.append(lambda t: setattr(c, "location", (.75 + .55 * ease(U(t, .08, .22)), 5.4 + 1.0 * ease(U(t, .08, .22)), 0))); e.key(0, {"rarm.swing": 44, "rarm.raise": 30, "torso.pitch": 8}); e.move(.06, .24, {"rarm.swing": 58, "rarm.raise": 34, "torso.pitch": 2}); say(s, e, "e6"); s.face(e, .75, "smug", (-.2, 0)); e.move(.7, .2, {"head.tilt": 9}); st.area((-1, 13, 7.5), (-1, 5, 4), 4, 3, 420, "#fff0dc"); cam(s, (-1.0, 14.0, 5.4), (.1, 5, 3.3), 46, (-.9, 13.4, 5.2), (0, 5, 3.4), 45)
def H_sigh(s, st): st.classroom(); classmates(s, 9, skip=(2,)); n = s.actor("noah", -.6, 5.0, 0, face="deadpan", look=(.5, 0)); s.late = lambda: satchel(s, st, "noah"); n.key(0, {"head.turn": -14}); n.move(.45, .4, {"head.turn": 14}); s.face(n, .5, "deadpan", (-.5, 0)); n.move(1.0, .3, {"torso.pitch": -5, "arms.raise": 6, "head.nod": -6, "head.turn": 0}); s.face(n, 1.05, "closed", (0, 0), "small"); n.move(1.35, .4, {"torso.pitch": 9, "arms.raise": 0, "head.nod": 15}); st.area((-1, 12, 7.5), (-.6, 5, 4), 4, 3, 420, "#fff0dc"); cu(s, -.6, 5.0, 8, (7.6, 6.6), 4.8, 4.1, 42)
def H_both(s, st, f=("sweet", "happy"), nf="deadpan"):
    base(s, st); n = s.A["noah"]; n.f = [(-1, nf, (0, 0), None)]; i = s.actor("isa", X + 1.95, -1.1, 14, face=f[0], look=(.7, .1), z=.25); e = s.actor("elena", X - 1.95, -1.1, -14, face=f[1], look=(-.7, .1), z=.25); i.key(0, {"torso.pitch": 8, "head.tilt": -8, "arms.swing": 8}); e.key(0, {"torso.pitch": 8, "head.tilt": 8, "arms.swing": 8}); s.face(e, 0, f[1], (-.7, .1), "smile"); s.face(n, 1.35, "nervous", (0, 0)); st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc"); cam(s, (X + .5, 10.4, 4.8), (X, 0, 3.9), 48, (X + .1, 9.4, 4.8), (X, 0, 3.95), 47); return i, e, n
def H_smile(s, st): i, e, n = H_both(s, st); [setattr(a, "f", [(-1, q, (0, 0), "smile" if a is e else None)]) for a, q in ((i, "smug"), (e, "tender"), (n, "blank"))]; i.key(0, {"head.turn": 0, "head.nod": 6}); e.key(0, {"head.turn": 0, "head.nod": 6}); [setattr(a, "noblink", 1) for a in (i, e, n)]; cam(s, (X, 9.8, 4.9), (X, 0, 4.0), 48, (X, 8.0, 5.0), (X, 0, 4.2), 47)
