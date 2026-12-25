"""Propaganda posters of the two kingdoms -> assets/xmas/poster_*.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda s: ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"), s)
W, H = 780, 1100

def rays(d, c, cols, n=28):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        d.polygon([c, (c[0] + 1500 * math.cos(a0), c[1] + 1500 * math.sin(a0)), (c[0] + 1500 * math.cos(a1), c[1] + 1500 * math.sin(a1))], fill=cols[k % 2])

def text(d, y, s, size, col, stroke):
    while F(size).getbbox(s)[2] > W - 90: size -= 4
    f = F(size); w = f.getbbox(s)[2]
    d.text(((W - w) / 2, y), s, font=f, fill=col, stroke_width=6, stroke_fill=stroke)

def eyes(d, cx, cy, s, col):
    for k in (-1, 1):
        d.polygon([(cx + k * 1.35 * s, cy - .75 * s), (cx + k * .25 * s, cy - .05 * s), (cx + k * .45 * s, cy + .5 * s), (cx + k * 1.25 * s, cy + .3 * s)], fill=col)

def fangs(d, cx, cy, s, bg, fg):
    d.chord([cx - 1.4 * s, cy - s, cx + 1.4 * s, cy + s], 0, 180, fill=bg)
    for k in range(-3, 4):
        x = cx + k * .36 * s
        d.polygon([(x - .17 * s, cy), (x + .17 * s, cy), (x, cy + (.62 if k % 2 else .4) * s)], fill=fg)

def krampus(d, c, dark, eye):
    x, y = c
    for k in (-1, 1):
        pts = []
        for q in range(13):
            u = q / 12; pts.append((x + k * (90 + 150 * math.sin(u * 2.3)), y - 120 - 270 * u, 46 * (1 - u) + 3))
        for px, py, r in pts: d.ellipse([px - r, py - r, px + r, py + r], fill=dark)
        for p, q in zip(pts, pts[1:]): d.line([p[:2], q[:2]], fill=dark, width=int(2 * p[2]))
    d.rounded_rectangle([x - 165, y - 160, x + 165, y + 170], 60, fill=dark)
    d.polygon([(x - 330, y + 420), (x - 210, y + 130), (x + 210, y + 130), (x + 330, y + 420)], fill=dark)
    for k in (-1, 1):
        for q in range(4): d.polygon([(x + k * (230 + q * 26), y + 60 + q * 24), (x + k * (262 + q * 26), y + 70 + q * 24), (x + k * (285 + q * 30), y - 40 + q * 30)], fill=dark)
    eyes(d, x, y - 20, 82, eye); fangs(d, x, y + 70, 78, eye, dark)

def santa(d, c, red, dark, eye, white):
    x, y = c
    d.polygon([(x - 330, y + 420), (x - 220, y + 110), (x + 220, y + 110), (x + 330, y + 420)], fill=dark)
    d.rounded_rectangle([x - 160, y - 150, x + 160, y + 160], 50, fill=dark)
    d.polygon([(x - 175, y - 130), (x + 175, y - 130), (x + 120, y - 330), (x + 250, y - 210), (x + 60, y - 390), (x - 90, y - 330)], fill=red)
    d.rounded_rectangle([x - 195, y - 165, x + 195, y - 105], 30, fill=white); d.ellipse([x + 215, y - 245, x + 285, y - 175], fill=white)
    d.polygon([(x - 150, y + 50), (x + 150, y + 50), (x + 110, y + 230), (x + 40, y + 200), (x, y + 300), (x - 40, y + 200), (x - 110, y + 230)], fill=white)
    eyes(d, x, y - 25, 78, eye); fangs(d, x, y + 72, 62, dark, white)

def finish(im, seed, name):
    r = random.Random(seed); n = Image.effect_noise((W // 3, H // 3), 60).resize((W, H)).convert("L")
    im = Image.composite(im, Image.new("RGB", (W, H), "#d9c7a0"), n.point(lambda v: 255 - max(0, 128 - v) // 1))
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(1)), .5); d = ImageDraw.Draw(im)
    for x in (45, W - 45):
        for y in (45, H - 45): d.ellipse([x - 13, y - 13, x + 13, y + 13], fill="#c9b27a", outline="#5a4a2a", width=4)
    im.save(os.path.join(ROOT, "assets", "xmas", name))

def base(cols, frame):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); rays(d, (W / 2, 500), cols); return im, d

def border(d, c):
    d.rectangle([14, 14, W - 14, H - 14], outline=c, width=22)

im, d = base(("#e9c98a", "#d9a45a"), None); krampus(d, (W / 2, 520), "#1d1030", "#ff2b2b"); d.rectangle([0, 860, W, H], fill="#a3131f"); border(d, "#a3131f")
text(d, 60, "BEWARE!", 130, "#a3131f", "#fff1d0"); text(d, 880, "THEY ARE", 84, "#fff1d0", "#4a0810"); text(d, 966, "MONSTERS", 104, "#ffd34d", "#4a0810"); finish(im, 1, "poster_krampus.png")
im, d = base(("#b3202a", "#8f1420"), None); krampus(d, (W / 2, 540), "#140a24", "#c45bff"); d.rectangle([0, 900, W, H], fill="#f0d9a5"); border(d, "#f0b429")
text(d, 56, "KEEP OUT", 110, "#ffd34d", "#3a0810"); text(d, 905, "NEVER CROSS", 80, "#8f1420", "#fff1d0"); text(d, 985, "THE WALL", 86, "#8f1420", "#fff1d0"); finish(im, 2, "poster_krampus2.png")
im, d = base(("#6a4b9c", "#533686"), None); santa(d, (W / 2, 560), "#c01826", "#170d24", "#ff2b2b", "#e8e0f5"); d.rectangle([0, 880, W, H], fill="#1d1033"); border(d, "#1d1033")
text(d, 50, "BEWARE!", 126, "#e9d8ff", "#1d1033"); text(d, 898, "THEY ARE", 80, "#cfb4ff", "#0b0616"); text(d, 980, "MONSTERS", 98, "#ff5b5b", "#0b0616"); finish(im, 3, "poster_santa.png")
im, d = base(("#2e1f52", "#3d2a6e"), None); santa(d, (W / 2, 580), "#8f1420", "#0b0616", "#ffcf3a", "#cfc3ea"); d.rectangle([0, 905, W, H], fill="#cfb4ff"); border(d, "#8f86b4")
text(d, 56, "HE SEES YOU", 96, "#e9d8ff", "#120a24"); text(d, 908, "NEVER CROSS", 78, "#2e1f52", "#ffffff"); text(d, 985, "THE WALL", 84, "#2e1f52", "#ffffff"); finish(im, 4, "poster_santa2.png")
