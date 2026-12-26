"""Between the Lines, episode 1, scenes 1-2: every shot, pose, look and camera move. Times in seconds of the finished film."""
import os, sys, math, random
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "../../bounce"); sys.path[:0] = [H, os.path.join(H, "../pledges")]
import kit; from kit import P, slide, stride, reach; import anim
FPS = 30
# voice lines: id -> (file, start in film, first sound in file, tempo); words = [text, start, end] in the file
W = dict(n1="In .08 .24|this .32 .4|school, .6 1.12|there 1.2 1.28|was 1.36 1.44|a 1.49 1.55|girl 1.6 1.84|I 1.96 2.08|couldn't 2.2 2.4|stand. 2.56 3.4|She 3.56 3.62|was 3.68 3.92|arrogant, 4 4.72|bossy, 4.8 5.36|and 5.44 5.52|treated 5.56 5.92|everything 6 6.4|like 6.48 6.56|a 6.6 6.64|competition. 6.72 7.7",
  m1="Maybe .96 1.28|next 1.36 1.68|time. 1.8 2.5", b1="Nobody .5 .68|likes .72 1.04|you. 1.12 1.72",
  n2="There .16 .24|was .32 .4|also .48 .72|a .88 .92|girl .96 1.28|I 1.44 1.52|was 1.6 1.68|slowly 1.76 2.24|falling 2.32 2.56|in 2.64 2.72|love 2.8 2.96|with. 3.12 3.6|I 4.16 4.24|just 4.32 4.48|didn't 4.52 4.72|know 4.8 4.88|they 4.96 5.04|were 5.08 5.12|the 5.2 5.28|same 5.4 5.52|person. 5.6 6.25",
  n3="And .16 .4|just .48 .72|like .8 .96|that, 1.04 1.52|I 1.76 1.84|started 1.92 2.24|talking 2.32 2.56|to 2.64 2.72|a 2.8 2.98|complete 3.17 3.36|stranger 3.44 4.08|every 4.16 4.48|day. 4.64 5.1", laugh="heh 0.05 1.7")
VO = dict(n1=(.35, .06, 1.12), m1=(7.55, .90, 1.0), b1=(9.05, .46, 1.0), n2=(10.45, .12, 1.04), laugh=(34.75, .0, 1.0), n3=(36.25, .12, 1.0))
def words(i): t, o, k = VO[i]; return [(w.rsplit(" ", 2)[0], t + (float(w.split(" ")[-2]) - o) / k, t + (float(w.split(" ")[-1]) - o) / k) for w in W[i].split("|")]
CUTS = [0, 3.3, 5.05, 7.3, 8.9, 10.3, 13.7, 17.6, 19.8, 21.5, 22.5, 25.1, 26.4, 29.6, 31.1, 32.4, 34.6, 36.1, 38.6, 41.6]
NAMES = "A_school B_mira C_exams D_smug E_deadpan F_letter G_reveal H_walk I_pull J_fall K_question L_think M_write N_light O_return P_reply Q_laugh R_table S_stranger".split()
SHOTS = {n: (CUTS[i], CUTS[i + 1]) for i, n in enumerate(NAMES)}; D = CUTS[-1]; TITLE = (15.9, 17.6)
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
# ------------------------------------------------------------------ scene 1
def A_school(s, st):
    st.school(); r = random.Random(3)
    s.cam = Cam(K(0, (20, 84, 40), (1, 10, 9), 44), K(s.D, (9.8, 33, 18.5), (8.6, 0, 14.6), 38)); i = 0
    for k in range(15):
        x = -4.6 + (k * 3.7 % 9.4); y = 15 + k * 3.1; v = 3.0 + (k % 3) * .35; a = s.actor("w%d" % k, x, y, 180 + r.uniform(-5, 5), kind=("bg", k % 10), face="happy"); slide(a, [(0, x, y), (s.D, x + .1, y - v * s.D)]); stride(a, 0, s.D, v, amp=30, arms=26, lean=2); a.key(0, {"head.turn": r.uniform(-30, 30)})
    for k, (x, y, w) in enumerate(((-9, 30, -50), (-11.4, 31.2, -110), (10.6, 26, 70), (9.6, 44, 100), (-9.8, 50, -80))): a = s.actor("g%d" % k, x + (1.6 if x < 0 else -1.6), y, w, kind=("bg", (k + 4) % 10), face="laugh"); a.key(0, {"rarm.swing": 40}); a.move(.6 + .3 * k, .3, {"rarm.swing": 95}); a.move(1.8, .3, {"rarm.swing": 30})
