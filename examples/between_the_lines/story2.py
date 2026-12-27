"""Between the Lines, episode 1, scenes 3-7. Same tools as story.py; loaded at its end. LEN = (shot, seconds)."""
import story as _s; globals().update({k: v for k, v in vars(_s).items() if not k.startswith("__")})
R_ = math.radians
W.update(m2="I .24 .48|genuinely .52 1.2|don't 1.28 1.52|understand 1.6 2.24|how 2.36 2.48|someone 2.68 2.88|this 2.96 3.2|annoying 3.36 3.92|exists. 4 4.8", m3="Talking .16 .56|to .64 .72|you .8 1.04|is 1.28 1.44|the 1.56 1.68|best 1.84 2|part 2.08 2.24|of 2.32 2.4|my 2.48 2.56|day. 2.64 3.1", b2="I'm .24 .48|cooked. .72 1.4",
  b3="Tomorrow, .6 .88|I'll .96 1.12|leave 1.2 1.36|the 1.4 1.44|letter 1.52 1.76|early 1.84 2.24|and 2.36 2.48|watch 2.56 2.8|who 2.88 2.96|collects 3.04 3.44|it. 3.52 3.76|A 4 4.16|flawless 4.24 4.8|plan. 5.04 5.4", m4="Tomorrow, .08 .88|I'll .96 1.12|arrive 1.2 1.44|early 1.52 1.92|and 2.04 2.16|watch 2.24 2.48|who 2.56 2.64|leaves 2.72 2.96|the 3.01 3.07|letter. 3.12 3.55|A 3.82 3.98|flawless 4.08 4.64|plan. 4.72 5.24",
  nar="Two .08 .24|of .32 .48|the .52 .56|smartest .72 1.28|students 1.52 1.76|in 1.84 1.92|school. 2 2.6|Combined 3.04 3.44|intelligence: 3.8 4.4|zero. 4.75 5.3",
  m5="Sometimes .32 .96|I 1.28 1.36|wish 1.44 1.6|I 1.64 1.68|could 1.76 1.84|disappear 1.92 2.48|for 2.56 2.64|a 2.68 2.72|day. 2.8 3.2|Not 3.68 3.84|forever. 4 4.5|Just 4.88 5.04|long 5.12 5.28|enough 5.36 5.52|to 5.6 5.68|stop 5.76 6|being 6.08 6.32|whoever 6.4 6.8|everyone 6.88 7.2|expects 7.28 7.76|me 7.8 7.84|to 7.92 8|be. 8.1 8.4",
  b4="You .24 .32|don't .36 .56|owe .64 .88|anyone .96 1.28|a 1.44 1.48|perfect 1.52 1.84|version 1.92 2.24|of 2.28 2.32|yourself. 2.4 3|Whoever 3.68 4|you 4.08 4.24|really 4.32 4.56|are, 4.64 4.95|I'm 5.44 5.52|glad 5.56 5.76|I 5.92 5.97|met 6.03 6.08|you. 6.16 6.4", m6="Who .4 .64|are .8 1.04|you? 1.12 1.5",
  b5="No. .16 .7|No, 1.2 1.56|no, 1.68 2.04|no. 2.16 2.6", m7="What .16 .24|are .32 .4|you .48 .64|looking .8 .96|at? 1.04 1.4", b6="…Nothing. .4 .95", m8="You .24 .32|look .4 .56|like .64 .8|you've .84 1.04|seen 1.12 1.2|a 1.28 1.36|ghost. 1.44 2.1", n4="Turns .08 .48|out, .56 1.04|she'd 1.28 1.6|known 1.72 1.84|for 1.92 2|eleven 2.08 2.64|days. 2.72 3.3")
LEN = """T_reach 1.5|T_stare 1.7|T_seat 2.0|T_tap 1.3|T_angry 2.6|T_grin 1.9|T_bed 3.4|T_cooked 3.0
U_board 3.0|U_flaw 1.55|U_mira 3.3|U_mflaw 1.55|U_hide 1.7|U_susn 1.0|U_susm 1.0|U_lib 2.2|U_place 1.4|U_horn .9|U_horm .9|U_zero 2.95|U_zero2 2.15
V_exam 1.8|V_fade 2.8|V_whisper 1.5|V_window 2.8|V_find 2.7|V_ins 2.9|V_stop 3.0|V_write 2.9|V_pen 1.7|V_read 2.7|V_tear 4.3
W_enter 1.9|W_pick 1.3|W_note 2.1|W_shock 2.0|W_flash 1.5|W_grab .9|W_what 1.6|W_nothing 1.7|W_narrow 1.3
X_alone 2.5|X_open 1.6|X_msg 2.2|X_rise 3.5|X_ghost 2.4|X_red 1.4|X_soft 1.8|X_eyes 4.0|X_black 2.4"""
for q in LEN.replace("\n", "|").split("|"): n_, d_ = q.split(); NAMES.append(n_); CUTS.append(round(CUTS[-1] + float(d_), 3)); SHOTS[n_] = (CUTS[-2], CUTS[-1])
_s.D = D = CUTS[-1]; at = lambda n, d=0: SHOTS[n][0] + d
VO.update(m2=(at("T_angry", .25), .2, 1.1), m3=(at("T_bed", .2), .14, 1.0), b2=(at("T_cooked", 1.55), .18, 1.0), b3=(at("U_board", .1), .55, 1.12), m4=(at("U_mira", .1), .05, 1.12), nar=(at("U_zero"), .05, 1.06), m5=(at("V_find", .7), .15, 1.04), b4=(at("V_write", .4), .2, 1.03), m6=(at("V_tear", 2.55), .28, 1.0),
  b5=(at("W_shock", 1.1), .1, 1.0), m7=(at("W_what", .1), .1, 1.0), b6=(at("W_nothing", .7), .17, 1.0), m8=(at("X_ghost", .3), .15, 1.0), n4=(at("X_eyes", .4), .05, 1.0))
def say(a, i, keep=1): a.talk = [(x, y) for _, x, y in words(i)]
def lerp(t, a, b): return ease(max(0, min(1, (t - a) / (b - a))))
def hold(s, st, a, img, w=1.0, asp=1.25, loc=(0, 1.62, .50), rot=(44, 0, 180)):
    """a sheet in both hands (arms.swing 88, twist 24)"""
    e = st.empty("letter", s.rig[a.name].joints["Torso"], loc, rot); st.plane_img(st.img(img, .8), w, w * asp, e, bend=.05); st.plane_img(st.mat("#f3e8cc", .85, .05), w, w * asp, e, (0, -.012, 0), bend=.05); return e
def clear(x, y, r=.9, zmin=-1, zmax=9, big=5):
    """take the set pieces standing around (x, y) out of the picture"""
    import bpy, mathutils; bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type == "MESH":
            q = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]; m = sum(q, mathutils.Vector()) / 8
            if abs(m.x - x) < r and abs(m.y - y) < r and zmin < m.z < zmax and max(max(v[i] for v in q) - min(v[i] for v in q) for i in (0, 1)) < big: o.hide_render = True
def headless(s, n): J = s.rig[n].joints["Head"]; [setattr(o, "hide_render", True) for o in J.children_recursive if o.type == "MESH"]
def key_light(st, a, tgt, e=70, c="#ffe6c4", s=2.5): st.area(a, tgt, s, s, e, c)
READ = {"arms.swing": 88, "arms.twist": 24, "head.nod": 14}; LOW = {"arms.swing": 50, "arms.twist": 24, "head.nod": 12}
# ------------------------------------------------------------------ scene 3: rivals and strangers
def lunch(s, n, skip=()):
    Q = [(-8.5, 9.5), (8.5, 9.5), (0, 17), (-8.5, 17), (8.5, 17), (0, 9.5)]; k = 0
    for i, (x, y) in enumerate(Q):
        for a, b, w in ((-1.7, -2.2, 0), (1.7, -2.2, 0), (-1.7, 2.2, 180), (1.7, 2.2, 180)):
            if k >= n or (i, a) in skip: continue
            c = s.actor("l%d" % k, x + a, y + b, w + (k * 23 % 24) - 12, kind=("bg", k % 10), face=("happy", "laugh", "soft", "curious")[k % 4], sit=-.15); c.key(0, {"arms.swing": 50, "arms.twist": 16, "head.turn": (k * 41 % 60) - 30}); c.move(.3 + .13 * (k % 5), .4, {"rarm.swing": 80 if k % 2 else 40, "head.nod": 8}); k += 1
