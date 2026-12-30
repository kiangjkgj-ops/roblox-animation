"""cover/COVER/0000.png -> cover/episode_1_cover.jpg : dark edges, blue against red, the title"""
import os, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920; F = "../../assets/fonts/"
a = np.asarray(Image.open("cover/COVER/0000.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(float) / 255; yy, xx = np.mgrid[0:H, 0:W]; x = xx / W; y = yy / H
g = np.clip((a - .52) * 1.28 + .5, 0, 1); m = g.mean(2, keepdims=True); g = np.clip(m + (g - m) * 1.15, 0, 1)
v = np.clip(np.hypot((x - .5) * 1.15, (y - .42) * 1.0) - .33, 0, 1)[..., None] * 1.5; tint = np.stack([.10 + .30 * x, .05 + 0 * x, .24 - .14 * x], 2); g = g * (1 - np.clip(v, 0, .85)) + tint * np.clip(v, 0, .85)
d = np.clip((y - .52) / .2, 0, 1)[..., None] * .80; g = g * (1 - d) + np.array([.035, .015, .05]) * d
im = Image.fromarray((np.clip(g, 0, 1) * 255).astype("uint8")).convert("RGBA")
def line(t, yc, w, col, mx=400):
    global im; s = mx
    while True:
        f = ImageFont.truetype(F + "DMSerifDisplay-Italic.ttf", s); b = f.getbbox(t)
        if b[2] - b[0] <= w: break
        s -= 2
    p = (W / 2 - (b[0] + b[2]) / 2, yc - (b[1] + b[3]) / 2); sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).text(p, t, font=f, fill=(0, 0, 0, 255), stroke_width=16, stroke_fill=(0, 0, 0, 255)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(im).text(p, t, font=f, fill=col, stroke_width=7, stroke_fill=(12, 6, 14))
line("MY TWO FIANCÉES", 1165, 900, (255, 250, 238)); line("WANT ME", 1305, 560, (255, 250, 238)); line("DEAD", 1505, 760, (226, 34, 52), 300)
f = ImageFont.truetype(F + "Montserrat-900.ttf", 44); d = ImageDraw.Draw(im); t = "EPISODE 1"; b = d.textbbox((0, 0), t, font=f); d.text((W / 2 - b[2] / 2, 1650), t, font=f, fill=(255, 214, 130), stroke_width=4, stroke_fill=(12, 6, 14))
im.convert("RGB").save("cover/episode_1_cover.jpg", quality=95)