def B_mira(s, st):
    st.classroom(); classmates(s, 9, look=1); m = s.actor("mira", 4.3, 5.2, 14, face="smug", look=(-.4, 0)); n = s.actor("noah", st.NX, 0, -10, face="annoyed", look=(-.7, -.2), sit=SITZ); pose_desk(n); n.key(0, {"rarm.swing": 92, "rarm.twist": 28, "head.tilt": -8, "head.turn": 18}); exam(s, st, 97, (st.NX, 1.9), 4)
    m.key(0, {"root.yaw": 34, "head.turn": -14, "head.nod": 4, "arms.swing": 4}); m.move(.12, .22, {"root.yaw": 2, "head.turn": 4, "head.nod": -10, "torso.pitch": -5, "rarm.raise": 28, "rarm.swing": 150, "larm.raise": 18}); m.move(.62, .25, {"rarm.swing": 62, "rarm.twist": 46, "head.tilt": 7}); s.face(m, .55, "closed", m="smirk"); s.face(m, 1.05, "smug", (.4, .1)); m.move(1.05, .3, {"head.turn": 14, "larm.raise": 26, "larm.swing": -18})
    s.cam = Cam(K(0, (2.7, 14.4, 3.4), (4.6, 4, 3.7), 47, (4.3, 5.5, 4.4), 1.0), K(s.D, (3.0, 13.2, 3.5), (4.6, 4, 3.8), 45, (4.3, 5.5, 4.4), 1.0))
def exam(s, st, score, xy, rot=0, z=2.452):
    e = st.plane_img(st.img("exam_%s.png" % ("mira" if score == 98 else "noah"), .75), 1.12, 1.57, None, (xy[0], xy[1], z), (90, 0, rot), nx=6, bend=.012); return e
def C_exams(s, st):
    st.classroom(); x0, y0 = st.NX, 1.72; exam(s, st, 97, (x0 + .64, y0 + .02), 3); e = exam(s, st, 98, (0, 0), 0, 2.47); s.actor("noah", st.NX, -.25, 0, face="annoyed", sit=SITZ).key(0, {"larm.swing": 40, "rarm.swing": 30, "torso.pitch": -6}); classmates(s, 2, skip=(0,))
    m = s.actor("mira", x0 - 1.3, 4.45, 180, face="smug"); m.key(0, {"rarm.swing": 100, "rarm.raise": 14, "torso.pitch": 4}); m.move(.18, .16, {"rarm.swing": 47, "rarm.raise": 4, "torso.pitch": 17}, ease="in"); m.move(1.35, .35, {"rarm.swing": 34, "torso.pitch": 10})
    def f(t):
        u = max(0, min(1, (t - .1) / .24)); u = 1 - (1 - u) ** 3; e.location = (x0 - .64, y0 + 1.7 * (1 - u), 2.475 + .9 * (1 - u)); e.rotation_euler = (math.radians(90 + 25 * (1 - u)), 0, math.radians(-5 + 14 * (1 - u)))
    s.hooks.append(f); s.cam = Cam(K(0, (x0 + .15, 4.9, 7.0), (x0, 1.75, 2.45), 45, (x0, y0, 2.45), 2.2, -3), K(s.D, (x0 + .05, 4.5, 6.6), (x0, 1.72, 2.45), 43, (x0, y0, 2.45), 2.2, -1))