def T_reach(s, st):
    st.cafeteria(); lunch(s, 12, ((5, -1.7), (5, 1.7))); c = st.carton("choc", None, (0, .75, 3.0)); st.key = None
    for n, q in (("noah", 1), ("mira", -1)):
        a = s.actor(n, q * 2.25, 2.75, 180 - q * 11, face="happy" if q > 0 else "soft", look=(0, .5)); arm = "rarm" if q > 0 else "larm"; a.key(0, {arm + ".swing": 20, "head.nod": 6}); a.move(.12, .3, {arm + ".swing": 91, arm + ".twist": 8, "torso.pitch": 6}, ease="in"); s.face(a, .55, "shock", (-q * .9, .2)); a.move(.56, .14, {"head.turn": q * 6, "torso.pitch": 0}); a.move(.85, .2, {"head.turn": q * 30, "head.nod": 2}); s.face(a, .95, "glare", (-q * .8, 0))
    key_light(st, (0, -1.8, 5.2), (0, 3, 4.4), 60, "#fff4e4", 3); s.cam = Cam(K(0, (0, -7.6, 4.8), (0, 3, 4.1), 60, (0, 1.4, 4), 6), K(.5, (0, -7.4, 4.7), (0, 3, 4.1), 59, (0, 1.4, 4), 6), K(s.D, (0, -6.6, 4.6), (0, 3, 4.2), 60, (0, 2.4, 4.4), 6))
def T_stare(s, st):
    st.cafeteria(front=True); y = 2.2; c = st.carton("choc", None, (0, y - .42, 3.08))
    for n, q in (("noah", 1), ("mira", -1)):
        a = s.actor(n, q * 2.62, y, q * 53, face="glare", look=(-q * .5, 0)); arm = "larm" if q > 0 else "rarm"; a.key(0, {arm + ".swing": 90, "torso.pitch": 3, "head.turn": q * 6}); a.move(.1, .9, {"torso.pitch": 13, "head.nod": -8}); s.face(a, .55, "furious", (-q * .5, 0)); a.layer(lambda ac, t, q=q, arm=arm: {arm + ".raise": 1.6 * math.sin(t * 46), "head.tilt": .8 * math.sin(t * 40 + q)} if t > .5 else {})
    z = []; r = random.Random(4); em = st.emit("#fff2a0", 9)
    for k in range(6):
        M = st.Mesh(); p = [(-1.25, y + .95, 4.75)] + [(-1.25 + 2.5 * i / 8, y + 1.0, 4.75 + r.uniform(-.28, .28)) for i in range(1, 8)] + [(1.25, y + .95, 4.75)]; [M.cyl(em, u, v, .024, n=5) for u, v in zip(p, p[1:])]; z += M.build("zap", None, 0)
    s.hooks.append(lambda t: [setattr(o, "hide_render", not (t > .5 and int(t * 15) % 6 == i)) for i, o in enumerate(z)] + [setattr(c, "location", (.03 * math.sin(t * 44), y - .42, 3.08))])
    key_light(st, (0, 11, 7), (0, y, 4), 420, "#fff0da", 4); s.cam = Cam(K(0, (0, 15.4, 4.8), (0, 1.5, 3.9), 53, (0, y + .6, 4.3), 2.5), K(.5, (0, 15.0, 4.8), (0, 1.5, 3.9), 52, (0, y + .6, 4.3), 2.5), K(.7, (0, 13.0, 4.6), (0, 1.5, 4.1), 57, (0, y + .6, 4.3), 2.5, 2), K(s.D, (0, 12.6, 4.6), (0, 1.5, 4.15), 57, (0, y + .6, 4.3), 2.5, 3))
def T_seat(s, st):
    st.classroom(); classmates(s, 9); m = s.actor("mira", st.NX, 0, 8, face="smug", look=(.1, 0), sit=SITZ); m.key(0, {"arms.swing": 40, "arms.twist": 14}); m.move(.25, .3, {"arms.swing": 66, "arms.twist": 58, "torso.pitch": -7, "head.nod": -8, "head.tilt": -6}); s.face(m, .75, "proud"); m.move(.75, .3, {"head.tilt": 7, "head.nod": -12})
    n = s.actor("noah", 2.9, 4.7, -46, face="shock", look=(.5, -.2)); n.key(0, {"head.turn": -14}); n.move(1.0, .25, {"head.turn": 34, "head.nod": 3, "torso.pitch": 4}); s.face(n, 1.05, "deadpan", (-.2, 0)); key_light(st, (4, 11, 7), (5, 1, 3.5), 200)
    s.cam = Cam(K(0, (6.5, 14.5, 5.0), (4.55, 1.5, 3.7), 49, (5, 2.5, 4), 2.4), K(s.D, (6.2, 14.0, 4.8), (4.45, 1.5, 3.8), 46, (5, 2.5, 4), 2.4))
def tapping(s, st, n):
    e = st.pencil(s.rig["noah"].joints["Right Arm"], (.5, -.46, -1.64), (-88, 0, 8), 1.15)
def tap_arm(n, t0=0): n.layer(lambda a, t: {"rarm.swing": 7 * abs(math.sin((t + t0) * 14))})
def T_tap(s, st):
    st.classroom(); classmates(s, 6); n = s.actor("noah", st.NX, 0, -6, face="smug", look=(-.6, 0), sit=SITZ); n.key(0, {"larm.swing": 46, "larm.twist": 20, "rarm.swing": 92, "rarm.twist": 16, "head.tilt": -8, "head.turn": 10, "head.nod": 2}); tap_arm(n); s.late = lambda: tapping(s, st, n); n.move(.6, .3, {"head.tilt": 6}); key_light(st, (4.5, 6, 6), (st.NX, 0, 3.4), 90)
    s.cam = Cam(K(0, (6.0, 6.6, 3.7), (7.05, .6, 3.0), 48, (7.0, 1.4, 3.2), 2.2, -3), K(s.D, (6.1, 6.0, 3.8), (7.0, .5, 3.2), 45, (7.0, 1.2, 3.4), 2.2, 0))
def vein(s, st, n, t0):
    """the red anime anger mark, popping up beside the hair"""
    e = st.empty("vein", s.rig[n].joints["Head"], (.10, .74, 1.30), (0, 0, 0)); M = st.Mesh(); m = st.emit("#e02433", 1.5)
    for a in (-1, 1):
        for b in (-1, 1): p = [(a * .27, b * .08), (a * .12, b * .10), (a * .10, b * .12), (a * .08, b * .27)]; [M.cyl(m, (u[0], 0, u[1]), (v[0], 0, v[1]), .035, n=6) for u, v in zip(p, p[1:])]
    M.build("vein", e, 0); s.hooks.append(lambda t: setattr(e, "scale", (max(1e-3, (1 + .16 * math.sin(t * 30)) * min(1, max(0, (t - t0) / .1))),) * 3))
def T_angry(s, st):
    st.classroom(); classmates(s, 9); m = s.actor("mira", st.MX, 0, -4, face="annoyed", look=(0, .5), sit=SITZ); say(m, "m2"); m.key(0, {"larm.swing": 50, "rarm.swing": 56, "arms.twist": 18, "head.nod": 13}); m.layer(lambda a, t: {"rarm.swing": 2 * math.sin(t * 21)} if t < .4 else {"head.tilt": .9 * math.sin(t * 50), "torso.pitch": .5 * math.sin(t * 44)}); s.face(m, .35, "furious", (.3, .3)); m.move(.4, 1.3, {"head.turn": -44, "head.nod": 0, "torso.twist": -8}); s.face(m, .9, "furious", (0, 0)); m.move(1.8, .3, {"torso.pitch": 8, "head.nod": 3})
    s.late = lambda: vein(s, st, "mira", .9); st.plane_img(st.img("exam_mira.png", .75), .95, 1.3, None, (st.MX, 1.85, 2.452), (90, 0, 4)); key_light(st, (6.5, 5, 6), (st.MX, 0, 3.6), 110, "#ffd8b0")
    s.cam = Cam(K(0, (6.3, 4.6, 3.9), (3.15, .15, 3.75), 44, (3.3, .5, 4.0), 1.2), K(1.5, (5.9, 4.1, 3.9), (3.15, .15, 3.85), 39, (3.3, .5, 4.0), 1.2), K(s.D, (5.2, 3.2, 3.9), (3.15, .15, 3.95), 35, (3.3, .5, 4.0), 1.2, 4))
