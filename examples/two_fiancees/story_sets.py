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
    M = st.Mesh(); M.ball(w, (-.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (.17, 0, .58), .17, 10, (1.2, .6, .55)); M.ball(w, (0, 0, .57), .1, 8); st_o += M.build("bow", e, 0); [__import__("bl").ink(o, .016) for o in st_o]; return e
def bag(st, loc, rot=0):
    e = st.empty("bag", None, loc, (0, 0, rot)); e.scale = (.7,) * 3; M = st.Mesh(); c = st.mat("#2a2433", .6, .1); d = st.mat("#1a1622", .6, .1); g = st.mat("#c9ced8", .3, .05, metal=.8)
    M.box(c, (0, 0, .42), (1.5, .62, .84)); M.box(d, (0, .1, .62), (1.54, .5, .46)); [M.box(g, (x, .37, .44), (.14, .05, .16)) for x in (-.4, .4)]; M.box(d, (0, 0, .98), (.6, .1, .08)); [M.box(d, (x, 0, .9), (.08, .1, .18)) for x in (-.28, .28)]
    o = M.build("bag", e, .06, 3); M = st.Mesh(); M.ball(st.mat("#a06be8", .4, .05), (.62, .42, .5), .13, 10); o += M.build("charm", e, 0); [__import__("bl").ink(q, .016) for q in o]; return e

NAMES = "s_night s_dusk s_mans s_dine s_vault s_pal s_ball s_hotel s_fort s_vdin s_gal s_roof s_cab s_elena".split(); SHOTS = {n: (0, 1) for n in NAMES}
def mk(fn, args, cam, who=()):
    def g(s, st):
        getattr(st, fn)(*args)
        for n, k, x, y, yaw, sit in who: s.actor(n, x, y, yaw, kind=k, sit=sit)
        s.cam = Cam(K(0, *cam), K(1, *cam))
    return g
s_night = mk("street", ("night", [((10, -12, 0), 0)]), ((1.5, 15, 4.5), (-.4, 0, 4), 50), [("noah", None, 0, 0, 0, None)]); s_dusk = mk("street", ("dusk",), ((1.5, 15, 4.5), (-.4, 0, 4), 50), [("noah", None, 0, 0, 0, None)])
s_mans = mk("mansion", (), ((3, 62, 7), (0, 0, 14), 40), [("noah", None, 0, 48, 180, None)]); s_dine = mk("dining", (), ((3, 5, 5.6), (0, -9, 4), 46), [("v", ("x", "vincent"), 0, -9.6, 0, -.45), ("g1", ("x", "guard"), 5, -11, 0, None), ("g2", ("x", "guard2"), -5, -11, 0, None)])
s_vault = mk("vault", (), ((0, 15, 5), (0, 0, 4), 48), [("noah", None, 0, 1, 0, None)]); s_pal = mk("palace", (), ((4, 62, 9), (0, 0, 10), 40)); s_ball = mk("ballroom", (), ((0, 16, 5), (0, -4, 5.5), 50), [("isa", None, 0, 2, 0, None), ("a", ("x", "gent"), 4, -3, 30, None), ("b", ("x", "lady"), 6.6, -3, -20, None), ("c", ("x", "gent2"), -4, -3, 10, None), ("d", ("x", "lady2"), -6.5, -4, 30, None)])
s_hotel = mk("hotel", (), ((8, 46, 4), (0, 0, 17), 52)); s_fort = mk("fortress", (), ((5, 44, 5), (0, 0, 13), 50), [("g%d" % i, ("x", "guard"), x, 14, 0, None) for i, x in enumerate((-4, 4))]); s_vdin = mk("volkov_dinner", (), ((0, 15, 6), (0, 0, 4), 50), [("elena", None, 0, 0, 0, -.45), ("a", ("x", "volkov"), 4.4, 0, 0, -.45), ("b", ("x", "gent3"), -4.4, 0, 0, -.45)])
s_gal = mk("gallery", (), ((0, 14, 6), (0, -4, 6.6), 45)); s_roof = mk("rooftop", (), ((3, 7, 5), (0, -7, 4), 50), [("elena", None, 1.6, -6.7, 0, .06), ("noah", None, -1.6, -6.7, 0, .06)]); s_cab = mk("cabin", (), ((-.2, 9, 5), (.4, 0, 4), 46), [("noah", None, 1.7, .1, 0, .0), ("g", ("x", "guard"), -1.7, .1, 0, .0)]); s_elena = mk("elena_room", (), ((0, 13, 5.4), (0, 0, 4.6), 46), [("elena", None, 0, 0, 0, None)])