def D_smug(s, st):
    st.classroom(); s.st.area((6.2, 0, 7), (4.8, 4, 4), 3, 3, 170, "#ffe6c4"); m = s.actor("mira", 4.9, 4.4, 168, face="smug", look=(0, .25)); m.talk = [(a, b) for _, a, b in words("m1")]; m.key(0, {"torso.pitch": 9, "head.nod": 0, "arms.swing": -28, "arms.raise": -8, "head.tilt": -3}); m.move(.15, .3, {"head.tilt": 9, "torso.pitch": 15, "head.nod": -5}); m.move(1.05, .25, {"head.tilt": -5, "head.turn": 8})
    s.cam = Cam(K(0, (6.2, -1.2, 3.9), (4.72, 4.0, 3.9), 37, (4.95, 3.7, 4.2), .9, 2), K(s.D, (6.05, -.6, 3.85), (4.72, 4.0, 4.0), 35, (4.95, 3.7, 4.2), .9, 0))
def E_deadpan(s, st):
    st.classroom(); classmates(s, 7); n = s.actor("noah", st.NX, 0, -14, face="deadpan", look=(-.5, -.3), sit=SITZ); n.talk = [(a, b) for _, a, b in words("b1")]; pose_desk(n); n.key(0, {"arms.swing": 16, "arms.twist": 0, "head.tilt": -11, "head.nod": 2, "torso.pitch": 7}); n.move(.95, .2, {"head.turn": 24, "head.nod": 8}); s.face(n, .98, "annoyed", (.7, .2), "wavy"); exam(s, st, 97, (st.NX + .5, 1.9), 4); exam(s, st, 98, (st.NX - .7, 1.95), -6)
    s.cam = Cam(K(0, (4.7, 6.4, 3.9), (6.35, 0, 3.15), 38, (6.5, .6, 3.6), 1.0, -2), K(s.D, (4.9, 5.7, 3.8), (6.4, 0, 3.25), 36, (6.5, .6, 3.6), 1.0, 0))
def letter(s, st, a, img="note_letter.png", w=1.0, loc=(0, 1.62, .36), rot=(28, 0, 180)):
    """a sheet held in both hands; the writing faces the reader"""
    T = s.rig[a.name].joints["Torso"]; e = st.empty("letter", T, loc, rot); st.plane_img(st.img(img, .8), w, w * 1.25, e, bend=.05); m = st.mat("#f3e8cc", .85, .05); b = st.plane_img(m, w, w * 1.25, e, (0, -.012, 0), bend=.05); return e
def F_letter(s, st):
    st.classroom(); classmates(s, 7); s.st.area((3.2, 5, 5.5), (st.NX, 0, 3.3), 2.5, 2.5, 90, "#ffe2b8"); n = s.actor("noah", st.NX, 0, -8, face="soft", look=(0, .8), sit=SITZ); n.key(0, {"arms.swing": 88, "arms.twist": 24, "head.nod": 15, "torso.pitch": 3}); s.face(n, 2.0, "love", (0, .7)); n.move(1.7, .45, {"head.tilt": 8, "head.nod": 11}); n.move(2.3, .5, {"head.tilt": -4, "head.nod": 14, "torso.pitch": 5}); 
    def late():
        letter(s, st, n, loc=(0, 1.62, .50), rot=(44, 0, 180)); J = s.rig["noah"].joints["Head"]; hd = [o for o in J.children_recursive if o.type == "MESH"]
        s.hooks.append(lambda t: [setattr(o, "hide_render", t < 1.35) for o in hd])
    s.late = late; L = (st.NX + .2, 1.62, 2.92); s.cam = Cam(K(0, (st.NX + .12, .55, 4.55), L, 58, L, 3, 3), K(1.35, (st.NX + .14, .62, 4.45), L, 55, L, 3, 1), K(1.3501, (5.9, 7.4, 4.9), (6.5, .4, 3.45), 38, (6.45, .6, 3.5), .8, 2), K(s.D, (6.1, 6.6, 4.85), (6.5, .4, 3.5), 34, (6.45, .6, 3.5), .8, 0))
