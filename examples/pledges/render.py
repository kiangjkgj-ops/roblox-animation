"""Full-size render, one folder per scene: python render.py [seg ...] -> segs/<i>/frames. Run again to pick up where it stopped; delete segs/<i> to redo one scene."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(H)
import story
ids = [int(a) for a in sys.argv[1:]] or list(range(len(story.SEGMENTS)))
def one(i):
    r = subprocess.run([sys.executable, "../../bounce/run.py", os.path.join(H, "story.py"), "--fps", str(story.FPS), "--res", os.environ.get("RES", "1080x1920"), "--samples", os.environ.get("SAMPLES", "5"), "--quality", os.environ.get("QUALITY", "preview"), "--sheet-only", "--out", "segs/%d" % i],
                       capture_output=True, text=True, env=dict(os.environ, SEG=str(i), RESUME="1", CAM_COLLIDE="0"))
    print(i, story.SEGMENTS[i][0], "ok" if "done ->" in r.stdout else "FAILED " + (r.stdout + r.stderr)[-900:], flush=True)
with ThreadPoolExecutor(int(os.environ.get("JOBS", 2))) as ex: list(ex.map(one, ids))
print("RENDER FINISHED", flush=True)
