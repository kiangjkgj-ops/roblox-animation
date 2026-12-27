"""frames/ + sound -> between_the_lines_episode_1.mp4 (1080x1920, 30 fps): colour grade, soft glow, words, title.  --stills 10,200 writes single pictures; --partial skips frames not drawn yet"""
import os, sys, subprocess, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H); import story; F = os.path.join(H, "../../assets/fonts"); W, Hh, FPS = 1080, 1920, 30
COOL = set("H_walk I_pull J_fall K_question L_think M_write V_exam V_fade V_whisper V_window V_find V_ins V_stop V_write V_pen".split()); TOTAL = round(story.D * FPS); START = {n: round(a * FPS) for n, (a, b) in story.SHOTS.items()}
CAP = [(w, a, b, i) for i in story.VO if i != "laugh" for w, a, b in story.words(i)]
for k in range(len(CAP) - 1):
    w, a, b, i = CAP[k]; nx = CAP[k + 1]; CAP[k] = (w, a, nx[1] if nx[3] == i and nx[1] - b < .5 else b + .18, i)
for k, (w, a, b, i) in enumerate(CAP):                                # a word never hangs over into the next shot
    for c in story.CUTS:
        if a < c - .12 and c - .03 < b <= c + .45: CAP[k] = (w, a, c, i)
DUSK = set("V_read V_tear X_alone X_open X_red X_eyes".split())          # sunset shots: lift the shadows
def font(name, size, wt=None):
    f = ImageFont.truetype(os.path.join(F, name), size)
    if wt:
        try: ax = f.get_variation_axes(); f.set_variation_by_axes([wt if a["name"] in (b"Weight", "Weight") else a["default"] for a in ax])
        except Exception: pass
    return f