def G_reveal(s, st):
    st.classroom(); classmates(s, 9); n = s.actor("noah", st.NX, 0, 0, face="love", look=(0, .7), sit=SITZ); n.key(0, {"arms.swing": 88, "arms.twist": 24, "head.nod": 13, "head.tilt": 4}); s.late = lambda: letter(s, st, n, loc=(0, 1.62, .50), rot=(44, 0, 180))
    m = s.actor("mira", st.MX, 0, 6, face="neutral", look=(0, .6), sit=SITZ); m.key(0, {"larm.swing": 52, "rarm.swing": 62, "arms.twist": 20, "head.nod": 13}); m.move(.7, .4, {"head.turn": -26, "head.nod": 2}); s.face(m, .78, "soft", (.8, 0)); s.face(m, 1.5, "shy", (.9, .1)); m.move(2.0, .3, {"head.turn": 16, "head.nod": 16, "torso.pitch": 7}); s.face(m, 2.05, "shy", (-.5, .5))
    p = st.plane_img(st.img("w/059.png", .8), .9, 1.12, None, (st.MX - .3, 1.9, 2.46), (90, 0, -8)); s.cam = Cam(K(0, (5.3, 11.8, 4.5), (5.1, 0, 3.9), 46, (6.5, .6, 3.5), 1.1), K(.9, (5.0, 12.2, 4.6), (4.9, 0, 4.1), 48, (3.2, .6, 3.5), 1.2), K(s.D, (4.8, 13.4, 4.8), (4.85, 0, 4.6), 50, (3.2, .6, 3.5), 1.8))
# ------------------------------------------------------------------ scene 2
def book(st, pull=None): b = st.astro(); b.location = (st.SX, st.SY, st.SZ + .06); b.rotation_euler = (0, 0, math.radians(90)); return b
def rain(s, st):
    o, h = st.rain_lines(); s.hooks.append(lambda t: setattr(o, "location", (0, 0, -((t + 1) * 21 % h))))
def H_walk(s, st):
    st.library("rain"); rain(s, st); book(st); n = s.actor("noah", -.2, -13.6, 0, face="neutral", look=(.5, -.2)); v = 3.0; slide(n, [(0, -.2, -13.6), (s.D, .5, -13.6 + v * s.D)]); stride(n, 0, s.D, v, amp=28, arms=20, lean=1, arm_mask="l"); n.key(0, {"rarm.swing": -8, "head.turn": 22}); n.move(.7, .4, {"head.turn": -26, "head.nod": -6}); s.face(n, .75, "curious", (.6, -.3), "small"); st.area((-1.5, 2, 7), (0, -9, 4), 3, 3, 420, "#ffd9ae")
    s.cam = Cam(K(0, (-1.7, -.4, 3.4), (.4, -13, 5.2), 52, (-.1, -13, 4.5), 1.4), K(s.D, (-1.2, 1.0, 4.6), (.5, -8, 4.5), 46, (.4, -7, 4.5), 1.4))
def I_pull(s, st):
    st.library("rain"); rain(s, st); b = book(st); X = st.SX; y = st.SY; n = s.actor("noah", 2.05, y + .10, -90, face="curious", look=(0, -.2), z=0); s.st.point((X + 2.6, y + .4, 6.0), 45, "#ffd2a0", .4); s.st.area((4.2, y - 1.3, 5.7), (2.6, y, 4.4), 1, 1, 70, "#ffd9ae"); n.key(0, {"rarm.swing": 100, "rarm.twist": 36, "torso.pitch": 9}); n.move(.55, .5, {"rarm.swing": 66, "rarm.twist": 10, "torso.pitch": -2, "torso.twist": -10}); s.face(n, 1.05, "think", (.1, .5), "o"); n.move(1.1, .3, {"head.nod": 10, "head.tilt": 6})
    def f(t): u = ease(max(0, min(1, (t - .55) / .55))); b.location = (X - 1.5 * u, y - .35 * u, st.SZ + .06 - .9 * u * u); b.rotation_euler = (0, math.radians(-12 * u), math.radians(90 + 16 * u))
    s.hooks.append(f); s.cam = Cam(K(0, (X + 2.9, y + .25, 4.75), (X - 2, y, 4.55), 42, (X, y, 4.5), .9), K(.6, (X + 2.6, y + .25, 4.75), (X - 2, y, 4.5), 41, (X, y, 4.5), .9), K(s.D, (X + 2.2, y + .2, 4.75), (X - 2.4, y, 4.5), 40, (2.6, y, 4.5), .9))
