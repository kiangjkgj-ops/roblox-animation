"""New voice on an already drawn film: every finished picture is kept, each shot is played faster so it still starts and ends on the
same words. 30 fps, so about every drawn 24 fps picture is used.   python retime.py plan | draw"""
import json, os, sys, shutil, importlib.util
import numpy as np
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); T = os.path.join(H, "..", "..", "tools"); sys.path[:0] = [T, H]
OLD = os.path.join(H, "..", "christmas_enemy"); OUT = 30
def mod(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def build():
    o, n = mod("so", OLD + "/story.py"), mod("sn", H + "/story.py"); ot, nt = json.load(open(OLD + "/timings.json")), json.load(open("timings.json"))
    assert [w.lower() for w in ot["words"]] == [w.lower() for w in nt["words"]]
    A = []                                                       # per shot: anchors (new time, old time)
    for a, b in zip(o.SEGMENTS, n.SEGMENTS):
        assert a[0] == b[0]; P = [(b[1], a[1])]; r = (a[2] - a[1]) / (b[2] - b[1])
        for (o0, _), (n0, _) in zip(ot["times"], nt["times"]):     # follow the words inside long shots, but never lurch
            if n0 - P[-1][0] < 1.1 or b[2] - n0 < 1.1 or not a[1] < o0 < a[2]: continue
            s1, s2 = (o0 - P[-1][1]) / (n0 - P[-1][0]), (a[2] - o0) / (b[2] - n0)
            if abs(s1 / r - 1) < .14 and abs(s2 / r - 1) < .14: P.append((n0, o0))
        P.append((b[2], a[2])); A.append(P)
    return o, n, ot, nt, A
def cap(a):
    import post, grade
    from PIL import Image
    k, live, g = a; f = "frames/%04d.png" % k
    im = Image.open(g).convert("RGBA")
    if live: post._draw_caps(im, live, (k - 1) / OUT, OUT)
    im.convert("RGB").save(f, compress_level=1)
if __name__ == "__main__":
    o, n, ot, nt, A = build(); END = nt["duration"]
    new2old = lambda t: next(np.interp(t, *zip(*P)) for P in A if t < P[-1][0] or P is A[-1])
    def old2new(t):
        P = next(P for P in A if t < P[-1][1] or P is A[-1]); return float(np.interp(t, [q[1] for q in P], [q[0] for q in P]))
    N = int(round(END * OUT)); src = []; bounds = [o.frames_of(s[1], s[2]) for s in o.SEGMENTS]
    for k in range(N):
        t = (k + .5) / OUT; i = next((i for i, P in enumerate(A) if t < P[-1][0]), len(A) - 1); f0, f1 = bounds[i]
        src.append((i, int(np.clip(int(np.interp(t, *zip(*A[i])) * o.FPS) - f0, 0, f1 - f0 - 1)) + 1))
    sp = [(P[-1][1] - P[0][1]) / (P[-1][0] - P[0][0]) for P in A]
    print("pictures", N, "used", len(set(src)), "of", bounds[-1][1], "| speed min %.2f max %.2f mean %.2f" % (min(sp), max(sp), np.mean(sp)))
    print({a[0]: round(s, 2) for a, s in zip(o.SEGMENTS, sp)})
    off = [(old2new(a[0]) - b[0], w) for a, b, w in zip(ot["times"], nt["times"], nt["words"])]
    print("picture vs word drift: mean %.2f max %.2f s" % (np.mean([abs(x) for x, _ in off]), max(abs(x) for x, _ in off)), sorted(off, key=lambda q: -abs(q[0]))[:6])
    oc = json.load(open(OLD + "/captions_placed.json")); W = nt["times"]; assert len(oc) == len(W)
    caps = [[W[i][0] if i else 0.0, min(W[i + 1][0], W[i][1] + .35) if i + 1 < len(W) else W[i][1] + .35] + c[2:] for i, c in enumerate(oc)]
    assert all(c[1] - c[0] > .05 for c in caps), "a caption is too short to be seen"
    json.dump(caps, open("captions_placed.json", "w"))
    fx = []
    for e in json.load(open(OLD + "/sfx.json")):
        t = old2new(e[0]); d = len(e) > 3 and e[3] and max(.2, old2new(min(e[0] + e[3], ot["duration"] - .01)) - t); fx.append([round(t, 3), e[1], e[2], d or None])
    json.dump(fx, open("sfx.json", "w")); json.dump(src, open("src.json", "w"))
    if sys.argv[1:] == ["draw"]:
        import grade
        os.makedirs("frames", exist_ok=True)
        key = lambda s: "clean/%02d_%04d.png" % s; os.makedirs("clean", exist_ok=True)      # coloured pictures, kept without captions
        need = [s for s in sorted(set(src)) if not os.path.exists(key(s))]
        grade.grade_files([(OLD + "/segs/%d/frames/%04d.png" % s, key(s)) for s in need], "vivid"); print("coloured", len(need), flush=True)
        jobs = [(k + 1, [c for c in caps if c[0] <= k / OUT + 1e-6 < c[1]], key(src[k])) for k in range(N)]
        with ProcessPoolExecutor(4) as ex: list(ex.map(cap, jobs, chunksize=8))
        import post; post.encode("frames", "silent.mp4", OUT); print("DRAWN")
