"""Automated quality control for a rendered story clip. Runs at the end of story_render.py, or by hand:

    python bounce/tools/qc.py bounce/clips/<name>            -> prints the report, writes <clip>/qc_report.json

It looks at everything the plan checks (make_video.py check) cannot see, because it only exists after baking,
rendering and mixing:

  ASSET      a face, avatar or face variant the bake asks for is missing on disk
  CAST       one character name drawn with two different avatars (inconsistent appearance)
  SPIN       a character turns faster than ~70 deg in one frame (reads as a snap)
  TELEPORT   a character jumps more than 2.5 studs in one frame inside a shot
  FLOAT      a character hangs more than 1.5 studs above the floor for over 1.5 s
  SINK       a character's feet are more than 0.5 stud under the floor (and the plan did not sink them)
  OVERLAP    two characters stand inside each other (closer than 1.5 studs) for over 0.3 s
  PLAIN      a character on screen wears a plain face (the default Roblox smile, a flat mouth, eyes only, or no face
             set, which shows the avatar's own face) instead of an expression (plan "expressive_faces": false = ok)
  NOFACE     a shot over 1.2 s where no character's face is in frame (empty shot or camera aimed wrong)
  FLAT       a run of frames with almost no picture detail: black, a wall or a body filling the lens
  CAPTION    a caption covers a face, leaves the Shorts/Reels/TikTok safe zone, or does not match the script
  MONEY      a money amount in the captions is not written like $1,000,000 / $0.01
  AUDIO      audio and video lengths differ, loudness is off target, the music is too close to the voice, or
             the audio clips
Errors must be fixed; warnings are worth a look. Intentional moments (an ending fade to black) are allowed in
<clip>/qc.json: {"allow_flat": [[118.9, 120.0]], "allow_noface": [[44.0, 47.0]]}.
"""
import glob
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import caption_place as CP  # noqa: E402

FACES = os.path.join(ROOT, "assets", "generated", "faces")


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, kind, t, msg):
        self.items.append(dict(level=level, kind=kind, t=None if t is None else round(t, 2), msg=msg))

    def errors(self):
        return [i for i in self.items if i["level"] == "error"]


def _story(clip):
    import importlib.util
    spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _in(t, spans):
    return any(a <= t <= b for a, b in spans)


