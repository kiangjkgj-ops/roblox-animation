"""Picture overlays for "Everyone Got $1,000,000 Except Him" (story_render.py calls overlay(fdir, fps) after the
colour grade, before the captions).

  phone pop-ups   big phone notification cards for the balances and MISSION TWO UNLOCKED
  countdown       TIME REMAINING 00:30 ticking down in the control room
  flicker         the old house's light flickering
  ending          cut to black after "Oh, come on."
"""
import glob
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
FONT2 = os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf")

# (t0, t1, app line, big line, big colour)
PHONE = [
    (6.05, 7.9, "ROBLOX TOWN BANK", "BALANCE: $0.01", (248, 113, 113)),
    (90.5, 92.4, "ROBLOX TOWN BANK", "NEW BALANCE: $10,000,000", (74, 222, 128)),
    (96.35, 98.0, "ROBLOX TOWN BANK", "BALANCE: $0.00", (248, 113, 113)),
    (117.85, 118.95, "??? UNKNOWN", "MISSION TWO UNLOCKED", (250, 204, 21)),
]
COUNT = (65.4, 76.27, 30)          # shown from, until, starting seconds
FLICKER = [(56.9, 57.05), (57.15, 57.3), (58.6, 58.75), (59.9, 60.0), (60.1, 60.3), (62.2, 62.35), (63.4, 63.5)]
BLACK = 118.95
_fonts = {}


def font(path, px):
    k = (path, px)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, px)
    return _fonts[k]


def fit(d, text, path, px, max_w):
    while px > 8 and d.textlength(text, font=font(path, px)) > max_w:
        px -= 2
    return font(path, px)


def phone_card(img, app, big, col, age):
    """Notification card, top of the frame; slides down and pops in over 0.2 s."""
    W, H = img.size
    u = min(1.0, age / 0.2)
    ease = 1 - (1 - u) ** 3
    cw, ch = int(W * 0.86), int(H * 0.115)
    x0 = (W - cw) // 2
    y0 = int(H * 0.07 - (1 - ease) * H * 0.08)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 8, x0 + cw + 4, y0 + ch + 8], radius=int(ch * 0.25),
                                         fill=(0, 0, 0, int(140 * ease)))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(W * 0.012)))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=int(ch * 0.25), fill=(255, 255, 255, int(245 * ease)),
                        outline=col + (255,), width=max(2, W // 160))
    r = int(ch * 0.30)
    cx, cy = x0 + int(ch * 0.45), y0 + ch // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    f = font(FONT, int(r * 1.3))
    d.text((cx, cy), "$" if "MISSION" not in big else "!", font=f, anchor="mm", fill=(255, 255, 255, 255))
    tx = cx + r + int(W * 0.03)
    d.text((tx, y0 + ch * 0.30), app, font=font(FONT2, max(10, int(ch * 0.17))), anchor="lm", fill=(110, 110, 120, 255))
    fb = fit(d, big, FONT, int(ch * 0.34), x0 + cw - tx - W * 0.03)
    d.text((tx, y0 + ch * 0.66), big, font=fb, anchor="lm", fill=tuple(int(c * 0.8) for c in col) + (255,))
    if u < 1:
        s = 0.85 + 0.15 * ease
        layer = layer.resize((int(W * s), int(H * s)))
        tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
        tmp.alpha_composite(layer, ((W - layer.size[0]) // 2, int(H * 0.07 * (1 - s))))
        layer = tmp
    img.alpha_composite(layer)


def countdown(img, secs, age):
    W, H = img.size
    text = "TIME REMAINING  00:%02d" % max(0, secs)
    d = ImageDraw.Draw(img)
    f = font(FONT, int(W * 0.052))
    tw = d.textlength(text, font=f)
    bw, bh = tw + W * 0.08, W * 0.11
    x0, y0 = (W - bw) / 2, H * 0.075
    pulse = 1.0 if age % 1.0 < 0.5 else 0.75
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=bh * 0.3, fill=(20, 4, 8, 225),
                        outline=(255, 60, 60, 255), width=max(2, W // 180))
    d.text((W / 2, y0 + bh / 2), text, font=f, anchor="mm", fill=(255, int(70 * pulse), int(70 * pulse), 255))


def overlay(fdir, fps):
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    for fp in files:
        t = (int(os.path.basename(fp)[:-4]) - 1) / fps
        phone = [p for p in PHONE if p[0] <= t < p[1]]
        count = COUNT[0] <= t < COUNT[1]
        flick = any(a <= t < b for a, b in FLICKER)
        black = t >= BLACK
        if not (phone or count or flick or black):
            continue
        img = Image.open(fp).convert("RGBA")
        if black:
            img = Image.new("RGBA", img.size, (0, 0, 0, 255))
        else:
            if flick:
                img = Image.blend(img, Image.new("RGBA", img.size, (0, 0, 0, 255)), 0.6)
            if count:
                countdown(img, COUNT[2] - int(t - COUNT[0]), t - COUNT[0])
            for t0, t1, app, big, col in phone:
                phone_card(img, app, big, col, t - t0)
        img.convert("RGB").save(fp)