def note_obj(st, img="w/000.png", w=1.05): e = st.empty("note"); st.plane_img(st.img(img, .8), w, w * 1.25, e, bend=.07); st.plane_img(st.mat("#f3e8cc", .85, .05), w, w * 1.25, e, (0, -.015, 0), bend=.07); return e
def J_fall(s, st):
    st.library("rain"); rain(s, st); n = s.actor("noah", 2.5, st.SY, -62, face="curious", look=(0, .8)); n.key(0, {"rarm.swing": 58, "rarm.twist": 25, "head.nod": 20, "larm.swing": 6}); e = note_obj(st, "w/000.png", 1.0); st.area((1, 5, 5), (2, 1, 0), 3, 3, 260, "#ffd9ae")
    def f(t): u = max(0, min(1, t / .66)); sw = math.sin(u * 9) * (1 - u) ** .8; e.location = (1.9 + .8 * sw - .3 * u, st.SY + 1.2 + 1.3 * u, 3.9 * (1 - u) ** 1.15 + .07); e.rotation_euler = (math.radians(90 + 38 * math.sin(u * 9 + 1) * (1 - u) + 22 * (1 - u)), math.radians(30 * sw), math.radians(20 + 70 * (1 - u)))
    s.hooks.append(f); s.cam = Cam(K(0, (.0, 8.4, 3.0), (1.8, .4, 2.9), 50, (1.7, 1.0, 1.6), 2.0), K(s.D, (.3, 6.6, 3.0), (1.6, 1.3, .8), 42, (1.6, 1.5, .1), 1.8))
TB = (.0, -18.95, 2.635)            # where notes lie on the reading table
def table(s, st, sunny):
    st.library("sun" if sunny else "rain"); (None if sunny else rain(s, st)); M = st.Mesh(); m = st.wood("#9a6038", 0, .3); M.box(m, (0, -18.5, 2.51), (9.4, 6.2, .24)); M.build("top", None, .03); c = st.empty("pc", None, (1.75, -18.5, 2.63), (0, 0, 14)); b = st.astro(s=1.0); b.location = (-1.75, -20.05, 2.63); b.rotation_euler = (0, math.radians(90), math.radians(-14)); st.pencils(1.2, -18.0, 2, 2.62)
    st.area((1.8, -16.4, 7), TB, 2.4, 2.4, 210 if sunny else 190, "#ffd6a4"); 
def sheet(st, img, w=1.75, rot=3): return st.plane_img(st.img(img, .8), w, w * 1.25, None, TB, (90, 0, rot), bend=.02, thick=.012)
def topcam(s, d0=5.2, d1=4.7, r0=-2, r1=0, fov=36, dy=.0): s.cam = Cam(K(0, (.12, TB[1] + d0 * .5, TB[2] + d0 * .87), (0, TB[1] + dy, TB[2]), fov, TB, 2.4, r0), K(s.D, (.04, TB[1] + d1 * .5, TB[2] + d1 * .87), (0, TB[1] + dy, TB[2]), fov, TB, 2.4, r1))
def K_question(s, st): table(s, st, False); sheet(st, "w/000.png"); topcam(s, 5.1, 4.6, -3, 0, dy=-.12)
def L_think(s, st):
    st.library("rain"); rain(s, st); n = s.actor("noah", 1.6, st.SY, -10, face="sad", look=(0, .8)); n.key(0, {"arms.swing": 50, "arms.twist": 24, "head.nod": 15}); n.move(.3, .35, {"head.nod": -8, "head.turn": 16, "head.tilt": 5}); s.face(n, .34, "think", (.5, -.6)); s.face(n, .92, "smug", (0, .5)); n.move(.9, .22, {"head.nod": 10, "head.turn": 0, "head.tilt": -7}); s.late = lambda: letter(s, st, n, "w/000.png", loc=(0, 1.62, .02), rot=(38, 0, 180)); st.area((-1, 6, 7), (1.6, -1, 4.2), 2.5, 2.5, 330, "#ffd9ae")
    s.cam = Cam(K(0, (-.4, 5.4, 4.7), (1.5, -1, 4.15), 38, (1.6, -.5, 4.5), .8, 2), K(s.D, (0, 4.6, 4.7), (1.5, -1, 4.3), 35, (1.6, -.5, 4.5), .8, 0))
