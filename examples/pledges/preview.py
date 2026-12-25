"""Low-res look at the film before the big render: 3 pictures per shot.  python preview.py 0 1 2 ... -> prev/<seg>/, prev/sheet_*.jpg"""
import json, os, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story
from kit import B, FPS
import anim
sys.path.insert(0, os.path.join(B, "..")); from settings import blender_exe
FR = [float(x) for x in os.environ.get("AT", ".06,.5,.94").split(",")]
segs = [int(x) for x in sys.argv[1:]] or list(range(len(story.SEGMENTS)))
def bake(i):
    S = story.build(i); d = S.bake(FPS); out = os.path.join(HERE, "prev", str(i)); os.makedirs(out, exist_ok=True)
    cuts = [c[0] for c in S.cuts] + [S.duration]; keep = []
    for a, b in zip(cuts, cuts[1:]):
        keep += [min(len(d["frames"]) - 1, int(round((a + (b - a) * f) * FPS))) for f in FR]
    d["frames"] = [d["frames"][k] for k in keep]
    anim.save(d, os.path.join(out, "bake.json"))
    for f in glob.glob(os.path.join(out, "f", "*.png")): os.remove(f)
    return i
def render(i):
    out = os.path.join(HERE, "prev", str(i))
    r = subprocess.run([blender_exe(), "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--", os.path.join(out, "bake.json"), os.path.join(out, "f"),
        "--res", os.environ.get("RES", "360x640"), "--samples", "6", "--blur", "0", "--dof", "0", "--quality", "preview"], capture_output=True, text=True, env=dict(os.environ, CAM_COLLIDE="0"))
    if "RENDERED" not in r.stdout: print("FAILED", i, (r.stdout + r.stderr)[-1800:])
    return i
for i in segs: bake(i)
with ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: list(ex.map(render, segs))
from PIL import Image, ImageDraw
W, H = 252, 448
L = [(i, f) for i in segs for f in sorted(glob.glob(os.path.join(HERE, "prev", str(i), "f", "*.png")))]
for p in range(0, len(L), 16):
    im = Image.new("RGB", (8 * (W + 4), 2 * (H + 4)))
    for k, (i, f) in enumerate(L[p:p + 16]):
        q = Image.open(f).convert("RGB").resize((W, H)); ImageDraw.Draw(q).text((4, 4), "%d:%s" % (i, os.path.basename(f)[2:4]), fill="yellow")
        im.paste(q, ((k % 8) * (W + 4), (k // 8) * (H + 4)))
    im.save(os.path.join(HERE, "prev", "sheet_%s_%d.jpg" % (os.environ.get("TAG", "a"), p // 16)), quality=88)
print(len(L), "pictures")
