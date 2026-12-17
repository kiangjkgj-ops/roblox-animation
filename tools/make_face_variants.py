"""Make blink and mouth variants of every cartoon face, for automatic blinking and lip-sync.

    python tools/make_face_variants.py         -> assets/generated/faces/<face>_blink.png, <face>_m.png, <face>_m_blink.png

<face>_blink   the same face with the eyes closed (a soft lid curve where each eye was)
<face>_m       the same face with the mouth in the other position: closed mouths open (the "talk" mouth), open mouths
               half close. Lip-sync alternates <face> and <face>_m with the voice, so the expression is kept while
               the character talks (before, talking swapped the whole face to "talk" and lost the emotion).
Faces whose eyes are not simple round eyes (hearts, spirals, tears, already closed) get no _blink variant; the
engine then simply does not blink with that face.
"""
import glob
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets", "generated", "faces")
NO_BLINK = {"dizzy", "love", "sleep", "joy", "cry", "teary", "sob", "blank"}


def cheeks(img):
    """Blush cheeks: pink blobs off to the sides (a pink tongue sits in the middle and is not one). They are never
    part of the mouth: not measured with it and not erased when the mouth changes."""
    px = np.array(img).astype(int)
    pink = (px[..., 3] > 20) & (px[..., 0] > 180) & (px[..., 1] < 170) & (px[..., 2] > 90)
    lab, _ = ndimage.label(pink)
    out = np.zeros(pink.shape, bool)
    for k, s in enumerate(ndimage.find_objects(lab), 1):
        if abs((s[1].start + s[1].stop) / 2 - 512) > 120:
            out |= lab == k
    return out


def parts(img):
    a = (np.array(img)[..., 3] > 100) & ~cheeks(img)
    lab, n = ndimage.label(a)
    out = []
    for k, s in enumerate(ndimage.find_objects(lab), 1):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if (y1 - y0) * (x1 - x0) > 300:
            out.append(dict(k=k, y0=y0, y1=y1, x0=x0, x1=x1, h=y1 - y0, w=x1 - x0))
    return lab, out


def eyes_of(ps):
    return [p for p in ps if 140 <= p["h"] <= 330 and 170 <= p["w"] <= 340 and 290 <= p["y0"] <= 560]


def mouth_of(ps):
    low = [p for p in ps if p["y0"] >= 560 and abs((p["x0"] + p["x1"]) / 2 - 512) < 140]
    return max(low, key=lambda p: p["w"] * p["h"]) if low else None


def ink(img):
    """The line colour of the face (darkest opaque pixels)."""
    a = np.array(img)
    m = a[..., 3] > 200
    if not m.any():
        return (17, 17, 17, 255)
    rgb = a[..., :3][m]
    d = rgb[rgb.sum(1) <= np.percentile(rgb.sum(1), 10)]
    return tuple(int(v) for v in d.mean(0)) + (255,)


def blink(img, eyes):
    out = img.copy()
    px = np.array(out)
    for e in eyes:
        px[e["y0"] - 4:e["y1"] + 4, e["x0"] - 4:e["x1"] + 4] = 0          # erase the open eye (ring + pupil)
    out = Image.fromarray(px)
    d = ImageDraw.Draw(out)
    col = ink(img)
    for e in eyes:
        cy = e["y0"] + e["h"] * 0.55
        w = e["w"] * 0.82
        cx = (e["x0"] + e["x1"]) / 2
        box = (cx - w / 2, cy - e["h"] * 0.28, cx + w / 2, cy + e["h"] * 0.28)
        d.arc(box, 20, 160, fill=col, width=max(14, int(e["w"] * 0.075)))
    return out


def mouth_alt(img, mouth, talk_img, talk_mouth):
    px = np.array(img)
    keep = cheeks(img)
    blush = px.copy()
    if mouth["h"] >= 90:                          # open mouth -> half closed (squash it towards its top)
        crop = Image.fromarray(px[mouth["y0"]:mouth["y1"], mouth["x0"]:mouth["x1"]])
        nh = max(20, int(mouth["h"] * 0.45))
        px[mouth["y0"]:mouth["y1"], mouth["x0"]:mouth["x1"]] = 0
        out = Image.fromarray(px)
        out.alpha_composite(crop.resize((mouth["w"], nh), Image.LANCZOS), (mouth["x0"], mouth["y0"]))
        return _restore(out, blush, keep)
    # closed or small mouth -> the "talk" mouth, centred where this mouth is
    px[mouth["y0"] - 3:mouth["y1"] + 3, mouth["x0"] - 3:mouth["x1"] + 3] = 0
    if keep.any():                                # mouth ends drawn over a cheek: clear them too (cheeks come back)
        y0, y1 = mouth["y0"] - 30, mouth["y1"] + 30
        px[y0:y1, mouth["x0"] - 60:mouth["x1"] + 60][~keep[y0:y1, mouth["x0"] - 60:mouth["x1"] + 60]] = 0
    out = Image.fromarray(px)
    t = talk_mouth
    crop = talk_img.crop((t["x0"], t["y0"], t["x1"], t["y1"]))
    cx = (mouth["x0"] + mouth["x1"]) // 2
    out.alpha_composite(crop, (cx - t["w"] // 2, max(0, mouth["y0"] - 30)))
    return _restore(out, blush, keep)


def _restore(out, orig, keep):
    """Put the cheeks back under the new mouth (the mouth is drawn over them, as in the base face)."""
    if not keep.any():
        return out
    base = np.zeros_like(orig)
    base[keep] = orig[keep]
    full = ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=12))   # gaps where a line crossed it
    gap = full & ~keep
    if gap.any():
        base[gap] = np.median(orig[keep], axis=0).astype(orig.dtype)
    under = Image.fromarray(base)
    under.alpha_composite(out)
    return under


def main():
    talk = Image.open(os.path.join(DIR, "talk.png")).convert("RGBA")
    talk_mouth = mouth_of(parts(talk)[1])
    made = []
    for f in sorted(glob.glob(os.path.join(DIR, "*.png"))):
        name = os.path.basename(f)[:-4]
        if name.endswith(("_blink", "_m")):
            continue
        img = Image.open(f).convert("RGBA")
        _lab, ps = parts(img)
        eyes = eyes_of(ps) if name not in NO_BLINK else []
        mouth = mouth_of(ps)
        if len(eyes) == 2:
            blink(img, eyes).save(os.path.join(DIR, name + "_blink.png"))
            made.append(name + "_blink")
        if mouth is not None and name != "sleep":
            m = mouth_alt(img, mouth, talk, talk_mouth)
            m.save(os.path.join(DIR, name + "_m.png"))
            made.append(name + "_m")
            if len(eyes) == 2:
                blink(m, eyes).save(os.path.join(DIR, name + "_m_blink.png"))
                made.append(name + "_m_blink")
    meta = {}
    for f in sorted(glob.glob(os.path.join(DIR, "*.png"))):
        name = os.path.basename(f)[:-4]
        if name.endswith(("_blink", "_m")):
            continue
        m = mouth_of(parts(Image.open(f).convert("RGBA"))[1])
        meta[name] = dict(blink=os.path.exists(os.path.join(DIR, name + "_blink.png")),
                          mouth=os.path.exists(os.path.join(DIR, name + "_m.png")),
                          open=bool(m and m["h"] >= 90))
    json.dump(meta, open(os.path.join(DIR, "variants.json"), "w"), indent=1)
    print(len(made), "face variants:", " ".join(made))


if __name__ == "__main__":
    main()