def T_grin(s, st):
    st.classroom(); classmates(s, 7, skip=(1,)); n = s.actor("noah", st.NX, 0, 4, face="smug", look=(0, 0), sit=SITZ); n.key(0, {"larm.swing": 46, "larm.twist": 20, "rarm.swing": 92, "rarm.twist": 16, "head.turn": 34, "head.nod": 0}); tap_arm(n, 2); s.late = lambda: tapping(s, st, n); s.face(n, .55, "proud"); n.move(.5, .25, {"head.tilt": 9, "head.nod": -5}); n.move(1.2, .25, {"head.tilt": -4}); key_light(st, (3, 5, 6), (st.NX, 0, 3.6), 90)
    s.cam = Cam(K(0, (3.5, 5.6, 4.1), (6.85, .4, 3.3), 45, (6.6, .8, 3.8), 1.8, 2), K(s.D, (3.8, 5.1, 4.1), (6.8, .4, 3.35), 43, (6.6, .8, 3.8), 1.8, -1))
def T_bed(s, st):
    st.bedroom(); m = s.actor("mira", -3.35, .3, -72, face="soft", look=(0, .6), sit=.2); m.key(0, {**READ, "head.nod": 12, "torso.pitch": -8}); s.face(m, .9, "love", (0, .5)); m.move(.9, .5, {"head.tilt": 7}); s.face(m, 2.2, "closed"); m.move(2.2, .4, {"head.tilt": -4, "head.nod": 4, "torso.pitch": -11}); s.late = lambda: (hold(s, st, m, "note_letter.png"), [setattr(o, "hide_render", True) for l in ("Left Leg", "Right Leg") for o in s.rig["mira"].joints[l].children_recursive]); key_light(st, (.5, 5.5, 6), (-3.3, .3, 4.2), 120, "#ffdcb8", 1.6)
    s.cam = Cam(K(0, (3.6, 7.2, 5.6), (-3.1, .2, 3.95), 44, (-2.9, .5, 4.5), 1.4), K(s.D, (2.2, 5.8, 5.2), (-3.1, .2, 4.05), 41, (-2.9, .5, 4.5), 1.4))
def T_cooked(s, st):
    st.library("sun"); n = s.actor("noah", 1.6, st.SY, -10, face="soft", look=(0, .7)); n.key(0, READ); s.face(n, .35, "shock", (0, .5)); n.move(.35, .1, {"head.nod": 4}); s.face(n, .75, "flush", (0, .4)); n.move(.8, 1.0, LOW); n.move(1.5, .3, {"head.nod": -4}); s.face(n, 1.5, "flush", (0, 0)); n.move(2.3, .4, {"head.tilt": 8, "head.nod": 2}); key_light(st, (-1, 6, 7), (1.6, -1, 4.2), 230, "#ffe2b8")
    def late():
        e = hold(s, st, n, "note_letter.png")
        def f(t): u = lerp(t, .8, 1.8); e.location = (0, 1.62, .50 - .48 * u); e.rotation_euler = (R_(44 - 6 * u), 0, R_(180))
        s.hooks.append(f)
    s.late = late; s.cam = Cam(K(0, (-.2, 5.6, 4.7), (1.5, -1, 4.2), 40, (1.6, -.5, 4.5), .9), K(1.4, (0, 4.8, 4.6), (1.5, -1, 4.3), 38, (1.6, -.5, 4.5), .9), K(s.D, (.35, 3.7, 4.6), (1.55, -1, 4.45), 33, (1.6, -.5, 4.5), .9))
# ------------------------------------------------------------------ scene 4: two flawless plans
def mini(s, st, who, x, y, yaw, face):
    a = s.actor(who, x, y, yaw, face=face); k = .5
    def late():
        s.rig[who].root.scale = (k,) * 3; M = st.Mesh(); M.cyl(st.wood("#d9a860", 2), (0, 0, 0), (0, 0, -4.4), .13, .09, 8); M.ball(st.mat("#e8564a", .4), (0, 0, -4.4), .24, 10); M.build("stick", s.rig[who].joints["Right Arm"], 0, loc=(.5, .2, -1.2), rot=(12, 0, 0))
    s.late = late; return a
def U_board(s, st, who="noah", q=1):
    st.mind(who); a = mini(s, st, who, -3.1, 3.0, -8, "scheme"); a.key(0, {"rarm.swing": 20, "rarm.raise": 60, "head.turn": 0}); key_light(st, (-2, 9, 6), (-3.1, 3, 2), 260, "#fff0d8", 2)
    a.move(.15, .3, {"rarm.swing": 30, "rarm.raise": 118, "head.tilt": -5}); a.move(.9, .25, {"rarm.raise": 138, "head.turn": -14}); s.face(a, 1.0, "scheme", (.5, -.2)); a.move(1.7, .25, {"rarm.raise": 104, "head.turn": 6}); s.face(a, 1.8, "smug", (0, 0)); a.move(2.3, .25, {"head.tilt": 7, "rarm.raise": 124}); [a.move(t, .16, {"root.z": .35}) or a.move(t + .16, .16, {"root.z": 0}) for t in ()]
    s.cam = Cam(K(0, (q * 1.5, 25, 5.6), (0, 0, 5.5), 47, (0, 1, 4), 6, -2 * q), K(1.2, (q * .8, 23, 5.4), (0, 0, 5.4), 47, (0, 1, 4), 6), K(s.D, (-1.2, 18.5, 4.4), (-1.0, 0, 4.5), 47, (-2, 2, 3), 6, 1.5 * q))
def U_flaw(s, st, who="noah", q=1):
    st.mind(who); a = mini(s, st, who, -2.6, 3.4, -4, "smug"); key_light(st, (-1.4, 8, 5), (-2.6, 3.4, 2.2), 130, "#fff0d8", 2); a.key(0, {"rarm.swing": 10, "rarm.raise": 20}); a.move(.12, .22, {"arms.raise": 60, "arms.swing": 20, "head.nod": -10, "torso.pitch": -6}); s.face(a, .2, "proud"); a.move(.85, .25, {"arms.raise": 34, "larm.swing": 60, "larm.twist": 60, "head.tilt": 8})
    s.cam = Cam(K(0, (-2.0, 11.0, 2.8), (-2.5, 0, 3.0), 41, (-2.6, 3.4, 2.3), 2.5), K(.25, (-2.3, 9.2, 2.5), (-2.6, 0, 2.7), 40, (-2.6, 3.4, 2.3), 2.5, 3 * q), K(s.D, (-2.3, 8.6, 2.4), (-2.6, 0, 2.75), 39, (-2.6, 3.4, 2.3), 2.5, 4 * q))
def U_mira(s, st): U_board(s, st, "mira", -1)
def U_mflaw(s, st): U_flaw(s, st, "mira", -1)
HN, HM, CAMH = (-8.3, 2.15), (-8.3, -4.15), 10.9
def hiders(s, st, fn="sus", fm="sus", lean=1, b=True):
    st.library("sun", hide=True); n = s.actor("noah", *HN, -90, face=fn, look=(.5, 0)); m = s.actor("mira", *HM, -90, face=fm, look=(-.5, 0))
    n.key(0, {"torso.roll": 13 * lean, "head.tilt": 6 * lean, "head.turn": 4}); m.key(0, {"torso.roll": -13 * lean, "head.tilt": -6 * lean, "head.turn": -4}); [key_light(st, (-2.4, y, 7), (-8, y, 4.6), 330, "#ffe2b8", 2) for y in (1.2, -3.2)]; return n, m
def through(s, d0=0, d1=-.35, f0=47, f1=45, z=4.85): s.cam = Cam(K(0, (CAMH + d0, -1, z), (0, -1, 4.55), f0, (-5, -1, 4.5), 9), K(s.D, (CAMH + d1, -1, z), (0, -1, 4.55), f1, (-5, -1, 4.5), 9))
def backlit(st): st.area((7.4, 1.6, 7.0), (4.8, -1, 4.4), 1.2, 1.2, 60, "#ffe0b0"); st.point((3.4, -1, 6.4), 40, "#ffdca8", .4)
def U_hide(s, st):
    n, m = hiders(s, st, lean=0); book(st); backlit(st); n.move(.15, .3, {"torso.roll": 12, "head.tilt": 6}); m.move(.45, .3, {"torso.roll": -12, "head.tilt": -6}); n.move(1.15, .2, {"torso.roll": 6}); m.move(1.25, .2, {"torso.roll": -7}); through(s)