def M_write(s, st):
    import json, bpy; table(s, st, False); w = 1.75; o = sheet(st, "w/000.png", w); tex = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); pens = json.load(open(os.path.join(H, "art/pens.json")))
    e = st.empty("hand"); M = st.Mesh(); sk = st.mat(st.SKIN, .55, .05, 1.2); M.box(sk, (-.36, .36, .30), (.62, .62, .55)); O = M.build("h", e, .10, 4); M = st.Mesh(); M.box(st.cloth(st.WHITE), (-.66, .66, .34), (.72, .16, .62), 45); O += M.build("h", e, .03); M = st.Mesh(); M.box(st.cloth(st.NAVY), (-1.42, 1.42, .40), (.80, 2.0, .72), 45); O += M.build("h", e, .07); M = st.Mesh(); d = (-.42, .30, .95); M.cyl(st.mat("#2a5fa8", .25, coat=.6), (d[0] * .12, d[1] * .12, d[2] * .12), d, .045, n=12); M.cyl(st.mat("#e8c070", .3, metal=.8), (0, 0, 0), (d[0] * .12, d[1] * .12, d[2] * .12), .008, .045, 12); O += M.build("pen", e, 0); [st.ink(q, .012) for q in O]
    n = len(pens) - 1; c = math.radians(3)
    def f(t):
        k = max(0, min(n, (t - .12) / 2.55 * n)); i = int(k); tex.image = bpy.data.images.load(os.path.join(H, "art/w/%03d.png" % i), check_existing=True); p = pens[max(1, i)]; q = pens[min(n, max(1, i + 1))]; u = k - i if q[1] == p[1] else ease(k - i); px, py = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u; lx, ly = w * (.5 - px / 1000), w * 1.25 * (py / 1250 - .5); jig = 0 if k >= n else 1
        up = max(0, (t - 2.72) / .4); e.location = (TB[0] + lx * math.cos(c) - ly * math.sin(c) - up * .7, TB[1] + lx * math.sin(c) + ly * math.cos(c) + .035 * jig * math.sin(t * 41) + up * .9, TB[2] + .03 + .02 * jig * abs(math.sin(t * 30)) + up * .4)
    s.hooks.append(f); topcam(s, 5.0, 4.7, 0, -2, dy=.05)
def N_light(s, st):
    """rain clears and the afternoon sun sweeps across the shelf"""
    h = st.library("sun"); book(st); o, H_ = st.rain_lines(); su = h["sun"]; L = h["lights"]; E = [l.data.energy for l in L]; C = [tuple(l.data.color) for l in L]; sky = [q.inputs[1].default_value for q in h["sky"]]; lp = [st.point((0, y, 10.7), 1, "#ffc27a", .5) for y in (-9, -1)]
    import bpy; beams = [q for q in bpy.data.materials if q.name.startswith("beam")]; bg = bpy.context.scene.world.node_tree.nodes["Background"]
    def f(t):
        u = ease(max(0, min(1, (t - .15) / 1.0))); su.data.energy = 8.5 * u; su.rotation_euler = (math.radians(66 + 6.5 * ease(min(1, t / s.D))), 0, math.radians(8 - 18 * ease(min(1, t / s.D)))); o.hide_render = u > .35; o.location = (0, 0, -(t * 40 % H_)); bg.inputs[1].default_value = .7 + .25 * u
        for l, e, c in zip(L, E, C): l.data.energy = e * (.55 + .45 * u); l.data.color = [a + (b - a) * u for a, b in zip((.45, .60, .95), c)]
        for q, k in zip(h["sky"], sky): q.inputs[1].default_value = k * (.42 + .58 * u)
        for p in lp: p.data.energy = 700 * (1 - u) + 1
        for m in beams: next(q for q in m.node_tree.nodes if q.type == "MATH" and q.operation == "MULTIPLY" and not q.inputs[1].is_linked and q.inputs[1].default_value < .5).inputs[1].default_value = .13 * u + 1e-4
    s.hooks.append(f); s.cam = Cam(K(0, (-.9, 0, 4.2), (.6, -20, 6.4), 50, (0, -14, 5), 2.8), K(s.D, (-.4, -2.5, 4.4), (.4, -20, 6.4), 47, (0, -16, 5), 2.8))