def _runs(times, gap):
    out = []
    for t in times:
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def check_bakes(clip, story, R, allow):
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    cast = plan.get("cast", {})
    avatars = set(os.path.basename(os.path.dirname(p)) for p in
                  glob.glob(os.path.join(ROOT, "assets", "avatars*", "*", "avatar.json")))
    for name, av in cast.items():
        if avatars and av not in avatars:
            R.add("error", "ASSET", None, "%s is drawn as avatar '%s', which is not in assets/" % (name, av))
    seen = {}
    for i, b in enumerate(plan["beats"]):                       # per-beat avatar overrides
        for name, av in (b.get("cast") or {}).items():
            seen.setdefault(name, set()).add(av)
    for name, avs in seen.items():
        avs.add(cast.get(name, name))
        if len(avs) > 1:
            R.add("warn", "CAST", None, "%s is drawn with different avatars: %s" % (name, sorted(avs)))
    faces_missing = set()
    plain_ok = plan.get("expressive_faces", True) is False
    PLAIN = {"happy", "neutral", "talk", "blank", None}
    for i, seg in enumerate(story.SEGMENTS):
        bp = os.path.join(clip, "segs", str(i), "bake.json")
        if not os.path.exists(bp):
            R.add("error", "ASSET", seg[1], "segment %d (%s) was never baked/rendered" % (i, seg[0]))
            continue
        B = json.load(open(bp))
        fps = B["fps"]
        fr = B["frames"]
        T0 = seg[1]
        sink_ok = {n for n, a in (B.get("actors") or {}).items() if isinstance(a, dict) and a.get("sink")}
        spin_lim = math.radians(70) * 24.0 / fps
        float_t, overlap_t, sink_t = {}, {}, {}
        plain = {}
        for k, f in enumerate(fr):
            t = T0 + k / fps
            for n, s in f["actors"].items():
                fc = s.get("face")
                if fc and not os.path.exists(os.path.join(FACES, fc + ".png")):
                    faces_missing.add(fc)
                if not s.get("vis", True):
                    continue
                base = fc.replace("_m_blink", "").replace("_blink", "").replace("_m", "") if fc else None
                if base in PLAIN and not plain_ok:
                    plain.setdefault(n, []).append(t)
                z = s["loc"][2]
                if z > 1.5:
                    float_t.setdefault(n, []).append(t)
                if z < -0.5 and n not in sink_ok:
                    sink_t.setdefault(n, []).append(t)
                if k and f.get("cut") == fr[k - 1].get("cut"):
                    p = fr[k - 1]["actors"].get(n)
                    if p and p.get("vis", True):
                        dy = abs((s["yaw"] - p["yaw"] + math.pi) % (2 * math.pi) - math.pi)
                        if dy > spin_lim:
                            R.add("warn", "SPIN", t, "%s turns %d deg in one frame" % (n, math.degrees(dy)))
                        d = math.dist(s["loc"][:2], p["loc"][:2])
                        if d > 2.5:
                            R.add("error", "TELEPORT", t, "%s jumps %.1f studs in one frame" % (n, d))
            vis = [(n, s) for n, s in f["actors"].items() if s.get("vis", True)]
            for a in range(len(vis)):
                for b in range(a + 1, len(vis)):
                    (na, sa), (nb, sb) = vis[a], vis[b]
                    if abs(sa["loc"][2] - sb["loc"][2]) < 2 and math.dist(sa["loc"][:2], sb["loc"][:2]) < 1.5:
                        overlap_t.setdefault((na, nb), []).append(t)
        for n, ts in plain.items():
            for a, b in _runs(ts, 1.5 / fps):
                R.add("warn", "PLAIN", a, "%s shows a plain face until %.1f s" % (n, b))
        for n, ts in float_t.items():
            for a, b in _runs(ts, 1.5 / fps):
                if b - a > 1.5:
                    R.add("warn", "FLOAT", a, "%s floats above the floor until %.1f s" % (n, b))
        for n, ts in sink_t.items():                       # short dips are landings and falls: only sustained
            for a, b in _runs(ts, 1.5 / fps):
                if b - a > 1.0:
                    R.add("warn", "SINK", a, "%s stays under the floor until %.1f s" % (n, b))
        for (na, nb), ts in overlap_t.items():
            for a, b in _runs(ts, 1.5 / fps):
                if b - a > 0.3:
                    R.add("error", "OVERLAP", a, "%s and %s stand inside each other until %.1f s" % (na, nb, b))
        # shots with no face at all
        cuts = {}
        for k, f in enumerate(fr):
            cuts.setdefault(f.get("cut", 0), []).append(k)
        for c, idx in cuts.items():
            t0, t1 = T0 + idx[0] / fps, T0 + idx[-1] / fps
            if t1 - t0 < 1.2 or _in(t0, allow.get("allow_noface", [])):
                continue
            if not any(CP.frame_boxes(fr[k]) for k in idx[:: max(1, len(idx) // 6)]):
                R.add("warn", "NOFACE", t0, "a %.1f s shot (to %.1f s) shows no face" % (t1 - t0, t1))
    for fc in sorted(faces_missing):
        R.add("error", "ASSET", None, "face image missing: assets/generated/faces/%s.png" % fc)


def check_frames(clip, R, allow, fps):
    out = os.path.join(clip, "out.mp4")
    if not os.path.exists(out):
        R.add("error", "FLAT", None, "no out.mp4 to check")
        return None
    W, H = 54, 96
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", out, "-vf", "scale=%d:%d" % (W, H), "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    import numpy as np
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    # 6 x 8 tiles: a frame is empty when three quarters of its tiles are flat and they all have about the same
    # colour. A caption or a phone pop-up only fills a few tiles, so it cannot hide an empty frame any more.
    T = F.reshape(len(F), 8, H // 8, 6, W // 6).transpose(0, 1, 3, 2, 4).reshape(len(F), 48, -1)
    flat = (T.std(2) < 5.0).mean(1)
    spread = T.mean(2).std(1)
    bad = [k / fps for k in range(len(F)) if flat[k] >= 0.75 and spread[k] < 14.0]
    for a, b in _runs(bad, 1.5 / fps):
        if b - a < 2.5 / fps or _in(a, allow.get("allow_flat", [])):
            continue
        R.add("error", "FLAT", a, "%.2f s of empty picture (black, a wall or a body over the lens) until %.2f s"
              % (b - a + 1 / fps, b))
    return len(F) / fps


def check_captions(clip, story, R):
    cp = os.path.join(clip, "captions_placed.json")
    if not os.path.exists(cp):
        R.add("warn", "CAPTION", None, "no captions_placed.json (render older than the caption placer)")
        return
    caps = json.load(open(cp))
    boxes = CP.face_boxes(clip, story)
    fps = story.FPS
    covered = 0
    for t0, t1, text, style, base in caps:
        f0, f1 = int(round(t0 * fps)), int(round(t1 * fps))
        n = sum(1 for f in range(f0, max(f0 + 1, f1)) if CP.covered(boxes, base, f, 0.06 * len(text) + 0.04))
        if n > max(2, 0.4 * (f1 - f0)):
            covered += 1
            R.add("warn", "CAPTION", t0, "'%s' covers a face for %d frames" % (text, n))
        if not (0.2 <= base <= 0.78):
            R.add("error", "CAPTION", t0, "'%s' is outside the safe zone (at %.0f %% height)" % (text, base * 100))
        if "$" in text and not re.fullmatch(r"\$\d{1,3}(,\d{3})*(\.\d\d)?", text.strip(".,!?")):
            R.add("error", "MONEY", t0, "money written as '%s'" % text)
    tm = json.load(open(os.path.join(clip, "timings.json")))
    script = re.findall(r"[a-z0-9$',.]+", " ".join(tm["words"]).lower())
    shown = [c[2] for c in caps]
    if len(shown) != len([w for w in tm["words"] if w.strip('".,!?;:¿¡…')]):
        R.add("warn", "CAPTION", None, "%d captions for %d spoken words" % (len(shown), len(tm["words"])))
    if caps and caps[-1][1] > tm["duration"] + 0.05:
        R.add("warn", "CAPTION", caps[-1][0], "the last caption outlasts the voice track")
    R.add("info", "CAPTION", None, "%d captions, %d placed off a face, %d still touching one" %
          (len(caps), sum(1 for c in caps if c[4] != CP.BASELINES[0]), covered))
    _ = script


def check_audio(clip, R, video_len):
    out = os.path.join(clip, "out.mp4")
    if not os.path.exists(out):
        return
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration",
                         "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    try:
        alen = float(pr)
        if video_len and abs(alen - video_len) > 0.25:
            R.add("error", "AUDIO", None, "audio %.2f s vs video %.2f s: out of sync at the end" % (alen, video_len))
    except ValueError:
        R.add("error", "AUDIO", None, "no audio stream in out.mp4")
        return
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = None
    for m in re.finditer(r"I:\s+(-?[\d.]+) LUFS", r):          # the last one is the summary
        pass
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    if m:
        lufs = float(m.group(1))
        if not -16.5 <= lufs <= -12.5:
            R.add("warn", "AUDIO", None, "loudness %.1f LUFS (Shorts target about -14)" % lufs)
        R.add("info", "AUDIO", None, "loudness %.1f LUFS" % lufs)
    if p and max(float(x) for x in p) > -0.5:
        R.add("warn", "AUDIO", None, "true peak %.1f dBFS: may clip on phones" % max(float(x) for x in p))
    sp = os.path.join(clip, "audio", "mix_stats.json")
    if os.path.exists(sp):
        s = json.load(open(sp))
        gap = s["voice_rms_db"] - s["bed_rms_db"]
        if gap < 12:
            R.add("error", "AUDIO", None, "music only %.0f dB under the voice: it will drown the words" % gap)
        R.add("info", "AUDIO", None, "music sits %.0f dB under the voice" % gap)


def run(clip):
    clip = os.path.abspath(clip)
    story = _story(clip)
    ap = os.path.join(clip, "qc.json")
    allow = json.load(open(ap)) if os.path.exists(ap) else {}
    import plan_story                                   # spans may be word anchors ("b16", "b34w2+0.5", "end")
    for k in ("allow_flat", "allow_noface"):
        allow[k] = [[plan_story.clip_time(clip, a) - 0.1,
                     plan_story.clip_time(clip, b) + (5.0 if b == "end" else 0.1)] for a, b in allow.get(k, [])]
    R = Report()
    check_bakes(clip, story, R, allow)
    vlen = check_frames(clip, R, allow, story.FPS)
    check_captions(clip, story, R)
    check_audio(clip, R, vlen)
    # collapse repeats of the same kind of warning for the same thing (one line per second is plenty)
    seen, items = set(), []
    for it in sorted(R.items, key=lambda i: (i["t"] is None, i["t"] or 0)):
        key = (it["kind"], it["msg"].split(" ")[0], None if it["t"] is None else int(it["t"]))
        if it["kind"] in ("SPIN", "SINK") and key in seen:
            continue
        seen.add(key)
        items.append(it)
    R.items = items
    json.dump(R.items, open(os.path.join(clip, "qc_report.json"), "w"), indent=1)
    for it in R.items:
        t = "" if it["t"] is None else "%6.2fs " % it["t"]
        print("%-5s %-9s %s%s" % (it["level"].upper(), it["kind"], t, it["msg"]))
    e = len(R.errors())
    w = sum(1 for i in R.items if i["level"] == "warn")
    print("QC: %d error(s), %d warning(s)  -> %s" % (e, w, os.path.join(clip, "qc_report.json")))
    return e


if __name__ == "__main__":
    sys.exit(1 if run(sys.argv[1]) else 0)
