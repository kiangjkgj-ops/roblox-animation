"""I Fell in Love With the Enemy on Christmas: staging. SEGMENTS + build() for bounce/tools/story_render.py.
All times are film seconds from timings.json; T(i) = when narration word i starts."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *  # noqa
TM = json.load(open(os.path.join(HERE, "timings.json")))
T = lambda i, d=0.0: TM["times"][i][0] + d
END = TM["duration"]
frames_of = lambda a, b: (int(round(a * FPS)), int(round(b * FPS)))
SEGMENTS = []
SG, KG = ["xm_sguard_a", "xm_sguard_b"], ["xm_kguard_a", "xm_kguard_b"]
SC, KC = ["xm_scit_%d" % i for i in range(1, 6)], ["xm_kcit_%d" % i for i in range(1, 5)]
SNOW = dict(n=1300, box=[46, 46, 30], size=.07, wind=[.9, .3, -3.2])
SNOWF = dict(n=2600, box=[90, 90, 50], size=.13, wind=[2.0, .5, -5])
STORM = dict(n=3000, box=[34, 34, 22], size=.075, wind=[15, 3.5, -7], glow=.9)


def seg(name, t0, t1, set_name, **kw):
    def dec(fn):
        SEGMENTS.append((name, t0, t1, set_name, lambda: fn(Film(name, t0, t1, set_name, **kw))))
        return fn
    return dec


def grid(x0, dx, nx, y0, dy, ny):
    return [(x0 + dx * i, y0 + dy * j) for j in range(ny) for i in range(nx)]


def armies(F, y0, y1, pose="guard", nx=5, x0=15, dy=5.2, poses=None, face="angry", skip=None):
    if F.S.set == "xmas_town" and F.S.look.get("stage", {}).get("wall") == "gap":     # leave room for the kings at the front
        sk = skip or (lambda x, y: False)
        skip = lambda x, y: sk(x, y) or (abs(y - 1) < 4.4 and abs(x) < 15)
    pts = [p for p in grid(x0, 5, nx, y0, dy, int((y1 - y0) / dy))]
    l = [p for p in pts if not (skip and skip(p[0], p[1]))]
    r = [(-p[0], p[1]) for p in pts if not (skip and skip(-p[0], p[1]))]
    F.crowd(SG, l, pose, face, yaw=90, poses=poses)
    F.crowd(KG, r, pose, face, yaw=-90, poses=poses)


def dark_side(F):
    for y in range(-140, 70, 26):
        F.light((-27, y, 15), "#b45cff", 9000, 3); F.light((29, y, 15), "#ff9a50", 4500, 3)


# ================================================================== 1. the divided town
C0 = 0.0
C1 = T(6, -.10)                    # "For hundreds of years"
C2 = T(20, -.12) if False else None
def w(word, nth=0):
    """index of the nth occurrence of a word (without punctuation)"""
    k = [i for i, q in enumerate(TM["words"]) if q.strip('.,!?"').lower() == word.lower()]
    return k[nth]


t_for, t_on1, t_on2, t_we, t_andthey, t_but = T(8, -.1), T(18, -.1), T(26, -.1), T(34, -.1), T(41, -.1), T(50, -.1)


@seg("war_aerial", 0.0, t_for, "xmas_town", look="xm_war", stage={"wall": "full", "y1": 60}, snow=SNOWF, aurora=.55, stars=True)
def _(F):
    S, D = F.S, F.D
    armies(F, -150, 66, nx=5)
    shot(S, 0, D, ((3, 96, 66), (0, 12, 14), 62), ((-3, 58, 45), (0, -60, 14), 58), roll=(-3, 2))
    r = [(-1.2, 34), (-.9, 4), (-.55, 22), (-.3, -20), (0.0, 12), (.35, 40), (.6, -8), (.95, 20), (1.2, -34), (1.55, 6), (1.8, -14), (2.1, 14), (2.4, -40)]
    for k, (t, y) in enumerate(r):
        for sd in (1, -1):
            y_ = y - 9 * (sd < 0) - 6; tt = t + .17 * (sd < 0)
            F.f["shots"].append(dict(t0=tt, t1=tt + 1.55, p0=[sd * 30, y_, 6], p1=[-sd * 27, y_ - 8, 1], h=44, color=RED if sd > 0 else PUR, size=1.5))
            if 0 <= tt + 1.55 < D:
                F.f["bursts"].append(dict(t=tt + 1.55, pos=[-sd * 27, y_ - 8, 1.5], color=RED if sd > 0 else PUR, n=40, speed=16, life=.8, size=.6, grav=8))
                F.f["puffs"].append(dict(t=tt + 1.55, pos=[-sd * 27, y_ - 8, 1], n=9, size=2.6, spread=6, life=1.2))
    F.f["bursts"].append(dict(t=.02, pos=[0, 12, 58], color="#ffe0a0", n=90, speed=34, life=1.4, size=.8, grav=5))
    dark_side(F)
    F.sfx(0.0, "xm_boom", .9); F.sfx(.05, "xm_wind", .35, 3.2)
    for t in (.4, .75, 1.3, 1.9, 2.5): F.sfx(t, "xm_fly", .3)
    for t in (.65, 1.25, 1.9, 2.4): F.sfx(t, "thud", .35)


@seg("wall", t_for, t_on1, "xmas_town", look="xm_war", stage={"wall": "full", "y1": 60}, snow=SNOWF, aurora=.7, stars=True)
def _(F):
    S, D = F.S, F.D
    armies(F, -120, 50, nx=5, skip=lambda x, y: 10 < x < 30 and y > 6)
    m = D * .47; dark_side(F)
    # at the foot of the wall behind Santa's soldiers, then a crane over the top into the dark kingdom
    shot(S, 0, m, ((24, 24, 2.4), (6, -14, 13), 58), ((19, 14, 3.2), (3, -20, 17), 58), roll=(2, 0))
    shot(S, m, D, ((40, 46, 30), (0, -30, 24), 55), ((14, 34, 52), (-52, -76, 14), 55), ease="smooth")
    F.sfx(m, "whoosh", .3)


# ------------------------------------------------------------------ the two rulers with their people
def ruler(F, king, folk, kids, sx, face, scale):
    S, D = F.S, F.D
    K = F.actor(king, sx * 3, 1.2, sx * 90, face, scale=scale, arm=62)
    pts = [(sx * a, b) for a, b in ((8.5, -3.2), (9.5, 5.6), (8.6, 8.2), (12.5, -3.4), (13, 0.6), (12.7, 4.8), (16.5, -2.6), (17, 1.6), (16.4, 5.6), (20.5, -1), (21, 3.6), (6.4, -5.0))]
    F.crowd(folk, pts, "cheer" if sx > 0 else "stand", "joy" if sx > 0 else "smile", yaw=sx * 90, jit=.35)
    ks = []
    for i, (x, y, av) in enumerate(kids):
        k = F.actor("kid%d" % i, x, y, sx * 90, "smile", scale=.62, avatar=av, arm=0)
        ks.append(k)
    shot(S, 0, D, ((sx * -14.5, 4.2, 4.6), (sx * 3.4, 1.2, 4.3), 50), ((sx * -10.5, 2.6, 2.6), (sx * 3.4, 1.2, 4.7), 50), roll=(sx * -2, 0))
    F.light((sx * -7, 6, 8), "#ffd9b0" if sx > 0 else "#d9bcff", 1500 if sx > 0 else 4200, 1.5)
    return K, ks


@seg("santa_people", t_on1, t_on2, "xmas_street", look="xm_evening", stage={"side": "santa"}, snow=SNOW)
def _(F):
    K, ks = ruler(F, "xm_santa", SC, [(-1.2, 4.4, "xm_scit_3"), (-.8, -2.0, "xm_scit_4")], 1, "smile", 1.25)
    A.wave(K, F.t(T(w("santa"))), side="l", n=2, face="joy", scene=F.S)
    J.hop(ks[0], .7, scene=F.S); J.hop(ks[0], 1.4, scene=F.S)
    F.sfx(.1, "xm_cheer", .25, 2.6)


@seg("krampus_children", t_on2, t_we, "xmas_street", look="xm_night", stage={"side": "krampus"}, snow=SNOW, stars=True)
def _(F):
    K, ks = ruler(F, "xm_krampus", KC, [(1.2, 4.4, "xm_kcit_1"), (.8, -2.0, "xm_kcit_2"), (-2.6, 6.6, "xm_kcit_3")], -1, "angry", 1.3)
    t = F.t(T(w("krampus")))
    # the scary king looks down at the child beside him, and softens
    P(K, t + .25, .5, head_nod=24, head_turn=-34, torso_roll=3)
    K.face(t + .5, "smile")
    P(K, t + .3, .5, larm_swing=26, larm_raise=16)
    P(ks[0], t + .2, .4, head_nod=-22, head_turn=24, face="joy")
    P(ks[1], t + .5, .4, arms_swing=150, face="joy"); P(ks[1], t + 1.2, .4, arms_swing=10)


# ================================================================== 2. posters
t_mon = T(w("monsters"), -.45)


@seg("noah_posters", t_we, t_andthey, "xmas_street", look="xm_evening", stage={"side": "santa"}, snow=SNOW)
def _(F):
    S, D = F.S, F.D
    m = F.t(t_mon)
    N = F.actor("noah", 9.6, -1.6, 90, "neutral")
    v = 5.0
    slide(N, [(0, 9.6, -1.6, 90), (m, 9.6 - v * m, -1.6, 90), (D, 9.6 - v * D, -1.6, 90)])
    stride(N, 0, D, v, amp=30, arms=24, lean=2)
    P(N, .35, .35, head_turn=48, head_nod=-6, torso_twist=8); N.face(.6, "worried")
    c = F.actor("scit_a", -7.5, 2.6, -90, "smile", avatar="xm_scit_2")
    slide(c, [(0, -8, 3.4, -90), (D, -8 + 4 * D, 3.4, -90)]); stride(c, 0, D, 4, amp=30, arms=24, lean=2)
    shot(S, 0, m, ((4.6, 9.6, 3.6), (8.6, -3, 4.0), 48), ((1.4, 9.0, 3.4), (4.2, -3, 4.0), 46))
    shot(S, m, D, ((2.4, 4.4, 2.2), (0, -7.4, 3.9), 40), ((.4, 1.6, 3.2), (0, -7.4, 4.0), 42), roll=(-7, 2), ease="smooth")
    N.show(m, False); c.show(m, False)
    F.sfx(m, "xm_sting", .35)


@seg("krampus_posters", t_andthey, t_but, "xmas_street", look="xm_night", stage={"side": "krampus"}, snow=SNOW, stars=True)
def _(F):
    S, D = F.S, F.D
    mom = F.actor("mom", -4.4, -3.8, 170, "sad", avatar="xm_kcit_2")
    k1 = F.actor("kid1", 1.7, -3.4, 180, "worried", avatar="xm_kcit_1", scale=.66)
    k2 = F.actor("kid2", -1.4, -3.0, 184, "worried", avatar="xm_kcit_4", scale=.6)
    m = D * .42
    P(k1, .15, .3, rarm_swing=112, rarm_raise=10)                      # the child points at the poster
    for a, y, f in ((k1, 18, "terror"), (mom, 8, "worried"), (k2, -14, "terror")):
        W.turn(a, m - .15, y, scene=S); a.face(m, f)
    P(k1, m, .25, rarm_swing=0, rarm_raise=0)
    P(k1, m + .25, .3, arms_swing=62, torso_pitch=6); P(k2, m + .2, .3, arms_swing=66, torso_pitch=6)
    P(mom, m + .35, .35, arms_raise=22, head_nod=8)
    shot(S, 0, m, ((3.8, 8.6, 5.6), (-.6, -7.4, 3.7), 48), ((2.2, 6.6, 4.8), (-.6, -7.4, 3.8), 46), roll=(3, 0))
    shot(S, m, D, ((-3.2, 7.2, 2.2), (-1.0, -3.4, 3.0), 48), ((-.6, 6.2, 2.5), (.1, -3.4, 3.0), 48), fit=(k1, k2), lim=1.0)


# ================================================================== 3. the crossing
t_cross, t_before = T(w("crossed"), -.12), T(w("before"), -.1)
t_mys, t_into, t_her = T(68, -.08), T(73, -.1), T(77, -.12)


@seg("storm", t_but, t_before, "xmas_crack", stage={"log": False}, look="xm_storm", snow=STORM,
     mist=[[0, 12, 0, 60, 14, .55, "#a9b6de"], [0, -9, 0, 70, 12, .5, "#9aa8d6"]])
def _(F):
    S, D = F.S, F.D
    m = F.t(t_cross)
    N = F.actor("noah", 1, 24, 180, "worried")
    v = 5.2
    y_ = lambda t: 24 - v * t
    e = D - .85
    slide(N, [(0, 1, 24, 178), (e, 0, y_(e), 178), (D, 0, y_(e) - .3, 178)])
    stride(N, 0, e, v, amp=31, arms=10, lean=14, arm_mask="l")
    P(N, 0, .02, rarm_swing=128, rarm_raise=-14, head_nod=10)
    P(N, .1, .3, larm_raise=14, torso_roll=3)
    P(N, e - .05, .3, rarm_swing=6, rarm_raise=6, head_nod=-6); N.face(e, "shock")
    P(N, e + .15, .3, head_turn=30); P(N, e + .5, .25, head_turn=-30)
    shot(S, 0, m, ((-3.0, 8.5, 2.5), (.6, 20, 4.0), 52), ((-2.6, 3.4, 2.8), (.2, 14, 4.0), 48), roll=(5, -3))
    shot(S, m, D, ((9.5, -22, 9), (0, 6, 7), 56), ((3.6, -11.0, 4.6), (0, y_(e), 4.4), 46), ease="smooth", roll=(-4, 0))
    F.light((3, y_(e) - 6, 6), "#a860ff", [[0, 0], [m, 300], [D, 1500]], 1.2)
    F.sfx(0, "xm_wind", .6, D); F.sfx(e, "xm_sting", .3)


@seg("guards_search", t_before, t_mys, "xmas_crack", stage={"log": False}, look="xm_storm", snow=dict(STORM, wind=[10, 3, -6]), mist=[[0, -24, 0, 70, 12, .5, "#8d86cf"]])
def _(F):
    S, D = F.S, F.D
    m = D * .56
    v = 9.5
    for n, x, y0, av in (("g1", 1.6, -31, KG[0]), ("g2", 6.4, -35, KG[1]), ("g3", -3.0, -36, KG[0])):
        g = F.actor(n, x, y0, 0, "angry", avatar=av)
        slide(g, [(0, x, y0, 0), (D, x + .5, y0 + v * D, 0)])
        stride(g, 0, D, v, amp=42, arms=8, lean=10, arm_mask="")
        P(g, 0, .02, larm_swing=92, larm_raise=6)
        F.item("lantern_purple", g, "Left Arm", (-.5, .25, -1.35), rot=(-92, 0, 0))
        F.light((.5, 2.4, 3.2), "#b45cff", 420, .5, on=g, flicker=.1)
        g.talk = [(0, D)]
        P(g, .3, .3, head_turn=28 if n != "g2" else -28)
    N = F.actor("noah", -9.6, -5.2, 150, "terror")
    P(N, 0, .02, arms_swing=-14, arms_raise=26, torso_pitch=-6)
    P(N, m + .1, .25, head_turn=-46); P(N, m + .45, .2, head_turn=30)
    shot(S, 0, m, ((4.0, -11, 1.7), (1.8, -30, 4.4), 52), ((3.4, -9.0, 1.5), (1.8, -24, 4.2), 52), roll=(-5, -5))
    shot(S, m, D, ((-12.6, -13.6, 3.6), (-9.6, -5.2, 4.1), 44), ((-12.0, -12.2, 3.9), (-9.6, -5.2, 4.2), 40))
    F.light((-13, -12, 6), "#c39bff", [[0, 0], [m, 700], [D, 1000]], 1)
    F.sfx(0, "xm_wind", .4, D)


@seg("rescue", t_mys, t_into, "xmas_crack", stage={"log": False}, look="xm_storm", snow=dict(STORM, wind=[8, 3, -6]), mist=[[-12, -34, 0, 70, 12, .4, "#8d86cf"]])
def _(F):
    S, D = F.S, F.D
    N = F.actor("noah", -7.6, -8.4, 120, "terror")
    L = F.actor("xm_luna", -10.6, -11.4, -45, "worried")
    g = .5                                               # she grabs his hand, then they run for the house
    ux, uy = -.62, -.785
    hd = 142
    v = 9.5
    q = g + .3
    slide(L, [(0, -13.6, -9.6, -100), (.3, -11.2, -7.8, -92), (g + .05, -11.0, -7.6, -92), (q, -11.0, -7.9, hd - 360), (D, -11.0 + ux * v * (D - q), -7.9 + uy * v * (D - q), hd - 360)])
    slide(N, [(0, -7.6, -8.4, 150), (g + .12, -7.6, -8.4, 150), (q, -7.65, -8.75, hd), (D, -7.65 + ux * v * (D - q), -8.75 + uy * v * (D - q), hd)])
    stride(L, g + .15, D, v, amp=42, arms=30, lean=12, arm_mask="r"); stride(N, g + .25, D, v, amp=42, arms=30, lean=12, arm_mask="l")
    clasp(F, L, "l", N, "r", .16, D, ramp=.14)
    N.face(.34, "shock"); L.face(.5, "neutral")
    c = shot(S, 0, D, ((-20.5, -12.0, 3.4), (-9.6, -8.2, 3.9), 44), ((-22.5, -15.5, 3.0), (-13.4, -12.4, 3.7), 46), roll=(3, -2), fit=(L, N))
    F.light((-14, -8, 7), "#b07cff", 1100, 1); F.light((-5, -14, 6), "#8fa6ff", 500, 1)
    F.sfx(.2, "cloth", .5); F.sfx(.5, "whoosh", .4); F.sfx(0, "xm_wind", .4, D)


# ================================================================== 4. Luna
t_she, t_small, t_andb, t_nothing = T(81, -.1), T(86, -.1), T(88, -.05), T(99, -.1)
DUST = dict(n=260, box=[22, 22, 12], size=.03, wind=[.15, .1, -.7], glow=1.0)
HL = dict(sun=dict(energy=0.0))


def house_light(F, k=1.0):
    F.light((3.5, 6, 8.5), "#b9a4ff", 900 * k, 1.2); F.light((-7, 2.5, 7), "#8fb0ff", 520 * k, 1.0); F.light((7, -4, 6.5), "#ffb98a", 330 * k, .8)


@seg("luna_reveal", t_into, t_andb, "xmas_house", look="xm_house", snow=DUST)
def _(F):
    S, D = F.S, F.D
    a, b, c = F.t(t_her), F.t(t_she), F.t(t_small)
    house_light(F)
    L = F.actor("xm_luna", 14, .5, 90, "worried"); N = F.actor("noah", 17.5, .5, 90, "terror")
    v = 11.0; r = .95                                      # through the door, into the room
    slide(L, [(0, 13.5, -.4, 90), (r, 13.5 - v * r, -.8, 90), (r + .3, 2.2, -.9, 60), (a, 1.9, -.9, -10)])
    slide(N, [(0, 17.2, 1.4, 90), (r + .1, 17.2 - v * (r + .1), 1.8, 90), (r + .35, 5.4, 2.0, 100), (a, 5.6, 2.2, 150)])
    stride(L, 0, r, v, amp=43, arms=30, lean=12, arm_mask="r"); stride(N, 0, r + .1, v, amp=43, arms=30, lean=12, arm_mask="l")
    P(N, r + .3, .3, torso_pitch=16, head_nod=8, arms_swing=16)
    shot(S, 0, a, ((-6.5, 5.6, 3.0), (7.5, .4, 3.8), 50), ((-4.0, 6.4, 3.4), (3.6, .4, 3.8), 52), roll=(-3, 0), ease="smooth", fit=(L, N))
    L.key(a, {"root.x": 1.9, "root.y": -.9, "root.yaw": -10})
    # close-up: she lifts her head into the moonlight and looks at him (screen left)
    P(L, a - .05, .02, head_nod=30, head_turn=12)
    P(L, a + .35, .9, head_nod=-2, head_turn=8); L.face(a - .02, "neutral"); L.face(a + 1.15, "smile")
    N.show(a, False)
    shot(S, a, b, ((.2, 7.2, 4.6), (1.9, -.9, 4.35), 40), ((.8, 5.2, 4.7), (1.9, -.9, 4.5), 38))
    L.noblink = True
    L.face(b, "neutral")
    shot(S, b, c, ((1.5, 3.0, 4.85), (1.9, -.6, 4.62), 34), ((1.75, 2.2, 4.8), (1.9, -.6, 4.66), 32), roll=(0, 2))
    P(L, c - .02, .3, head_tilt=13, head_turn=-16, head_nod=9)
    L.face(c, "smile")
    shot(S, c, D, ((5.0, 3.0, 6.2), (1.9, -.8, 5.35), 38), ((4.0, 3.6, 6.0), (1.9, -.8, 5.3), 38))
    F.light((.2, 4.2, 5.2), "#e6dcff", [[0, 0], [a - .02, 0], [a, 130], [D, 150]], .6)
    F.sfx(.0, "door_open", .6); F.sfx(r + .1, "door_close", .5); F.sfx(b, "sparkle", .25)


@seg("house_talk", t_andb, t_nothing, "xmas_house", look="xm_house", snow=DUST)
def _(F):
    S, D = F.S, F.D
    house_light(F)
    L = F.actor("xm_luna", -1.2, -1.2, -62, "worried"); N = F.actor("noah", 3.0, -.4, 78, "shock")
    m = F.t(T(w("noah", 1), -.1))
    P(N, .1, .3, arms_swing=40, arms_raise=16, torso_pitch=-9)
    slide(N, [(0, 2.9, -.4, 78), (.1, 2.9, -.4, 78), (.55, 4.1, -.3, 78), (D, 4.1, -.3, 78)])
    P(L, .5, .4, larm_swing=48, larm_raise=6, head_tilt=8)             # an open hand: I won't hurt you
    P(L, 1.5, .4, arms_swing=10, head_nod=12); L.face(1.4, "sad")
    shot(S, 0, m, ((1.4, 9.0, 3.8), (1.5, -1, 4.0), 64), ((1.3, 8.2, 3.7), (1.5, -1, 4.0), 62), fit=(L, N), lim=1.03)
    N.face(m, "shock"); N.face(m + .9, "sad")
    P(N, m + .3, .6, arms_swing=0, arms_raise=0, torso_pitch=4, head_tilt=6)
    shot(S, m, D, ((-1.5, 4.4, 4.0), (4.0, -.3, 4.2), 42), ((-.3, 3.4, 4.1), (4.0, -.3, 4.3), 40))


t_from = T(w("from", 0), -.05)


@seg("house_laugh", t_nothing, T(w("every"), -.1), "xmas_house", look="xm_house", snow=DUST)
def _(F):
    S, D = F.S, F.D
    house_light(F, 1.15); F.light((0, 5, 6), "#ffd0a0", [[0, 0], [D, 520]], 1.0)
    L = F.actor("xm_luna", -2.1, -1.6, -40, "neutral"); N = F.actor("noah", 2.1, -1.4, 40, "worried")
    m = F.t(t_from) + .05
    P(L, .25, .3, arms_swing=138, arms_raise=24, torso_pitch=10, head_tilt=-8, ease="out"); L.face(.3, "grin")   # "roar!" with claw hands
    for k in range(4): P(L, .7 + k * .22, .14, arms_swing=128 if k % 2 else 142)
    N.face(.42, "shock"); P(N, .42, .16, torso_pitch=-10, arms_raise=22)
    P(N, m - .1, .3, torso_pitch=0, arms_raise=4); N.face(m - .1, "joy")
    P(L, m - .15, .35, arms_swing=10, arms_raise=4, torso_pitch=4, head_tilt=9); L.face(m, "joy")
    @N.layer
    def lol(a, t): return {} if t < m else {"torso.pitch": 4 * abs(math.sin((t - m) * 9)), "head.nod": -6 * abs(math.sin((t - m) * 9))}
    @L.layer
    def lol2(a, t): return {} if t < m else {"torso.pitch": 3 * abs(math.sin((t - m) * 10 + 1)), "larm.swing": min(1, (t - m) * 4) * 88, "larm.raise": -min(1, (t - m) * 4) * 22}
    shot(S, 0, m, ((3.8, 4.6, 4.8), (-1.9, -1.6, 4.2), 44), ((3.0, 5.0, 4.4), (-1.6, -1.6, 4.2), 44))
    shot(S, m, D, ((-3.0, 8.0, 3.2), (.1, -1.6, 3.8), 62), ((-.8, 7.6, 3.6), (.1, -1.6, 3.8), 60), fit=(L, N), lim=1.0)
    F.sfx(.3, "pop", .3)


# ================================================================== 5. the secret nights
t_ev, t_see, t_exch, t_watch, t_dream, t_until = T(w("every"), -.1), T(w("border", 1), .25), T(w("exchanged") - 1, -.1), T(w("watched"), -.1), T(w("dreamed") - 1, -.1), T(w("until"), -.1)


@seg("sneak", t_ev, t_exch, "xmas_crack", look="xm_night", snow=SNOW, stars=True, aurora=.35, mist=[[0, -10, 0, 60, 8, .4, "#8f9be6"]])
def _(F):
    S, D = F.S, F.D
    m = F.t(t_see)
    N = F.actor("noah", 12.5, 17, 90, "sus")
    L = F.actor("xm_luna", 1.2, 4.0, -30, "smile")
    e = m + .95
    slide(N, [(0, 16.5, 15.5, 90 + 32), (m, 7.6, 10.0, 122), (e, 4.9, 6.0, 128), (D, 4.9, 6.0, 122)])
    v = math.hypot(8.9, 5.5) / m
    stride(N, 0, m, v, amp=26, arms=12, lean=9); stride(N, m, e, 5.0, amp=36, arms=30, lean=5)
    P(N, .4, .25, head_turn=52); P(N, 1.05, .25, head_turn=-44); P(N, 1.7, .25, head_turn=0); N.face(1.7, "smile"); N.face(m, "joy")
    L.key(0, {"root.yaw": -52}); A.wave(L, m + .05, side="r", n=2, face="joy", scene=S)
    J.hop(L, m + 1.25, scene=S)
    shot(S, 0, m, ((7.6, 19.0, 1.9), (15.6, 14.9, 3.6), 48), ((.6, 14.2, 2.4), (7.4, 9.8, 3.8), 46), roll=(2, 0))
    shot(S, m, D, ((-1.6, 16.5, 3.8), (2.4, 4.6, 4.0), 48), ((-.6, 18.0, 4.0), (2.9, 5.0, 3.9), 48))
    F.light((6, 13, 7), "#ffd9b0", 800, 1.2); F.light((-7, 9, 7), "#b99bff", 700, 1.2)


def bench(F, gifts=False, yn=0, yl=0):
    """Noah and Luna on the log, hand in hand."""
    out = []
    for n, x, f in (("noah", 2.05, "smile"), ("xm_luna", -2.05, "smile")):
        a = F.actor(n, x, 7.9, 0, f)
        a.key(-.5, {"root.z": 1.46, "legs.swing": 88, "torso.pitch": 2, "arms.swing": 14, "legs.raise": 2})
        a.ch["root.z"].default = 0
        out.append(a)
    return out


@seg("gifts", t_exch, t_watch, "xmas_crack", look="xm_night", snow=SNOW, stars=True, aurora=.35)
def _(F):
    S, D = F.S, F.D
    N = F.actor("noah", 2.4, 11.6, 84, "joy"); L = F.actor("xm_luna", -2.4, 11.6, -84, "joy")
    m = D * .55
    P(N, 0, .02, arms_swing=78, arms_raise=-6); P(L, 0, .02, arms_swing=70, arms_raise=-6)
    g0 = lambda a, t, k: tuple((hand(a, "l", t)[i] + hand(a, "r", t)[i]) / 2 for i in range(3))
    def red(t):
        p, q = g0(N, t, 0), g0(L, t, 0)
        u = max(0, min(1, (t - .15) / .5)); u = u * u * (3 - 2 * u)
        x = p[0] - .55 + (q[0] + .55 - p[0] + .55) * u
        return (x, 11.6, p[2] + (q[2] - p[2]) * u - .6, 0, 0, 0)
    # both hands on the box: arms turned inward to its sides, all the time
    def grip(a, side, wide):
        def tg(t):
            y = math.radians(a.value("root.yaw", t)); f = (-math.sin(y), math.cos(y)); r = (math.cos(y), math.sin(y)); e = 1 if side == "r" else -1
            x0, y0 = a.value("root.x", t), a.value("root.y", t); w = wide(t)
            return (x0 + f[0] * 2.1 + r[0] * w * e, y0 + f[1] * 2.1 + r[1] * w * e, 3.45)
        reach(a, side, tg, 0, D + 1, .01)
    for q in (N, L):
        q._dur = D
        for sd in "lr": grip(q, sd, lambda t: .7 if t < m else 1.05)
    slide(N, [(0, 2.4, 11.6), (.25, 2.0, 11.6), (.7, 2.0, 11.6), (m - .002, 2.4, 11.6)]); slide(L, [(0, -2.4, 11.6), (.25, -2.0, 11.6), (.7, -2.0, 11.6), (m - .002, -2.4, 11.6)])
    P(N, .1, .4, torso_pitch=10); P(L, .1, .35, torso_pitch=8); P(L, .6, .3, torso_pitch=-3, face="love"); P(N, .6, .3, torso_pitch=0)
    F.item_fn("gift_red", red, t=(-1, m), scale=1.0)
    shot(S, 0, m, ((-1.4, 21.4, 4.2), (0, 11.6, 3.6), 44), ((.4, 20.0, 4.0), (0, 11.6, 3.6), 43), fit=(L, N))
    # reverse: both face us, each with the other's present
    for a, x, y in ((N, 1.9, -14), (L, -1.9, 14)):
        a.key(m - .001, {"root.yaw": a.value("root.yaw", 0)}, "linear"); a.key(m, {"root.x": x, "root.yaw": y}, "linear")
    a = N; N.key(m - .001, {"root.x": 2.4}, "linear"); L.key(m - .001, {"root.x": -2.4}, "linear")
    for q in (N, L):
        q.key(m, {"torso.pitch": 0, "arms.swing": 74, "arms.raise": -8}, "linear"); q.face(m, "joy")
        q.spring["root.yaw"] = None
        P(q, m + .1, .3, head_tilt=9 if q is N else -9, head_turn=16 if q is N else -16)
        F.item("gift_purple" if q is N else "gift_red", q, "Torso", (0, 2.0, -.45), t=(m, 9), scale=1.0)
    shot(S, m, D, ((0, 18.6, 5.0), (0, 11.6, 3.9), 42), ((0, 17.4, 4.8), (0, 11.6, 4.0), 42), roll=(-3, 1), fit=(L, N))
    F.light((3, 18, 7), "#ffd9b0", 1000, 1.2); F.light((-5, 16, 7), "#b99bff", 700, 1.2)
    F.sfx(.45, "sparkle", .3); F.sfx(m, "ui_pop", .2)


@seg("snowfall_aurora", t_watch, t_until, "xmas_crack", look="xm_night", snow=dict(SNOW, n=1900, wind=[.5, .2, -2.2]), stars=True, aurora=[[0, .5], [1.4, .7], [2.6, 1.25]])
def _(F):
    S, D = F.S, F.D
    m = F.t(t_dream)
    N, L = bench(F)
    clasp(F, N, "l", L, "r", -1, m, fwd=60, ramp=.01); clasp(F, N, "r", L, "l", m, D + 1, fwd=25, ramp=.01)
    P(N, .1, .5, head_nod=-22, head_turn=6); P(L, .2, .5, head_nod=-24, head_turn=-8); L.face(.3, "joy")
    P(L, m - .02, .02, head_turn=0); P(L, m + .5, .9, head_tilt=-15, torso_roll=-5, head_nod=-10); P(N, m + .9, .6, head_turn=-52, head_nod=0); P(L, m + 1.5, .5, head_turn=34)
    for q in (N, L):
        q.spring["root.yaw"] = None; q.key(m - .001, {"root.yaw": 0}, "linear"); q.key(m, {"root.yaw": 180}, "linear")
    P(N, m - .02, .02, head_turn=10, head_nod=-20)
    shot(S, 0, m, ((-2.6, 16.0, 2.6), (0, 7.8, 4.4), 44), ((-1.4, 15.0, 2.9), (0, 7.8, 4.9), 43), fit=(L, N))
    shot(S, m, D, ((1.4, 21.5, 3.0), (0, 0, 9.5), 54), ((-.6, 19.5, 3.4), (0, 0, 9.8), 54), ease="smooth", fit=(L, N))
    N.key(m, {"root.yaw": 180}, "linear") if False else None
    F.light((2, 14, 6), "#ffd9b0", [[0, 700], [m - .02, 700], [m, 120]], 1.2); F.light((-5, 13, 7), "#a9b4ff", 500, 1.2)


# ================================================================== 6. discovered
t_guards, t_lcap, t_ncap = T(139, -.15), T(142, -.1), T(146, -.12)
REDSNOW = dict(SNOW)


@seg("discovered", t_until, t_ncap, "xmas_crack", look="xm_night", snow=dict(SNOW, wind=[4, 1, -4]), stars=True, mist=[[0, 26, 0, 60, 9, .4, "#c98a8a"]])
def _(F):
    S, D = F.S, F.D
    a, b = F.t(t_guards), F.t(t_lcap)
    N, L = bench(F)
    clasp(F, N, "l", L, "r", -1, a + .25, fwd=60)
    P(N, .1, .4, head_turn=-24); P(L, .1, .4, head_turn=24, head_tilt=8)
    s = .85
    for q, k in ((N, 1), (L, -1)):
        q.face(0, "love" if q is L else "smile"); q.face(s, "shock"); P(q, s, .16, head_turn=0, head_nod=-6, torso_pitch=-7, ease="out")
    F.light((3, 26, 7), "#ff3a28", [[0, 0], [s - .2, 0], [s + .1, 5200], [a, 6500], [b, 3500], [D, 3500]], 1.2, flicker=.2)
    F.light((-4, 14, 7), "#b9b4ff", 600, 1.2)
    shot(S, 0, a, ((.6, 14.4, 3.7), (0, 7.8, 4.6), 42), ((.2, 13.2, 3.9), (0, 7.8, 4.7), 42), fit=(N, L), lim=1.05)
    # the guards burst out of the dark
    v = 7.6
    gs = []
    for i, (x, y) in enumerate(((-4.5, 39), (.2, 36.5), (5, 39.5), (9, 43), (-9, 44))):
        g = F.actor("g%d" % i, x, y, 180, "furious", avatar=SG[i % 2])
        slide(g, [(0, x, y + 3, 180), (a, x, y, 180), (b - .001, x, y - v * (b - a), 180)])
        stride(g, a, b, v, amp=43, arms=8, lean=10, arm_mask="l"); g.talk = [(a, D)]
        P(g, a + .3, .3, rarm_swing=48); gs.append(g)
    shot(S, a, b, ((-1.0, 13.6, 2.3), (.6, 30, 4.6), 50), ((-.6, 12.6, 2.5), (.4, 24, 4.4), 50), roll=(-5, 4))
    # Luna dragged away, Noah held back: side view
    for q in (N, L):
        q.key(b - .001, {"root.z": 1.46, "legs.swing": 88, "root.x": q.value("root.x", 0), "root.y": 7.9, "root.yaw": 0}, "linear")
        q.spring["lleg"] = q.spring["rleg"] = None; q.spring["root.z"] = None; q.spring["root.yaw"] = None
    y0 = 14.0
    sl = 2.2
    N.key(b, {"root.z": 0, "legs.swing": 0, "root.x": 4.0, "root.y": y0, "root.yaw": 88, "torso.pitch": 14, "head.nod": -8, "head.turn": 0, "legs.raise": 5}, "linear")
    L.key(b, {"root.z": 0, "legs.swing": 0, "root.x": -.6, "root.y": y0, "root.yaw": -88, "torso.pitch": 12, "head.nod": -6, "head.turn": 0, "head.tilt": 0, "legs.raise": 4}, "linear")
    L.key(D, {"root.x": -.6 - sl * (D - b)}, "linear"); N.key(D, {"root.x": 4.0 + .8}, "linear")
    N.face(b, "scream"); L.face(b, "scream"); L.face(b + .8, "cry")
    P(N, b - .02, .02, rarm_swing=94, larm_swing=70); P(L, b - .02, .02, rarm_swing=70, larm_swing=94)
    stride(L, b + .05, D, sl, amp=16, arms=0, lean=0, arm_mask=""); stride(N, b + .05, D, 1.2, amp=14, arms=0, lean=0, arm_mask="")
    for i, (g, x, y, yaw, vx) in enumerate(((gs[0], -2.6, y0 - 2.6, -74, -sl), (gs[1], -3.4, y0 + 2.3, -104, -sl), (gs[2], 6.4, y0 - 2.4, 70, .35), (gs[3], 6.9, y0 + 2.2, 104, .35), (gs[4], 11, y0 - 6, 90, 0))):
        g.key(b, {"root.x": x, "root.y": y, "root.yaw": yaw, "torso.pitch": -5, "rarm.swing": 62}, "linear")
        g.key(D, {"root.x": x + vx * (D - b)}, "linear")
        g.face(b, "angry")
        g._dur = D
    reach(gs[0], "l", lambda t: tuple(p + o for p, o in zip(shoulder(L, "r", t), (0, -.2, -.5))), b, D + 1, .01)
    reach(gs[1], "l" if False else "l", lambda t: tuple(p + o for p, o in zip(shoulder(L, "l", t), (0, .3, -.5))), b, D + 1, .01)
    reach(gs[2], "l", lambda t: tuple(p + o for p, o in zip(shoulder(N, "l", t), (.2, -.2, -.5))), b, D + 1, .01)
    reach(gs[3], "l", lambda t: tuple(p + o for p, o in zip(shoulder(N, "r", t), (.2, .3, -.5))), b, D + 1, .01)
    F.light((0, 24, 8), "#ffb08a", [[0, 0], [b - .01, 0], [b, 2200], [D, 2200]], 1.5)
    F.S.contacts = getattr(S, "contacts", []) + [((g.name, q.name), b, D) for g in gs for q in (N, L)]
    shot(S, b, D, ((2.4, y0 + 13.5, 3.4), (1.4, y0, 4.0), 48), ((-.6, y0 + 12.6, 3.2), (.6, y0, 4.0), 48), roll=(4, -3), fit=(N, L), lim=1.02)
    F.sfx(s, "xm_sting", .5); F.sfx(a, "xm_shout", .35); F.sfx(b, "cloth", .5); F.sfx(b + .1, "metal", .3)


# ================================================================== 7. the throne room
t_warn, t_other, t_refuse, t_aband, t_xmas = T(151, -.12), T(w("from", 1), -.05), T(166, -.12), T(w("refused"), .55), T(172, -.12)
TH = dict(look="xm_throne", snow=dict(n=160, box=[40, 40, 26], size=.03, wind=[.1, .1, -.3], color="#ffd98a", glow=1.6))


def court(F, face="angry"):
    pts = [(s * 11.5, y) for s in (-1, 1) for y in range(-14, 34, 6)]
    F.crowd(SG, [(x, y, 90 if x > 0 else -90) for x, y in pts], "rest", face, jit=.05)


@seg("throne_wide", t_ncap, t_warn, "xmas_throne", **TH)
def _(F):
    S, D = F.S, F.D
    court(F)
    K = F.actor("xm_santa", 0, -29.4, 0, "angry", scale=1.25, z=3.0, arm=62)
    v = 3.4
    N = F.actor("noah", 0, 6, 180, "worried"); g1 = F.actor("g1", 4.2, 7.6, 180, "angry", avatar=SG[0]); g2 = F.actor("g2", -4.2, 7.6, 180, "angry", avatar=SG[1])
    for a, x, y in ((N, 0, 6), (g1, 4.2, 7.6), (g2, -4.2, 7.6)):
        slide(a, [(0, x, y, 180), (D, x, y - v * D, 180)]); stride(a, 0, D, v, amp=27, arms=10, lean=3, arm_mask="l")
    P(N, 0, .02, head_nod=12)
    m = D * .62
    shot(S, 0, m, ((-6.5, 26, 19.5), (0, -20, 9), 58), ((-3.0, 19, 9.5), (0, -20, 9), 56), ease="smooth")
    shot(S, m, D, ((2.6, -14, 4.6), (0, -2, 4.1), 48), ((2.0, -12.6, 4.3), (0, -3, 4.1), 46))
    F.light((3, -12, 9), "#ffe0b4", [[0, 0], [m - .01, 0], [m, 1100]], 1.5)
    F.sfx(0, "xm_boom", .35); F.sfx(0, "door_open", .3)


@seg("throne_warn", t_warn, t_refuse, "xmas_throne", **TH)
def _(F):
    S, D = F.S, F.D
    court(F)
    m = F.t(t_other)
    K = F.actor("xm_santa", 0, -26.2, 0, "furious", scale=1.25, z=3.0, arm=62)
    N = F.actor("noah", 0, -9.5, 180, "worried"); g1 = F.actor("g1", 4.4, -7.0, 180, "angry", avatar=SG[0]); g2 = F.actor("g2", -4.4, -7.0, 180, "angry", avatar=SG[1])
    K.talk = [(0, D)]
    P(K, .25, .2, larm_swing=84, larm_raise=-4, torso_pitch=9, ease="out")
    for k in range(6): P(K, .75 + k * .3, .13, larm_swing=72 if k % 2 == 0 else 88, head_nod=8 if k % 2 == 0 else 2)
    P(N, m, .3, head_nod=16, arms_swing=6); N.face(m, "sad"); N.face(m + 1.1, "teary"); P(N, m + 1.0, .5, head_nod=-8)
    shot(S, 0, m, ((2.4, -13.6, 2.6), (0, -26.2, 8.0), 44), ((1.4, -16.2, 3.4), (0, -26.2, 8.6), 44), roll=(3, -1))
    shot(S, m, D, ((-3.2, -19.5, 8.6), (0, -9.4, 4.0), 40), ((-2.2, -17.4, 7.0), (0, -9.4, 4.2), 38))
    F.light((-4, -15, 9), "#ffdcae", 500, 1.2)
    F.sfx(.3, "xm_boom", .25)


@seg("throne_refuse", t_refuse, t_xmas, "xmas_throne", **TH)
def _(F):
    S, D = F.S, F.D
    court(F)
    K = F.actor("xm_santa", 0, -26.2, 0, "angry", scale=1.25, z=3.0, arm=62)
    N = F.actor("noah", 0, -9.5, 180, "sad"); g1 = F.actor("g1", 7.4, -6.0, 180, "angry", avatar=SG[0]); g2 = F.actor("g2", -7.4, -6.0, 180, "angry", avatar=SG[1])
    m = F.t(t_aband)
    P(N, 0, .02, head_nod=20)
    P(N, .2, .35, head_nod=-6, torso_pitch=-3); N.face(.35, "angry")
    slide(N, [(0, 0, -9.5, 180), (.5, 0, -9.5, 180), (.95, 0, -11.9, 180), (D, 0, -11.9, 180)]); stride(N, .5, .95, 5.3, amp=30, arms=20, lean=4)
    P(N, .95, .3, rarm_swing=68, rarm_raise=-34)                       # fist to the heart
    for k in range(3): P(N, m - .1 + k * .2, .16, head_turn=(18, -18, 0)[k])
    N.talk = [(.6, D)]
    shot(S, 0, m, ((2.8, -19.6, 2.8), (0, -10.6, 4.1), 44), ((1.9, -18.6, 3.1), (0, -11.6, 4.3), 42), roll=(-2, 0))
    # over Noah's shoulder: the king is taken aback
    K.face(m, "shock"); P(K, m + .1, .2, torso_pitch=-8, head_nod=-4); K.face(m + .75, "furious"); P(K, m + .75, .3, torso_pitch=6)
    shot(S, m, D, ((3.0, -5.0, 5.6), (.5, -26.2, 7.0), 40), ((2.6, -6.0, 5.2), (.4, -26.2, 7.4), 38))
    F.light((-4, -16, 9), "#ffdcae", 600, 1.2)


# ================================================================== 8-9. Christmas morning
t_arm, t_ran, t_hold, t_thats, t_drop, t_simm, t_stop = T(w("both") , -.12), T(w("ran") - 1, -.1), T(w("holding"), -.1), T(188, -.1), T(w("dropped"), .3), T(194, -.1), T(w("stop"), -.1)
DAWN = dict(look="xm_dawn", stage={"wall": "gap", "y1": 60}, snow=dict(SNOW, n=1500), mist=[[0, -13, 0, 90, 7, .4, "#ffd9cf"]])
clear = lambda x, y: abs(x) < 12


def kings(F, sx=9.0, y=0.0, fs="angry", fk="angry"):
    s = F.actor("xm_santa", sx, y, 90, fs, scale=1.25, arm=62); k = F.actor("xm_krampus", -sx, y, -90, fk, scale=1.3, arm=62)
    return s, k


@seg("dawn_armies", t_xmas, t_ran, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6)
    s, k = kings(F)
    a = F.t(T(w("armies"), .35)); b = a + (D - a) * .5
    shot(S, 0, a, ((17, 62, 46), (0, -24, 6), 54), ((9, 40, 13), (0, -24, 9), 54), ease="smooth")
    shot(S, a, b, ((-1.6, -2.6, 3.0), (9, 0, 5.6), 44), ((-.4, -2.2, 3.2), (9, 0, 5.8), 42), roll=(-2, -2))
    shot(S, b, D, ((1.6, 3.4, 3.0), (-9, 0, 5.8), 46), ((.4, 2.8, 3.2), (-9, 0, 6.0), 44), roll=(2, 2))
    P(s, a - .1, .5, head_nod=6); P(k, b - .1, .5, head_nod=8)
    F.light((5, 8, 7), "#ffe2c0", 700, 1.5); F.light((-5, 8, 7), "#e3c8ff", 900, 1.5)
    F.sfx(0, "xm_drum", .5); F.sfx(a, "metal", .2)


def pair(F, fx=2.2, y=2.0, yaw=0, face="worried"):
    N = F.actor("noah", fx, y, yaw, face); L = F.actor("xm_luna", -fx, y, yaw, face)
    return N, L


@seg("run_between", t_ran, t_thats, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    armies(F, -30, 74, nx=5, x0=8.6, dy=4.4)
    s, k = kings(F)
    m = F.t(t_hold)
    N, L = pair(F, yaw=180)                                          # they run toward -y, so Noah is on screen right
    v = 11.5
    for a, x in ((N, 2.2), (L, -2.2)):
        slide(a, [(0, x, 46, 180), (D, x, 46 - v * D, 180)])
        a.key(0, {"head.turn": 0})
    stride(N, 0, D, v, amp=43, arms=34, lean=10, arm_mask="l"); stride(L, 0, D, v, amp=43, arms=34, lean=10, arm_mask="r")
    clasp(F, N, "r", L, "l", -1, D + 1, fwd=lambda t: 8 * math.sin(t * 9))
    P(N, .5, .3, head_turn=30); P(N, 1.0, .3, head_turn=0); P(L, .7, .3, head_turn=-28); P(L, 1.2, .3, head_turn=0)
    yy = lambda t: 46 - v * t
    shot(S, 0, m, ((3.4, yy(0) - 15, 5.0), (0, yy(0), 4.0), 50), ((1.2, yy(m) - 12, 3.2), (0, yy(m), 4.0), 48), fit=(N, L))
    shot(S, m, D, ((-1.2, yy(m) - 9.0, 2.2), (0, yy(m), 2.6), 40), ((-4.4, yy(D) - 14.0, 3.6), (0, yy(D), 3.9), 48))
    F.light((3, -9, 5), "#ffe6cc", 900, 1.2, on=N)
    F.sfx(0, "whoosh", .3)


@seg("necklace_falls", t_thats, t_simm, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6)
    s, k = kings(F)
    N, L = pair(F, 2.2, 2.0, 0, "worried")
    m = F.t(t_drop)
    slip = m - .28
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=6)
    P(N, .1, .25, head_turn=42, rarm_swing=66, rarm_raise=18); P(L, .2, .25, head_turn=-42)
    P(L, slip, .15, head_turn=0, head_nod=22); L.face(slip, "shock")
    F.hide(L, "NECKLACE", slip, 99)
    gx, gy = -2.2, 3.7
    def drop(t):
        z = max(.16, 3.1 - 11 * max(0, t - slip) ** 2) if t < m else max(.16, 3.7 - 4.4 * (t - m) - 2.5 * (t - m) ** 2)
        a = 0 if z <= .17 else 1
        return (gx, gy, z, 80 * a + 200 * a * (t - slip), 40 * a * math.sin(t * 9), 160 * t if a else 25)
    F.item_fn("necklace", drop, t=(slip, 99), scale=.95)
    shot(S, 0, m, ((-3.6, 14.2, 3.4), (0, 2, 4.0), 44), ((-2.8, 12.6, 3.4), (-.3, 2, 3.8), 44), fit=(N, L))
    hit = m + .60
    shot(S, m, D, ((-1.4, 8.4, 1.6), (gx, gy, 2.0), 38), ((-1.7, 7.4, 1.7), (gx - .1, gy + .1, .2), 38), ease="out", roll=(-3, 3))
    F.f["puffs"].append(dict(t=hit, pos=[gx, gy, .1], n=26, size=.11, spread=.75, life=.7, rise=.35, color="#ffffff"))
    F.f["bursts"].append(dict(t=hit, pos=[gx, gy, .25], n=16, color="#bfe4ff", speed=2.6, life=.8, size=.05, grav=1.0))
    F.light((1, 9, 6), "#ffe6cc", 800, 1.2)
    F.sfx(slip, "ding", .35); F.sfx(hit, "sparkle", .4)


@seg("santa_stop", t_simm, T(201, -.1), "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    m = F.t(T(w("army"), .2))
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6, poses=[[m, "rest"]], face="worried")
    s, k = kings(F)
    N, L = pair(F, 2.2, 2.0, 0, "shock")
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=6); F.hide(L, "NECKLACE")
    s.face(0, "shock"); s.face(.5, "scream"); s.talk = [(.5, 2)]
    P(s, .4, .16, larm_raise=14, larm_swing=92, torso_pitch=5, ease="out"); P(s, .4, .2, head_nod=-6)
    F.item_fn("necklace", lambda t: (-2.2, 3.7, .16, 0, 0, 25), scale=.95)
    shot(S, 0, m, ((-2.8, -2.6, 3.2), (9.2, .2, 5.4), 48), ((-1.0, -2.0, 3.4), (9.2, .2, 5.6), 46), ease="out")
    shot(S, m, D, ((-4, 27, 9), (4, -2, 6.2), 52), ((-3, 23, 7.5), (4, -2, 6.4), 50), fit=(s, N, L))
    F.light((4, 7, 7), "#ffe2c0", 900, 1.4)
    F.sfx(.4, "xm_boom", .5); F.sfx(m, "metal", .3); F.sfx(m + .15, "metal", .2)


# ================================================================== 10. the truth
t_rec, t_bel, t_dis, t_kr, t_hehad, t_raised, t_luwas, t_forc, t_lie, t_low, t_did, t_first = (T(w("recognized") - 1, -.1), T(w("belonged", 1) - 1, -.1), T(w("disappeared") - 2, -.1),
    T(w("finally") - 1, -.1), T(w("rescued") - 2, -.1), T(w("raised") - 1, -.1), T(w("descendant") - 3, -.1), T(w("centuries") - 1, -.1), T(w("fighting"), -.1), T(w("lowered") - 1, -.12), T(w("did") - 1, -.1), T(258, -.12))


@seg("recognized", t_rec, t_bel, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6, pose="rest", face="worried")
    k = F.actor("xm_krampus", -9, 0, -90, "worried", scale=1.3, arm=62)
    N, L = pair(F, 2.2, 1.2, 0, "worried")
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=6); F.hide(L, "NECKLACE")
    s = F.actor("xm_santa", 2.6, 6.4, 100, "shock", scale=1.25, arm=62)
    # one knee in the snow, reaching for it, then holding it up to his eyes
    P(s, 0, .02, lleg_swing=62, rleg_swing=-62, torso_pitch=20, head_nod=20, larm_swing=62)
    P(s, .15, .55, larm_swing=112, larm_raise=-8, torso_pitch=6, head_nod=2)
    base = s.sample
    def planted(t):                                                  # both boots rest exactly on the snow
        o = base(t); w = max(abs(o["lleg.swing"]), abs(o["rleg.swing"])); th = math.radians(w)
        o["root.z"] = -.46 * max(0, 2 - 2 * math.cos(th) - .5 * math.sin(th)); return o
    s.sample = planted
    s.face(.75, "teary")
    P(s, 0, .02, rarm_swing=0, rarm_raise=20)
    def hang(t):
        h = hand(s, "l", t)
        return (h[0] - .15, h[1] + .55, max(.25, h[2] - 1.05), 90, 0, 205 + 10 * math.sin(t * 5))
    F.item_fn("necklace", hang, scale=.85)
    shot(S, 0, D, ((-7.0, 12.8, 2.4), (.8, 6.2, 3.0), 46), ((-5.8, 12.0, 3.2), (1.1, 6.2, 3.9), 43), ease="smooth")
    F.light((-3, 11, 6), "#ffe2c0", 800, 1.2); F.light((-1, 8, 2.5), "#a8dcff", 120, .4)
    F.sfx(.1, "sparkle", .3)


FLASH = dict(snow=dict(n=700, box=[36, 36, 22], size=.06, wind=[3, 1, 1.6], color="#ffb060", glow=2.5))


@seg("flash_daughter", t_bel, t_dis, "xmas_throne", look="xm_throne", snow=dict(n=500, box=[34, 34, 22], size=.05, wind=[.2, .1, -.8], color="#ffe0a0", glow=2.0))
def _(F):
    S, D = F.S, F.D
    F.look(sat=.72, bloom=1.0, lift=(.05, .035, .01))
    s = F.actor("xm_santa", 2.4, -8, 0, "smile", scale=1.25, arm=0); F.hide(s, "WEAPON")
    d = F.actor("xm_daughter", -1.45, -7.7, 0, "joy", scale=.76)
    clasp(F, s, "l", d, "r", -1, D + 1, fwd=20)
    P(s, .2, .6, head_turn=30, head_nod=22, torso_roll=-3); P(d, .5, .4, head_nod=-20, head_turn=-26)
    shot(S, 0, D, ((-4.4, 3.8, 3.0), (.4, -8, 4.4), 46), ((-3.0, 1.6, 2.8), (.4, -8, 4.1), 44), fit=(s, d))
    F.light((-3, 1, 6), "#ffd9a8", 900, 1.4)
    F.sfx(0, "xm_flash", .4)


@seg("flash_lost", t_dis, t_kr, "xmas_crack", stage={"log": False}, look="xm_flash", **FLASH, mist=[[0, 2, 0, 60, 14, .35, "#d99060"], [0, 24, 0, 60, 10, .5, "#c07a55"]])
def _(F):
    S, D = F.S, F.D
    d = F.actor("xm_daughter", 0, 15, 180, "cry", scale=.76)
    v = 3.0
    slide(d, [(0, 1.0, 17, 176), (D, .4, 17 - v * D, 176)]); stride(d, 0, D, v / .76, amp=27, arms=0, lean=6, arm_mask="")
    P(d, 0, .02, arms_swing=70, arms_raise=-26); P(d, .5, .3, head_turn=36); P(d, 1.2, .3, head_turn=-30); d.face(1.1, "terror")
    shot(S, 0, D, ((-2.8, 3.8, 2.0), (.6, 16, 3.4), 44), ((-1.6, .2, 3.6), (.3, 11, 4.6), 50), roll=(3, -2))
    for t, x, y in ((.15, -8, 24), (.75, 10, 21), (1.35, -11, 16), (1.75, 7, 27)):
        F.f["bursts"].append(dict(t=t, pos=[x, y, 2], color="#ff9a4a", n=50, speed=15, life=.9, size=.4, grav=7)); F.f["puffs"].append(dict(t=t, pos=[x, y, 1], n=12, size=2.4, spread=4.5, life=1.3, color="#8a6a60", rise=5))
        F.f["lights"].append(dict(pos=[x, y, 4], color="#ff8a3a", radius=1, keys=[[0, 0], [t - .02, 0], [t + .05, 5000], [t + .5, 0]])); F.sfx(t, "thud", .5)


@seg("krampus_speaks", t_kr, t_hehad, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6, pose="rest", face="worried")
    k = F.actor("xm_krampus", -9, 2.5, -80, "sad", scale=1.3, arm=62)
    s = F.actor("xm_santa", 3.4, 4.2, 98, "shock", scale=1.25, arm=62)
    N, L = pair(F, 2.2, -2.0, 0, "worried"); 
    for a, y in ((N, 20), (L, 40)): a.ch["root.yaw"].default = y
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=6); F.hide(L, "NECKLACE")
    P(k, 0, .02, head_nod=24); P(k, .3, .6, head_nod=0, torso_pitch=4)
    P(k, .5, .4, larm_swing=70, larm_raise=-32)                        # hand on his heart
    P(k, 1.5, .4, larm_swing=52, larm_raise=14)
    k.talk = [(.6, D)]
    shot(S, 0, D, ((-2.2, 7.8, 5.0), (-9, 2.5, 5.7), 40), ((-3.6, 6.2, 5.6), (-9, 2.5, 6.1), 38), ease="smooth")
    F.light((-3, 8, 7), "#ffe0ff", 800, 1.2)


@seg("flash_rescue", t_hehad, t_raised, "xmas_crack", stage={"log": False}, look="xm_flash", **FLASH, mist=[[0, -20, 0, 70, 14, .7, "#d99060"]])
def _(F):
    S, D = F.S, F.D
    d = F.actor("xm_daughter", .2, 14.4, 8, "terror", scale=.76)
    P(d, 0, .02, arms_swing=120, arms_raise=-10, torso_pitch=16, head_nod=8)
    k = F.actor("xm_krampus", 0, 10.4, 0, "furious", scale=1.3, arm=0); F.hide(k, "WEAPON")
    g = .75
    slide(k, [(0, -3.5, 3.0, -25), (g, -.1, 10.6, -20), (g + .15, 0, 11.0, 0), (D, 0, 11.0, 0)]); stride(k, 0, g, 8.6, amp=40, arms=20, lean=10, arm_mask="")
    P(k, 0, .02, arms_swing=30, arms_raise=20)
    P(k, g - .15, .2, arms_swing=76, arms_raise=4, torso_pitch=22, ease="out"); k.face(g, "angry"); k.face(g + 1.0, "worried"); P(k, g + .9, .4, head_nod=20)
    d.face(g + .7, "teary"); P(d, g + .7, .4, arms_swing=30, torso_pitch=0, head_nod=-14)
    for t, x, y in ((.1, 9, 2), (g + .2, -6, 5.5), (g + .75, 7, 4), (g + 1.3, -9, 2)):
        F.f["bursts"].append(dict(t=t, pos=[x, y, 3], color="#ff9a4a", n=60, speed=17, life=.9, size=.42, grav=7)); F.f["puffs"].append(dict(t=t, pos=[x, y, 1], n=12, size=2.6, spread=5, life=1.3, color="#8a6a60", rise=5))
        F.f["lights"].append(dict(pos=[x, y, 4], color="#ff8a3a", radius=1, keys=[[0, 0], [t - .02, 0], [t + .05, 6000], [t + .5, 0]])); F.sfx(t, "thud", .5)
    F.f["shots"] += [dict(t0=.1, t1=g + .2, p0=[-26, -10, 20], p1=[-6, 5.5, 3], h=8, color="#ff7a3a", size=.9)]
    F.S.contacts = [((d.name, k.name), 0, D)]
    m = D * .5
    shot(S, 0, m, ((6.5, 24, 2.0), (-.6, 9, 4.4), 48), ((4.6, 22.4, 2.0), (0, 11, 4.6), 46), roll=(-4, 3))
    shot(S, m, D, ((-3.4, 20.2, 2.6), (0, 12.4, 4.0), 44), ((-2.2, 19.2, 3.0), (0, 12.4, 4.4), 42), fit=(d,))
    F.light((0, 20, 6), "#ffc090", 900, 1.2); F.sfx(0, "xm_flash", .4)


@seg("flash_raised", t_raised, t_luwas, "xmas_street", look="xm_night", stage={"side": "krampus"}, snow=dict(SNOW, n=1000, color="#fff0d8"))
def _(F):
    S, D = F.S, F.D
    F.look(sat=.85, bloom=1.0, lift=(.05, .03, .05), exposure=.25)
    v = 3.6
    k = F.actor("xm_krampus", 7, .2, 90, "smile", scale=1.3, arm=0); F.hide(k, "WEAPON")
    d = F.actor("xm_daughter", 8, 4.7, 90, "joy", scale=.76)
    slide(k, [(0, 7, .2, 90), (D, 7 - v * D, .2, 90)]); slide(d, [(0, 7, 4.0, 90), (D, 7 - v * D, 4.0, 90)])
    stride(k, 0, D, v / 1.3, amp=24, arms=10, lean=2, arm_mask="l"); stride(d, 0, D, v / .76, amp=33, arms=20, lean=2, arm_mask="r")
    clasp(F, k, "r", d, "l", -1, D + 1, fwd=lambda t: 14 * math.sin(t * 6))
    P(k, .3, .5, head_turn=-34, head_nod=18); P(d, .4, .5, head_turn=30, head_nod=-22); d.key(0, {"root.z": 0})
    F.crowd(KC, [(-16, -3.4, -60), (-20, 2.6, -90), (-13, -4.6, -40), (-24, -1, -90)], "wave", "smile", jit=.2)
    shot(S, 0, D, ((-9.6, 9.6, 2.8), (5.6, 1.6, 4.2), 44), ((-13.0, 7.4, 2.8), (7 - v * D, 1.6, 4.3), 46), fit=(k, d))
    F.light((-3, 9, 7), "#ffd9c0", 1300, 1.4); F.sfx(0, "xm_flash", .3)


@seg("descendant", t_luwas, t_low, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    a, b = F.t(t_forc), F.t(t_lie)
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6, pose="rest", face="worried", skip=lambda x, y: 26 < y < 40 and abs(x) < 24)
    s, k = kings(F, 9.5, 3.0, "teary", "sad")
    N, L = pair(F, 2.2, 1.0, 0, "worried")
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=6)
    F.hide(L, "NECKLACE") 
    L.noblink = True; L.face(0, "shock"); P(L, .2, .3, larm_swing=74, larm_raise=-30); L.face(1.0, "teary"); P(L, 1.0, .6, head_nod=-8, head_tilt=-6)
    P(N, .3, .5, head_turn=36); N.face(.2, "shock")
    shot(S, 0, a, ((-4.0, 10.4, 4.4), (-1.6, 1, 4.3), 40), ((-3.2, 7.6, 4.6), (-2.0, 1, 4.5), 38))
    # both armies seen from high above, the couple alone in the middle
    shot(S, a, b, ((-20, 48, 42), (0, 2, 0), 48), ((8, 44, 34), (0, 2, 2), 46))
    # two soldiers, enemies this morning, look at each other
    g = F.actor("gs", 3.3, 33, 66, "angry", avatar=SG[0]); h = F.actor("gk", -3.3, 33, -66, "angry", avatar=KG[0])
    for q, sg in ((g, 1), (h, -1)):
        q.face(b + .35, "worried"); q.face(b + 1.1, "sad"); P(q, b + .3, .5, head_nod=10, rarm_swing=20); P(q, b + .9, .4, head_nod=2)
    shot(S, b, D, ((-1.8, 44.5, 4.6), (0, 33, 4.0), 44), ((.8, 43.6, 4.3), (0, 33, 4.0), 43), fit=(g, h), lim=1.05)
    F.light((-2, 9, 7), "#ffe6d8", 800, 1.3); F.light((0, 43, 8), "#ffe6d8", 900, 1.5)


# ================================================================== 11. the wall comes down
@seg("weapons_down", t_low, t_first, "xmas_town", **DAWN)
def _(F):
    S, D = F.S, F.D
    m = F.t(t_did)
    armies(F, -30, 56, nx=6, x0=12.5, dy=4.6, pose="rest", face="worried", poses=[[m + .5, "stand"]])
    s, k = kings(F, 8.5, 2.0, "sad", "sad")
    N, L = pair(F, 2.2, -11, 0, "worried"); clasp(F, N, "l", L, "r", -1, D + 1, fwd=6); F.hide(L, "NECKLACE")
    for a, t in ((s, .3), (k, m + .15)):
        P(a, t, .8, rarm_swing=12, rarm_raise=8, head_nod=14)
        F.f["weapon"][a.name] = [[t, 0], [t + .8, 112]]
        P(a, t + .9, .4, head_nod=0); a.face(t + 1.0, "smile")
    shot(S, 0, m, ((-1.8, -2.0, 3.2), (8.5, 2, 5.0), 48), ((-.4, -.8, 3.4), (8.5, 2, 5.4), 45))
    shot(S, m, D, ((-1.2, 8.8, 3.4), (-8.5, 2, 4.9), 48), ((-2.0, 7.6, 3.6), (-8.5, 2, 5.4), 45))
    F.light((0, 9, 7), "#ffe6d8", 900, 1.4)
    F.sfx(.5, "metal_heavy", .3); F.sfx(m + .4, "metal_heavy", .3)


t_wall, t_that = T(w("wall", 2), -.25), T(w("that", 1), -.25) if TM["words"][w("that", 1) + 1] == "Christmas" else T(271, -.25)


@seg("wall_falls", t_first, T(271, -.25), "xmas_town", look="xm_dawn", stage={"wall": "gap", "y1": 60}, snow=dict(SNOWF, n=1800))
def _(F):
    S, D = F.S, F.D
    m = F.t(t_wall) - .35
    t0 = .55
    F.f["wall_fall"] = dict(t0=t0, y0=-16, speed=70, dur=1.5)
    armies(F, -30, 60, nx=5, x0=12.5, dy=4.6, pose="stand", face="shock", poses=[[m + 1.0, "cheer"]])
    s, k = kings(F, 11.5, 1.0, "shock", "shock")
    s.key(0, {"rarm.swing": 12}); k.key(0, {"rarm.swing": 12}); F.f["weapon"] = {s.name: [[0, 112]], k.name: [[0, 112]]}
    for a, y in ((s, 150), (k, 210)): a.ch["root.yaw"].default = y
    N, L = pair(F, 2.2, 4.0, 180, "shock")
    for a, y in ((N, 150), (L, 172)): a.ch["root.yaw"].default = y
    clasp(F, N, "r", L, "l", -1, D + 1, fwd=6); F.hide(L, "NECKLACE")
    # low, from the wall's side: faces lit as it starts to sink; then the whole valley opens
    P(N, .3, .3, head_nod=-16); P(L, .35, .3, head_nod=-16); N.face(1.3, "joy"); L.face(1.4, "joy"); P(N, 1.3, .3, head_turn=-30); P(L, 1.4, .3, head_turn=42, head_nod=-4)
    shot(S, 0, m, ((-5.4, 16.0, 3.2), (1.0, -14, 13), 60), ((-4.4, 18.5, 4.2), (1.0, -14, 11), 60), roll=(-2, 1), fit=(N, L), lim=1.06)
    shot(S, m, D, ((30, 58, 40), (0, -70, 8), 56), ((0, 74, 62), (0, -80, 4), 58), ease="smooth")
    for i in range(18):
        y = -20 - 22 * i
        for q in (0, .35):
            F.f["puffs"].append(dict(t=t0 + abs(y + 16) / 70 + .55 + q, pos=[0, y, 1.5], n=16, size=6.5, spread=15, life=2.4, rise=8, color="#fbe6e6", alpha=.42))
    F.sfx(t0, "xm_rumble", .9, 4.5); F.sfx(m + .9, "xm_cheer", .5, 2.4)


# ================================================================== 12. peace
PARTY = dict(look="xm_party", stage={"wall": "none", "tree": True, "y1": 60}, snow=dict(SNOW, n=1500, wind=[.4, .2, -2.4]), stars=True)
t_he, t_peace = T(w("gave") - 1, -.12), T(w("peace"), -.12)


def party_crowd(F, near=10.0):
    import random
    r = random.Random(3)
    pts = []
    for ring, (R, n) in enumerate(((24, 30), (29, 36), (34, 40), (39, 44))):
        for i in range(n):
            a = 2 * math.pi * i / n + ring * .1
            x, y = math.cos(a) * R, -30 + math.sin(a) * R
            if y > -8 and abs(x) < near: continue
            pts.append((x, y, math.degrees(math.atan2(-(0 - x), (4 if y > -10 else -30) - y)) if y > -10 else math.degrees(math.atan2(x, -30 - y))))
    r.shuffle(pts)
    k = len(pts) // 3
    F.crowd([SC[0], KC[0], SC[1], KC[1], SC[3], KC[2], SG[0], KG[0]], pts[:2 * k], "cheer", "joy", jit=.4)
    F.crowd([SC[2], KC[3], SC[4], KC[0], SG[1], KG[1]], pts[2 * k:], "clap", "joy", jit=.4)


@seg("love", T(271, -.25), t_he, "xmas_town", **PARTY)
def _(F):
    S, D = F.S, F.D
    party_crowd(F)
    N, L = pair(F, 2.2, -4, 0, "smile")
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=8)
    m = D * .5
    P(N, .5, .5, head_turn=38); P(L, .6, .5, head_turn=-38, head_nod=-4); L.face(.9, "blushing"); N.face(1.0, "blushing")
    P(L, m + .1, .6, head_tilt=10); L.face(m + .3, "love")
    shot(S, 0, m, ((-4.5, 13.5, 2.0), (0, -8, 9.0), 56), ((-1.6, 11.5, 2.6), (0, -6, 6.4), 50), ease="smooth")
    shot(S, m, D, ((3.2, 6.4, 4.6), (-.4, -4, 4.4), 40), ((2.0, 5.0, 4.6), (-.3, -4, 4.45), 38), fit=(N, L), lim=1.12)
    F.light((4, 8, 6), "#ffd6a6", 900, 1.2); F.light((-5, 6, 7), "#c9a4ff", 700, 1.2)
    F.sfx(0, "xm_bells", .35)


@seg("together", t_he, t_peace, "xmas_town", **PARTY)
def _(F):
    S, D = F.S, F.D
    party_crowd(F)
    m = D * .46
    s = F.actor("xm_santa", 1.85, -7.9, 90, "smile", scale=1.25, arm=0); k = F.actor("xm_krampus", -1.85, -5.4, -90, "smile", scale=1.3, arm=0)
    F.hide(s, "WEAPON"); F.hide(k, "WEAPON")
    clasp(F, s, "r", k, "r", .25, m, fwd=52)
    P(s, .3, .3, torso_pitch=6); P(k, .3, .3, torso_pitch=6); s.face(.7, "joy"); k.face(.8, "joy"); P(s, .1, .3, head_turn=-46); P(k, .1, .3, head_turn=46)
    shot(S, 0, m, ((2.4, 9.0, 3.6), (0, -6.6, 5.0), 48), ((-1.2, 7.8, 3.8), (0, -6.6, 5.2), 48), fit=(s, k), lim=1.0)
    for a in (s, k): a.show(m, False)
    # children of both kingdoms and two old enemies dance together
    for i, (n, av, x, y, yaw, sc) in enumerate((("c1", "xm_scit_3", 4.0, 8.2, -20, .66), ("c2", "xm_kcit_1", 1.5, 8.6, 6, .66), ("d1", SG[0], -2.1, 6.6, -14, 1), ("d2", KG[0], -5.8, 6.8, 14, 1))):
        q = F.actor(n, x, y, yaw, "joy", scale=sc, avatar=av, arm=0)
        F.hide(q, "WEAPON"); q.show(0, False); q.show(m, True)
        if sc < 1: 
            for j in range(3): J.hop(q, m + .12 + .42 * j + .1 * i, scene=S)
        setattr(F, n, q)
        P(q, m + .2, .3, head_tilt=8 * (-1) ** i)
    clasp(F, F.c1, "l", F.c2, "r", m - .3, D + 1, fwd=20)
    clasp(F, F.d1, "l", F.d2, "r", m - .3, D + 1, fwd=lambda t: 40 + 50 * math.sin(t * 7))
    @F.d1.layer
    def sw(a, t): return {"torso.roll": 7 * math.sin(t * 7)}
    @F.d2.layer
    def sw2(a, t): return {"torso.roll": 7 * math.sin(t * 7)}
    shot(S, m, D, ((4.4, 19.4, 2.6), (-.8, 6.6, 6.6), 48), ((.6, 18.6, 3.0), (-.8, 6.6, 7.0), 47), fit=(F.c1, F.c2, F.d1, F.d2), lim=1.04)
    F.light((3, 17, 7), "#ffd6a6", 1200, 1.4); F.light((-5, 15, 7), "#c9a4ff", 900, 1.2)
    F.sfx(.3, "xm_cheer", .4, 3)


@seg("peace", t_peace, END, "xmas_town", **dict(PARTY, aurora=1.0))
def _(F):
    S, D = F.S, F.D
    party_crowd(F)
    N, L = pair(F, 2.2, -4, 0, "smile")
    s = F.actor("xm_santa", 9.4, -6.5, 24, "smile", scale=1.25, arm=0); k = F.actor("xm_krampus", -9.4, -6.5, -24, "smile", scale=1.3, arm=0)
    F.hide(s, "WEAPON"); F.hide(k, "WEAPON")
    A.wave(s, 1.0, side="r", n=2, face="joy", scene=S)
    clasp(F, N, "l", L, "r", -1, D + 1, fwd=8)
    P(N, .2, .5, head_turn=36); P(L, .2, .5, head_turn=-36, head_tilt=8); L.face(.3, "love")
    c = shot(S, 0, D, ((-1.0, 9.5, 4.0), (0, -4, 4.6), 46), ((0, 96, 74), (0, -60, 16), 58), ease="smooth")
    r = [(.9, -46, -80, 80), (1.25, 44, -95, 88), (1.6, -20, -130, 104), (1.95, 66, -70, 74), (2.25, 8, -110, 112), (2.55, -64, -100, 92), (2.85, 34, -140, 100), (3.1, -30, -90, 84), (3.4, 52, -110, 104)]
    for i, (t, x, y, z) in enumerate(r):
        col = ("#ff5a4a", "#b86aff", "#ffd45a", "#6affb0", "#7ab8ff")[i % 5]
        F.f["shots"].append(dict(t0=t - .75, t1=t, p0=[x * .8, y, 4], p1=[x, y, z], h=0, color="#ffe9b0", size=.8))
        F.f["bursts"].append(dict(t=t, pos=[x, y, z], color=col, n=150, speed=36, life=1.7, size=1.25, grav=4, glow=9))
        F.sfx(t, "xm_firework", .28)
    F.light((4, 8, 6), "#ffd6a6", 900, 1.2); F.light((-5, 6, 7), "#c9a4ff", 700, 1.2)
    F.sfx(0, "xm_bells", .35); F.sfx(.4, "xm_cheer", .4, 3)


def build(index=None):
    i = int(os.environ.get("SEG", 0)) if index is None else index
    SEGMENTS[i][4]()
    return None


_last = None
def _wrap():
    """each segment function gets a Film; build() must return its Scene"""
    import functools
    for i, (n, a, b, st, fn) in enumerate(SEGMENTS):
        def mk(fn=fn, n=n, a=a, b=b, st=st):
            made = []
            orig = Film.__init__
            def init(self, *ar, **kw):
                orig(self, *ar, **kw); made.append(self)
            Film.__init__ = init
            try: fn()
            finally: Film.__init__ = orig
            run_fits(made[0].S)
            return made[0].S
        SEGMENTS[i] = (n, a, b, st, mk)
_wrap()


def build(index=None):
    i = int(os.environ.get("SEG", 0)) if index is None else index
    return SEGMENTS[i][4]()


if __name__ == "__main__":
    prev = 0
    for i, s in enumerate(SEGMENTS):
        assert abs(s[1] - prev) < 1e-6, (s[0], s[1], prev)
        prev = s[2]
        S = build(i)
        S.prepare()
        cuts = [c[0] for c in S.cuts] + [S.duration]
        col = S.collisions()
        print("%2d %-16s %6.2f-%6.2f shots %s hands %.2f %s" % (i, s[0], s[1], s[2], ["%.2f" % (q - p) for p, q in zip(cuts, cuts[1:])], check_hands(S), ("OVERLAP %s" % col) if col else ""))
    assert abs(prev - END) < 1e-6