def open_book(s, st, a, loc=(0, 1.5, .02), rot=(-52, 0, 0)):
    e = st.empty("ob", s.rig[a.name].joints["Torso"], loc, rot); M = st.Mesh(); bl, pg = st.mat("#1c2654", .45, .15, 3), st.mat("#f0e4c6", .85)
    for q in (-1, 1): M.box(bl, (q * .56, -.05, 0), (1.12, .06, 1.6), -q * 9); M.box(pg, (q * .54, .03, 0), (1.04, .12, 1.48), -q * 9)
    M.build("ob", e, .015); return e
def O_return(s, st):
    st.library("sun"); n = s.actor("noah", 2.0, st.SY - .1, -24, face="curious", look=(0, .7), z=0); n.key(0, {"arms.swing": 48, "arms.twist": 20, "head.nod": 10}); n.move(.4, .16, {"head.nod": 18, "torso.pitch": 5, "arms.swing": 54}); s.face(n, .45, "happy", (0, .8), "o"); n.move(.75, .3, {"head.tilt": 6}); st.area((-1, 6, 7), (2, -1, 4), 2.5, 2.5, 240, "#ffe2b8")
    def late():
        e = open_book(s, st, n, (0, 1.72, .02), (-40, 0, 0)); p = st.empty("n", e, (0, .16, 0)); st.plane_img(st.img("note_r.png", .8), .95, 1.19, p, bend=.05); st.plane_img(st.mat("#f3e8cc", .85), .95, 1.19, p, (0, .01, 0), (0, 0, 180), bend=-.05)
        def f(t): u = ease(max(0, min(1, (t - .45) / .4))); p.location = (0, .16 + .12 * u, .10 + .62 * u); p.rotation_euler = (math.radians(-14 * u), 0, 0)
        s.hooks.append(f)
    s.late = late; s.cam = Cam(K(0, (-1.2, 6.0, 4.9), (2.0, -1, 3.9), 42, (2.2, -.4, 4.4), 1.0, -2), K(s.D, (-.6, 5.2, 4.9), (2.0, -1, 4.0), 39, (2.2, -.4, 4.4), 1.0, 0))
def P_reply(s, st): table(s, st, True); sheet(st, "note_r.png", 1.75, -3); topcam(s, 5.0, 4.6, 3, 0)
def Q_laugh(s, st):
    st.library("sun"); n = s.actor("noah", 1.6, st.SY, -10, face="soft", look=(0, .7)); n.key(0, {"arms.swing": 50, "arms.twist": 24, "head.nod": 14}); n.move(.18, .2, {"head.nod": -6, "torso.pitch": -5}); s.face(n, .22, "laugh"); s.late = lambda: letter(s, st, n, "note_r.png", loc=(0, 1.62, .02), rot=(38, 0, 180)); st.area((-1, 6, 7), (1.6, -1, 4.2), 2.5, 2.5, 230, "#ffe2b8"); s.face(n, 1.18, "love", (0, .4)); n.move(1.1, .3, {"head.nod": 8, "head.tilt": 7, "torso.pitch": 2})
    n.layer(lambda a, t: {"root.z": .05 * abs(math.sin(t * 17)) * max(0, min(1, (t - .2) * 8)) * max(0, min(1, (1.15 - t) * 5)), "head.nod": 2.5 * math.sin(t * 34) * (.2 < t < 1.1)}); s.cam = Cam(K(0, (-.2, 5.0, 4.4), (1.5, -1, 4.2), 37, (1.6, -.5, 4.5), .8, -2), K(s.D, (.1, 4.4, 4.5), (1.5, -1, 4.3), 34, (1.6, -.5, 4.5), .8, 0))
