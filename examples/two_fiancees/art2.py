"""Printed things for this film: phones, files, photos, signs, night windows. Needs art/p_*.png (python portraits.py)."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
from art import font, A
def P(n, s): im = Image.open(A + "/p_%s.png" % n).convert("RGB"); return im.resize(s, Image.LANCZOS)
def fit(d, xy, t, w, fs, fill, nm="Montserrat-900.ttf"):
    while d.textlength(t, font=font(nm, fs)) > w: fs -= 2
    d.text(xy, t, font=font(nm, fs), fill=fill, anchor="mm")
def phone():
    im = Image.new("RGB", (600, 1200), (12, 14, 26)); d = ImageDraw.Draw(im)
    for y in range(1200): d.line([0, y, 600, y], fill=(16 + y // 60, 18 + y // 90, 40 + y // 22))
    d.text((300, 190), "8:47", font=font("Montserrat-800.ttf", 150), fill="white", anchor="mm"); d.text((300, 300), "Tuesday", font=font("Montserrat-800.ttf", 40), fill=(200, 206, 230), anchor="mm")
    d.rounded_rectangle([24, 440, 576, 760], 44, fill=(244, 244, 250)); d.rounded_rectangle([54, 472, 114, 532], 14, fill=(170, 22, 36)); d.text((84, 502), "!", font=font("Montserrat-900.ttf", 46), fill="white", anchor="mm"); d.text((134, 502), "UNKNOWN", font=font("Montserrat-800.ttf", 34), fill=(90, 92, 104), anchor="lm"); d.text((546, 502), "now", font=font("Montserrat-800.ttf", 28), fill=(140, 142, 152), anchor="rm")
    fit(d, (300, 606), "NOAH", 480, 96, (20, 20, 28)); fit(d, (300, 698), "SURVIVED.", 490, 96, (176, 20, 34)); im.save(A + "/phone.png")
def file():
    im = Image.new("RGB", (1000, 1320), (238, 230, 210)); s = Image.effect_noise((1000, 1320), 16); im = Image.blend(im, Image.merge("RGB", [s] * 3), .05); d = ImageDraw.Draw(im); K = (34, 30, 34); R_ = (178, 22, 34)
    d.rectangle([40, 40, 960, 1280], outline=K, width=5); d.text((500, 100), "CONFIDENTIAL", font=font("Montserrat-900.ttf", 60), fill=K, anchor="mm"); d.line([80, 150, 920, 150], fill=K, width=5)
    d.rectangle([250, 180, 750, 720], fill=(252, 250, 244), outline=(150, 140, 124), width=4); im.paste(P("noah", (460, 480)), (270, 200)); fit(d, (500, 800), "TARGET:", 800, 110, R_); fit(d, (500, 920), "NOAH BLACKWOOD", 860, 110, K)
    for i, (a, w) in enumerate((("AGE  18", 560), ("STATUS  ACTIVE", 640), ("", 700), ("", 480))):
        y = 1010 + i * 62
        if a: d.text((110, y), a, font=font("Montserrat-800.ttf", 36), fill=K, anchor="lm")
        else: d.rectangle([110, y - 16, 110 + w, y + 16], fill=K)
    st = Image.new("RGBA", (520, 170), (0, 0, 0, 0)); q = ImageDraw.Draw(st); q.rounded_rectangle([8, 8, 512, 162], 18, outline=R_ + (225,), width=12); q.text((260, 86), "ELIMINATE", font=font("Montserrat-900.ttf", 76), fill=R_ + (225,), anchor="mm"); st = st.rotate(14, expand=True, resample=Image.BICUBIC); im.paste(st, (450, 1050), st); im.save(A + "/file.png")
def photos():
    for n, t in (("isa", "Isabella Moretti"), ("elena", "Elena Volkov")): im = Image.new("RGB", (800, 1000), (250, 246, 238)); im.paste(P(n, (700, 740)), (50, 50)); fit(ImageDraw.Draw(im), (400, 890), t, 700, 110, (50, 40, 60), "Caveat.ttf"); im.save(A + "/photo_%s.png" % n)
    a, b = P("moretti", (800, 1100)), P("volkov", (800, 1100)); im = Image.new("RGB", (1600, 1100)); im.paste(a, (0, 0)); im.paste(b, (800, 0)); im = im.filter(ImageFilter.MedianFilter(5)); im = Image.blend(im, Image.new("RGB", im.size, (120, 84, 40)), .16); r = random.Random(4); pts = [(800 + r.randint(-46, 46), y) for y in range(-10, 1130, 44)]
    for k, nm in enumerate("lr"):
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(pts + ([(0, 1130), (0, -10)] if k == 0 else [(1600, 1130), (1600, -10)]), fill=255); o = im.convert("RGBA"); d = ImageDraw.Draw(o); d.line(pts, fill=(246, 238, 220, 255), width=20); o.putalpha(m); o.save(A + "/torn_%s.png" % nm)
def painting(): im = P("vincent", (560, 500 * 560 // 500)); im = im.resize((1120, 1120)).crop((0, 0, 1120, 1000)).filter(ImageFilter.MedianFilter(7)); im = Image.blend(im, Image.new("RGB", im.size, (120, 80, 40)), .22); im.save(A + "/painting.png")
def sign(nm, t, bg, fg, w=1600, h=300, f="DMSerifDisplay-Italic.ttf"): im = Image.new("RGB", (w, h), bg); fit(ImageDraw.Draw(im), (w // 2, h // 2 - 12), t, w * .9, int(h * .8), fg, f); im.save(A + "/sign_%s.png" % nm)
def windows():
    for k in range(4):
        r = random.Random(k)
        for md, wall, off, on in (("night", (22, 24, 44), (34, 38, 66), [(255, 206, 120), (255, 180, 92), (190, 214, 255)]), ("dusk", (146, 96, 104), (118, 84, 112), [(255, 226, 150), (255, 206, 128), (255, 190, 140)]), ("day", (206, 196, 190), (112, 150, 184), [(236, 244, 250), (150, 186, 214), (130, 168, 200)])):
            im = Image.new("RGB", (256, 512), wall); d = ImageDraw.Draw(im)
            for y in range(12, 500, 24):
                for x in range(12, 246, 24): d.rectangle([x, y, x + 13, y + 14], fill=r.choice(on) if r.random() < (.34 if md == "night" else .3) else off)
            im.save(A + "/bld_%s%d.png" % (md, k))
if __name__ == "__main__":
    phone(); file(); photos(); painting(); windows(); sign("grand", "The Moretti Grand", (58, 22, 30), (246, 212, 130)); sign("black", "BLACKWOOD", (20, 18, 28), (246, 204, 116), f="Montserrat-900.ttf"); sign("shop", "NIGHT OWL MART", (24, 74, 86), (250, 240, 214), f="Montserrat-900.ttf"); sign("cafe", "Rosie's Ramen", (120, 32, 34), (252, 236, 208))
