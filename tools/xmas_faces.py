"""The shared face pictures draw sad/worried brows sloping like angry ones and the other way round. This film needs readable
emotions, so it uses corrected copies: assets/generated/faces/film/* (dark eyes) and faces/purple/* (Krampus' people)."""
import glob, os
import numpy as np
from PIL import Image
from scipy import ndimage as ni
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "generated", "faces")
SWAP = ("worried", "terror", "sad", "teary", "cry", "blushing", "angry", "furious", "evil", "pain", "sob")
os.makedirs(os.path.join(F, "film"), exist_ok=True)
MARK = os.path.join(F, "purple", "BROWS_FIXED")
def fix(p, q, swap):
    im = Image.open(p).convert("RGBA"); a = np.array(im); n = 0
    if swap:
        al = a[..., 3] > 25
        lab, k = ni.label(al, np.ones((3, 3))); H, W = al.shape; c = []
        for i, sl in enumerate(ni.find_objects(lab)):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            m = lab[sl] == i + 1; col = a[sl][m][:, :3].astype(int)
            if w > W * .1 and h < w * .75 and col.max(1).mean() < 90: c.append((sl[0].start, sl, m))
        c = sorted(c, key=lambda t: t[0])[:2]
        for _, sl, m in c:
            r = a[sl].copy(); keep = r.copy(); r[~m] = 0; keep[m] = 0
            fl = r[:, ::-1]; mm = m[:, ::-1]; keep[mm] = fl[mm]; a[sl] = keep; n += 1
    Image.fromarray(a).save(q); return n
bad = []
for p in sorted(glob.glob(os.path.join(F, "*.png"))):
    b = os.path.basename(p)[:-4]; s = b.split("_")[0] in SWAP
    if s != (fix(p, os.path.join(F, "film", b + ".png"), s) == 2): bad.append(b)
    if s and os.path.exists(os.path.join(F, "purple", b + ".png")) and not os.path.exists(MARK):
        pp = os.path.join(F, "purple", b + ".png")
        if fix(pp, pp, True) != 2: bad.append("purple/" + b)
open(MARK, "w").write("brows corrected by tools/xmas_faces.py\n"); print("not fixed:", bad)