FLASH = [("P_reply", 30), ("D_smug", 14), ("T_angry", 52), ("T_stare", 28), ("V_ins", 40)]          # the memories in W_flash: 9 pictures of each
def src(k):
    n = [q for q in story.NAMES if START[q] <= k][-1]; i = k - START[n]
    if n == "W_flash": m, j = FLASH[min(4, i // 9)]; return n, os.path.join("frames", m, "%04d.png" % (j + i % 9))
    if n == "X_black": return n, None
    full = round(story.SHOTS[n][1] * FPS) - START[n]; f = lambda j: os.path.join("frames", n, "%04d.png" % j)
    return n, f(i - 1) if i == full - 1 and i and not os.path.exists(f(i)) else f(i)      # rounding can leave a shot one picture short: hold its last one
def grade(x, cool):
    x = x.astype(np.float32) / 255; g = cv2.GaussianBlur(np.clip(x - .62, 0, 1), (0, 0), 22); x = 1 - (1 - x) * (1 - g * .55); x = np.clip((x - .025) * 1.05, 0, 1); x = x ** .86 if cool else x; x = x + (.24 if cool else .38) * (x * x * (3 - 2 * x) - x)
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
def card(k):
    t = k / FPS - story.SHOTS["X_black"][0]; im = Image.new("RGB", (W, Hh), (0, 0, 0)); u = min(1, max(0, (t - .35) / .45)); v = min(1, max(0, (story.D - k / FPS) / .4))
    if u > 0: im = text(im, (540, 900), "TO BE", font("DMSerifDisplay-Italic.ttf", 150), (255, 250, 238), 0, .94 + .06 * u, u * v); im = text(im, (540, 1060), "CONTINUED.", font("DMSerifDisplay-Italic.ttf", 150), (255, 250, 238), 0, .94 + .06 * u, u * v)
    return im
def golden(x):                                                          # scene 7: keep the golden light, but hair, eyes and ribbon stay their own colours
    x = x.astype(np.float32) * np.float32([.93, 1.0, 1.13]); g = x.mean(2, keepdims=True); x = g + (x - g) * .88
    d = np.clip((x[..., 0] - 2.45 * x[..., 1]) / 30, 0, 1) * np.clip((x[..., 0] - 120) / 50, 0, 1); return np.clip(x * (1 - cv2.GaussianBlur(d, (0, 0), 1.2)[..., None] * np.float32([.12, .50, .12])), 0, 255)
def frame(k):
    n, fp = src(k); t = k / FPS
    if n == "X_black": return card(k)
    if not os.path.exists(fp): return None
    x = np.asarray(Image.open(fp).convert("RGB").resize((W, Hh), Image.LANCZOS)); b = cv2.GaussianBlur(x, (0, 0), 1.5).astype(np.float32); x = np.clip(x + .45 * (x - b), 0, 255); x = (x / 255) ** .80 * 255 if n in DUSK else x; x = golden(x) if n[:2] == 'X_' else x; x = grade(x, n in COOL)
    v = t - story.SHOTS[n][0]
    if n in ("U_horn", "U_horm") and v > .08: x = speed(x, min(1, (v - .08) / .08), k // 2, .85)
    if n == "T_stare" and v > .52: x = speed(x, min(1, (v - .52) / .1), k // 2, .5)
    if n == "W_shock" and v > 1.08: x = speed(x, min(1, (v - 1.08) / .15), k // 3, .45)
    if n == "W_flash": e = (k - START[n]) % 9; g = x.mean(2, keepdims=True); x = np.clip((x * .45 + g * .55) * np.float32([1.05, 1.0, .92]) + (110 * (1 - e / 2.5) if e < 2.5 else 0), 0, 255).astype(np.uint8)
    q = t - story.SHOTS["H_walk"][0]                                    # white flash in and out of the flashback, soft dissolve to the end
    if abs(q) < .22: x = (x + (np.float32([255, 246, 232]) - x) * (1 - abs(q) / .22) * .92).astype(np.uint8)
    im = Image.fromarray(x); T0, T1 = story.TITLE
    if T0 - .02 <= t < T1:
        u = min(1, (t - T0 + .02) / .28); u = 1 - (1 - u) ** 3; g = np.clip((960 - np.arange(Hh)) / 420, 0, 1)[:, None, None] * .62 * u; im = Image.fromarray((np.asarray(im) * (1 - g) + np.float32([38, 14, 22]) * g).astype(np.uint8)); f = font("DMSerifDisplay-Italic.ttf", 168); im = text(im, (540, 390), "BETWEEN", f, (255, 250, 238), 0, .86 + .14 * u, u, 22); im = text(im, (540, 560), "THE LINES", f, (255, 250, 238), 0, .86 + .14 * u, u, 22)
        w = int(330 * u); a = np.asarray(im).copy(); a[672:676, 540 - w:540 + w] = (244, 196, 120); im = Image.fromarray(a); im = text(im, (540, 724), "EPISODE 1", font("Montserrat-800.ttf", 38), (255, 232, 196), 0, 1, u, 12, track=12)
    if .25 < q < 1.95: a = min(1, (q - .25) / .2, (1.95 - q) / .25); im = text(im, (540, 330), "THREE WEEKS EARLIER", font("Montserrat-800.ttf", 56), (255, 255, 255), 0, 1, a, 14, track=8)
    c = {"U_hide": "THE NEXT AFTERNOON", "W_enter": "THE NEXT MORNING"}.get(n)       # small time labels
    if c and .1 < v < 1.5: im = text(im, (540, 330), c, font("Montserrat-800.ttf", 56), (255, 255, 255), 0, 1, min(1, (v - .1) / .15, (1.5 - v) / .2), 14, track=8)
    for w, a, b, i in CAP:
        if a <= t + 1e-6 < b:
            p = min(1, (t - a) / .1); sc = .82 + .18 * p + .07 * np.sin(np.pi * p); col = (255, 255, 255); im = text(im, (540, 1590 if n == "F_letter" and t < story.SHOTS[n][0] + 1.35 else CAPY.get(n, 1370)), w, font("NotoSans.ttf", 100, 800), col, 11, sc, 1, 0)
    return im
CAPY = dict(R_table=1500, S_stranger=1560, G_reveal=1400, W_grab=1500, W_flash=1500, V_ins=1590, V_find=1500, V_write=1560, V_pen=1600, V_read=1560, V_tear=1560, T_bed=1500, T_angry=1500, U_board=1500, U_mira=1500, U_flaw=1520, U_mflaw=1520, U_zero=1480, U_zero2=1500, X_eyes=1500, X_ghost=1520, W_what=1500, W_nothing=1500, W_shock=1500)
def work(k): im = frame(k); return None if im is None else im.tobytes()
if __name__ == "__main__":
    a = sys.argv
    if "--stills" in a:
        os.makedirs("stills", exist_ok=True)
        for k in map(int, a[a.index("--stills") + 1].split(",")): im = frame(k); im and im.save("stills/%04d.png" % k)
        sys.exit()
    K = range(TOTAL); out = "between_the_lines_episode_1.mp4"; snd = "audio/final_audio.wav"
    if "--range" in a:                                                  # --range 3.3,13.7 test.mp4 = one piece of the film
        i = a.index("--range"); t0, t1 = map(float, a[i + 1].split(",")); out = a[i + 2]; K = range(round(t0 * FPS), round(t1 * FPS)); snd = "audio/part.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/final_audio.wav", "-af", "atrim=%.4f:%.4f,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=%.3f:d=0.25" % (t0, t1, t1 - t0 - .25), snd], check=True)
    gone = [k for k in K if src(k)[1] and not os.path.exists(src(k)[1])]; assert not gone, "%d pictures not drawn yet, first %s" % (len(gone), src(gone[0])[1])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", snd, "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for q in ex.map(work, K, chunksize=4): p.stdin.write(q)
    p.stdin.close(); assert p.wait() == 0; print("FINISHED", out)
