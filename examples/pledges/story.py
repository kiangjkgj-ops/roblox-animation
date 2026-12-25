"""Pledges Have to Win Christmas: staging. SEGMENTS + build() for bounce/run.py. Times come from timings.json:
A(id) / Z(id) = start / end of a line, Wd(id, word) = when a word starts (film seconds)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *  # noqa
TM = json.load(open(os.path.join(HERE, "timings.json"))); END = TM["duration"]
A_ = lambda i, d=0.0: TM["lines"][i][0] + d
Z = lambda i, d=0.0: TM["lines"][i][1] + d
Wd = lambda i, w, d=0.0: next(q[1] for q in TM["words"] if q[4] == i and q[0].lower().strip(".,!?") == w.lower()) + d
frames_of = lambda a, b: (int(round(a * FPS)), int(round(b * FPS)))
SEGMENTS = []
SNOW = dict(n=1100, box=[46, 46, 30], size=.07, wind=[.9, .3, -3.2]); SNOWF = dict(n=2400, box=[90, 90, 50], size=.13, wind=[2.0, .5, -5])
IN = "xm_house"; HATS = ["pl_noah_hat", "pl_kai_hat", "pl_milo_hat", "pl_remy_hat"]; BRO = ["pl_bro_%d" % i for i in range(1, 6)]; TOWN = ["xm_scit_%d" % i for i in range(1, 6)]


def seg(name, t0, t1, set_name, look="xm_night", **kw):
    def dec(fn):
        SEGMENTS.append((name, t0, t1, set_name, lambda: fn(Film(name, t0, t1, set_name, look, **kw)))); return fn
    return dec


def say(F, a, i): a.talk.append((F.t(A_(i)), F.t(Z(i))))
def sit(a, t=0, fwd=86, arms=None):
    a.key(t, {"legs.swing": fwd})
    if arms is not None: a.key(t, {"arms.swing": arms})
def nudge(a, t, amt=5, d=.16): P(a, t, d, head_nod=amt); P(a, t + d, d * 1.4, head_nod=0)
def laugh(a, t0, t1, k=1.0):
    @a.layer
    def _(ac, t): return {"torso.pitch": -3 * k * abs(math.sin((t - t0) * 11)), "head.nod": -5 * k * abs(math.sin((t - t0) * 11))} if t0 < t < t1 else {}
def bounce(a, t0, t1, h=.7, f=2.4, ph=0.0):
    """happy jumping with thrown arms"""
    @a.layer
    def _(ac, t):
        if not t0 <= t <= t1: return {}
        s = abs(math.sin(math.pi * f * (t - t0) + ph)); return {"root.z": h * s, "legs.swing": -14 * s, "arms.swing": 18 * math.sin(math.pi * 2 * f * (t - t0) + ph)}
def shake(S, t0, amp=.25, dur=.35):
    for c in [c for _, c in S.cuts]:
        @c.layer
        def _(t):
            u = t - t0
            if not 0 <= u < dur: return {}
            k = amp * (1 - u / dur) ** 1.5; i = int(t * FPS); return dict(tx=k * math.sin(i * 7.7), tz=k * math.cos(i * 5.3), roll=k * 5 * math.sin(i * 3.9))


# ================================================================== 1. Christmas Eve
k1 = 1.85
@seg("aerial", 0, k1, "pledge_town", look="xm_evening", snow=SNOWF, stars=True)
def _(F):
    S, D = F.S, F.D
    F.crowd(TOWN, [(x, y, r) for x, y, r in ((-9, 3, 120), (-6, 5, 200), (8, 4, 60), (11, 1, -40), (4, 8, 180), (-14, -4, 90), (15, -6, -90), (-3, 11, 180), (18, 8, 160), (-19, 9, 200))], "stand", "joy", jit=.8)
    F.crowd(TOWN, [(-1, 4, 180), (2.5, 3, 180), (-12, 9, 180), (12, 9, 170)], "cheer", "joy", scale=.68)
    shot(S, 0, D, ((34, 70, 58), (0, -60, 4), 58), ((10, 40, 21), (0, -50, 13), 54), ease="out", roll=(-5, 0)); F.sfx(0, "xm_bells", .42); F.sfx(0, "whoosh", .35)


@seg("kids", k1, A_("n1b", -.12), "pledge_street", look="xm_evening", snow=SNOW)
def _(F):
    S, D = F.S, F.D
    F.item_fn("snowman_body", lambda t: (0, 0, 0, 0, 0, 0), scale=.8)
    a = F.actor("kidA", 2.4, .3, 88, "joy", scale=.68, avatar="xm_scit_1"); b = F.actor("kidB", -2.3, .3, -88, "grin", scale=.66, avatar="xm_scit_4")
    def head(t): u = min(1, max(0, (t - .12) / .45)); u = u * u * (3 - 2 * u); return (1.35 * (1 - u), .1, 3.35 + .55 * u + .25 * math.sin(math.pi * u), 0, 0, 0)
    F.item_fn("snowman_head", head, scale=.8); P(a, 0, .02, arms_swing=128); P(a, .12, .4, arms_swing=142); J.hop(a, .75, scene=S); P(a, .7, .2, arms_swing=165)
    P(b, 0, .02, arms_swing=70); [P(b, .1 + j * .14, .1, arms_swing=(86, 66)[j % 2]) for j in range(4)]; P(b, .75, .2, arms_swing=160); J.hop(b, .85, scene=S)
    for i, (x, y, w) in enumerate(((3.7, -4.2, -14), (-3.7, -4.2, 14))): q = F.actor("par%d" % i, x, y, w, "joy", avatar=TOWN[1 + 2 * i]); laugh(q, .1, D); P(q, .5, .25, arms_swing=78); [P(q, .8 + j * .2, .09, arms_raise=-22 * (j % 2)) for j in range(3)]
    shot(S, 0, D, ((-2.6, 15.5, 3.6), (0, -.6, 3.1), 54), ((-1.0, 13.8, 3.6), (0, -.6, 3.2), 54)); F.sfx(.2, "xm_cheer", .10, 1.3); F.sfx(.55, "step_grass", .6)


k2 = Wd("n1b", "more", -.05)
@seg("hill", A_("n1b", -.12), k2, "pledge_town", look="xm_evening", snow=SNOWF, stars=True)
def _(F):
    shot(F.S, 0, F.D, ((13, 6, 6), (4, -60, 14), 50), ((3, -84, 24), (0, -190, 38), 44), ease="smooth", roll=(3, 0)); F.sfx(0, "xm_wind", .16, F.D)


@seg("brothers", k2, A_("n1c", -.1), "pledge_house", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; m = D * .52
    for i, x in enumerate((-8.8, -4.5, 4.5, 8.8)): a = F.actor("b%d" % i, x, -2.4, -x * 1.5, ("smug", "angry", "sus", "smug")[i], avatar=BRO[i], z=11.75); P(a, 0, .02, arms_swing=52, arms_raise=-24); nudge(a, m + .3 + i * .1, -7)
    c = F.actor("pl_chet", 0, -2.4, 0, "smug", z=11.75); P(c, 0, .02, larm_swing=6, larm_raise=24, rarm_swing=6, rarm_raise=24)
    shot(S, 0, m, ((-16.2, 27.5, 2.8), (-12.7, 7, 4.3), 42), ((-15.2, 25.6, 3.0), (-12.8, 7, 4.2), 40)); shot(S, m, D, ((2.6, 13.8, 17.4), (0, -3, 15.3), 52), ((1.0, 10.6, 17.0), (0, -3, 15.4), 48))
    F.light((2, 5, 16), "#ffd2a0", 700, 1); F.sfx(m, "whoosh", .25)


# ================================================================== 2. The final task
def basement(F, chet=True, bros=True, pledges=True, hats=False, cy=3.4):
    d = {}
    if chet: c = d["chet"] = F.actor("pl_chet", 0, -6.05, 0, "smug", z=1.85); sit(c, arms=80)
    if bros:
        for i, (x, y, w) in enumerate(((5.6, -5.6, -14), (-5.6, -5.6, 14), (9.4, -4.2, -30), (-9.4, -4.2, 30))): b = d["b%d" % i] = F.actor("b%d" % i, x, y, w, ("sus", "angry", "smug", "sus")[i], avatar=BRO[i], z=.4 if abs(x) < 6.5 else 0); P(b, 0, .02, arms_swing=50, arms_raise=-22)
    if pledges:
        for n, x, y in (("noah", 0, cy), ("kai", 4.7, cy + .5), ("milo", -4.7, cy + .4), ("remy", 9.0, cy + 1.4)): d[n] = F.actor(n, x, y, 180, "neutral")
    F.light((0, -1.2, 8.8), "#ffdcb0", 420, .8); return d


m1 = Wd("n1c", "tonight", -.08)
@seg("noah_intro", A_("n1c", -.1), A_("c1", -.12), "pledge_base", look=IN)
def _(F):
    S, D = F.S, F.D; m = F.t(m1); d = basement(F); N = d["noah"]; N.face(0, "worried")
    P(N, .5, .3, head_turn=24); P(N, 1.0, .3, head_turn=-20); P(N, 1.45, .25, head_turn=0, head_nod=4); N.face(1.2, "neutral")
    for n in ("kai", "milo", "remy"): P(d[n], 0, .02, head_nod=6)
    shot(S, 0, m, ((-2.2, -3.6, 4.6), (0, 3.4, 4.4), 44), ((-.5, -2.6, 4.6), (0, 3.4, 4.5), 40)); shot(S, m, D, ((6.4, 8.8, 8.6), (0, -3, 3.4), 70), ((2.2, 9.0, 7.6), (0, -4, 4.0), 68), ease="smooth", roll=(-3, 0)); F.sfx(m, "door_close", .4)


m2 = Wd("c1", "opportunity", -.35)
@seg("speech", A_("c1", -.12), A_("c2", -.2), "pledge_base", look=IN)
def _(F):
    S, D = F.S, F.D; m = F.t(m2); d = basement(F); c = d["chet"]; say(F, c, "c1")
    P(c, .2, .35, head_nod=-6); P(c, .9, .4, torso_pitch=7, head_nod=-6, rarm_swing=104, rarm_raise=14); P(c, 1.5, .3, rarm_swing=92, rarm_raise=30); P(c, m, .3, rarm_swing=80, rarm_raise=0, torso_pitch=0)
    for i, n in enumerate(("noah", "kai", "milo", "remy")): d[n].face(m, ("joy", "grin", "joy", "smile")[i]); P(d[n], m + .1 + i * .06, .22, head_nod=-8); J.hop(d[n], m + .25 + .13 * i, scene=S)
    P(d["kai"], m + .2, .2, arms_swing=86); P(d["milo"], m + .4, .22, arms_swing=158); P(d["milo"], m + 1.0, .25, arms_swing=0)
    shot(S, 0, m, ((2.8, 1.6, 3.6), (0, -5.6, 4.9), 56), ((1.1, .2, 4.0), (0, -5.8, 5.0), 48)); shot(S, m, D, ((-8.4, -4.6, 5.6), (.6, 3.8, 3.7), 60), ((-7.2, -5.0, 5.2), (.4, 3.8, 3.8), 60)); [d[b].show(m, False) for b in ("b1", "b3")]


@seg("task", A_("c2", -.2), A_("h1", -.22), "pledge_base", look=IN)
def _(F):
    S, D = F.S, F.D; m = F.t(A_("c3", -.12)); d = basement(F, pledges=False); c = d["chet"]; say(F, c, "c2"); say(F, c, "c3")
    P(c, .15, .3, head_tilt=8); P(c, m - .1, .3, head_tilt=0, torso_pitch=14, head_nod=-12); c.face(m, "evil")
    P(c, m + .2, .3, rarm_swing=112, rarm_raise=-6); [P(c, m + .5 + .3 * j, .15, rarm_swing=(96, 114)[j % 2]) for j in range(3)]
    shot(S, 0, m, ((-2.4, 1.0, 4.6), (0, -5.8, 5.1), 40), ((-1.8, .2, 4.7), (0, -5.8, 5.1), 38)); shot(S, m, D, ((.8, -.8, 2.9), (0, -5.3, 5.3), 44), ((.2, -2.3, 3.7), (0, -5.3, 5.4), 38), roll=(4, 0), ease="smooth"); F.sfx(m, "xm_boom", .28)


@seg("decorations", A_("h1", -.22), A_("c4", -.18), "pledge_base", look=IN)
def _(F):
    S, D = F.S, F.D; d = basement(F, chet=False, bros=False); N = d["noah"]; say(F, N, "h1"); N.face(0, "worried")
    P(N, .1, .3, larm_swing=62, larm_raise=16, head_tilt=9); P(N, 1.2, .3, larm_swing=8, larm_raise=4)
    P(d["kai"], .1, .3, head_turn=-34); P(d["milo"], .2, .3, head_turn=36); d["kai"].face(.2, "sus"); d["milo"].face(.3, "shock")
    shot(S, 0, D, ((1.0, -6.0, 4.8), (0, 3.4, 4.0), 48), ((.5, -5.0, 4.7), (0, 3.4, 4.1), 46))


q1, q2 = Z("c4", .12), Z("c4", .85)
@seg("stutter", A_("c4", -.18), A_("n2", -.12), "pledge_base", look=IN)
def _(F):
    S, D = F.S, F.D; a, b = F.t(q1), F.t(q2); d = basement(F); c, N = d["chet"], d["noah"]; say(F, c, "c4"); c.noblink = True; c.face(0, "neutral"); N.face(0, "terror")
    P(c, 0, .02, torso_pitch=10, head_nod=-8, head_tilt=0); P(c, .3, 1.2, head_tilt=7)
    for i in range(4): P(d["b%d" % i], a + .10 + .07 * i, .16, head_turn=(-10, 10, 14, -14)[i], head_nod=-4); d["b%d" % i].face(0, "neutral")
    N.face(b, "worried"); P(N, b + .35, .12, head_turn=9); P(N, b + .8, .12, head_turn=-8); P(N, b + .5, .5, arms_raise=-3, head_nod=5)
    shot(S, 0, a, ((0, -1.6, 4.9), (0, -5.6, 5.3), 40), ((0, -2.6, 5.0), (0, -5.6, 5.4), 38)); shot(S, a, b, ((0, 8.8, 6.4), (0, -5, 4.0), 66), ((0, 8.7, 6.4), (0, -5, 4.0), 66)); shot(S, b, D, ((0, -4.0, 4.7), (0, 3.4, 4.5), 38), ((0, -.7, 4.6), (0, 3.4, 4.55), 34), ease="in")
    F.sfx(a + .05, "ui_drop", .25); F.sfx(b + .55, "stomach_growl", .30, .7)


# ================================================================== 3. The preparation
p1, p2 = Wd("n2", "criminal", .25), Wd("n2", "point", -.1)
def sack(F, a, part="Right Arm", t=(-1, 1e9)): F.item("sack", a, part, ((.5 if part[0] == "R" else -.5), .1, -1.45), t=t)


@seg("hats", A_("n2", -.12), p1, "pledge_house", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; h = .62; a = F.actor("noah", 0, 12, 0, "worried"); b = F.actor("noah2", 0, 12, 0, "angry", avatar="pl_noah_hat"); a.show(h, False); b.show(0, False); b.show(h, True)
    for q in (a, b): P(q, .15, .25, arms_swing=158, arms_raise=8); P(q, h - .06, .08, arms_swing=176, head_nod=10); P(q, h + .15, .16, arms_swing=4, arms_raise=2, head_nod=-3)
    shot(S, 0, D, ((1.4, 18.6, 3.4), (0, 12, 5.0), 48), ((.3, 17.2, 4.0), (0, 12, 4.9), 44), roll=(-5, 0)); F.light((3, 17, 8), "#ffd9b0", 380, .8); F.sfx(h - .02, "xm_boom", .3); F.sfx(h - .05, "cloth", .6)


@seg("walk", p1, p2, "pledge_house", snow=SNOW, stars=True, look="xm_night")
def _(F):
    S, D = F.S, F.D; v = 3.4
    for i, (x, y) in enumerate(((0.0, 9.0), (4.1, 7.6), (-4.1, 7.4), (8.0, 6.0))):
        a = F.actor("p%d" % i, x, y, 0, ("angry", "sus", "neutral", "smug")[i], avatar=HATS[i]); slide(a, [(0, x, y, 0), (D, x, y + v * D, 0)]); stride(a, 0, D, v, amp=30, arms=16, lean=2); sack(F, a, "Right Arm" if i % 2 else "Left Arm")
        if i == 3: P(a, D * .45, .2, torso_pitch=24, head_nod=-10); P(a, D * .45 + .25, .3, torso_pitch=0, head_nod=0); a.face(D * .45, "shock"); a.face(D * .45 + .6, "smug")
    shot(S, 0, D, ((-.6, 28.5, 1.6), (1.7, 9, 4.9), 60), ((2.4, 36.5, 2.0), (1.8, 9 + v * D, 4.5), 57), roll=(-3, 3)); F.light((0, 26, 9), "#ffd2a0", 900, 1.2); F.sfx(0, "whoosh", .3)


@seg("load", p2, A_("k1", -.12), "pledge_house", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; T_ = (.10, .55, 1.0, 1.5); hit = lambda t: next((.16 * math.sin((t - q - .5) * 40) * math.exp(-(t - q - .5) * 9) for q in reversed(T_) if t > q + .5), 0)
    F.item_fn("van", lambda t: (0, 19, abs(hit(t)), 0, 5 * hit(t), 0))                       # nose to the camera: sacks go in through both cab windows
    A = [F.actor("p%d" % i, x, 21.9, w, "angry", avatar=HATS[i]) for i, x, w in ((1, 7.4, 72), (2, -7.4, -72))]
    for k, t in enumerate(T_):
        a = A[k % 2]; x0 = (6.0, -6.0)[k % 2]; P(a, max(0, t - .1), .08, arms_swing=30); P(a, t, .14, arms_swing=-10); P(a, t + .14, .14, arms_swing=128, torso_pitch=8); P(a, t + .5, .3, arms_swing=0, torso_pitch=0)
        def fly(q, x0=x0, t=t): u = min(1, max(0, (q - t - .2) / .36)); return (x0 * (1 - .55 * u), 21.6, 4.6 + 2.0 * u + 1.6 * math.sin(math.pi * u), 0, 260 * u, 0)
        F.item_fn("sack", fly, t=(t - .1, t + .58), scale=.8); F.sfx(t + .55, "hit_soft", .45); F.sfx(t + .1, "whoosh", .25)
    [a.face(1.9, "smug") for a in A]; n = F.actor("noah", 0, 30.0, 0, "worried", avatar="pl_noah_hat"); r = F.actor("p3", -2.3, 19.45, 0, "neutral", avatar=HATS[3], z=2.55); sit(r)
    for q in (T_[1], T_[3]): P(r, q + .52, .07, head_tilt=24); P(r, q + .62, .25, head_tilt=0); r.face(q + .52, "pain"); r.face(q + .95, "neutral")      # Brandon catches the sacks with his face
    P(n, .55, .2, head_turn=-30, head_nod=-6); P(n, 1.1, .25, head_turn=26); P(n, 1.6, .25, head_turn=0, head_nod=8); n.face(1.6, "sus")
    shot(S, 0, D, ((2.4, 50.5, 13.5), (0, 23, 4.8), 60), ((.6, 48.0, 12.5), (0, 23, 5.0), 59)); F.light((2, 37, 9), "#ffd2a0", 1300, 1.2)


def cab(F, x, y, yaw=0, vel=0.0, who=(0, 1), z=0.0, faces=("neutral", "neutral")):
    """Van with driver (Noah, screen-right seen from the front) and passenger, moving along its own +y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); fw = (-s, c); pos = vel if callable(vel) else (lambda t: vel * t)
    F.item_fn("van", lambda t: (x + fw[0] * pos(t), y + fw[1] * pos(t), z + .05 * math.sin(t * 31), 0, .5 * math.sin(t * 23), yaw)); R = []
    for i, dx in zip(who, (1.95, -1.95)):
        a = F.actor("p%d" % i, 0, 0, yaw, faces[len(R)], avatar=HATS[i], z=z + 2.55); sit(a); n = int(F.D * FPS) + 2
        slide(a, [(k / FPS, x + c * dx - s * .45 + fw[0] * pos(k / FPS), y + s * dx + c * .45 + fw[1] * pos(k / FPS), yaw) for k in range(n)]); R.append(a)
    P(R[0], 0, .02, arms_swing=72, arms_raise=-10); return R


