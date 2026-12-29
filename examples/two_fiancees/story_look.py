"""Between the Lines, episode 1, scenes 1-2: every shot, pose, look and camera move. Times in seconds of the finished film."""
import os, sys, math, random
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "../../bounce"); sys.path[:0] = [H, os.path.join(H, "../pledges")]
import kit; from kit import P, slide, stride, reach; import anim
FPS = 30
# voice lines: id -> (file, start in film, first sound in file, tempo); words = [text, start, end] in the file
VO = {}; W = {}
def words(i): t, o, k = VO[i]; return [(w.rsplit(" ", 2)[0], t + (float(w.split(" ")[-2]) - o) / k, t + (float(w.split(" ")[-1]) - o) / k) for w in W[i].split("|")]
CUTS = [0, 3, 5]
NAMES = ["REF", "REF2"]
SHOTS = {n: (CUTS[i], CUTS[i + 1]) for i, n in enumerate(NAMES)}; D = CUTS[-1]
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
    def __init__(s, name): s.name = name; s.D = SHOTS[name][1] - SHOTS[name][0]; s.t0 = SHOTS[name][0]; s.S = anim.Scene(name, duration=s.D); s.A = {}; s.hooks = []; s.kind = {}
    def actor(s, n, x, y, yaw, kind=None, face="neutral", look=(0, 0), sit=None, z=0):
        a = s.S.actor(n, x=x, y=y, yaw=yaw); s.kind[n] = kind or n; a.f = [(-1, face, look, None)]; a.talk = []; a._dur = s.D; kit.alive(a, s.t0); s.A[n] = a
        if sit is not None: a.key(0, {"root.ground": 0, "root.z": sit, "legs.swing": 90})
        elif z: a.ch["root.z"].default = z
        return a
    def face(s, a, t, e, look=(0, 0), m=None): a.f = sorted([q for q in a.f if abs(q[0] - t) > 1e-6] + [(t, e, look, m)], key=lambda q: q[0])
    def face_at(s, a, t):
        q = [q for q in a.f if q[0] <= t][-1]; T = t + s.t0; m = q[3]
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
    M = st.Mesh(); M.ball(w, (-.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (0, 0, .57), .1, 8); st_o += M.build("bow", e, 0); [bl.ink(o, .016) for o in st_o]; return e
def bag(st, loc, rot=0):
    e = st.empty("bag", None, loc, (0, 0, rot)); e.scale = (.7,) * 3; M = st.Mesh(); c = st.mat("#2a2433", .6, .1); d = st.mat("#1a1622", .6, .1); g = st.mat("#c9ced8", .3, .05, metal=.8)
    M.box(c, (0, 0, .42), (1.5, .62, .84)); M.box(d, (0, .1, .62), (1.54, .5, .46)); [M.box(g, (x, .37, .44), (.14, .05, .16)) for x in (-.4, .4)]; M.box(d, (0, 0, .98), (.6, .1, .08)); [M.box(d, (x, 0, .9), (.08, .1, .18)) for x in (-.28, .28)]
    o = M.build("bag", e, .06, 3); M = st.Mesh(); M.ball(st.mat("#a06be8", .4, .05), (.62, .42, .5), .13, 10); o += M.build("charm", e, 0); [bl.ink(q, .016) for q in o]; return e
import bl
def base(s, st):
    st.classroom(); classmates(s, 9, skip=(1, 0), look=1)
    n = s.actor("noah", st.NX, 0, 0, face="nervous", look=(0, .15), sit=SITZ); pose_desk(n); n.key(0, {"arms.swing": 58, "arms.twist": 16, "head.nod": -4, "torso.pitch": -5}); lunchbox(st, (st.NX + .72, 1.85, 2.44), 10); bag(st, (st.NX - .74, 1.65, 2.44), -14)
def REF(s, st, y=-1.12, w=1.75):
    base(s, st); X = st.NX
    i = s.actor("isa", X + w, y, 14, face="smug", look=(.75, .1), z=.25); i.key(0, {"torso.pitch": 7, "larm.swing": 6, "larm.raise": 6, "rarm.swing": 6, "head.turn": 2, "head.tilt": -8, "head.nod": 3})
    e = s.actor("elena", X - w, y, -14, face="annoyed", look=(-.75, .1), z=.25); e.key(0, {"torso.pitch": 7, "larm.swing": 6, "rarm.swing": -10, "rarm.raise": 14, "head.turn": -2, "head.tilt": 8, "head.nod": 3})
    st.area((X, 7, 7.5), (X, 0, 4), 5, 3, 420, "#fff0dc")
    s.cam = Cam(K(0, (X - .3, 9.4, 4.7), (X, 0, 3.9), 46, (X, .4, 4.2), 3.2), K(s.D, (X - .2, 9.0, 4.7), (X, 0, 3.9), 45, (X, .4, 4.2), 3.2))
def REF2(s, st):
    REF(s, st)