def R_table(s, st):
    st.library("sun"); import bpy; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("chair")]; n = s.actor("noah", .3, -22.0, 0, face="soft", look=(0, .8), sit=-.35); n.key(0, {"rarm.swing": 60, "rarm.twist": 24, "larm.swing": 58, "larm.twist": 14, "head.nod": 17, "torso.pitch": 8}); n.layer(lambda a, t: {"rarm.swing": 2.6 * math.sin(t * 23), "rarm.raise": 3 * math.sin(t * 5)} if t < 1.6 else {}); n.move(1.55, .35, {"head.nod": 0, "head.turn": 20, "torso.pitch": 2}); s.face(n, 1.6, "happy", (-.6, -.3), "smile")
    M = st.Mesh(); c = st.wood("#8a5130", 2); M.box(c, (.3, -22.1, .95), (1.9, 1.7, .16)); M.box(c, (.3, -22.95, 2.6), (2.0, .16, 1.2)); M.build("ch", None, .03); st.plane_img(st.img("w/059.png", .8), .95, 1.19, None, (.2, -20.35, 2.64), (90, 0, 176)); st.area((-1.5, -13, 7), (.3, -21, 3.6), 3, 3, 330, "#ffe2b8"); b = st.astro(); b.location = (-1.5, -20.3, 2.63); b.rotation_euler = (0, math.radians(90), math.radians(24))
    s.cam = Cam(K(0, (-2.3, -14.6, 4.6), (.2, -21.8, 3.7), 40, (.3, -21.4, 3.9), 1.1), K(s.D, (-1.2, -12.4, 5.6), (.1, -21.8, 4.6), 46, (.3, -21.4, 3.9), 1.1))
def S_stranger(s, st):
    st.library("sun"); b = book(st); X, y = st.SX, st.SY; n = s.actor("noah", 2.0, y + 2.05, -90, face="happy", look=(-.3, 0)); n.key(0, {"rarm.swing": 88, "rarm.raise": 2}); n.move(.62, .3, {"rarm.swing": 20}); n.key(.95, {"root.yaw": -90, "root.y": y + 2.05}); n.move(.95, .25, {"root.yaw": 0}); n.move(1.0, 1.1, {"root.y": y + 7.4}, ease="linear"); stride(n, 1.05, 2.1, 5.0, amp=32, arms=24)
    def f(t): u = 1 - (1 - max(0, min(1, t / .6))) ** 2; b.location = (X - 1.25 * (1 - u), y + .38, st.SZ + .06 + .06 * (1 - u)); b.rotation_euler = (0, 0, math.radians(90 - 6 * (1 - u)))
    m = s.actor("mira", 9.0, y - 3.6, 60, face="neutral", look=(.5, 0)); m.key(0, {"larm.swing": 10}); m.key(1.05, {"root.y": y - 3.6, "root.yaw": 30}); m.move(1.05, .6, {"root.y": y - .42, "root.yaw": 86}); s.face(m, 1.6, "curious", (-.2, 0), "small"); s.face(m, 2.15, "shy", (-.2, .3)); m.move(2.1, .25, {"head.nod": 8, "head.tilt": 7, "rarm.swing": 95, "rarm.twist": 20}); st.area((6.9, y + 1, 7.4), (9, y - .4, 4.4), 2, 2, 260, "#ffe2b8"); st.point((6.6, y - .1, 4.9), 26, "#ffdca8", .3); st.area((-1.5, y + 2, 7), (X, y, 4.2), 2.5, 2.5, 200, "#ffe2b8")
    s.hooks.append(f); s.cam = Cam(K(0, (-1.0, y + .5, 4.6), (X, y + .1, 4.55), 42, (X, y, 4.5), .9), K(1.25, (-.4, y + .1, 4.6), (X, y - .1, 4.55), 38, (X, y, 4.5), .9), K(2.0, (.1, y + .0, 4.6), (X, y - .2, 4.55), 33, (8.6, y - .4, 4.5), .9), K(s.D, (.5, y - .05, 4.6), (X, y - .25, 4.55), 31, (8.6, y - .4, 4.5), .9))
