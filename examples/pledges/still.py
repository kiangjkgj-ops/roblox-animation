"""Quick stills: python still.py name1 name2 ... (see STILLS) -> prev/still_<name>.png"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from kit import *
import anim
HERE = os.path.dirname(os.path.abspath(__file__))
IN = dict(sun=dict(energy=0.0), haze=None)
def film(nm, st, look="xm_night", stage=None, **k): return Film(nm, 0, .5, st, look, stage, **k)
def cast():
    F = film("cast", "pledge_street")
    for i, n in enumerate(("pl_noah_hat", "pl_kai_hat", "pl_milo_hat", "pl_remy_hat")): F.actor(n, 5 - i * 3.3, 4.0, 0)
    for i, n in enumerate(("pl_chet", "pl_santa", "pl_santa87", "pl_noah_bro")): F.actor(n, 5 - i * 3.3, .2, 0 if i != 3 else 180, z=.3, scale=1.12 if i == 1 else 1)
    for i in range(5): F.actor("pl_bro_%d" % (i + 1), 6.4 - i * 3.2, -4.0, 0, z=.4)
    shot(F.S, 0, .5, ((0, 18, 5), (0, 0, 3.4), 46)); return F
def props():
    F = film("props", "pledge_street")
    for i, (n, x, y, s) in enumerate((("van", 9, -2, 1), ("sleigh", -1, -2, 1), ("inflatable", -8.5, 0, 1), ("snowman", 5, 9, 1), ("dog", 1, 13, 1.6), ("sack_full", -3, 10, 1), ("gifts", -8, 9, 1), ("tree", -14, -2, 1))): F.item_fn(n, lambda t, x=x, y=y: (x, y, 0, 0, 0, 0), scale=s)
    shot(F.S, 0, .5, ((2, 25, 13), (-1.5, 1, 3), 78)); return F
def w(nm, st, cam, look="xm_night", stage=None, act=()):
    def f():
        F = film(nm, st, look, stage)
        for a in act: F.actor(a[0], *a[1:4], z=a[4] if len(a) > 4 else 0)
        shot(F.S, 0, .5, cam); return F
    return f
def chet():
    F = film("chet", "pledge_base", "xm_house"); a = F.actor("pl_chet", 1.6, 1, -8, "smug"); b = F.actor("pl_santa", -1.7, 1, 8, "neutral", scale=1.12); shot(F.S, 0, .5, ((0, 8.5, 5), (0, 1, 4.3), 46)); return F
def backs():
    F = film("backs", "pledge_base", "xm_house"); F.actor("pl_chet", 1.6, 1, 172); F.actor("pl_noah_bro", -1.7, 1, 0, "joy"); shot(F.S, 0, .5, ((0, 8.5, 5), (0, 1, 4.3), 46)); return F
def photo87():
    F = film("photo87", "pledge_house", "xm_dawn", dict(sad=False, sign=False)); a = F.actor("pl_santa87", 0, 6.6, 0, "neutral", scale=1.12)
    for i, x in enumerate((8.6, 4.4, -4.4)): q = F.actor("b%d" % i, x, 5.6, -x * 1.5, ("smug", "smile", "smug")[i], avatar=("pl_bro_4", "pl_bro_1", "pl_bro_5")[i]); P(q, 0, .02, arms_swing=50, arms_raise=-22)
    P(a, 0, .02, arms_swing=50, arms_raise=-22); c = F.actor("pl_chet", -8.8, 6.6, 10, "worried"); P(c, 0, .02, arms_swing=40, arms_raise=-14); F.item("shovel", c, "Torso", (0, 1.25, -.4), rot=(30, 0, 0), scale=.75)
    shot(F.S, 0, .5, ((-.2, 32, 5.2), (-.4, 5, 4.6), 36)); return F
STILLS = dict(photo87=photo87, chet=chet, backs=backs, cast=cast, props=props, town=w("t", "pledge_town", ((30, 96, 66), (0, -90, 6), 55), "xm_evening"), hill=w("h", "pledge_town", ((8, -88, 14), (0, -190, 34), 45), "xm_evening"),
  street=w("s", "pledge_street", ((10, 17, 6), (-6, -4, 4.5), 55), act=[("pl_noah_hat", 0, 2, 0)]), tiny=w("ti", "pledge_street", ((6, 9, 5), (0, -11, 4.5), 55), stage=dict(tiny=True), act=[("pl_noah_hat", 0, -6, 0)]),
  base=w("b", "pledge_base", ((3, 9.5, 5), (0, -5, 4.4), 58), "xm_house", act=[("pl_chet", 0, -4.6, 0, .8)]), den=w("d", "pledge_den", ((-4, 9, 5), (2, -6, 4.4), 60), "xm_house", act=[("pl_santa", 0, -11, 0)]),
  home=w("hm", "pledge_den", ((3, 8.5, 5), (0, -5, 4), 60), "xm_house", stage=dict(kind="home"), act=[("pl_milo_hat", 3, 3, 20)]), house=w("ho", "pledge_house", ((6, 36, 6), (0, -6, 13), 52), act=[("pl_chet", 0, -1, 0, .7), ("pl_bro_1", 4, -3, 0, 11.7), ("pl_noah_hat", -4, 9, 0)]),
  shop=w("sh", "pledge_shop", ((8, 40, 4), (0, -20, 15), 55), act=[("pl_noah_hat", 0, 12, 180)]))
def run(n):
    S = STILLS[n]().S; run_fits(S); d = S.bake(FPS); d["frames"] = d["frames"][:1]; p = os.path.join(HERE, "prev", "still_" + n); os.makedirs(p, exist_ok=True); anim.save(d, p + "/bake.json")
    r = subprocess.run(["blender", "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--", p + "/bake.json", p, "--res", os.environ.get("RES", "540x960"), "--samples", "6", "--blur", "0", "--quality", "preview"], capture_output=True, text=True, env=dict(os.environ, CAM_COLLIDE="0"))
    if "RENDERED" not in r.stdout: print("FAILED", n, (r.stdout + r.stderr)[-1500:])
if __name__ == "__main__":
    from PIL import Image
    N = sys.argv[1:] or list(STILLS); list(ThreadPoolExecutor(4).map(run, N)); W, H = 405, 720
    N = [n for n in N if os.path.exists("prev/still_%s/0001.png" % n)]; im = Image.new("RGB", (W * min(4, len(N)), H * math.ceil(len(N) / 4)))
    for i, n in enumerate(N): im.paste(Image.open("prev/still_%s/0001.png" % n).convert("RGB").resize((W, H)), (i % 4 * W, i // 4 * H))
    im.save("prev/stills.jpg", quality=88)
