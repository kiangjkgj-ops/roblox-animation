"""Film effects of "Pledges Have to Win Christmas": everything in xmas_fx.py plus this film's own props (van, sleigh, tree ...).
Every model faces +y (front) with its origin on the ground unless noted."""
import math, os, random
import bpy
import xmas_fx as F
from xmas_fx import G  # noqa: F401
import sets as S
import sets_school as K
import xmas_kit as X
from sets import Batch
_model = F.model
F.POSE.update(point={"rarm": 88, "larm": 4}, up={"rarm": 172, "larm": 172}, cross={"rarm": 40, "larm": 40})
m = X.m


def _tube(B, a, b, r, mt, n=8):
    """Straight rod between two points (axis aligned pieces are enough for these props)."""
    k = max(2, int(math.dist(a, b) / (r * 1.2)))
    for i in range(k + 1):
        u = i / k; B.box(tuple(a[j] + (b[j] - a[j]) * u for j in range(3)), (r * 2, r * 2, r * 2), mt)


def loft(B, prof, mt, sides=14, c=(0, 0, 0), sq=1.0, front=None):
    """Closed round body: prof [(z, r)] standing at c."""
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]): B.cone((c[0], c[1], c[2] + z0), max(r0, .001), max(r1, .001), z1 - z0, mt, sides)