def U_sus(s, st, who, q):
    n, m = hiders(s, st); a = n if q > 0 else m; s.face(a, 0, "sus", (0, 0)); s.face(a, .35, "sus", (-q * .9, 0)); s.face(a, .7, "narrow", (q * .3, 0)); a.move(.6, .2, {"torso.roll": q * 17}); y = (HN if q > 0 else HM)[1] - q * .5
    s.cam = Cam(K(0, (-1.2, y - q * 1.9, 4.7), (-8, y - q * .25, 4.5), 38, (-7.7, y, 4.6), 1.2), K(.28, (-2.0, y - q * 1.9, 4.7), (-8, y - q * .2, 4.55), 31, (-7.7, y, 4.6), 1.2, q * 4), K(s.D, (-2.2, y - q * 1.9, 4.7), (-8, y - q * .2, 4.55), 29, (-7.7, y, 4.6), 1.2, q * 5))
def U_susn(s, st): U_sus(s, st, "noah", 1)
def U_susm(s, st): U_sus(s, st, "mira", -1)
def U_lib(s, st):
    n, m = hiders(s, st, "curious", "curious"); b = book(st); backlit(st); [s.face(a, 1.5, "shock", (q * .3, 0)) for a, q in ((n, 1), (m, -1))]; o = s.actor("old", 2.35, 3.4, 180, kind="old", face="neutral", look=(0, .2)); v = 4.4; slide(o, [(0, 2.35, 3.0, 180), (.9, 2.35, 3.0 - v * .9, 180), (1.12, 2.35, -1, 270)]); stride(o, 0, .88, v, amp=30, arms=16, lean=3); o.move(1.05, .3, {"rarm.swing": 88, "rarm.twist": 34, "larm.swing": 80, "larm.twist": 34}); s.face(o, 1.1, "kind"); o.move(1.5, .4, {"arms.swing": 66, "head.nod": 8, "head.tilt": 6})
    def f(t): u = lerp(t, 1.42, 1.9); b.location = (st.SX - 1.0 * u, st.SY, st.SZ + .06 - .55 * u); b.rotation_euler = (0, 0, R_(90))
    s.hooks.append(f); through(s, -.2, -.6, 47, 44)
def U_place(s, st):
    st.library("sun"); y = 5.2; o = s.actor("old", 2.0, y, -84, kind="old", face="kind"); o.key(0, {"rarm.swing": 96, "rarm.twist": 20, "larm.swing": 20, "head.nod": -2, "head.turn": -56}); o.move(.15, .4, {"rarm.swing": 104, "torso.pitch": 7}); o.move(.8, .3, {"rarm.swing": 60, "torso.pitch": 0}); o.move(.85, .25, {"head.tilt": 8}); b = st.astro()
    def f(t): u = lerp(t, .12, .55); b.location = (3.1 + 1.44 * u, y - 1.0, 4.42 - .03 * u); b.rotation_euler = (0, 0, R_(90))
    s.hooks.append(f); key_light(st, (1.5, -1, 7.5), (2.6, y, 4.4), 260, "#ffe2b8"); s.cam = Cam(K(0, (3.2, -4.2, 5.5), (2.9, y, 4.4), 43, (2.4, y - .6, 4.6), 3), K(s.D, (3.3, -3.2, 5.4), (3.0, y, 4.45), 41, (2.4, y - .6, 4.6), 3))
def U_hor(s, st, q):
    n, m = hiders(s, st); a = n if q > 0 else m; s.face(a, 0, "shock"); s.face(a, .16, "horror"); a.noblink = 1; a.move(.1, .12, {"arms.swing": 34, "head.nod": -8, "torso.roll": q * 15}); a.layer(lambda ac, t: {"head.tilt": 2.2 * math.sin(t * 62), "torso.pitch": 1.2 * math.sin(t * 55)} if t > .2 else {}); y = (HN if q > 0 else HM)[1] - q * .5
    st.area((-3.4, y - q * 1.4, 2.4), (-8, y, 4.7), 1.4, 1.4, 130, "#9fb4ff"); s.cam = Cam(K(0, (.4, y - q * 1.9, 4.6), (-8, y - q * .2, 4.5), 44, (-7.7, y, 4.6), 1.6), K(.22, (-2.6, y - q * 1.7, 4.5), (-8, y - q * .2, 4.55), 32, (-7.7, y, 4.6), 1.6, q * 7), K(s.D, (-2.9, y - q * 1.6, 4.5), (-8, y - q * .2, 4.58), 30, (-7.7, y, 4.6), 1.6, q * 9))
def U_horn(s, st): U_hor(s, st, 1)
def U_horm(s, st): U_hor(s, st, -1)
def U_zero(s, st):
    n, m = hiders(s, st, "blank", "blank"); backlit(st); n.noblink = m.noblink = 1; n.move(.3, .6, {"torso.roll": 20, "head.tilt": 16, "head.nod": 10}); m.move(.5, .6, {"torso.roll": -20, "head.tilt": -16, "head.nod": 10}); through(s, -.6, .1, 46, 49)
def U_zero2(s, st):
    n, m = hiders(s, st, "blank", "blank"); backlit(st); n.noblink = m.noblink = 1; n.key(0, {"torso.roll": 20, "head.tilt": 16, "head.nod": 10}); m.key(0, {"torso.roll": -20, "head.tilt": -16, "head.nod": 10}); z = at("U_zero2") ; T = words("nar")[-1][1] - z
    n.move(T, .18, {"head.nod": 34, "torso.pitch": 14}); m.move(T, .18, {"head.nod": 34, "torso.pitch": 14}); [s.face(a, T, "closed", m="flat") for a in (n, m)]
    s.cam = Cam(K(0, (10.9, -1, 4.8), (0, -1, 4.5), 44, (-8, -1, 4.6), 9), K(T, (10.7, -1, 4.8), (0, -1, 4.5), 43, (-8, -1, 4.6), 9), K(T + .12, (10.7, -1, 4.7), (0, -1, 4.45), 34, (-8, -1, 4.6), 9), K(s.D, (10.7, -1, 4.7), (0, -1, 4.45), 33, (-8, -1, 4.6), 9))
# ------------------------------------------------------------------ scene 5: the letter
def pov(s, x, y, z=0, a=0, b=.15, f0=58, f1=54, w=(0, 0)): s.cam = Cam(K(0, (x + .02, y + .5, 5.2 + z), (x + .02, y + 1.62, 3.5 + z), f0, (x, y + 1.62, 3.5 + z), 3, a), K(s.D, (x, y + .5 + b, 5.2 + z - b), (x + w[0], y + 1.62, 3.5 + z + w[1]), f1, (x, y + 1.62, 3.5 + z), 3, 0))
def V_exam(s, st):
    st.classroom("cool"); m = s.actor("mira", st.MX, 0, 0, face="smug", sit=SITZ); m.key(0, READ); m.layer(lambda a, t: {"arms.swing": .35 * math.sin(t * 38)} if t > .7 else {}); s.late = lambda: (hold(s, st, m, "exam_84.png", 1.0, 1.4), headless(s, "mira")); pov(s, st.MX, 0, SITZ, 3, .12, 62, 57, (0, .10)); key_light(st, (st.MX + 1, -1.5, 6.5), (st.MX, 1.6, 2.9), 45, "#eef2ff", 2)
def V_fade(s, st):
    st.classroom("cool"); classmates(s, 9); m = s.actor("mira", st.MX, 0, -4, face="smug", look=(0, .6), sit=SITZ); m.key(0, {**READ, "head.nod": 10, "torso.pitch": -2}); s.face(m, .7, "fading", (0, .6), "smile"); s.face(m, 1.15, "fading", (0, .6)); s.face(m, 1.8, "hurt", (0, .7)); m.move(.8, 1.3, {"head.nod": 15, "torso.pitch": 5, "arms.swing": 82}); s.late = lambda: hold(s, st, m, "exam_84.png", .9, 1.3, (0, 1.62, .36)); key_light(st, (4.4, 6, 6.5), (st.MX, 0, 3.8), 80, "#dfe8ff")
    s.cam = Cam(K(0, (4.3, 7.2, 4.4), (3.1, 0, 3.75), 38, (3.1, .55, 4.0), .9), K(s.D, (3.9, 5.2, 4.3), (3.1, 0, 3.9), 34, (3.1, .55, 4.0), .9))
