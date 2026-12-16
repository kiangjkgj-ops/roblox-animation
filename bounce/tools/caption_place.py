"""Face-aware caption placement.

Captions used to sit at one fixed height (61 % down the frame). In close-ups that is exactly where faces are, so
words covered eyes and mouths (million 0:10, 0:36-0:39, 1:21-1:29, 1:53-1:57). This module projects every visible
character's head into the frame from the baked camera, then picks, per caption, the first caption height from a
preferred list that stays clear of all faces for the caption's whole time on screen, inside the Shorts / Reels /
TikTok safe zone.

    boxes = face_boxes(clip, story)            # {global frame index (0-based): [(x0, y0, x1, y1), ...]} fractions
    base  = pick_baseline(boxes, f0, f1)       # caption baseline as a fraction of the frame height
"""
import json
import math
import os

HEAD_Z = 4.5          # head centre above the actor's floor point (studs, R6 at scale 1)
HEAD_R = 0.95         # half size of the head box incl. hair (studs)
ASPECT = 9 / 16       # width / height of the vertical frame

# caption baselines to try, best first (fractions of the frame height). Safe zone for Shorts, Reels and TikTok:
# nothing in the top ~14 % (channel name, search) or the bottom ~22 % (title, description, buttons).
BASELINES = [0.61, 0.70, 0.76, 0.34, 0.27, 0.52]
CAP_H = 0.055         # caption height above the baseline (fraction of the frame height, incl. outline)
CAP_DROP = 0.015      # outline below the baseline
CAP_W = 0.62          # widest caption (fraction of the frame width), centred


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1e-9
    return (a[0] / n, a[1] / n, a[2] / n)


def project(cam, p):
    """World point -> (x, y) frame fractions from the top-left, and depth. None when behind the camera."""
    f = _norm(_sub(cam["target"], cam["pos"]))
    r = _norm(_cross(f, (0, 0, 1)))
    u = _cross(r, f)
    d = _sub(p, cam["pos"])
    z = _dot(d, f)
    if z < 0.3:
        return None
    t = 2 * math.tan(math.radians(cam["fov"]) / 2)       # the vertical (long) side spans fov
    y = 0.5 - (_dot(d, u) / z) / t + cam.get("sy", 0.0)
    x = 0.5 + (_dot(d, r) / z) / t / ASPECT - cam.get("sx", 0.0) / ASPECT
    return x, y, z


def frame_boxes(fr):
    cam = fr["cam"]
    t = 2 * math.tan(math.radians(cam["fov"]) / 2)
    out = []
    for st in fr["actors"].values():
        if not st.get("vis", True):
            continue
        lx, ly, lz = st["loc"]
        c = project(cam, (lx, ly, lz + HEAD_Z))
        if c is None:
            continue
        x, y, z = c
        h = HEAD_R / z / t                       # half height as a fraction of the frame height
        w = h / ASPECT
        box = (x - w, y - h * 1.15, x + w, y + h)
        if box[2] < 0 or box[0] > 1 or box[3] < 0 or box[1] > 1:
            continue
        out.append(box)
    return out


def face_boxes(clip, story):
    boxes = {}
    for i, seg in enumerate(story.SEGMENTS):
        t0, t1 = seg[1], seg[2]
        f0, f1 = story.frames_of(t0, t1)
        bp = os.path.join(clip, "segs", str(i), "bake.json")
        if not os.path.exists(bp):
            continue
        frames = json.load(open(bp))["frames"]
        for k, fr in enumerate(frames[: f1 - f0]):
            boxes[f0 + k] = frame_boxes(fr)
    return boxes


def _hits(base, boxes, half_w):
    y0, y1 = base - CAP_H, base + CAP_DROP
    x0, x1 = 0.5 - half_w, 0.5 + half_w
    for b in boxes:
        if b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0:
            return True
    return False


def pick_baseline(boxes, f0, f1, width=0.35):
    """First baseline in BASELINES clear of every face from frame f0 up to f1 (exclusive); the default when none is."""
    span = [b for f in range(f0, max(f0 + 1, f1)) for b in boxes.get(f, [])]
    half = min(CAP_W, width) / 2 + 0.02
    for base in BASELINES:
        if not _hits(base, span, half):
            return base
    # nothing is fully clear: the one that overlaps faces for the fewest frames
    best, cost = BASELINES[0], 1e9
    for base in BASELINES:
        c = sum(1 for f in range(f0, max(f0 + 1, f1)) if _hits(base, boxes.get(f, []), half))
        if c < cost:
            best, cost = base, c
    return best


def covered(boxes, base, f, width=0.35):
    """True when a caption at this baseline covers a face in frame f (used by the QC report)."""
    return _hits(base, boxes.get(f, []), min(CAP_W, width) / 2 + 0.02)