def ball(B, c, r, mt, n=7, sides=14):
    P = [(-r * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    loft(B, P, mt, sides, c)


def tree(B, s=1.0, lights=True):
    lf, lf2, tr = m("tr_a", "#1f6a3c", .85), m("tr_b", "#2c8350", .85), m("tr_w", "#6a4327", .9)
    B.cone((0, 0, 0), .42 * s, .34 * s, 1.8 * s, tr, 9)
    bl = [m("tr_l%d" % i, c, emit=4.0) for i, c in enumerate(("#ff5a4a", "#ffd34d", "#6ec6ff", "#ff8ad0"))]
    for i in range(5):
        r, z = (3.3 - i * .60) * s, (1.3 + i * 1.75) * s
        B.cone((0, 0, z), r, r * .22, 2.7 * s, lf if i % 2 else lf2, 12, i * .3)
        if lights:
            for k in range(9 - i):
                a = i + k * 2 * math.pi / (9 - i); B.box((math.cos(a) * r * .86, math.sin(a) * r * .86, z + .5 * s), (.30 * s,) * 3, bl[(k + i) % 4], 45)
    st = m("tr_star", "#ffdf70", emit=6.0)
    B.box((0, 0, 10.6 * s), (.35 * s, .3 * s, 1.5 * s), st); B.box((0, 0, 10.7 * s), (1.4 * s, .3 * s, .35 * s), st); B.box((0, 0, 10.7 * s), (.75 * s, .32 * s, .75 * s), st)


def gift(B, x, y, z, s, c, rib, yaw=0, tall=.85):
    B.box((x, y, z + s * tall / 2), (s, s, s * tall), c, yaw); B.box((x, y, z + s * tall / 2), (s * .2, s * 1.04, s * tall * 1.03), rib, yaw); B.box((x, y, z + s * tall / 2), (s * 1.04, s * .2, s * tall * 1.03), rib, yaw)
    for q in (-1, 1): B.box((x + q * s * .16, y, z + s * tall + s * .08), (s * .26, s * .14, s * .18), rib, yaw)


GC = [("#c8202f", "#ffd34d"), ("#2f6fc0", "#f4f4ff"), ("#1f7a45", "#ffd34d"), ("#f0b429", "#c8202f"), ("#8a3fa0", "#ffe6a0")]
gm = lambda i: (m("g_%d" % (i % 5), GC[i % 5][0], .5), m("gr_%d" % (i % 5), GC[i % 5][1], .4))


def van(B):
    """Beat-up cream delivery van, open side windows; the floor of the cab is at z 1.7. Length 15 (y), width 6.6 (x)."""
    body, low, rust, dk, tire = m("v_body", "#d8cfae", .55), m("v_low", "#4f8f8a", .55), m("v_rust", "#8a4a28", .95), m("v_dk", "#23242a", .7), m("v_tire", "#17171b", .9)
    chrome, seat = m("v_chr", "#a9adb8", .3), m("v_seat", "#5a3a2c", .9)
    B.box((0, -.2, 1.5), (6.4, 14.6, .5), dk)
    for sx in (-1, 1):
        B.box((sx * 3.15, -3.5, 3.0), (.3, 8.0, 2.8), low); B.box((sx * 3.15, -3.5, 6.2), (.3, 8.0, 3.8), body)          # cargo side
        B.box((sx * 3.15, 2.6, 2.9), (.3, 4.4, 2.6), low); B.box((sx * 3.15, 2.6, 7.9), (.3, 4.4, .5), body)             # door, open window
        B.box((sx * 3.15, 4.75, 6.0), (.3, .35, 4.2), body); B.box((sx * 3.32, 2.6, 4.3), (.12, 4.4, .3), chrome)
        B.box((sx * 3.33, 1.0, 3.6), (.12, .7, .2), dk); B.box((sx * 3.9, 4.6, 5.0), (.9, .25, .9), dk)
        B.box((sx * 3.33, -5.4 + sx, 2.4), (.06, 1.9, 1.0), rust); B.box((sx * 3.33, -1.6, 5.3), (.06, 1.1, .7), rust)
        for y in (-4.6, 4.9):
            for k in range(9):
                a = k * math.pi / 9; B.box((sx * 2.95, y, 1.15), (.9, 2.3 * abs(math.cos(a)) + .35, 2.3 * abs(math.sin(a)) + .35), tire)
            B.box((sx * 3.42, y, 1.15), (.1, .9, .9), chrome)
    B.box((0, -.9, 8.25), (6.6, 12.6, .4), body); B.box((0, -7.4, 5.0), (6.4, .3, 6.6), body); B.box((0, -7.58, 5.0), (.12, .06, 6.0), dk)
    B.box((0, 6.0, 2.9), (6.4, 2.6, 2.6), body); B.box((0, 6.0, 4.25), (6.0, 2.4, .25), body); B.box((0, 7.35, 2.0), (6.9, .5, .7), chrome); B.box((0, 7.32, 3.1), (3.0, .12, 1.0), dk)
    hl = m("v_hl", "#fff2c4", emit=7.0); B.box((-2.4, 7.35, 3.2), (1.0, .2, 1.0), hl); B.box((2.4, 7.35, 3.05), (1.0, .2, .8), m("v_hloff", "#8f8a78", .4))      # one headlight works
    B.box((0, 5.0, 4.8), (6.3, .4, .7), dk); B.box((0, -.2, 3.4), (5.8, .5, 3.4), seat); B.box((0, .6, 2.1), (5.8, 1.8, .9), seat)
    _tube(B, (1.5, 3.9, 4.3), (1.5, 3.4, 4.6), .1, dk)
    for k in range(10):
        a = k * .628; B.box((1.5 + math.cos(a) * .5, 3.35 + math.sin(a) * .25, 4.65 + math.sin(a) * .42), (.2, .18, .2), dk)
    B.box((-3.33, -3.6, 5.2), (.04, 1.6, 1.6), m("v_tape", "#b9bcc4", .4), 0)
    for k in range(7): B.box((0 + (k - 3) * .8, -1.5 - .5 * (k % 2), 8.6), (.7, .7, .35), m("v_snow", "#f4f7ff", .6))


def sleigh(B):
    """Santa's sleigh: floor at z 1.8, seats two rows; length 15, width 6.6. Name plate on the side and the back."""
    red, dred, gold, seat = m("sl_r", "#b5121f", .28), m("sl_d", "#7c0c16", .4), m("sl_g", "#f2b632", .22), m("sl_s", "#4a2016", .85)
    trim = m("sl_t", "#fff4e2", .8)
    for sx in (-1, 1):
        for k in range(30):                                                                    # curled gold runners
            u = k / 29; y = -7.4 + 15.2 * u; z = .2 + (max(0, u - .80) / .20) ** 2 * 3.4
            B.box((sx * 2.7, y - max(0, u - .93) * 10, z), (.32, .66, .32), gold)
        for y in (-5, -1, 3): B.box((sx * 2.7, y, .95), (.28, .3, 1.4), gold)
        for k in range(26):                                                                    # side panel with a swooping top line
            u = k / 25; y = -6.8 + 12.6 * u; top = 4.7 + 1.9 * (1 - u) ** 2.2 - 1.6 * math.sin(math.pi * min(1, u * 1.05)) ** 1.5 + 1.9 * max(0, u - .72) / .28 * .9
            B.box((sx * 3.1, y, (1.7 + top) / 2), (.34, .56, top - 1.7), red); B.box((sx * 3.1, y, top + .12), (.62, .56, .32), gold)
        B.box((sx * 3.3, -.3, 3.0), (.1, 7.4, 1.5), gold); B.box((sx * 3.34, -.3, 3.0), (.1, 7.1, 1.2), dred)
    B.box((0, -.6, 1.75), (6.2, 12.2, .3), dred); B.box((0, -6.7, 4.0), (6.2, .4, 5.0), red); B.box((0, -6.7, 6.6), (6.6, .7, .4), gold); B.box((0, 5.6, 3.6), (6.2, .4, 3.8), red); B.box((0, 5.75, 5.7), (6.5, .6, .4), gold)
    for y in (-2.6, 2.4): B.box((0, y - 1.0, 3.6), (5.7, .5, 2.6), seat); B.box((0, y, 2.7), (5.7, 1.7, .5), seat)
    lp = m("sl_l", "#ffd58a", emit=6.0)
    for sx in (-1, 1): B.box((sx * 3.1, 5.9, 6.4), (.55, .55, .8), lp)


def widen(B, k):
    for mt, (vs, fs) in B.parts.items(): vs[:] = [(v[0] * k, v[1], v[2]) for v in vs]


def build_model(kind, root):
    B = Batch("it_" + kind); extra = []
    sn, dk = m("p_snow", "#f2f6ff", .6), m("p_dk", "#1c1c22", .6)
    if kind == "van": van(B); widen(B, 1.3)
    elif kind == "sleigh":
        sleigh(B); widen(B, 1.36)
        for sx in (-1, 1): extra.append(K.text("PROPERTY OF S. CLAUS", (sx * 3.44 * 1.36, -.3, 2.98), .52, "#ffe08a", rot=(math.radians(90), 0, math.radians(sx * 90)), extrude=.03, emit=.6))
    elif kind == "tree": tree(B)
    elif kind == "tree_frame":                                                                   # the doorway that comes off with the tree
        w, w2 = m("df_w", "#fff0d6", .6), m("df_b", "#a83a2a", .8)
        r = random.Random(2)
        for sx in (-1, 1):
            B.box((sx * 1.95, 0, 0), (.55, .9, 6.0), w)
            for k in range(5): B.box((sx * (2.5 + r.uniform(0, .5)), 0, -2.4 + k * 1.2), (1.2, .7, 1.0), w2, 0)
        B.box((0, 0, 3.2), (4.5, .9, .6), w)
        for k in range(4): B.box((-1.8 + k * 1.2, 0, 3.9 + r.uniform(-.1, .3)), (1.0, .7, 1.0), w2)
    elif kind == "sack":                                                                         # empty, floppy; origin at the top (hand)
        c = m("sk", "#8a6a44", .95); loft(B, [(-2.6, .2), (-2.5, .75), (-1.6, .85), (-.7, .6), (-.35, .3), (0, .42)], c, 9)
    elif kind == "sack_full":
        c = m("sk", "#8a6a44", .95); loft(B, [(0, .9), (.3, 1.35), (1.4, 1.5), (2.4, 1.0), (2.8, .5), (3.2, .75)], c, 11)
    elif kind == "cookies":                                                                      # plate; origin = middle of the plate
        loft(B, [(0, .55), (.06, .85), (.14, .9)], m("pl", "#f6f4ee", .3), 18)
        for k in range(7): a = k * 1.05; r = .5 if k else 0; loft(B, [(.14 + .1 * (k == 0), .27), (.28 + .1 * (k == 0), .25)], m("ck", "#b9793a", .8), 10, (r * math.cos(a), r * math.sin(a), 0))
    elif kind == "cookie":
        loft(B, [(-.06, .26), (.06, .25)], m("ck", "#b9793a", .8), 10)
    elif kind == "inflatable":                                                                   # 7 studs tall air-filled Santa
        r, w, sk, bk = m("inf_r", "#dd2433", .25), m("inf_w", "#ffffff", .3), m("inf_s", "#f3c6a5", .3), m("inf_b", "#1a1a20", .25)
        loft(B, [(0, 1.2), (.5, 1.9), (1.8, 2.3), (3.0, 2.0), (3.9, 1.2)], r, 18); loft(B, [(1.35, 2.34), (1.85, 2.36)], bk, 18); B.box((0, 2.32, 1.6), (.8, .2, .7), m("inf_g", "#ffcf3a", .25))
        ball(B, (0, 0, 4.7), 1.25, sk); ball(B, (0, .42, 4.15), 1.05, w); loft(B, [(5.2, 1.35), (5.55, 1.35)], w, 16); loft(B, [(5.5, 1.15), (6.4, .6), (7.0, .12)], r, 14); ball(B, (0, 0, 7.1), .32, w)
        for sx in (-1, 1): ball(B, (sx * 2.2, .3, 3.0), .75, r); ball(B, (sx * 2.7, .5, 2.4), .5, w); ball(B, (sx * .8, .5, .1), .75, bk); B.box((sx * .42, 1.16, 4.95), (.2, .12, .3), bk)
        ball(B, (0, 1.3, 4.6), .2, r)
    elif kind == "phone":                                                                        # stands along z, screen faces +y
        B.box((0, 0, 0), (.42, .1, .82), dk); B.box((0, .055, 0), (.36, .02, .72), m("ph_s", "#8fd0ff", emit=2.5))
    elif kind == "shovel":                                                                       # held at the origin, blade at the bottom
        w = m("sh_w", "#8a5a34", .8)
        for k in range(14): B.box((0, 0, 1.4 - k * .32), (.17, .17, .34), w)
        B.box((0, 0, 1.65), (.7, .17, .17), w); B.box((0, .1, -3.6), (1.25, .12, 1.4), m("sh_b", "#7f8896", .35)); B.box((0, .28, -3.75), (1.0, .4, .8), sn)
    elif kind == "rolling_pin":
        w = m("rp", "#c99658", .6); loft(B, [(-.1, .09), (.35, .1), (.36, .2), (1.75, .2), (1.76, .1), (2.15, .09)], w, 10)
    elif kind.startswith("snowman"):
        def face(z): 
            for sx in (-1, 1): B.box((sx * .28, .78, z + .22), (.16, .16, .16), dk)
            for k in range(5): B.box((0, .85 + k * .17, z), (.24 - k * .04,) * 3, m("car", "#f08a2c", .7))
        if kind in ("snowman", "snowman_body"): ball(B, (0, 0, 1.4), 1.6, sn); ball(B, (0, 0, 3.5), 1.15, sn); [B.box((0, 1.12, 3.1 + k * .45), (.16,) * 3, dk) for k in range(3)]
        if kind == "snowman":
            ball(B, (0, 0, 5.0), .85, sn); face(5.0); loft(B, [(5.55, 1.05), (5.68, 1.05)], dk, 16); loft(B, [(5.68, .7), (6.6, .7)], dk, 16); loft(B, [(4.15, .95), (4.45, .95)], m("scf", "#c8202f", .9), 14)
            for sx in (-1, 1): _tube(B, (sx * 1.0, 0, 3.7), (sx * 2.2, 0, 4.7), .07, m("twig", "#5a3a22", .9))
        if kind == "snowman_head": ball(B, (0, 0, 0), .85, sn); face(0); loft(B, [(.55, 1.05), (.68, 1.05)], dk, 16); loft(B, [(.68, .7), (1.6, .7)], dk, 16)
        if kind == "snowman_ball": ball(B, (0, 0, 1.2), 1.2, sn)
    elif kind == "dog":                                                                          # tiny dog in a Christmas sweater; legs are separate boxes
        c, c2, sw, wh = m("dg", "#d9a05c", .9), m("dg2", "#7a4a26", .9), m("dg_s", "#c8202f", .9), m("dg_w", "#fff3e0", .9)
        B.box((0, -.05, .95), (.72, 1.5, .72), sw); [B.box((0, -.55 + k * .5, .95), (.75, .14, .75), wh) for k in range(3)]; B.box((0, -.95, .95), (.6, .4, .6), c)
        B.box((0, 1.0, 1.55), (.85, .8, .78), c); B.box((0, 1.5, 1.4), (.45, .35, .36), wh); B.box((0, 1.7, 1.52), (.18, .1, .14), dk); B.box((0, 1.52, 1.18), (.34, .3, .08), m("dg_t", "#e8697a", .6))
        for sx in (-1, 1): B.box((sx * .36, .85, 2.1), (.22, .2, .5), c2); B.box((sx * .22, 1.41, 1.72), (.14, .06, .18), dk); B.box((sx * .22, 1.42, 1.90), (.24, .06, .07), dk)
        _tube(B, (0, -1.15, 1.2), (0, -1.45, 1.75), .09, c)
    elif kind == "dogleg": B.box((0, 0, -.3), (.2, .24, .66), m("dg", "#d9a05c", .9))
    elif kind == "jacket":                                                                       # folded navy varsity jacket; origin in the middle
        B.box((0, 0, 0), (1.7, 1.15, .42), m("jk_n", "#1f2f5c", .85)); [B.box((sx * .72, .1, .12), (.5, 1.0, .36), m("jk_g", "#e9a92c", .8)) for sx in (-1, 1)]
        g = m("jk_l", "#e9a92c", .7); B.box((-.16, 0, .225), (.09, .55, .03), g); B.box((.16, 0, .225), (.09, .55, .03), g); B.box((0, 0, .225), (.09, .62, .03), g, 32)
    elif kind == "jacket_up":                                                                    # the same jacket held up by its shoulders, front to +y
        n, au, cr = m("jk_up", "#34509c", .85), m("jk_g", "#e9a92c", .8), m("jk_c", "#f2e3cf", .8)
        B.box((0, 0, 0), (1.5, .34, 1.9), n); B.box((0, 0, -.98), (1.54, .38, .16), au)
        for sx in (-1, 1): B.box((sx * .98, 0, -.02), (.46, .32, 1.8), au); B.box((sx * .98, 0, -.92), (.5, .36, .14), n)
        B.box((0, .18, .72), (.34, .04, .5), cr, 45); [B.box((0, .19, .2 - .36 * q), (.1, .05, .1), au) for q in range(3)]
        for dx in (.24, .54): B.box((dx, .19, .32), (.09, .05, .5), au)
        for q in range(5): B.box((.49 - .05 * q, .19, .50 - .09 * q), (.10, .05, .13), au)
    elif kind.startswith("door"): 
        w = m("dr_w" + kind, {"door_red": "#a3161f"}.get(kind, "#6a3f26"), .7); B.box((1.6, 0, 3.4), (3.2, .28, 6.8), w)       # hinge at the origin, opens around z
        for z in (1.9, 4.9): B.box((1.6, .16, z), (2.2, .08, 2.2), m("dr_p", "#54301c", .7)); B.box((1.6, -.16, z), (2.2, .08, 2.2), m("dr_p", "#54301c", .7))
        for q in (-1, 1): B.box((2.85, q * .3, 3.3), (.22, .3, .22), m("dr_k", "#f2b632", .25))
    elif kind == "gifts": 
        r = random.Random(3)
        for k in range(9): c, rb = gm(k); s = r.uniform(1.1, 1.8); gift(B, r.uniform(-1.8, 1.8), r.uniform(-2.4, 2.4), 0 if k < 6 else 1.4, s, c, rb, r.uniform(0, 60))
    elif kind.startswith("present"): c, rb = gm(int(kind[7:] or 0)); gift(B, 0, 0, 0, 1.35, c, rb)
    elif kind == "photo":
        fr = m("fr", "#c79a3a", .3); B.box((0, -.08, 0), (4.5, .14, 3.5), fr); B.box((0, -.02, 0), (4.1, .1, 3.1), m("fr2", "#3a2416", .7))
        o = X.picture("photo87", "../pledges/photo87.png", (0, .06, .0), 3.7, 2.72, 0, glow=.25); extra.append(o); B.box((0, .02, -1.95), (1.7, .1, .42), m("fr_p", "#e0b64a", .25))
        extra.append(K.text("NOG - EST. 1987", (0, .09, -1.95), .17, "#2a1a0c", extrude=.01))
    else: return None
    for o in B.build() + extra: o.parent = root
    return root


def model(kind, S_):
    root = bpy.data.objects.new(kind, None); bpy.context.scene.collection.objects.link(root)
    r = build_model(kind, root)
    if r is None: bpy.data.objects.remove(root); return _model(kind, S_)
    return r


F.model = model
setup, frame = F.setup, F.frame