def V_whisper(s, st):
    st.classroom("cool")
    for k, (x, y, w, f, kd) in enumerate(((3.0, -4.2, -36, "curious", 5), (6.4, -4.2, 38, "shock", 1), (-2.6, -4.2, -30, "sad", 3), (3.1, -8.4, 0, "curious", 2), (6.6, -8.4, 10, "neutral", 4))):
        a = s.actor("c%d" % k, x, y, w * .4, kind=("bg", kd), face=f, look=(.6 if w < 0 else -.6, .1), sit=SITZ); a.key(0, {"head.turn": w * .45, "arms.swing": 46, "arms.twist": 14})
        if k < 2: q = 1 if k == 0 else -1; arm = "rarm" if q > 0 else "larm"; a.move(.05, .25, {"torso.roll": 7 * q, "head.tilt": 6 * q}); a.talk = [(s.t0 + .15 + .6 * k, s.t0 + .75 + .7 * k)]
    key_light(st, (4.5, 3, 8), (4.6, -4, 3.6), 130, "#dfe8ff"); s.cam = Cam(K(0, (7.9, 6.4, 5.9), (4.75, -3.6, 3.7), 42, (4.6, -4, 4), 1.6), K(s.D, (7.6, 5.6, 5.8), (4.75, -3.6, 3.8), 40, (4.6, -4, 4), 1.6))
def V_window(s, st):
    st.classroom("cool"); m = s.actor("mira", st.MX, 0, -8, face="hurt", look=(.5, -.1), sit=SITZ); m.key(0, {"larm.swing": 40, "rarm.swing": 46, "arms.twist": 22, "head.turn": -40, "head.nod": 2, "torso.pitch": 5}); m.move(1.2, .8, {"head.nod": 8, "head.tilt": -5}); s.face(m, 1.6, "sad", (.4, .4)); st.plane_img(st.img("exam_84.png", .75), 1.0, 1.4, None, (st.MX - .1, 1.8, 2.452), (90, 0, 8))
    for k, (x, y, w, kd) in enumerate(((-4.9, -2.2, 0, 1), (-4.9, -5.4, 0, 0), (-4.9, -8.6, 0, 5))): v = 2.6; a = s.actor("w%d" % k, x, y, 0, kind=("bg", kd), face="happy"); slide(a, [(0, x, y), (s.D, x, y + v * s.D)]); stride(a, 0, s.D, v, amp=26, arms=18, lean=2)
    key_light(st, (8.8, 4, 6), (st.MX, 0, 3.8), 110, "#cfdcf6"); s.cam = Cam(K(0, (9.2, 6.6, 4.6), (2.3, -.1, 3.6), 44, (3.3, .4, 4.0), 1.8), K(s.D, (8.7, 6.2, 4.5), (2.4, -.1, 3.7), 41, (3.3, .4, 4.0), 1.8))
def V_find(s, st):
    st.library("rain"); rain(s, st); n = s.actor("noah", 2.0, st.SY - .1, -24, face="happy", look=(0, .7)); n.key(0, {"arms.swing": 48, "arms.twist": 20, "head.nod": 10}); n.move(.4, .3, {"arms.swing": 54, "head.nod": 16}); s.face(n, 1.5, "soft", (0, .7)); n.move(1.4, .5, {"head.tilt": 5}); key_light(st, (-1, 6, 7), (2, -1, 4), 250, "#ffe0b8")
    def late():
        e = open_book(s, st, n, (0, 1.72, .02), (-40, 0, 0)); p = st.empty("n", e, (0, .16, 0)); st.plane_img(st.img("note_dis.png", .8), .95, 1.19, p, bend=.05); st.plane_img(st.mat("#f3e8cc", .85), .95, 1.19, p, (0, .01, 0), (0, 0, 180), bend=-.05)
        def f(t): u = lerp(t, .45, 1.1); p.location = (0, .16 + .12 * u, .10 + .62 * u); p.rotation_euler = (R_(-14 * u), 0, 0)
        s.hooks.append(f)
    s.late = late; s.cam = Cam(K(0, (-2.0, 7.4, 5.0), (2.0, -1, 3.9), 43, (2.2, -.4, 4.4), 1.1), K(s.D, (-1.0, 6.0, 4.9), (2.0, -1, 4.05), 39, (2.2, -.4, 4.4), 1.1))
def V_ins(s, st):
    st.library("rain"); rain(s, st); n = s.actor("noah", 1.6, st.SY, 0, face="soft"); n.key(0, READ); s.late = lambda: (hold(s, st, n, "note_dis.png"), headless(s, "noah")); pov(s, 1.6, st.SY, 0, -2, .08, 58, 56); key_light(st, (1.6, -3.6, 7), (1.6, .6, 3.5), 60, "#ffe8cc", 2)
def V_stop(s, st):
    st.library("rain"); rain(s, st); n = s.actor("noah", 1.6, st.SY, -10, face="soft", look=(0, .7)); n.key(0, LOW); s.face(n, .5, "fading", (0, .7), "flat"); s.face(n, 1.5, "hurt", (0, .7)); n.move(.6, 1.2, {"head.nod": 17, "torso.pitch": 4}); s.late = lambda: hold(s, st, n, "note_dis.png", 1.0, 1.25, (0, 1.62, .02), (38, 0, 180)); key_light(st, (-1, 6, 7), (1.6, -1, 4.2), 280, "#ffdcb4")
    s.cam = Cam(K(0, (-.4, 5.6, 4.6), (1.5, -1, 4.2), 38, (1.6, -.5, 4.5), .8), K(s.D, (.1, 4.2, 4.5), (1.5, -1, 4.35), 34, (1.6, -.5, 4.5), .8))
def V_write(s, st):
    st.library("rain"); rain(s, st); import bpy; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("chair")]; n = s.actor("noah", .3, -22.0, 0, face="hurt", look=(0, .8), sit=-.35); n.key(0, {"rarm.swing": 82, "rarm.twist": 24, "larm.swing": 80, "larm.twist": 20, "head.nod": 17, "torso.pitch": 6}); n.layer(lambda a, t: {"rarm.swing": 1.4 * math.sin(t * 19), "rarm.raise": 2.5 * math.sin(t * 4)} if t > .5 else {}); s.face(n, 1.4, "tender", (0, .8), "small"); n.move(1.3, .6, {"head.tilt": 5})
    M = st.Mesh(); c = st.wood("#8a5130", 2); M.box(c, (.3, -22.1, .95), (1.9, 1.7, .16)); M.box(c, (.3, -22.95, 2.6), (2.0, .16, 1.2)); M.build("ch", None, .03); st.plane_img(st.img("v/006.png", .8), .95, 1.19, None, (.2, -20.35, 2.64), (90, 0, 176)); s.late = lambda: tapping(s, st, n); b = st.astro(); b.location = (2.7, -20.6, 2.63); b.rotation_euler = (0, math.radians(90), math.radians(-24))
    key_light(st, (-1.5, -13, 7), (.3, -21, 3.6), 230, "#ffd8a8", 3); st.point((1.4, -19.9, 4.4), 60, "#ffc878", .3); s.cam = Cam(K(0, (-3.6, -13.6, 4.7), (.3, -21.8, 3.7), 38, (.3, -21.4, 3.9), 1.3), K(s.D, (-2.4, -14.6, 4.5), (.3, -21.8, 3.75), 35, (.3, -21.4, 3.9), 1.3))
