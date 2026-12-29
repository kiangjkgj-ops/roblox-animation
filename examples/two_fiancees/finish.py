"""frames/ + sound -> my_two_fiancees_episode_1.mp4 (1080x1920, 30 fps): colour, soft glow, words, title.
--stills 10,200 single pictures; --range 3.3,13.7 out.mp4 one piece; --dir preview uses the quick pictures; --light half-size, no glow"""
import os, sys, bisect, subprocess, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
A = sys.argv; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H); import story; F = os.path.join(H, "../../assets/fonts"); W, Hh, FPS = 1080, 1920, 30; DIR = A[A.index("--dir") + 1] if "--dir" in A else "frames"; LIGHT = "--light" in A
COOL = lambda n: n[:2] == "F_" or n in ("B_gate", "A_city", "A_boss", "C_fort", "C_guards", "C_hotel", "G_room", "G_ph2", "G_file", "G_look", "G_tear"); LIFT = dict(A_city=.84, A_boss=.80, B_gate=.80, C_fort=.80, C_guards=.80, C_din=.84, C_hotel=.9, F_guard=.78, F_n1=.85, F_n2=.85, F_hands=.85, F_shadow=.85, G_room=.78, G_look=.84, G_tear=.84, B_wide=.86)
TOTAL = round(story.D * FPS); START = {n: round(a * FPS) for n, (a, b) in story.SHOTS.items()}; END = {n: round(b * FPS) for n, (a, b) in story.SHOTS.items()}
CAP = [("".join(ch for ch in w.lower() if ch.isalnum() or ch in "'?-é"), a, b, i) for i in story.VO for w, a, b in story.words(i)]
for k in range(len(CAP) - 1):
    w, a, b, i = CAP[k]; nx = CAP[k + 1]; CAP[k] = (w, a, nx[1] if nx[3] == i and nx[1] - b < .5 else min(b + .18, nx[1]), i)
for k, (w, a, b, i) in enumerate(CAP):                                # a word never hangs over into the next shot
    for c in story.CUTS:
        if a < c - .12 and c - .03 < b <= c + .45: CAP[k] = (w, a, c, i)
CAPY = dict(B_photos=1560, C_queen=1560, D_sleep=1560, A_exist=1330, G_int=1480)
HAVE = {n: sorted(int(q[:4]) for q in os.listdir(os.path.join(DIR, n)) if len(q) == 8) if os.path.isdir(os.path.join(DIR, n)) else [] for n in story.DRAW}
def src(k):
    n = [q for q in story.NAMES if START[q] <= k][-1]; i = k - START[n]; m = n
    if n == "X_title": return n, None
    if n == "G_mem": m, i = "E_share", i + 8                             # what she remembers: the laugh on the roof
    L = HAVE[m]; j = bisect.bisect_right(L, i) - 1; return n, os.path.join(DIR, m, "%04d.png" % L[max(0, j)]) if L else ""
def font(name, size, wt=None):
    f = ImageFont.truetype(os.path.join(F, name), size)
    if wt:
        try: ax = f.get_variation_axes(); f.set_variation_by_axes([wt if a["name"] in (b"Weight", "Weight") else a["default"] for a in ax])
        except Exception: pass
    return f
def grade(x, cool):
    x = x.astype(np.float32) / 255; g = cv2.GaussianBlur(np.clip(x - .62, 0, 1), (0, 0), 22); x = 1 - (1 - x) * (1 - g * .55); x = np.clip((x - .025) * 1.05, 0, 1); x = x ** .88 if cool else x; x = x + (.24 if cool else .38) * (x * x * (3 - 2 * x) - x)
    l = x.mean(2, keepdims=True); sat = 1.10 if cool else 1.16; x = l + (x - l) * sat; sh, hi = ((.97, .995, 1.06), (1.0, 1.0, 1.0)) if cool else ((1.0, .985, 1.02), (1.045, 1.01, .945)); t = np.clip(l, 0, 1); x = x * (np.float32(sh) * (1 - t) + np.float32(hi) * t)
    hsv = cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); h = (hsv[..., 0] + 180) % 360 - 180       # strong reds (ribbon, tie, crest, carpet) become burgundy
    m = np.clip((13 - np.abs(h + 3)) / 5, 0, 1) * np.clip((hsv[..., 1] - .50) / .12, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; bur = np.stack([x[..., 0] * .68, x[..., 1] * .62 + .01, x[..., 0] * .13 + x[..., 2] * .26], 2); x = x * (1 - m) + bur * m
    yy, xx = np.mgrid[-1:1:Hh * 1j, -1:1:W * 1j]; x = x * (1 - .17 * np.clip(xx ** 2 * .7 + yy ** 2 * .8, 0, 1.5) ** 1.5)[..., None]; return np.clip(x * 255 + .5, 0, 255).astype(np.uint8)
def text(im, xy, s, f, fill, stroke=0, sc=1.0, al=1.0, shadow=0, sf=(20, 10, 14), track=0):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if track: 
        w = sum(d.textlength(c, f) + track for c in s) - track; x = xy[0] - w / 2
        for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor="lm", stroke_width=stroke, stroke_fill=sf); x += d.textlength(c, f) + track
    else: d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)
    a = np.asarray(L).astype(np.float32); 
    if sc != 1: M = cv2.getRotationMatrix2D(xy, 0, sc); a = cv2.warpAffine(a, M, im.size, flags=cv2.INTER_LINEAR)
    b = np.asarray(im).astype(np.float32)
    if shadow: s_ = cv2.GaussianBlur(a[..., 3], (0, 0), shadow)[..., None] / 255 * .75 * al; b = b * (1 - s_) + np.float32([30, 12, 18]) * s_
    m = a[..., 3:] / 255 * al; return Image.fromarray(np.clip(b * (1 - m) + a[..., :3] * m, 0, 255).astype(np.uint8))
