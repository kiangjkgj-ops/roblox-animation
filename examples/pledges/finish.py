"""Put the film together: colour, subtitles, cut to black, sound, one clip per scene, QC.  python finish.py [--res 1080x1920]"""
import glob, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "..", "bounce", "tools"); sys.path[:0] = [T, H]; os.chdir(H)
from PIL import Image
import post, grade, story, captions
FPS = story.FPS; COL = dict(narr=(255, 255, 255), chet=(255, 205, 60), noah=(120, 200, 255), kai=(255, 170, 90), santa=(140, 240, 150))
for k, c in COL.items(): post.STYLES["sp_" + k] = dict(post.STYLES["word"], cap=29.0 / 540, stroke=4.8 / 540, wrap=.94, color=c)
SCENES = [("1_christmas_eve", 0, 3), ("2_the_final_task", 4, 8), ("3_the_preparation", 9, 13), ("4_the_heist", 14, 21), ("5_the_wrong_house", 22, 25), ("6_santa_arrives", 26, 31), ("7_the_twist", 32, 36), ("8_christmas_morning", 37, 40)]
SRC = {}
for i, (n, a, b, *_) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(a, b)
    for k in range(f1 - f0): SRC[f0 + k + 1] = "segs/%d/frames/%04d.png" % (i, k + 1)
CAPS = json.load(open("captions.json")) if os.path.exists("captions.json") else []
def cap(n):
    t = (n - 1) / FPS; f = "frames/%04d.png" % n
    if t >= story.BLACK: Image.new("RGB", Image.open(f).size).save(f); return
    live = [c for c in CAPS if c[0] <= t + 1e-6 < c[1]]
    if live: im = Image.open(f).convert("RGBA"); post._draw_caps(im, live, t, FPS); im.convert("RGB").save(f, compress_level=1)
def sfx():
    import foley
    out = []; prev = None
    for i, (n, a, b, st, _) in enumerate(story.SEGMENTS):
        bake = json.load(open("segs/%d/bake.json" % i)); base = story.frames_of(a, b)[0] / FPS
        fx, _bed = foley.segment(bake, base, st, prev); prev = st; own = [[round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")] for e in bake.get("effects", []) if e["kind"] == "sfx"]
        out += [[q[0], q[1], q[2] * .8] for q in fx if q[1].startswith("step_")] + own
    out = [e for e in out if e[2] > .01 and e[0] < story.BLACK]; out.sort(key=lambda e: e[0]); json.dump(out, open("sfx.json", "w")); return out
if __name__ == "__main__":
    gone = [f for f in SRC.values() if not os.path.exists(f)]; assert not gone, (len(gone), gone[:3])
    CAPS[:] = captions.main(); os.makedirs("frames", exist_ok=True); os.makedirs("scenes", exist_ok=True); print(len(sfx()), "sounds")
    grade.grade_files([(SRC[n], "frames/%04d.png" % n) for n in SRC], "vivid")
    with ProcessPoolExecutor(4) as ex: list(ex.map(cap, sorted(SRC), chunksize=8))
    print("pictures done", flush=True); subprocess.run([sys.executable, "mix_film.py"], check=True); post.encode("frames", "silent.mp4", FPS)
    out = os.environ.get("OUT", "out.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "silent.mp4", "-i", "audio/final_audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
    for nm, a, b in SCENES:
        t0, t1 = story.frames_of(story.SEGMENTS[a][1], 0)[0] / FPS, story.frames_of(story.SEGMENTS[b][2], 0)[0] / FPS
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % t0, "-i", out, "-t", "%.4f" % (t1 - t0), "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "scenes/scene_%s.mp4" % nm], check=True)
    print("FINISHED", out)