def writing(s, st, pens, folder, w, dur, sunny=False):
    """close-up of the hand writing the last words"""
    import json, bpy; table(s, st, sunny); o = sheet(st, folder + "/000.png", w); tex = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); pens = json.load(open(os.path.join(H, "art", pens)))
    e = st.empty("hand"); M = st.Mesh(); sk = st.mat(st.SKIN, .55, .05, 1.2); M.box(sk, (-.36, .36, .30), (.62, .62, .55)); O = M.build("h", e, .10, 4); M = st.Mesh(); M.box(st.cloth(st.WHITE), (-.66, .66, .34), (.72, .16, .62), 45); O += M.build("h", e, .03); M = st.Mesh(); M.box(st.cloth(st.NAVY), (-1.42, 1.42, .40), (.80, 2.0, .72), 45); O += M.build("h", e, .07); M = st.Mesh(); d = (-.42, .30, .95); M.cyl(st.mat("#2a5fa8", .25, coat=.6), (d[0] * .12, d[1] * .12, d[2] * .12), d, .045, n=12); M.cyl(st.mat("#e8c070", .3, metal=.8), (0, 0, 0), (d[0] * .12, d[1] * .12, d[2] * .12), .008, .045, 12); O += M.build("pen", e, 0); [st.ink(q, .012) for q in O]
    n = len(pens) - 1; c = math.radians(3)
    def f(t):
        k = max(0, min(n, (t - .02) / dur * n)); i = int(k); tex.image = bpy.data.images.load(os.path.join(H, "art", folder, "%03d.png" % i), check_existing=True); p = pens[max(1, i)]; q = pens[min(n, max(1, i + 1))]; u = k - i if q[1] == p[1] else ease(k - i); px, py = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u; lx, ly = w * (.5 - px / 1000), w * 1.25 * (py / 1250 - .5); jig = 0 if k >= n else 1
        e.location = (TB[0] + lx * math.cos(c) - ly * math.sin(c), TB[1] + lx * math.sin(c) + ly * math.cos(c) + .03 * jig * math.sin(t * 38), TB[2] + .03 + .02 * jig * abs(math.sin(t * 28)))
    s.hooks.append(f)
def V_pen(s, st): writing(s, st, "pens_v.json", "v", 1.75, 1.6); topcam(s, 4.9, 4.6, 2, 0, dy=.05)
def V_read(s, st):
    st.classroom("sunset"); clear(9.4, -11); m = s.actor("mira", st.MX, 0, -6, face="fading", look=(0, .7), sit=SITZ); m.key(0, READ); s.face(m, 1.4, "teary", (0, .6)); m.move(1.2, .6, {"head.tilt": 5}); s.late = lambda: hold(s, st, m, "note_owe.png"); key_light(st, (8.8, 5, 5.5), (st.MX, 0, 3.8), 100, "#ffb070")
    s.cam = Cam(K(0, (-3.2, 12.2, 5.8), (4.0, 0, 4.0), 46, (3.1, .4, 3.8), 3), K(s.D, (-1.8, 10.4, 5.3), (3.8, 0, 3.95), 42, (3.1, .4, 3.8), 3))
def V_tear(s, st):
    st.classroom("sunset"); m = s.actor("mira", st.MX, 0, -14, face="teary", look=(0, .4), sit=SITZ); m.key(0, {"arms.swing": 72, "arms.twist": 24, "head.nod": 9}); m.noblink = 1; [s.face(m, .5 + .13 * k, "cry%d" % k, (0, .4 - .05 * k), "wobble") for k in range(5)]
    m.move(1.05, .35, {"rarm.swing": 146, "rarm.twist": 46, "head.nod": 5, "head.tilt": -5}); m.move(1.45, .3, {"rarm.swing": 150, "rarm.twist": 56}); s.face(m, 1.55, "closed", m="wobble"); m.move(1.95, .4, {"rarm.swing": 72, "rarm.twist": 24, "head.tilt": 4, "head.nod": 1}); s.face(m, 1.95, "relief", (.1, 0)); say(m, "m6"); s.face(m, 3.8, "relief", (0, 0)); m.move(3.5, .5, {"head.tilt": 8, "head.nod": 4})
    s.late = lambda: hold(s, st, m, "note_owe.png", .95, 1.25, (0, 1.62, .27), (42, 0, 180)); key_light(st, (6.8, 5, 6), (st.MX, 0, 3.8), 230, "#ffc490"); s.cam = Cam(K(0, (4.6, 5.8, 4.3), (3.2, 0, 3.9), 36, (3.2, .5, 4.0), .8), K(s.D, (4.2, 4.5, 4.2), (3.2, 0, 3.95), 32, (3.2, .5, 4.0), .8))
# ------------------------------------------------------------------ scene 6: the discovery
def paper_obj(st, img, w=.8): e = st.empty("p"); st.plane_img(st.img(img, .8), w, w * 1.25, e, bend=.06); st.plane_img(st.mat("#f3e8cc", .85), w, w * 1.25, e, (0, -.012, 0), bend=.06); return e
def W_enter(s, st):
    st.classroom(); classmates(s, 9); x0 = st.MX; v = 3.6; n = s.actor("noah", -2.6, 4.78, -90, face="happy", look=(.3, 0)); slide(n, [(0, -2.6, 4.78), (1.35, -2.6 + v * 1.35, 4.78), (1.65, -2.6 + v * 1.35 + .35, 4.78)]); stride(n, 0, 1.5, v, amp=30, arms=22, lean=2); b = st.notebook(); p = paper_obj(st, "note_too.png", .7); n.key(0, {"head.turn": 24}); n.move(1.25, .2, {"head.turn": 38, "head.nod": 16}); s.face(n, 1.2, "shock", (.3, .6)); tk = 1.0
    def f(t):
        u = max(0, min(1, (t - tk) / .48)); b.location = (x0 - .1 + .9 * u, 2.35 + 1.0 * u, 2.45 * (1 - u * u) + .04 + .35 * math.sin(math.pi * u)); b.rotation_euler = (R_(-200 * u + (20 if u >= 1 else 0)), R_(40 * math.sin(math.pi * u)), R_(12 - 50 * u)); q = max(0, min(1, (t - tk - .15) / .65)); p.location = (x0 + .1 + 1.4 * q, 2.9 + .8 * q + .3 * math.sin(q * 6), max(.05, 2.9 * (1 - q) ** 1.1 + .05)); p.rotation_euler = (R_(90 + 50 * math.sin(q * 7) * (1 - q)), R_(30 * math.sin(q * 9) * (1 - q)), R_(-30)); [setattr(c, "hide_render", t < tk + .15) for c in p.children]
    s.hooks.append(f); key_light(st, (2, 11, 7), (3, 3, 3), 180); s.cam = Cam(K(0, (3.0, 14.6, 4.4), (1.3, 1, 3.5), 45, (2, 4, 3.5), 2.8), K(1.0, (4.6, 13.0, 4.0), (2.6, 1, 3.1), 44, (3, 4, 3), 2.8), K(s.D, (4.9, 11.8, 4.2), (3.2, 2, 2.4), 45, (3.4, 4, 2), 2.8))
def W_pick(s, st):
    st.classroom(); x, y = 4.2, 4.6; b = st.notebook(); b.location = (x - .95, y - .75, .05); b.rotation_euler = (0, 0, R_(28)); p = paper_obj(st, "note_too.png", .95); e = st.empty("hand"); M = st.Mesh(); sk = st.mat(st.SKIN, .55, .05, 1.2); M.box(sk, (0, 0, 0), (.95, .95, .62)); O = M.build("h", e, .11, 4); M = st.Mesh(); M.box(st.cloth(st.WHITE), (0, 0, .36), (1.02, 1.02, .12)); O += M.build("h", e, .03); M = st.Mesh(); M.box(st.cloth(st.NAVY), (0, 0, 1.4), (1.07, 1.07, 2.0)); O += M.build("h", e, .08); [st.ink(o, .016) for o in O]
    def f(t): u = lerp(t, .05, .5); w = lerp(t, .62, 1.15); e.location = (x + .98 + .9 * (1 - u) + .1 * w, y + .15 + 1.2 * (1 - u), .42 + 2.2 * (1 - u) + 1.3 * w); e.rotation_euler = (R_(-28), R_(24), 0); p.location = (x + .1 * w, y, .07 + 1.3 * w); p.rotation_euler = (R_(90 - 26 * w), 0, R_(8 - 8 * w))
    s.hooks.append(f); key_light(st, (x - 1, y + 3, 6), (x, y, .3), 90, "#ffe6c4", 2); s.cam = Cam(K(0, (x - .1, y + 3.5, 4.6), (x - .1, y - .15, .2), 40, (x, y, .2), 3), K(s.D, (x, y + 3.0, 4.6), (x, y, .75), 38, (x, y, 1.0), 3))