def speed(x, u, seed, amp):
    """manga speed lines rushing in from the edges"""
    r = np.random.default_rng(seed); L = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(L); c = (W / 2, Hh * .47)
    for _ in range(90): a = r.uniform(0, 2 * np.pi); q = r.uniform(620, 900); w = r.uniform(.006, .022); d.polygon([(c[0] + np.cos(a) * q * .82, c[1] + np.sin(a) * q)] + [(c[0] + np.cos(a + s * w) * 1500, c[1] + np.sin(a + s * w) * 1500) for s in (-1, 1)], fill=255)
    m = np.asarray(L).astype(np.float32)[..., None] / 255 * amp * u; return (x * (1 - m) + np.float32([255, 250, 244]) * m).astype(np.uint8)
ease = lambda u: u * u * (3 - 2 * u); U = lambda t, a, d: max(0, min(1, (t - a) / d))
def card(k):
    t = k / FPS - story.SHOTS["X_title"][0]; im = Image.new("RGB", (W, Hh), (0, 0, 0)); v = min(1, max(0, (story.D - k / FPS) / .4)); f = font("DMSerifDisplay-Italic.ttf", 176)
    for j, (w, y, t0, c) in enumerate((("MY TWO", 640, .18, (255, 250, 238)), ("FIANCÉES", 820, .34, (255, 250, 238)), ("WANT ME", 1000, .62, (255, 250, 238)), ("DEAD", 1200, .92, (206, 32, 48)))):
        u = 1 - (1 - U(t, t0, .16)) ** 3
        if u > 0: im = text(im, (540, y), w, f if j < 3 else font("DMSerifDisplay-Italic.ttf", 270), c, 0, 1.25 - .25 * u + .02 * U(t, t0, 4), u * v)
    u = U(t, 2.35, .4); return text(im, (540, 1420), "TO BE CONTINUED...", font("Montserrat-800.ttf", 50), (255, 232, 196), 0, 1, u * v, track=10) if u > 0 else im
