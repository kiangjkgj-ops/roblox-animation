"""python still.py IN OUT word : colour, soft glow and caption, as in the finished film"""
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, Hh = 1080, 1920
def grade(x, cool):
    x = x.astype(np.float32) / 255; g = cv2.GaussianBlur(np.clip(x - .62, 0, 1), (0, 0), 22); x = 1 - (1 - x) * (1 - g * .55); x = np.clip((x - .025) * 1.05, 0, 1); x = x ** .86 if cool else x; x = x + (.24 if cool else .38) * (x * x * (3 - 2 * x) - x)
    l = x.mean(2, keepdims=True); sat = 1.10 if cool else 1.16; x = l + (x - l) * sat; sh, hi = ((.97, .995, 1.06), (1.0, 1.0, 1.0)) if cool else ((1.0, .985, 1.02), (1.045, 1.01, .945)); t = np.clip(l, 0, 1); x = x * (np.float32(sh) * (1 - t) + np.float32(hi) * t)
    hsv = cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); h = (hsv[..., 0] + 180) % 360 - 180       # strong reds (ribbon, tie, crest, carpet) become burgundy
    m = np.clip((13 - np.abs(h + 3)) / 5, 0, 1) * np.clip((hsv[..., 1] - .50) / .12, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; bur = np.stack([x[..., 0] * .68, x[..., 1] * .62 + .01, x[..., 0] * .13 + x[..., 2] * .26], 2); x = x * (1 - m) + bur * m
    yy, xx = np.mgrid[-1:1:Hh * 1j, -1:1:W * 1j]; x = x * (1 - .17 * np.clip(xx ** 2 * .7 + yy ** 2 * .8, 0, 1.5) ** 1.5)[..., None]; return np.clip(x * 255 + .5, 0, 255).astype(np.uint8)

im = Image.fromarray(grade(np.asarray(Image.open(sys.argv[1]).convert("RGB").resize((W, Hh), Image.LANCZOS)), False)); f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/fonts/Fredoka-var.ttf"), 104); f.set_variation_by_axes([700, 100] if f.get_variation_axes()[0]["name"] in (b"Weight", "Weight") else [100, 700])
ImageDraw.Draw(im).text((540, 1560), sys.argv[3], font=f, fill="white", anchor="mm", stroke_width=11, stroke_fill=(18, 12, 16)); im.save(sys.argv[2], quality=94)