def W_note(s, st):
    st.classroom(); n = s.actor("noah", 4.6, 4.4, 0, face="curious"); n.key(0, READ); n.layer(lambda a, t: {"arms.swing": .5 * math.sin(t * 40)} if t > 1.3 else {}); s.late = lambda: (hold(s, st, n, "note_too.png", 1.1), headless(s, "noah")); pov(s, 4.6, 4.4, 0, 3, .12, 58, 53, (0, .04)); key_light(st, (4.8, 3.2, 7), (4.6, 6, 3.4), 45, "#ffecd0", 2)
def W_shock(s, st):
    st.classroom(); classmates(s, 9); n = s.actor("noah", 4.8, 4.4, -6, face="curious", look=(0, .6)); n.key(0, LOW); s.face(n, .45, "shock", (0, .5)); s.face(n, .95, "shock", (0, 0)); n.move(.5, .9, {"head.nod": 0, "torso.pitch": -4}); n.noblink = 1; s.face(n, 1.12, "horror", (0, 0), "o"); n.layer(lambda a, t: {"head.tilt": 1.3 * math.sin(t * 44)} if t > 1.1 else {}); s.late = lambda: hold(s, st, n, "note_too.png", 1.0, 1.25, (0, 1.62, .02), (38, 0, 180)); key_light(st, (3.4, 10, 6), (4.8, 4.4, 4.5), 110)
    s.cam = Cam(K(0, (3.7, 11.8, 4.7), (4.8, 4.4, 4.2), 40, (4.7, 5, 4.5), 1.0), K(s.D, (4.4, 8.3, 4.6), (4.8, 4.4, 4.5), 30, (4.7, 5, 4.5), 1.0))
def duo(s, st, fn, fm, ln, lm): 
    classmates(s, 9); n = s.actor("noah", 6.6, 4.5, 48, face=fn, look=ln); m = s.actor("mira", 2.6, 4.5, -48, face=fm, look=lm); return n, m
def W_grab(s, st):
    st.classroom(); n, m = duo(s, st, "horror", "glare", (0, .4), (.5, .2)); s.face(n, 0, "shock", (0, .5)); n.key(0, {"larm.swing": 86, "larm.twist": 6, "head.nod": 8}); m.key(0, {"rarm.swing": 20, "torso.pitch": -2}); m.key(0, {"root.x": 1.2}); m.move(.0, .25, {"root.x": 2.6}); m.move(.08, .18, {"rarm.swing": 88, "torso.pitch": 8}, ease="in"); m.move(.34, .16, {"rarm.swing": 66, "rarm.twist": 34, "torso.pitch": -4, "torso.twist": 14}); s.face(m, .4, "shy", (.6, 0), "wavy"); s.face(n, .36, "horror", (-.6, .1)); n.move(.36, .2, {"torso.pitch": -9, "larm.swing": 60}); p = paper_obj(st, "note_too.png", .85)
    def f(t): u = 1 - (1 - max(0, min(1, (t - .30) / .2))) ** 2; p.location = (4.55 - 1.75 * u, 4.95 + 1.45 * u, 3.55 - .35 * u); p.rotation_euler = (R_(12), R_(-34 * u), R_(10 + 24 * u))
    s.hooks.append(f); key_light(st, (4.6, 12, 7), (4.6, 4.5, 4), 260); s.cam = Cam(K(0, (4.6, 14.9, 4.8), (4.5, 4.5, 3.8), 50, (4.6, 5, 4.3), 2.4), K(s.D, (4.5, 14.2, 4.7), (4.35, 4.5, 3.95), 50, (4.6, 5, 4.3), 2.4, 3))
def W_what(s, st):
    st.classroom(); classmates(s, 9); m = s.actor("mira", 3.6, 4.4, -16, face="glare", look=(0, 0)); m.noblink = 1; say(m, "m7"); m.key(0, {"rarm.swing": 20, "larm.swing": 60, "larm.twist": 40, "torso.pitch": 2}); m.move(.05, .3, {"arms.swing": -34, "arms.twist": -10, "torso.pitch": 11, "head.nod": 2}); s.face(m, 1.35, "sus", (0, 0)); m.move(1.2, .25, {"head.tilt": -9}); key_light(st, (6, 10, 6.5), (3.6, 4.4, 4.4), 130); s.cam = Cam(K(0, (5.4, 10.8, 4.6), (3.7, 4.4, 4.25), 38, (3.8, 5, 4.5), 1.0), K(s.D, (5.1, 9.8, 4.6), (3.7, 4.4, 4.4), 35, (3.8, 5, 4.5), 1.0))
def W_nothing(s, st):
    st.classroom(); classmates(s, 9); n = s.actor("noah", 6.0, 4.4, 18, face="nervous", look=(-.2, 0)); say(n, "b6"); s.face(n, .25, "nervous", (.8, -.3)); n.move(.2, .3, {"head.turn": -26, "head.nod": -4}); n.move(.6, .3, {"rarm.swing": 160, "rarm.twist": 30, "head.tilt": 8}); s.face(n, .95, "nervous", (.6, -.2), "grin" if 0 else None); n.layer(lambda a, t: {"rarm.swing": 4 * math.sin(t * 22)} if t > .9 else {}); key_light(st, (4, 10, 6.5), (6, 4.4, 4.4), 130); s.cam = Cam(K(0, (4.4, 11.4, 4.6), (6.0, 4.4, 4.2), 39, (5.8, 5, 4.5), 1.0, -2), K(s.D, (4.6, 10.6, 4.6), (6.0, 4.4, 4.3), 37, (5.8, 5, 4.5), 1.0, 0))
def W_narrow(s, st):
    st.classroom(); m = s.actor("mira", 3.6, 4.4, -10, face="sus", look=(0, 0)); m.noblink = 1; m.key(0, {"arms.swing": -34, "torso.pitch": 10, "head.nod": 2, "head.tilt": -6}); s.face(m, .4, "narrow", (0, 0)); m.move(.3, .8, {"torso.pitch": 15, "head.tilt": 5}); key_light(st, (5.4, 9, 6), (3.6, 4.4, 4.4), 90); s.cam = Cam(K(0, (4.5, 9.6, 4.7), (3.75, 4.8, 4.55), 30, (3.8, 5, 4.5), .9), K(s.D, (4.35, 8.7, 4.7), (3.75, 4.8, 4.62), 24, (3.8, 5, 4.5), .9, -3))
# ------------------------------------------------------------------ scene 7: the twist
NP = (.3, -22.0)
def evening(s, st, book_open=False):
    import bpy; st.library("eve"); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("chair")]; M = st.Mesh(); c = st.wood("#8a5130", 2); x, y = NP; M.box(c, (x, y - .1, .95), (1.9, 1.7, .16)); M.box(c, (x, y - .95, 2.6), (2.0, .16, 1.2)); M.build("ch", None, .03)
def table_book(st, img=None):
    """the astronomy book lying open on the table, a note tucked in, readable from Noah's side"""
    e = st.empty("ob", None, (.3, -19.75, 2.66), (90, 0, 180)); M = st.Mesh(); bl, pg = st.mat("#1c2654", .45, .15, 3), st.mat("#f0e4c6", .85)
    for q in (-1, 1): M.box(bl, (q * .72, .02, 0), (1.44, .06, 2.0), 0); M.box(pg, (q * .69, .10, 0), (1.34, .13, 1.88), 0)
    M.build("ob", e, .015); return st.plane_img(st.img(img, .8), 1.25, 1.56, e, (.0, .19, .02), (0, 0, 0), bend=.03) if img else None
def X_alone(s, st):
    evening(s, st); n = s.actor("noah", *NP, 0, face="sad", look=(0, .7), sit=-.35); n.key(0, {**READ, "arms.swing": 70, "head.nod": 4}); n.move(.9, .5, {"head.turn": 22, "head.nod": -2}); s.face(n, .95, "think", (-.5, .4)); n.move(1.7, .4, {"head.turn": 0, "head.nod": 5, "torso.pitch": 4}); s.face(n, 1.75, "hurt", (0, .7), "small"); s.late = lambda: hold(s, st, n, "note_owe.png", .9, 1.25, (0, 1.62, .25), (40, 0, 180)); b = st.astro(); b.location = (-1.5, -20.3, 2.63); b.rotation_euler = (0, R_(90), R_(24)); key_light(st, (-3, -14, 7), (.3, -21, 3.6), 300, "#ffc890", 3)
    s.cam = Cam(K(0, (-3.2, -10.2, 4.7), (.4, -21.5, 4.4), 44, (.3, -21.4, 3.9), 2), K(s.D, (-2.4, -13.0, 4.2), (.3, -21.7, 4.0), 41, (.3, -21.4, 3.9), 2))