LAB = dict(C_pal="THE MORETTIS", C_fort="THE VOLKOVS", D_sleep="THE NEXT MORNING", H_isa="THE NEXT MORNING")
SPEED = dict(D_student=(.58, .7, .5), D_gl1=(.0, 9, .5), D_gl2=(.0, 9, .5), F_shatter=(.2, 9, .6), F_freeze=(0, .5, .35), F_rush=(0, 9, .35))
FLASHES = [("C_tear", 1.25, (255, 248, 236), .9, .16), ("F_shatter", .2, (225, 238, 255), 1, .14), ("G_mem", 0, (255, 232, 200), .95, .22), ("G_tear", 0, (30, 20, 50), .9, .2), ("G_phone", 0, (160, 180, 255), .4, .15), ("G_ph2", 0, (160, 180, 255), .4, .15)]
DIP = [("E_door", .0, .25), ("F_walk", .28, .3), ("G_lib", .3, .3), ("D_sleep", .22, .25), ("H_isa", .22, .25), ("C_pal", 0, .15), ("B_walk", .15, .2)]        # fade through black: (shot that starts, seconds before, seconds after)
def frame(k):
    n, fp = src(k); t = k / FPS; v = t - story.SHOTS[n][0]
    if n == "X_title": return card(k)
    if not fp or not os.path.exists(fp): return None
    x = Image.open(fp).convert("RGB"); x = np.asarray(x.resize((W, Hh), Image.LANCZOS)); b = cv2.GaussianBlur(x, (0, 0), 1.5).astype(np.float32); x = np.clip(x + .45 * (x - b), 0, 255)
    if n in LIFT: x = (x / 255) ** LIFT[n] * 255
    x = grade(x, COOL(n))
    if n == "G_mem": g = x.mean(2, keepdims=True); x = np.clip((x * .55 + g * .45) * np.float32([1.10, 1.0, .86]) + 16, 0, 255).astype(np.uint8)
    if n == "H_smile": u = ease(U(v, .15, .9)); yy, xx = np.mgrid[-1:1:Hh * 1j, -1:1:W * 1j]; q = np.clip(1.06 - .75 * u * np.clip(xx ** 2 + yy ** 2 * .9, 0, 1.2), .12, 1)[..., None]; g = x.mean(2, keepdims=True); x = ((x * (1 - .35 * u) + g * .35 * u) * q * np.float32([1 + .06 * u, 1 - .10 * u, 1 - .05 * u])).clip(0, 255).astype(np.uint8)
    if n in SPEED and SPEED[n][0] <= v <= SPEED[n][1] + .1: a, z, m = SPEED[n]; x = speed(x, min(1, (v - a) / .08 + .3), k // 2, m)
    if n == "F_shatter" and .2 <= v < .55: s = (1 - (v - .2) / .35) * 26; M = np.float32([[1.05, 0, -27 + s * np.sin(k * 2.7)], [0, 1.05, -48 + s * np.cos(k * 3.3)]]); x = cv2.warpAffine(x, M, (W, Hh), borderMode=cv2.BORDER_REPLICATE)
    if n == "D_bag" and .3 <= v < .5: s = (1 - (v - .3) / .2) * 16; x = np.roll(x, int(s * np.cos(k * 3)), 0)
    for q, t0, c, a, d in FLASHES:
        e = t - story.SHOTS[q][0] - t0
        if -.01 <= e < d: x = (x + (np.float32(c) - x) * a * (1 - max(0, e) / d)).astype(np.uint8)
    for q, a, z in DIP:
        e = t - story.SHOTS[q][0]
        if -a <= e < z: x = (x * (min(1, -e / a) if e < 0 else min(1, (e + .03) / z))).astype(np.uint8)
    e = story.SHOTS["E_door"][0] - t                                       # the comic close: a circle shuts round Noah
    if 0 < e < .34: yy, xx = np.mgrid[0:Hh, 0:W]; r = 1150 * ease(e / .34); x = (x * np.clip((r - np.hypot(xx - 540, yy - 1120)) / 4, 0, 1)[..., None]).astype(np.uint8)
    im = Image.fromarray(x); c = LAB.get(n)
    if c and .12 < v < 1.5: im = text(im, (540, 330), c, font("Montserrat-800.ttf", 60), (255, 255, 255), 0, 1, min(1, (v - .12) / .15, max(0, min(1.5, story.SHOTS[n][1] - story.SHOTS[n][0]) - v) / .15), 14, track=8)
    for w, a, b, i in CAP:
        if a <= t + 1e-6 < b:
            f = ImageFont.truetype(os.path.join(F, "Fredoka-var.ttf"), 112); f.set_variation_by_axes([700, 100] if f.get_variation_axes()[0]["name"] in (b"Weight", "Weight") else [100, 700]); p = min(1, (t - a) / .1); im = text(im, (540, CAPY.get(n, 1400)), w, f, (255, 255, 255), 12, .82 + .18 * p + .07 * np.sin(np.pi * p), 1, 0)
    return im
def work(k): im = frame(k); return None if im is None else (im.resize((540, 960), Image.BILINEAR) if LIGHT else im).tobytes()
if __name__ == "__main__":
    if "--stills" in A:
        os.makedirs("stills", exist_ok=True)
        for k in map(int, A[A.index("--stills") + 1].split(",")): im = frame(k); im and im.save("stills/%04d.png" % k)
        sys.exit()
    K = range(TOTAL); out = "my_two_fiancees_episode_1.mp4"; snd = "audio/final_audio.wav"
    if "--range" in A: i = A.index("--range"); t0, t1 = map(float, A[i + 1].split(",")); out = A[i + 2]; K = range(round(t0 * FPS), round(t1 * FPS)); snd = "/tmp/claude-0/s/131961190011/scratchpad/part%d.wav" % K[0]; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/final_audio.wav", "-af", "atrim=%.4f:%.4f,asetpts=PTS-STARTPTS" % (t0, t1), snd], check=True)
    gone = [k for k in K if src(k)[1] == ""]; assert not gone, "shots not drawn yet: %s" % sorted({src(k)[0] for k in gone})
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960" if LIGHT else "1080x1920", "-r", "30", "-i", "-", "-i", snd, "-c:v", "libx264", "-crf", "26" if LIGHT else "17", "-preset", "veryfast" if LIGHT else "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k" if LIGHT else "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for q in ex.map(work, K, chunksize=4): p.stdin.write(q)
    p.stdin.close(); assert p.wait() == 0; print("FINISHED", out)
