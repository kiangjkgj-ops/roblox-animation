"""python render.py SHOT|all [--frames 0,20,40 | every frame] [--res 720x1280] [--spp 12] [--out dir]; frames already on disk are skipped"""
import sys, os, time, math, argparse, warnings; warnings.filterwarnings("ignore")
p = argparse.ArgumentParser(); p.add_argument("shots", nargs="+"); p.add_argument("--frames"); p.add_argument("--n", type=int); p.add_argument("--res", default="720x1280"); p.add_argument("--spp", type=int, default=12); p.add_argument("--out", default="frames"); p.add_argument("--threads", type=int, default=0); p.add_argument("--redo", action="store_true"); a = p.parse_args()
import importlib, bpy, bl, sets2 as sets; story = importlib.import_module(os.environ.get("STORY", "story")); import anim
H = os.path.dirname(os.path.abspath(__file__)); W, Ht = map(int, a.res.split("x"))
def run(name):
    t = time.time(); bl.M_.clear(); sc, cam = bl.setup(W, Ht, a.spp)
    if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
    s = story.Shot(name); s.st = sets; s.late = None; s.rig = {}; getattr(story, name)(s, sets)
    for n, k in s.kind.items(): s.rig[n] = bl.Student(n, k if isinstance(k, str) else bl.BG[k[1]] if k[0] == "bg" else bl.X[k[1]], .022 if isinstance(k, str) else .02)
    if s.late: s.late()
    d = s.S.bake(story.FPS * s.k); F = d["frames"]; order = d.get("joint_order", {}); N = len(F); out = os.path.join(H, a.out, name); os.makedirs(out, exist_ok=True)
    fr = [int(q) for q in a.frames.split(",")] if a.frames else [round(i * (N - 1) / max(1, a.n - 1)) for i in range(a.n)] if a.n else range(N); print(name, "build %.1fs" % (time.time() - t), N, "frames", flush=True); t = time.time(); c = 0
    for i in fr:
        fp = os.path.join(out, "%04d.png" % i)
        if i >= N or (os.path.exists(fp) and os.path.getsize(fp) > 1000 and not a.redo): continue
        T = i / story.FPS / s.k
        for n, r in s.rig.items(): r.pose(F[i]["actors"][n], order); r.set_face(*s.face_at(s.A[n], T))
        for h in s.hooks: h(T)
        pos, tg, fov, foc, fs, roll = s.cam.at(T); bl.aim(cam, pos, tg, fov, foc, fs, roll); sc.cycles.seed = i; sc.render.filepath = fp + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fp + ".tmp.png", fp); c += 1
        if c in (1, 5) or c % 25 == 0: print(name, i, "%.1f s/frame" % ((time.time() - t) / c), flush=True)
for n in (story.NAMES if a.shots == ["all"] else a.shots): run(n)
print("DONE", flush=True)