def X_open(s, st):
    evening(s, st); n = s.actor("noah", *NP, 0, face="curious", look=(0, .7), sit=-.35); n.key(0, {"arms.swing": 58, "arms.twist": 16, "head.nod": 16, "torso.pitch": 8}); n.move(.05, .35, {"arms.swing": 66, "arms.twist": 4}); s.face(n, .8, "shock", (0, .7)); n.move(.8, .14, {"head.nod": 9, "torso.pitch": 2, "arms.swing": 56}); s.face(n, 1.2, "shock", (0, .5)); table_book(st, "note_took.png"); key_light(st, (-3, -14, 7), (.3, -21, 3.6), 280, "#ffc890", 3); key_light(st, (.3, -18.6, 4.4), (.3, -21.4, 4.2), 14, "#ffe2b0", 1); s.cam = Cam(K(0, (-1.5, -15.2, 4.9), (.3, -21.4, 3.6), 40, (.3, -21.4, 4), 1.4), K(s.D, (-1.0, -16.2, 4.7), (.3, -21.4, 3.8), 36, (.3, -21.4, 4), 1.2))
def ots(s, st, face="blank"):
    evening(s, st); n = s.actor("noah", *NP, 0, face=face, sit=-.35); n.key(0, {"arms.swing": 56, "arms.twist": 4, "head.nod": 12, "torso.pitch": 6}); s.late = lambda: headless(s, "noah"); table_book(st, "note_took.png"); return n
def X_msg(s, st): ots(s, st); key_light(st, (1.6, -21.5, 6.6), (.3, -19.7, 2.7), 60, "#ffe0b4", 1.6); s.cam = Cam(K(0, (.3, -21.9, 5.7), (.3, -19.72, 2.7), 41, (.3, -19.75, 2.8), 4, 2), K(s.D, (.3, -21.75, 5.35), (.3, -19.72, 2.75), 41, (.3, -19.75, 2.8), 4))
MP = (-.5, -9.6)
def X_rise(s, st):
    ots(s, st); m = s.actor("mira", *MP, 176, face="smug", look=(0, 0)); m.key(0, {"arms.swing": -30, "arms.twist": -8, "head.tilt": 5}); m.move(2.4, .4, {"head.tilt": -6, "torso.roll": -3}); key_light(st, (-1.2, -17, 6.5), (MP[0], MP[1], 4), 210, "#ffc890", 2.5); a = (.3, -22.0, 5.4)
    s.cam = Cam(K(0, a, (.3, -19.6, 2.8), 40, (.3, -19.75, 2.8), 3), K(.7, a, (.3, -19.5, 2.85), 40, (.3, -19.75, 2.8), 3), K(2.3, (.15, -20.4, 4.9), (-.45, -9.6, 3.9), 40, (MP[0], MP[1] - .5, 4.4), 1.6), K(s.D, (0, -18.6, 4.8), (-.48, -9.6, 4.0), 37, (MP[0], MP[1] - .5, 4.4), 1.6))
def X_ghost(s, st):
    evening(s, st); m = s.actor("mira", *MP, 170, face="smug", look=(0, 0)); say(m, "m8"); m.key(0, {"arms.swing": -30, "arms.twist": -8, "head.tilt": -5}); m.move(.25, .3, {"head.tilt": 7, "torso.pitch": 7}); m.move(1.5, .3, {"head.tilt": -4, "head.nod": -5}); key_light(st, (-2.5, -15, 6.5), (MP[0], MP[1], 4.2), 130, "#ffd0a0", 2.5); s.cam = Cam(K(0, (.9, -17.0, 4.7), (-.25, -9.6, 4.2), 37, (-.5, -10.1, 4.5), .9), K(s.D, (.6, -15.9, 4.6), (-.3, -9.6, 4.35), 35, (-.5, -10.1, 4.5), .9))
def X_red(s, st):
    evening(s, st); n = s.actor("noah", *NP, 0, face="shock", look=(0, -.1), sit=-.35); n.noblink = 1; n.key(0, {"arms.swing": 56, "arms.twist": 4, "torso.pitch": -2}); s.face(n, .3, "flush", (0, -.1)); n.move(.3, .15, {"torso.pitch": -9, "head.nod": -5}); s.face(n, .95, "flush", (.6, .2)); n.move(.9, .25, {"head.turn": -14}); table_book(st, "note_took.png"); key_light(st, (-2, -15.5, 6.5), (.3, -21.6, 4), 170, "#ffcf9c", 2.5); s.cam = Cam(K(0, (-.7, -15.6, 4.6), (.3, -21.8, 3.95), 36, (.3, -21.4, 4), 1.0), K(.45, (-.4, -16.8, 4.4), (.3, -21.8, 4.0), 32, (.3, -21.4, 4), 1.0, 2), K(s.D, (-.4, -17.1, 4.4), (.3, -21.8, 4.0), 31, (.3, -21.4, 4), 1.0, 2))
def X_soft(s, st):
    evening(s, st); m = s.actor("mira", *MP, 172, face="smug", look=(0, 0)); m.key(0, {"arms.swing": -30, "arms.twist": -8, "head.tilt": -4}); s.face(m, .45, "shy", (.5, .3), "small"); m.move(.45, .4, {"head.turn": 14, "head.nod": 7}); s.face(m, 1.15, "tender", (0, 0)); m.move(1.05, .4, {"head.turn": 0, "head.nod": 2, "head.tilt": 6}); key_light(st, (-2.5, -15, 6.5), (MP[0], MP[1], 4.2), 130, "#ffc898", 2.5); s.cam = Cam(K(0, (.35, -15.6, 4.6), (-.4, -9.6, 4.45), 32, (-.5, -10.1, 4.5), .8), K(s.D, (.15, -14.9, 4.6), (-.4, -9.6, 4.5), 30, (-.5, -10.1, 4.5), .8))
def X_eyes(s, st):
    import bpy, mathutils; bpy.context.view_layer.update(); st.library("eve"); bpy.context.view_layer.update(); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("chair")]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.type == "MESH" and -3 < sum((o.matrix_world @ mathutils.Vector(c)).x for c in o.bound_box) / 8 < 3 and -21.5 < sum((o.matrix_world @ mathutils.Vector(c)).y for c in o.bound_box) / 8 < -17 and 2.6 < sum((o.matrix_world @ mathutils.Vector(c)).z for c in o.bound_box) / 8 < 5]; clear(-3.7, -16.6, 1.2); n = s.actor("noah", -3.3, -21.6, 38, face="flush", look=(-.3, 0)); m = s.actor("mira", -3.3, -16.8, 142, face="tender", look=(.3, 0)); n.key(0, {"arms.swing": 6, "head.turn": -10}); m.key(0, {"arms.swing": -22, "head.turn": 10, "head.tilt": 4}); s.face(n, 1.3, "love", (-.4, 0), "wobble"); n.move(1.2, .5, {"head.tilt": -5}); m.move(2.2, .5, {"head.tilt": -4}); s.face(m, 2.9, "relief", (.3, 0)); s.face(n, 3.0, "love", (-.4, 0)); table_book(st, "note_took.png"); key_light(st, (-9, -19.2, 7.5), (-3.2, -19.2, 4), 300, "#ffc890", 3.5)
    s.cam = Cam(K(0, (-14.8, -19.2, 4.9), (-3, -19.2, 4.1), 57, (-3.4, -19.2, 4.5), 2.2), K(s.D, (-13.8, -19.2, 4.8), (-3, -19.2, 4.25), 55, (-3.4, -19.2, 4.5), 2.2))
def W_flash(s, st): raise SystemExit("made of finished pictures in finish.py")
X_black = W_flash
_s.__dict__.update({k: v for k, v in globals().items() if k[:2] in ("T_", "U_", "V_", "W_", "X_") and callable(v)})
