"""Finish the film: captions (4 workers), stereo mix, encode, join, QC.  python finish.py [first_frame_without_caption]"""
import json, os, sys, subprocess, glob, shutil
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "..", "tools"); sys.path[:0] = [T, H]; os.chdir(H)
from PIL import Image
import post, grade, story
FPS = story.FPS; caps = json.load(open("captions_placed.json"))
SRC = {}
for i, (n, a, b, *_) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(a, b)
    for k in range(f1 - f0): SRC[f0 + k + 1] = "segs/%d/frames/%04d.png" % (i, k + 1)
def cap(n):
    t = (n - 1) / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
    if live:
        f = "frames/%04d.png" % n; im = Image.open(f).convert("RGBA"); post._draw_caps(im, live, t, FPS); im.convert("RGB").save(f, compress_level=1)
if __name__ == "__main__":
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    if K <= len(SRC):
        redo = range(max(1, K - 2), min(len(SRC), K + 2) + 1) if K > 1 else range(1, len(SRC) + 1)
        grade.grade_files([(SRC[n], "frames/%04d.png" % n) for n in redo], "vivid")
        with ProcessPoolExecutor(4) as ex: list(ex.map(cap, range(max(1, K - 2), len(SRC) + 1), chunksize=8))
    print("captions done", flush=True)
    subprocess.run([sys.executable, "mix_film.py"], check=True)
    post.encode("frames", "silent.mp4", FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "silent.mp4", "-i", "audio/final_audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", "out.mp4"], check=True)
    import qc; print("QC errors:", qc.run(H), flush=True); print("FINISHED")