@seg("driver", A_("k1", -.12), Z("h2", .22), "pledge_street", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; N, K_ = cab(F, 0, 3.4, 0); say(F, K_, "k1"); say(F, N, "h2"); m = F.t(A_("h2", -.1)); K_.face(0, "sus")
    P(K_, .05, .25, head_turn=-46); P(N, m, .2, head_turn=0, head_nod=-6); N.face(m, "smile"); K_.face(m + .75, "shock"); P(K_, m + .85, .15, head_turn=0); P(K_, m + .95, .2, arms_swing=78)
    shot(S, 0, m, ((-1.6, 17.6, 7.2), (0, 3.8, 6.1), 42), ((-1.0, 17.0, 7.2), (0, 3.8, 6.1), 41)); shot(S, m, D, ((2.9, 13.2, 6.9), (1.7, 3.8, 6.2), 36), ((2.3, 12.4, 6.8), (1.5, 3.8, 6.3), 34)); F.light((0, 10.5, 7), "#ffe2ba", 300, .8)


@seg("crash", Z("h2", .22), Z("h2", 2.45), "pledge_street", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; h = .78                                          # the van comes down the road along -x -> hits the snowman at x 0
    pos = lambda t: 34 * t if t < h else 34 * h + 5.2 * (1 - math.exp(-(t - h) * 5))
    x0 = 34 * h + 8.4; R = cab(F, x0, 3.4, 90, pos, faces=("joy", "shock")); [r.face(h, "scream") for r in R]
    for r in R: P(r, h, .08, torso_pitch=20, head_nod=14); P(r, h + .15, .3, torso_pitch=-4, head_nod=0); r.face(h + .9, "blank")
    F.item_fn("snowman", lambda t: (0, 3.4, 0, 0, 0, -30), t=(-1, h), scale=.95)
    xh = lambda t: x0 - pos(t) - 6.1
    def hd(t): u = min(1, (t - h) / .62); return (xh(t) * min(1, u * 1.3) , 3.4 + .7 * u, 4.6 + 5.4 * math.sin(math.pi * u) + .45 * u, 0, 700 * u if u < 1 else 700, -90 + 20 * u)
    F.item_fn("snowman_head", hd, t=(h, 99), scale=.95)
    F.f["puffs"] += [dict(t=h, pos=[0, 3.4, 2.2], n=26, size=2.3, spread=7, life=1.3, color="#f4f7ff", alpha=.75), dict(t=h + .05, pos=[-1, 3.4, 1.2], n=18, size=1.6, spread=9, life=1.0, color="#ffffff", alpha=.8)]; F.f["bursts"].append(dict(t=h, pos=[0, 3.4, 2.6], color="#f2f6ff", n=110, speed=24, life=1.1, size=.42, grav=16, glow=1.2))
    shot(S, 0, h + .30, ((-9.5, 8.2, 2.2), (2.5, 3.0, 3.5), 58), ((-8.5, 8.8, 2.3), (1.2, 3.2, 3.7), 56)); shot(S, h + .30, D, ((-13.5, 7.6, 7.0), (1.4, 3.4, 5.4), 52), ((-12.2, 6.2, 7.0), (1.4, 3.4, 5.7), 47))
    shake(S, h, .5, .5); F.light((-6, 6, 7), "#ffe2ba", 500, 1); F.sfx(0, "bus_pass", .5, h); F.sfx(h, "metal_heavy", 1.0); F.sfx(h, "xm_boom", .6); F.sfx(h + .05, "bodyfall", .8); F.sfx(h + .62, "plate", .5); F.sfx(h + 1.0, "metal", .4)


# ================================================================== 4. The heist
h0 = Z("h2", 2.45); h1, h2, h3, h4 = h0 + 2.5, h0 + 4.4, h0 + 6.4, A_("c5", -.15)
@seg("tree", h0, h1, "pledge_street", snow=SNOW, stars=True, stage=dict(tiny=True))
def _(F):
    S, D = F.S, F.D; p = 1.72; N = F.actor("noah", 0, -1.9, 180, "angry", avatar="pl_noah_hat")
    tug = lambda t: .32 * abs(math.sin(t * 7.2)) if t < p else 0
    F.item_fn("tree", lambda t: (0, -15.4 + tug(t), 3.0, -90, 0, 0), t=(-1, p), scale=1.0)
    F.item_fn("tree", lambda t: (0, -15.4 + 46 * (t - p), 3.0 + 9 * (t - p), -90 + 16 * (t - p), 0, 200 * (t - p)), t=(p, 99), scale=1.0); F.item_fn("tree_frame", lambda t: (0, -10.8 + 46 * (t - p), 3.2 + 9 * (t - p), 0, 0, 260 * (t - p)), t=(p, 99))
    P(N, 0, .02, arms_swing=74, arms_raise=-14, torso_pitch=-8)
    @N.layer
    def pull(a, t): k = abs(math.sin(t * 7.2)) if t < p else 0; return {"torso.pitch": -15 * k, "head.nod": 7 * k, "legs.swing": 11 * k, "root.y": .30 * k}
    N.face(p - .02, "scream"); P(N, p, .10, torso_pitch=-82, arms_swing=150, head_nod=-10)
    N.key(p, {"root.y": -1.9}); N.key(p + .22, {"root.y": 1.4}, "out")
    F.f["puffs"].append(dict(t=p, pos=[0, -10, 3], n=26, size=2.4, spread=8, life=1.0, color="#d9c9c0", alpha=.7))
    shot(S, 0, D, ((12.6, 6.8, 4.4), (0, -5.4, 3.7), 62), ((11.6, 9.0, 4.0), (0, -2.2, 3.2), 62), ease="in"); F.light((4, -4, 8), "#ffe0b0", 700, 1)
    for t in (.2, .64, 1.08, 1.5): F.sfx(t, "creak", .30, .4)
    F.sfx(p, "ui_pop", .9); F.sfx(p, "xm_boom", .5); F.sfx(p + .1, "whoosh", .8); F.sfx(p + .25, "bodyfall", .8); shake(S, p, .35)


@seg("granny", h1, h2, "pledge_street", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; v = 13.0; K_ = F.actor("pl_kai_hat", 6, 3.4, 90, "terror"); G = F.actor("grandma", 11.0, 6.4, 90, "furious")
    g_ = lambda t: 11.0 - (v + .4) * t
    slide(K_, [(0, 6, 3.4, 90), (D, 6 - v * D, 3.4, 90)]); slide(G, [(0, g_(0), 6.4, 90), (D, g_(D), 6.4, 90)]); stride(K_, 0, D, v, amp=46, arms=0, lean=10); stride(G, 0, D, v + 1, amp=46, arms=0, lean=14)
    P(K_, 0, .02, arms_swing=88, arms_raise=-12); F.item("present0", K_, "Torso", (0, 1.65, -.1), scale=1.15); [P(K_, .3 + j * .55, .2, head_turn=(50, 0)[j % 2]) for j in range(3)]
    F.item("rolling_pin", G, "Right Arm", (.5, .12, -1.35), rot=(-90, 0, 0), scale=1.2); P(G, 0, .02, larm_swing=40, rarm_swing=150); G.talk = [(0, D)]
    @G.layer
    def beat(a, t): return {"rarm.swing": 34 * math.sin(t * 17)}
    c = shot(S, 0, D, ((-9.0, 6.4, 3.4), (6.6, 4.6, 3.5), 56), ((-8.4 - v * D, 6.0, 3.0), (6.6 - v * D, 4.6, 3.6), 56)); F.sfx(0, "whoosh", .4); F.sfx(.25, "xm_shout", .3)
    F.light((-3, 4, 5), "#ffe0b0", 500, 1, on=K_)


@seg("cookies", h2, h3, "pledge_den", look=IN, stage=dict(kind="home"))
def _(F):
    S, D = F.S, F.D; M_ = F.actor("pl_milo_hat", -4.4, 1.6, -60, "sus"); g = .92; v = 5.2
    slide(M_, [(0, -4.6, 1.9, -78), (.72, -1.0, 1.0, -78), (g, -1.0, 1.0, -84), (g + .20, -1.0, 1.0, 10), (g + .50, -1.0, 1.0, 10), (g + .62, -1.4, 1.2, 70), (D, -7.6, 2.0, 84)]); stride(M_, 0, .72, v, amp=27, arms=0, lean=10); stride(M_, g + .55, D, 12, amp=40, arms=0, lean=8)
    P(M_, 0, .02, arms_swing=50, arms_raise=6); P(M_, .1, .15, head_turn=-46); P(M_, .4, .15, head_turn=20); M_.face(.55, "shock"); P(M_, .6, .2, arms_swing=80, arms_raise=-8, head_turn=0); M_.face(g, "joy"); P(M_, g, .2, arms_swing=86, arms_raise=-14)
    F.item_fn("cookies", lambda t: (1.35, .7, 2.7, 0, 0, 0), t=(-1, g)); F.item("cookies", M_, "Torso", (0, 1.75, .35), t=(g, 99))
    shot(S, 0, D, ((1.8, 11.0, 5.6), (-1.6, -1, 3.0), 60), ((-.6, 12.6, 5.0), (-2.2, 0, 3.2), 58)); F.sfx(g, "plate", .6); F.sfx(g + .1, "sparkle", .3); [F.sfx(.08 + .2 * j, "step_wood", .4) for j in range(4)]


@seg("inflatable", h3, h4, "pledge_street", snow=dict(SNOW, wind=[6, 1, -3]), stars=True)
def _(F):
    S, D = F.S, F.D; v = 3.4; a = F.actor("pl_noah_hat", -1.6, 2.2, -90, "pain"); b = F.actor("pl_milo_hat", -7.6, 2.2, -90, "worried"); lift = lambda t: 2.3 * max(0, math.sin((t - .35) * 2.3)) ** .8 if t > .35 else 0
    slide(a, [(0, -1.6, 2.2, -90), (D, -1.6 + v * D, 2.2, -90)]); stride(a, 0, D, v, amp=30, arms=0, lean=12); slide(b, [(0, -7.6, 2.2, -90), (D, -7.6 + v * D, 2.2, -90)]); stride(b, 0, .4, v, amp=30, arms=0, lean=6)
    for q in (a, b): P(q, 0, .02, arms_swing=168)
    @b.layer
    def kick(ac, t): return {"root.z": lift(t), "lleg.swing": 30 * math.sin(t * 16) * min(1, lift(t)), "rleg.swing": -30 * math.sin(t * 16) * min(1, lift(t))}
    b.face(.4, "scream"); F.item_fn("inflatable", lambda t: (-9.0 + v * t - .4 * lift(t), 2.2, 6.7 + lift(t) * .9, 0, 84 - 7.5 * lift(t) + 2 * math.sin(t * 9), 0), scale=1.0)
    shot(S, 0, D, ((-4.5, 22.5, 3.4), (-5.6, 2, 5.0), 60), ((-.8, 22.0, 3.4), (-5.6 + v * D, 2, 5.8), 60)); F.light((-4, 8, 8), "#ffe0b0", 800, 1); F.sfx(0, "xm_wind", .35, D); F.sfx(.4, "creak", .3, .5)


def phone(F, a, side="Right Arm"): s = 1 if side[0] == "R" else -1; F.item("phone", a, side, (s * .34, .34, -1.45), rot=(150, 0, s * -30)); P(a, 0, .02, **{side[0].lower() + "arm_swing": 142, side[0].lower() + "arm_raise": -13})
def chet_call(F, i, a, b, f0="neutral"):
    d = basement(F, pledges=False); c = d["chet"]; phone(F, c); say(F, c, i); c.face(0, f0); shot(F.S, 0, F.D, a, b); return c


@seg("call1", h4, Z("c5", .16), "pledge_base", look=IN)
def _(F):
    c = chet_call(F, "c5", ((-3.2, 2.2, 4.4), (.2, -5.8, 5.0), 44), ((-2.4, 1.0, 4.6), (.2, -5.8, 5.1), 41)); P(c, .3, .3, head_tilt=-6); F.sfx(0, "ui_toggle", .4)


@seg("call2", Z("c5", .16), Z("h3", .55), "pledge_street", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; N = F.actor("pl_noah_hat", 0, 1, -14, "worried"); phone(F, N); say(F, N, "h3"); m = F.t(Z("h3")); P(N, .1, .3, head_nod=6, torso_pitch=4); P(N, m, .15, head_turn=34); N.face(m, "sus")
    shot(S, 0, D, ((-1.6, 9.8, 4.6), (.7, 1, 4.8), 50), ((-1.3, 9.0, 4.7), (.7, 1, 4.9), 49)); F.light((3, 7, 7), "#ffe0b0", 380, .8)


@seg("dog", Z("h3", .55), A_("c6", -.15), "pledge_street", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; v = 12.0; R = F.actor("pl_remy_hat", 8, 3.6, 90, "scream"); slide(R, [(0, 8, 3.6, 90), (D, 8 - v * D, 3.6, 90)]); stride(R, 0, D, v, amp=47, arms=0, lean=-4); R.talk = [(0, D)]
    @R.layer
    def fl(a, t): return {"larm.swing": 165 + 22 * math.sin(t * 21), "rarm.swing": 165 - 22 * math.sin(t * 21), "larm.raise": 12, "rarm.raise": 12}
    x = lambda t: 11.6 - (v + .5) * t; hz = lambda t: .28 * abs(math.sin(t * 14))
    F.item_fn("dog", lambda t: (x(t), 6.2, hz(t), 7 * math.sin(t * 28), 0, 90), scale=1.0)
    for i, (dx, dy) in enumerate(((-.62, .22), (-.62, -.22), (.62, .22), (.62, -.22))): F.item_fn("dogleg", lambda t, dx=dx, dy=dy, i=i: (x(t) + dx, 6.2 + dy, .62 + hz(t), 0, (48 if i in (0, 3) else -48) * math.sin(t * 28), 0))
    shot(S, 0, D, ((-4.6, 7.4, 1.4), (10.2, 4.6, 3.1), 56), ((-4.0 - v * D, 7.0, 1.3), (10.4 - v * D, 4.6, 2.9), 56)); F.light((-3, 4, 4), "#ffe0b0", 420, 1, on=R)
    for t in (.12, .38, .8, 1.05, 1.4): F.sfx(t, "pl_yap", .42)
    F.sfx(.05, "noah_scream", .3)


j0 = Z("c6", .30)
@seg("call3", A_("c6", -.15), j0, "pledge_base", look=IN)
def _(F):
    c = chet_call(F, "c6", ((.6, -.6, 4.9), (.1, -5.8, 5.2), 40), ((.3, -1.5, 5.0), (.1, -5.8, 5.3), 38), "blank"); c.noblink = True


# ================================================================== 5. The wrong house
j1, j2 = A_("h4", -.15), Z("h4", .15); j3 = j2 + 1.15
@seg("jackpot", j0, j3, "pledge_shop", snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D; a, b = F.t(j1), F.t(j2); F.item_fn("sleigh", lambda t: (0, -7, 0, 0, 0, 62), scale=1.0)
    N = F.actor("pl_noah_hat", 0, 14.5, 180, "shock"); K_ = F.actor("pl_kai_hat", 4.6, 16.0, 176, "shock"); M_ = F.actor("pl_milo_hat", -4.6, 15.6, 184, "shock"); R = F.actor("pl_remy_hat", 9.0, 17.0, 176, "pain"); say(F, N, "h4")
    for q, y in ((N, 14.5), (K_, 16), (M_, 15.6), (R, 17)): x = q.ch["root.x"].default; slide(q, [(0, x, y + 3.2, 180), (.8, x, y, 180), (D, x, y, 180)]); stride(q, 0, .8, 4, amp=30, arms=20, lean=3)
    N.face(a + .2, "smile"); P(N, a + .1, .3, larm_raise=34, rarm_raise=34); N.face(b, "evil"); [q.face(a + .9, "joy") for q in (K_, M_)]; R.face(a + 1.0, "joy"); P(M_, a + .9, .2, arms_swing=150)
    shot(S, 0, a, ((1.0, 33, 11.0), (0, -8, 7.0), 58), ((.4, 28.5, 10.0), (0, -9, 7.4), 58), ease="out"); shot(S, a, b, ((-1.5, 6.4, 4.7), (.2, 15, 4.3), 54), ((-.8, 7.4, 4.7), (.1, 15, 4.4), 50)); shot(S, b, D, ((7.4, 10.4, 5.2), (-.2, -7, 4.6), 52), ((5.6, 9.0, 4.7), (.1, -7, 4.2), 50))
    F.light((-9, 3, 8), "#ffd890", 1300, 1); F.light((0, 7.5, 7), "#ffdca8", 420, 1); F.sfx(0, "xm_bells", .4); F.sfx(b, "sparkle", .6)


def riders(F, x, y, yaw, pos, z=0.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); fw = (-s, c); bob = lambda t: z + .12 * math.sin(t * 8); F.item_fn("sleigh", lambda t: (x + fw[0] * pos(t), y + fw[1] * pos(t), bob(t), 0, 0, yaw)); R = []
    for i, (dx, dy) in enumerate(((2.05, 2.15), (-2.05, 2.15), (2.05, -2.85), (-2.05, -2.85))):
        a = F.actor("r%d" % i, 0, 0, yaw, "joy", avatar=HATS[i], z=2.95 + z); sit(a, fwd=84); slide(a, [(k / FPS, x + c * dx - s * dy + fw[0] * pos(k / FPS), y + s * dx + c * dy + fw[1] * pos(k / FPS), yaw) for k in range(int(F.D * FPS) + 2)])
        a.layer(lambda ac, t: {"root.z": .12 * math.sin(t * 8)}); R.append(a)
    return R


def balcony(F, chet=True):
    for i, x in enumerate((-8.8, -4.5, 4.5, 8.8)): a = F.actor("b%d" % i, x, -2.6, 0, ("joy", "grin", "joy", "joy")[i], avatar=BRO[i], z=11.75); P(a, 0, .02, arms_swing=158, arms_raise=8); bounce(a, 0, 99, .55, 2.2 + .2 * i, i)
    if chet: c = F.actor("pl_chet", 0, -2.6, 0, "grin", z=11.75); P(c, 0, .02, arms_swing=80); c.layer(lambda ac, t: {"arms.raise": -16 * abs(math.sin(t * 9))}); return c


n1, n2 = Wd("n3", "Noah", -.1), A_("n4", -.15); n3 = Wd("n4", "stolen", -.1); E5 = Z("n4", .35)
@seg("return", j3, n1, "pledge_house", snow=SNOW, stars=True, stage=dict(sign=False))
def _(F):
    S, D = F.S, F.D; pos = lambda t: 34 * (1 - (1 - min(1, t / 1.9)) ** 2.2); R = riders(F, 34, 17.5, 90, pos); balcony(F)
    for i, r in enumerate(R): P(r, 0, .02, arms_swing=(160, 90, 165, 160)[i], arms_raise=6 if i != 1 else 0); r.layer(lambda ac, t, i=i: {"arms.swing": 12 * math.sin(t * 13 + i)})
    F.f["puffs"] += [dict(t=.1 + .28 * k, pos=[34 - pos(.1 + .28 * k) + 6, 17.5, .5], n=10, size=1.5, spread=4, life=1.0, color="#f4f7ff", alpha=.7) for k in range(6)]
    shot(S, 0, D, ((-13, 38, 3.4), (10, 12, 6.0), 60), ((-9.5, 42.5, 4.4), (.5, 7, 8.2), 58), ease="smooth"); F.sfx(0, "xm_bells", .55); F.sfx(.1, "whoosh", .6); F.sfx(.7, "xm_cheer", .42, 2.6); F.light((0, 26, 8), "#ffd9a8", 900, 1)


@seg("belong", n1, n2, "pledge_house", snow=SNOW, stars=True, stage=dict(sign=False))
def _(F):
    S, D = F.S, F.D; R = riders(F, 0, 17.5, 180, lambda t: 0); N = R[0]; balcony(F); [P(r, 0, .02, arms_swing=150) for r in R[1:]]; [r.layer(lambda ac, t, i=i: {"arms.swing": 14 * math.sin(t * 12 + i)}) for i, r in enumerate(R[1:])]
    N.face(0, "smile"); P(N, .3, .5, head_nod=-10, head_tilt=6); N.face(.9, "teary"); N.face(1.6, "joy"); P(N, 1.5, .3, arms_swing=150)
    shot(S, 0, D, ((-1.4, 5.4, 8.6), (-1.8, 15.4, 6.1), 46), ((-1.8, 6.8, 8.2), (-2.0, 15.4, 6.3), 42)); F.light((-3, 8, 9), "#ffd9a8", 480, 1); F.sfx(0, "xm_cheer", .22, D)


@seg("plate", n2, E5, "pledge_house", snow=SNOW, stars=True, stage=dict(sign=False))
def _(F):
    S, D = F.S, F.D; m = F.t(n3); R = riders(F, 0, 17.5, 90, lambda t: 0); [r.face(0, "joy") for r in R]; [r.layer(lambda ac, t, i=i: {"arms.swing": 168 + 8 * math.sin(t * 12 + i), "arms.raise": 14}) for i, r in enumerate(R)]
    shot(S, 0, m, ((-13.5, 24.5, 13.0), (1.2, 17.3, 6.0), 50), ((-11.5, 25.5, 12.4), (1.0, 17.3, 5.8), 50)); shot(S, m, D, ((3.6, 38.0, 4.2), (.3, 22, 3.5), 44), ((.3, 36.4, 3.2), (.3, 22, 3.1), 41), ease="smooth"); F.light((2, 29, 6), "#ffe6c0", 420, 1); F.sfx(m, "xm_boom", .45); F.sfx(m + .05, "mystery_sting", .30)


# ================================================================== 6. Santa arrives
kn = E5 + 1.05; op = kn + 1.95; rv = op + .55
def den(F, faces="joy", loot=True):
    d = {}
    for i, (x, y, w) in enumerate(((4.9, -1.8, 0), (7.4, 2.6, 0), (-4.2, 2.0, 0), (-6.4, -2.4, 0))): d["b%d" % i] = F.actor("b%d" % i, x, y, w, faces, avatar=BRO[i])
    d["chet"] = F.actor("pl_chet", -1.0, -2.6, 0, faces); return d


@seg("party", E5, op, "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; k = F.t(kn); d = den(F); N = d["noah"] = F.actor("pl_noah_hat", 1.9, 2.2, 0, "joy")
    for i, (n, a) in enumerate(d.items()):
        P(a, 0, .02, arms_swing=150 if i % 2 else 92); bounce(a, 0, k, .5, 2.3, i * .9); P(a, k, .12, arms_swing=24, arms_raise=6); a.face(k + .04, ("shock", "worried", "shock", "shock", "terror", "shock")[i % 6]); yw = math.degrees(math.atan2(-(0 - a.ch["root.x"].default), -10 - a.ch["root.y"].default)); P(a, k + .30 + .05 * i, .3, root_yaw=yw if yw >= 0 else yw + 360) if a.ch["root.x"].default > 0 else P(a, k + .30 + .05 * i, .3, root_yaw=yw if yw < 0 else yw - 360)
    j = lambda t: sum(.10 * math.exp(-(t - q) * 16) * math.sin((t - q) * 90) for q in (k, k + .45, k + .9) if t >= q)
    F.item_fn("door_brown", lambda t: (-1.6, -9.95 + j(t), 0, 0, 0, 0)); F.item_fn("photo", lambda t: (-5.0, -9.86, 6.4, 0, 2 * j(t) * 20, 0))
    k2 = k + .42; shot(S, 0, k2, ((-2.2, 13.8, 6.4), (.2, 0, 3.9), 62), ((-.6, 13.2, 5.8), (.3, 0, 4.0), 61), roll=(3, -1)); shot(S, k2, D, ((.8, 2.6, 3.8), (0, -9.6, 4.4), 56), ((.2, -1.6, 4.0), (0, -9.8, 4.2), 52), ease="smooth"); [q.show(k2, False) for q in d.values()]
    for q in (0, .45, .9): F.sfx(k + q, "pl_knock", 1.0); F.f["puffs"].append(dict(t=k + q, pos=[0, -9.4, 7.6], n=8, size=.6, spread=2.4, life=.9, color="#e6dcc4", alpha=.5, rise=-2)); 
    shake(S, k, .32, .3); shake(S, k + .45, .32, .3); shake(S, k + .9, .4, .4); F.sfx(0, "xm_cheer", .30, k)


@seg("reveal", op, Z("s1", .22), "pledge_den", look=IN, snow=dict(n=300, box=[30, 30, 16], size=.05, wind=[.5, .3, -2]))
def _(F):
    S, D = F.S, F.D; m = F.t(rv); s1 = F.t(A_("s1")); N = F.actor("pl_noah_hat", 3.5, -6.6, 140, "worried"); T_ = F.actor("pl_santa", 0, -12.2, 0, "angry", scale=1.16); say(F, T_, "s1"); T_.noblink = True
    op_ = lambda t: 104 * min(1, max(0, (t - .15) / .5)) ** .8; F.item_fn("door_brown", lambda t: (-1.6, -9.95, 0, 0, 0, op_(t))); F.item_fn("photo", lambda t: (-5.0, -9.86, 6.4, 0, 0, 0))
    P(N, 0, .02, larm_swing=70); P(N, .15, .35, larm_swing=20); N.face(.55, "terror"); P(N, .6, .2, torso_pitch=-10, arms_raise=14, head_nod=-14)
    P(T_, s1 - .1, .3, head_turn=-14); P(T_, s1 + .8, .5, head_turn=12); P(T_, 0, .02, arms_raise=9)
    shot(S, 0, m, ((.2, 3.6, 4.4), (1.2, -9, 4.0), 54), ((.5, 2.2, 4.2), (1.0, -9.6, 4.2), 52)); shot(S, m, D, ((.2, -3.6, 1.6), (0, -12, 4.9), 50), ((0, -5.4, 3.2), (0, -12, 5.5), 44), ease="smooth"); N.show(m, False)
    F.light((0, -7.5, 9), "#ffe6c4", [[0, 0], [.3, 0], [.6, 240]], .8); F.light((-2.6, -15.4, 7.5), "#a9c4ff", 420, .8); F.sfx(.12, "door_open", .8); F.sfx(.2, "creak", .5); F.sfx(.4, "xm_wind", .45, 1.6); F.sfx(m, "xm_boom", .6)


pt = Z("s1", .22)
def line_up(F, T0=0.0):
    """Santa inside the room, brothers in a half ring, Noah in the open."""
    d = {}
    for i, (x, y, w) in enumerate(((8.4, -3.4, 0), (9.2, 1.6, 0), (-6.8, 1.8, 0), (-9.8, -1.6, 0))): d["b%d" % i] = F.actor("b%d" % i, x, y, w, "worried", avatar=BRO[i])
    d["chet"] = F.actor("pl_chet", -5.4, -3.6, -40, "worried"); d["noah"] = F.actor("pl_noah_hat", 1.2, 1.8, 175, "terror"); d["santa"] = F.actor("pl_santa", 0, -6.4, -10, "angry", scale=1.16); d["santa"].noblink = True
    F.item_fn("door_brown", lambda t: (-1.6, -9.95, 0, 0, 0, 104)); F.item_fn("photo", lambda t: (-5.0, -9.86, 6.4, 0, 0, 0)); return d
def yaw_to(a, x, y): return math.degrees(math.atan2(-(x - a.ch["root.x"].default), y - a.ch["root.y"].default))


@seg("point", pt, A_("h5", -.15), "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); N = d["noah"]; N.face(0, "worried")
    for n, x, y, w in (("noah", 1.7, 3.6, 0), ("b0", 5.3, -1.4, 0), ("b1", 3.3, -5.4, 0), ("b2", -8.6, -1.0, 0), ("b3", -5.6, -4.6, 0), ("chet", -4.2, .6, 0), ("santa", -1.2, -4.4, 0)): [d[n].ch["root." + c].__setattr__("default", v) for c, v in (("x", x), ("y", y), ("yaw", w))]
    for i, n in enumerate(("b0", "b1", "b2", "b3", "chet")): a = d[n]; a.ch["root.yaw"].default = yaw_to(a, 1.7, 3.6); P(a, .12 + .03 * i, .10, rarm_swing=92, rarm_raise=-4, torso_pitch=5); a.face(.1, ("blank", "blank", "neutral", "sus", "smug")[i])
    P(N, .45, .16, head_turn=42); P(N, .72, .16, head_turn=-42); P(N, .98, .14, head_turn=0); N.face(.45, "shock")
    shot(S, 0, D, ((-.4, 15.4, 7.6), (.2, -.4, 3.7), 60), ((.2, 14.4, 6.9), (.2, 0, 3.8), 60)); F.sfx(.14, "whoosh", .7); F.sfx(.2, "cloth", .6); F.light((1, 6, 9), "#ffe6c4", 500, 1)


@seg("mandatory", A_("h5", -.15), Z("h5", .30), "pledge_den", look=IN, stage=dict(front=True))
def _(F):
    S, D = F.S, F.D; d = line_up(F); N = d["noah"]; say(F, N, "h5"); N.face(0, "worried"); P(N, .1, .2, arms_swing=-4, arms_raise=-2, head_nod=-9); P(N, 1.0, .2, head_tilt=8); N.face(1.7, "smile")
    for n in ("b1", "b2"): d[n].ch["root.yaw"].default = yaw_to(d[n], 1.2, 1.8); P(d[n], 0, .02, rarm_swing=92); d[n].face(0, "blank")
    d["santa"].ch["root.yaw"].default = -8; d["b1"].ch["root.x"].default = 5.4; d["b1"].ch["root.y"].default = 4.4; d["b2"].ch["root.x"].default = -3.0; d["b2"].ch["root.y"].default = 5.0; [d[n].ch["root.yaw"].__setattr__("default", yaw_to(d[n], 1.2, 1.8)) for n in ("b1", "b2")]
    shot(S, 0, D, ((3.4, -6.6, 5.4), (1.0, 1.8, 4.3), 48), ((3.0, -5.6, 5.2), (1.0, 1.8, 4.4), 46)); F.light((2, -2.8, 8), "#ffe6c4", 380, .8)


u1 = A_("c7", -.18)
@seg("still", Z("h5", .30), u1, "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); T_, C_ = d["santa"], d["chet"]; say(F, T_, "s2"); d["noah"].show(0, False); m = F.t(A_("s2")); C_.ch["root.yaw"].default = -20; C_.face(0, "worried"); C_.ch["root.x"].default = -6.4
    P(T_, .1, .95, root_yaw=58, head_turn=8, ease="smooth"); P(T_, m + .3, .3, head_nod=8); P(T_, m + .7, .4, head_nod=0)
    shot(S, 0, D, ((-2.2, 1.0, 5.2), (0, -6.4, 5.4), 46), ((-2.6, -.4, 5.4), (-.1, -6.4, 5.6), 40), ease="smooth"); F.light((-2, -1.5, 9), "#ffe6c4", 380, .8); F.sfx(.1, "creak", .35, 1.0)


@seg("bigbro", u1, A_("n5", -.12), "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); C_ = d["chet"]; say(F, C_, "c7"); d["santa"].show(0, False); C_.ch["root.yaw"].default = -30; C_.face(0, "worried"); F.item("cocoa", C_, "Left Arm", (-.5, .75, -1.25), rot=(-78, 0, 0)); P(C_, 0, .02, larm_swing=78)
    m = F.t(Wd("c7", "hey")); P(C_, m - .05, .22, rarm_swing=70, rarm_raise=26, head_tilt=-9); [P(C_, m + .2 + .16 * j, .1, rarm_raise=(40, 24)[j % 2]) for j in range(4)]; C_.face(m, "smile"); C_.face(m + 1.0, "worried")
    shot(S, 0, D, ((-1.6, 3.6, 4.6), (-5.4, -3.6, 4.5), 44), ((-2.2, 2.2, 4.6), (-5.4, -3.6, 4.6), 41)); F.light((-2.5, 1, 8), "#ffe6c4", 340, .8)


# ================================================================== 7. The twist
v1 = A_("n6", -.12); v2 = Wd("n6", "last", -.1)
@seg("photo", A_("n5", -.12), v2, "pledge_den", look=IN, stage=dict(front=True))
def _(F):
    S, D = F.S, F.D; m = F.t(v1); F.item_fn("photo", lambda t: (-5.0, -9.86, 6.4, 0, 0, 0)); k = 1.55; d = line_up(F); N, T_ = d["noah"], d["santa"]
    for n in d: d[n].show(0, n in ("noah", "b0")); d[n].show(k, False)
    N.ch["root.yaw"].default = 160; N.face(0, "sus"); P(N, .15, .3, head_turn=-24); P(N, .75, .25, head_turn=-24, head_nod=-10); N.face(.85, "shock"); d["b0"].ch["root.x"].default = 6.2; d["b0"].ch["root.y"].default = 3.6; d["b0"].ch["root.yaw"].default = 150
    shot(S, 0, k, ((-.4, -6.6, 5.0), (1.5, 1.8, 4.3), 48), ((0, -5.4, 4.9), (1.4, 1.8, 4.4), 45)); shot(S, k, m, ((-4.4, -.8, 6.0), (-5.0, -9.8, 6.2), 46), ((-5.1, -4.4, 6.4), (-5.0, -9.8, 6.3), 42), ease="smooth"); shot(S, m, D, ((-6.0, -6.4, 6.2), (-6.0, -9.8, 6.25), 34), ((-6.35, -7.6, 6.15), (-6.35, -9.8, 6.15), 32), ease="smooth")
    F.light((-5.2, -4, 9.0), "#ffe6c4", 260, .8); F.sfx(0, "xm_flash", .2); F.sfx(m, "ui_scratch", .3)


@seg("ashamed", v2, A_("s3", -.2), "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); C_ = d["chet"]; d["santa"].show(0, False); d["b2"].show(0, False); C_.ch["root.yaw"].default = -14; C_.face(0, "sad"); P(C_, .1, .6, head_nod=14, torso_pitch=5); C_.face(1.0, "teary"); P(C_, 1.0, .4, head_nod=2)
    shot(S, 0, D, ((-4.6, 3.4, 4.4), (-5.4, -3.6, 4.4), 42), ((-4.8, 1.4, 4.7), (-5.4, -3.6, 4.7), 38)); F.light((-3.5, 1, 8), "#ffe6c4", 340, .8)


w1 = A_("c8", -.08)
@seg("dropped", A_("s3", -.2), w1, "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); T_ = d["santa"]; [d[n].show(0, False) for n in ("noah", "chet")]; T_.ch["root.yaw"].default = 40; say(F, T_, "s3"); m = F.t(Wd("s3", "dropped", -.25)); P(T_, m - .1, .16, rarm_swing=118); P(T_, m + .06, .1, rarm_swing=70, torso_pitch=6)
    shot(S, 0, D, ((-4.0, -.6, 3.0), (-.1, -6.4, 5.2), 46), ((-3.4, -1.4, 3.2), (-.1, -6.4, 5.5), 42), roll=(-4, -2)); F.light((-3, -1.5, 9), "#ffe6c4", 380, .8); F.sfx(m + .1, "xm_boom", .5)


@seg("noooo", w1, Z("c8", .22), "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; d = line_up(F); C_ = d["chet"]; [d[n].show(0, False) for n in ("noah", "santa")]; C_.ch["root.x"].default = -2.4; C_.ch["root.y"].default = .4; C_.ch["root.yaw"].default = 0; C_.noblink = True; C_.face(0, "scream"); C_.talk = []
    P(C_, .02, .26, legs_swing=-88, ease="in"); P(C_, .1, .35, arms_swing=152, arms_raise=-34, head_nod=-26, torso_pitch=-8); C_.layer(lambda a, t: {"arms.raise": 3 * math.sin(t * 30), "head.turn": 3 * math.sin(t * 26)})
    for i in range(4): a = d["b%d" % i]; a.ch["root.yaw"].default = yaw_to(a, -2.4, .4); a.face(0, ("worried", "shock", "sad", "worried")[i])
    P(d["b2"], .5, .3, arms_swing=30, arms_raise=-20)
    shot(S, 0, D, ((-2.2, 7.6, 2.6), (-2.4, .4, 3.0), 50), ((-2.4, 7.4, 8.4), (-2.4, 0, 2.9), 54), ease="smooth", roll=(0, 14)); F.light((-2.4, 3, 9.5), "#fff0d8", 620, .6); F.sfx(.26, "bodyfall", .8)


@seg("congrats", Z("c8", .22), A_("n7", -.12), "pledge_den", look=IN)
def _(F):
    S, D = F.S, F.D; a0 = F.t(A_("s4")); g = a0 + .55; h = Z("s4") - F.base + .25; T_ = F.actor("pl_santa", 3.4, -2.2, -78, "smile", scale=1.16); N = F.actor("pl_noah_hat", 8.0, -1.7, 82, "worried") ; B_ = F.actor("noahb", 8.0, -1.7, 40, "joy", avatar="pl_noah_bro"); B_.show(0, False)
    say(F, T_, "s4"); T_.noblink = True; P(T_, 0, .02, arms_swing=66, arms_raise=-14); F.item_fn("photo", lambda t: (-5.0, -9.86, 6.4, 0, 0, 0)); F.item_fn("door_brown", lambda t: (-1.6, -9.95, 0, 0, 0, 0))
    def jk(t): u = min(1, max(0, (t - g) / .3)); u = u * u * (3 - 2 * u); return (5.45 + .85 * u, -2.0, 4.15 - .35 * u, 0, 0, 100)
    F.item_fn("jacket", jk, t=(-1, h)); P(N, g - .25, .25, arms_swing=72, arms_raise=-14); N.face(g, "shock"); N.face(g + .5, "teary"); P(T_, g + .3, .3, arms_swing=8, arms_raise=2)
    N.show(h, False); B_.show(h, True); P(B_, h + .02, .16, arms_swing=150, arms_raise=14); J.hop(B_, h + .05, scene=S)
    shot(S, 0, h, ((3.0, 9.4, 5.2), (5.6, -2, 4.3), 54), ((3.6, 8.6, 4.9), (5.8, -2, 4.4), 52), fit=(T_, N), lim=1.02); shot(S, h, D, ((5.6, 7.0, 3.4), (7.9, -1.7, 4.4), 48), ((6.0, 5.8, 3.6), (7.9, -1.7, 4.6), 46)); T_.show(h, False); F.light((5, 4, 9), "#ffe6c4", 520, .8); F.sfx(h, "sparkle", .5); F.sfx(g, "cloth", .5)


# ================================================================== 8. Christmas morning
z1, z2 = Wd("n7", "Noah", -.12), Wd("n7", "And", -.12)
@seg("return_gifts", A_("n7", -.12), z1, "pledge_street", look="xm_dawn", snow=dict(SNOW, n=500))
def _(F):
    S, D = F.S, F.D; K_ = F.actor("kai", 2.7, .8, 78, "smile"); M_ = F.actor("milo", 5.6, -2.4, 40, "smile"); k = F.actor("kidA", -2.0, .2, -82, "joy", scale=.68, avatar="xm_scit_1"); G = F.actor("grandma", -4.9, -2.0, -40, "smile"); R = F.actor("remy", 1.4, -2.9, 0, "pain")
    P(K_, 0, .02, arms_swing=70, arms_raise=-12, torso_pitch=8); P(k, 0, .02, arms_swing=100, arms_raise=-10); g = .55
    def pr(t): u = min(1, max(0, (t - .2) / .4)); return (.75 - 1.35 * u, .5, 2.9 - .2 * u, 0, 0, 0)
    F.item_fn("present0", pr, scale=.95); P(K_, g + .1, .3, arms_swing=6, torso_pitch=0); J.hop(k, .95, scene=S); F.item("present3", M_, "Torso", (0, 1.65, -.4), scale=1.1); P(M_, 0, .02, arms_swing=88, arms_raise=-12); P(G, .6, .3, rarm_swing=120); P(R, .4, .3, head_nod=16)
    F.item_fn("dog", lambda t: (-1.6, -1.6, 0, 0, 0, -70)); [F.item_fn("dogleg", lambda t, a=a, b=b: (-1.6 + a, -1.6 + b, .62, 0, 0, 0)) for a in (-.6, .6) for b in (-.22, .22)]
    shot(S, 0, D, ((2.0, 15.8, 4.6), (.4, -.6, 3.2), 60), ((.6, 14.6, 4.2), (.3, -.6, 3.2), 59)); F.sfx(0, "xm_bells", .4); F.sfx(.7, "sparkle", .3)


@seg("brother", z1, z2, "pledge_house", look="xm_dawn", snow=dict(SNOW, n=500), stage=dict(sad=False, sign=False))
def _(F):
    S, D = F.S, F.D; N = F.actor("pl_noah_bro", 0, 5.6, 0, "smug"); P(N, .3, .25, arms_swing=70, arms_raise=22); P(N, .62, .12, arms_swing=30, arms_raise=6); N.face(.7, "joy")
    for i, (x, y) in enumerate(((4.8, 4.2), (-4.8, 4.2), (8.8, 2.0), (-8.8, 2.0))): a = F.actor("b%d" % i, x, y, -x * 3, "joy", avatar=BRO[i], z=.7 if y < 1 else .0); P(a, 0, .02, arms_swing=155, arms_raise=6); bounce(a, .1, 99, .6, 2.3, i)
    shot(S, 0, D, ((1.8, 15.6, 2.2), (0, 4, 4.8), 56), ((.6, 14.0, 2.6), (0, 4, 4.8), 54), roll=(3, 0)); F.sfx(.1, "xm_cheer", .3, D)


def shovel(F, C_, t0, t1, per=1.15):
    """Dig and throw; the shovel sits in both hands."""
    u_ = lambda t: ((t - t0) % per) / per if t0 < t < t1 else 0
    e = lambda t: math.sin(math.pi * min(1, u_(t) * 1.25)) if t0 < t < t1 else 0
    C_.layer(lambda a, t: {"torso.pitch": 20 * (1 - e(t)) * (t < t1), "torso.twist": 26 * e(t), "arms.swing": 34 + 26 * e(t), "larm.raise": -24, "rarm.raise": -22, "head.nod": 6})
    F.item("shovel", C_, "Torso", (0, 1.35, -.35), rot=(48, 0, 0), scale=.74)


@seg("shovel", z2, A_("h6", -.55), "pledge_house", look="xm_dawn", snow=dict(SNOW, n=700), stage=dict(sad=False, sign=False))
def _(F):
    S, D = F.S, F.D; C_ = F.actor("pl_chet", -1.0, 15.5, 38, "pain"); shovel(F, C_, 0, 99); b = F.actor("b0", 6.6, 6.0, -10, "smug", avatar=BRO[0]); c = F.actor("b1", 10.8, 6.4, 10, "smug", avatar=BRO[2]); laugh(b, .5, 3); laugh(c, .8, 3); b.face(.5, "joy")
    for k in range(3):
        t = .62 + 1.15 * k
        if t < D: F.f["puffs"].append(dict(t=t, pos=[2.4, 17.0, 3.0], n=12, size=.9, spread=3.0, life=.8, color="#ffffff", alpha=.8)); F.sfx(t - .35, "step_grass", .9); F.sfx(t, "hit_soft", .3)
    shot(S, 0, D, ((3.4, 28.4, 3.0), (-1.7, 15.0, 3.5), 52), ((1.4, 27.2, 3.4), (-1.6, 15.0, 3.6), 51))


e1 = Z("h6", .25); BLACK = END - .75
@seg("ending", A_("h6", -.55), END, "pledge_house", look="xm_dawn", snow=dict(SNOW, n=700), stage=dict(sad=False, sign=False))
def _(F):
    S, D = F.S, F.D; a, m = F.t(A_("h6")), F.t(e1); C_ = F.actor("pl_chet", -1.5, 17.0, 14, "pain"); N = F.actor("pl_noah_bro", 1.9, -6.9, 0, "smug", z=.7); say(F, N, "h6"); C_.noblink = True
    shovel(F, C_, -.6, .5); C_.layer(lambda ac, t: {})
    F.item_fn("door_red", lambda t: (-1.6, -7.8, .7, 0, 0, -100 * min(1, max(0, (t - .05) / .35)) ** .7))
    slide(N, [(0, 1.2, -11, 0), (.15, 1.2, -11, 0), (.55, 1.2, -5.4, 0), (D, 1.2, -5.4, 0)]); stride(N, .15, .55, 12, amp=34, arms=10, lean=4); P(N, a + .5, .2, rarm_swing=100, rarm_raise=8, torso_pitch=6); N.face(m, "joy")
    C_.face(a - .1, "blank"); P(C_, a + .1, .3, head_nod=-6); 
    P(C_, m + .25, .9, root_yaw=2, head_turn=0, head_nod=-6, ease="smooth"); C_.face(m + .3, "neutral"); C_.face(m + 1.35, "sad")
    shot(S, 0, a + .05, ((3.6, 30.4, 4.2), (-1.5, 11, 4.2), 52), ((3.2, 29.8, 4.2), (-1.5, 11, 4.2), 51)); shot(S, a + .05, m, ((2.6, 7.4, 4.8), (1.0, -5.4, 5.2), 46), ((2.2, 5.0, 5.0), (1.0, -5.4, 5.4), 42)); shot(S, m, D, ((-1.1, 26.6, 4.2), (-1.5, 17, 4.2), 46), ((-1.5, 21.6, 4.75), (-1.5, 17, 4.65), 40), ease="smooth")
    F.sfx(.02, "door_open", .8)


def build(index=None):
    return SEGMENTS[int(os.environ.get("SEG", 0)) if index is None else index][4]()


def _wrap():
    for i, (n, a, b, st, fn) in enumerate(SEGMENTS):
        def mk(fn=fn):
            made, orig = [], Film.__init__
            def init(self, *ar, **kw): orig(self, *ar, **kw); made.append(self)
            Film.__init__ = init
            try: fn()
            finally: Film.__init__ = orig
            run_fits(made[0].S); return made[0].S
        SEGMENTS[i] = (n, a, b, st, mk)
_wrap()
if __name__ == "__main__":
    prev = 0
    for i, s in enumerate(SEGMENTS):
        assert abs(s[1] - prev) < 1e-6, (s[0], s[1], prev)
        prev = s[2]; S = build(i); S.prepare(); cuts = [c[0] for c in S.cuts] + [S.duration]; col = S.collisions()
        print("%2d %-13s %6.2f-%6.2f shots %s %s" % (i, s[0], s[1], s[2], ["%.2f" % (q - p) for p, q in zip(cuts, cuts[1:])], ("OVERLAP %s" % col) if col else ""))
    assert abs(prev - END) < 1e-6
