"""Everything drawn in 2D: faces, exams, notes, posters, blackboard, book cover. python art.py -> art/*.png (needs only Pillow)"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "art"); FT = os.path.join(H, "../../assets/fonts")
os.makedirs(A + "/faces", exist_ok=True)
INK = (22, 14, 16, 255); SS = 2
def font(n, s, w=None):
    f = ImageFont.truetype(os.path.join(FT, n), int(s))
    if w:
        try: f.set_variation_by_axes([w] if n.startswith("Cav") else [w, 100] if f.get_variation_axes()[0]["name"] in (b"Weight", "Weight") else [100, w])
        except Exception: pass
    return f
# ---------------------------------------------------------------- faces (1024 decal; the flat front of the head is x 210..814)
IRIS = dict(noah=((58, 34, 26), (112, 66, 44)), mira=((62, 31, 24), (134, 82, 54)))
def bez(p, n=26):
    out = []
    for i in range(n + 1):
        t = i / n; q = [list(a) for a in p]
        while len(q) > 1: q = [[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] for a, b in zip(q, q[1:])]
        out.append(tuple(q[0]))
    return out
def stroke(d, p, w0, w1=None, col=INK):
    """tapered ink line"""
    w1 = w0 if w1 is None else w1; n = len(p)
    for i, (x, y) in enumerate(p):
        k = i / max(1, n - 1); w = (w0 + (w1 - w0) * k) / 2; d.ellipse([(x - w) * SS, (y - w) * SS, (x + w) * SS, (y + w) * SS], fill=col)
    for i in range(n - 1):
        k = i / max(1, n - 1); d.line([p[i][0] * SS, p[i][1] * SS, p[i + 1][0] * SS, p[i + 1][1] * SS], fill=col, width=max(1, int((w0 + (w1 - w0) * k) * SS)))
E_ = dict(  # eyes: open amount, brow angle (inner end down +), brow lift, default mouth, blush, lower-lid squeeze
    neutral=(1, 0, 0, "flat", 0, 0), smug=(.56, -4, 16, "smirk", 0, .1), deadpan=(.5, 2, -6, "flat", 0, 0), annoyed=(.62, 20, -10, "frown", 0, .1), glare=(.55, 24, -14, "wavy", 0, .15),
    soft=(.86, -8, 10, "smile", .55, .12), love=(.92, -10, 16, "smile", 1, .15), think=(.9, -7, 8, "small", 0, 0), curious=(1.08, -6, 22, "o", 0, 0), sad=(.8, -20, 4, "small", 0, 0), laugh=("arc", -8, 18, "open", .7, 0), shy=(.7, -14, 8, "wobble", 1.3, .15), happy=(1, -6, 14, "grin", .3, .1), closed=("shut", 0, 4, "smile", .4, 0))
def face(who, expr, look=(0, 0), mouth=None, blink=False):
    nm = "%s_%s_%d_%d_%s%s.png" % (who, expr, round(look[0] * 10), round(look[1] * 10), mouth or "d", "_b" if blink else ""); fp = os.path.join(A, "faces", nm)
    if os.path.exists(fp): return fp
    op, ba, bl, dm, blush, lid = E_[expr]; mouth = mouth or dm; girl = who == "mira"
    im = Image.new("RGBA", (1024 * SS, 1024 * SS), (22, 14, 16, 0))
    if blush:
        b = Image.new("RGBA", im.size, (240, 84, 84, 0)); bd = ImageDraw.Draw(b)
        for s in (-1, 1): bd.ellipse([(512 + s * 218 - 84) * SS, 566 * SS, (512 + s * 218 + 84) * SS, 652 * SS], fill=(240, 84, 84, int(min(1, blush) * 165)))
        if blush > 1.2: bd.rounded_rectangle([330 * SS, 575 * SS, 694 * SS, 628 * SS], 40, fill=(240, 84, 84, 120))
        b = b.filter(ImageFilter.GaussianBlur(24 * SS)); im = Image.alpha_composite(im, b)
    d = ImageDraw.Draw(im)
    if blush >= .9:
        for s in (-1, 1):
            for k in (-1, 0, 1): stroke(d, [(512 + s * 218 + k * 34 + 11, 588), (512 + s * 218 + k * 34 - 11, 628)], 7, 5, (196, 48, 56, 235))
    ex, ey, rx, ry = (150, 500, 62, 88) if girl else (146, 498, 54, 78)
    for s in (-1, 1):
        cx = 512 + s * ex
        if op in ("arc", "shut") or blink:
            up = -1 if op == "arc" else 1; y0 = ey + (26 if up < 0 else 34)
            stroke(d, bez([(cx - rx * 1.12, y0), (cx - rx * .5, y0 + up * 62), (cx + rx * .5, y0 + up * 62), (cx + rx * 1.12, y0)]), 20)
            if girl: stroke(d, [(cx + s * rx * 1.05, y0), (cx + s * rx * 1.55, y0 - 24 * (1 if up < 0 else -.3))], 13, 4)
        else:
            o = min(1, op); top = ey - ry * (2 * o - 1); bot = ey + ry * (1 - lid * .8)
            m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m); md.ellipse([(cx - rx * 1.16) * SS, (ey - ry * op ** .1) * SS, (cx + rx * 1.16) * SS, (ey + ry) * SS], fill=255)
            md.rectangle([0, 0, im.size[0], top * SS], fill=0); md.rectangle([0, bot * SS, im.size[0], im.size[1]], fill=0)
            e = Image.new("RGBA", im.size, (252, 247, 240, 255)); ed = ImageDraw.Draw(e); ix, iy = cx + look[0] * 24, ey + look[1] * 18
            c0, c1 = IRIS[who]
            for k in range(40):
                q = k / 39; r = 1 - q * .45
                c = tuple(int(c0[j] + (c1[j] - c0[j]) * q) for j in range(3)); ed.ellipse([(ix - rx * .93 * r) * SS, (iy - ry * .98 * r + 26 * q) * SS, (ix + rx * .93 * r) * SS, (iy + ry * .98 * r + 14 * q) * SS], fill=c + (255,) if k else INK)
            ed.ellipse([(ix - rx * .46) * SS, (iy - ry * .58) * SS, (ix + rx * .46) * SS, (iy + ry * .42) * SS], fill=INK)
            ed.ellipse([(ix - rx * .62) * SS, (iy - ry * .72) * SS, (ix - rx * .02) * SS, (iy - ry * .16) * SS], fill=(255, 255, 255, 255)); ed.ellipse([(ix + rx * .22) * SS, (iy + ry * .22) * SS, (ix + rx * .55) * SS, (iy + ry * .52) * SS], fill=(255, 236, 214, 235))
            im.paste(e, (0, 0), m); d = ImageDraw.Draw(im)
            w = rx * 1.2 * math.sqrt(max(.35, 1 - ((top - ey) / ry) ** 2)) if o < .97 else rx * 1.08; dip = 26 if o >= .97 else 10; yy = top + (18 if o >= .97 else 2)
            stroke(d, bez([(cx - w, yy + 14), (cx - w * .5, yy - dip), (cx + w * .5, yy - dip), (cx + w, yy + 14)]), 23 if girl else 21)
            if girl:
                for q in ((1.02, 12, 1.62, -14), (.98, 24, 1.62, 16)): stroke(d, [(cx + s * w * q[0], yy + q[1] - 4), (cx + s * w * q[2], yy + q[3])], 15, 3)
            stroke(d, bez([(cx - rx * .62, bot + 1), (cx, bot + 7), (cx + rx * .62, bot + 1)]), 7)
        by = ey - ry - 40 - bl; a = math.tan(math.radians(ba)); L = 66; asym = 12 if expr in ("smug", "curious") and s > 0 else 0
        stroke(d, bez([(cx - s * L, by + a * L - asym), (cx, by - 14 - asym), (cx + s * L, by - a * L * .8 + 6 - asym)]), 11 if girl else 20, 6 if girl else 10)
    mx, my = 512, 690
    def open_(w, h, tooth=True, y=my - 18):
        p = bez([(mx - w, y), (mx - w * .5, y - 8), (mx + w * .5, y - 8), (mx + w, y)]) + bez([(mx + w, y), (mx + w * .8, y + h * 1.25), (mx - w * .8, y + h * 1.25), (mx - w, y)])
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon([(a * SS, b * SS) for a, b in p], fill=255)
        e = Image.new("RGBA", im.size, (112, 22, 30, 255)); ed = ImageDraw.Draw(e); ed.ellipse([(mx - w * .62) * SS, (y + h * .5) * SS, (mx + w * .62) * SS, (y + h * 1.5) * SS], fill=(232, 98, 98, 255))
        if tooth: ed.rectangle([(mx - w) * SS, (y - 12) * SS, (mx + w) * SS, (y + h * .24) * SS], fill=(255, 252, 246, 255))
        im.paste(e, (0, 0), m); stroke(ImageDraw.Draw(im), p, 13)
    S = lambda *p, w=15, e=None: stroke(ImageDraw.Draw(im), bez(p), w, e)
    if mouth == "flat": S((mx - 46, my), (mx, my - 3), (mx + 46, my))
    elif mouth == "small": S((mx - 28, my + 4), (mx, my - 8), (mx + 28, my + 6))
    elif mouth == "smirk": S((mx - 58, my + 8), (mx - 5, my + 24), (mx + 50, my + 8), (mx + 82, my - 30)); S((mx + 66, my - 40), (mx + 88, my - 36), (mx + 98, my - 18), w=10)
    elif mouth == "smile": S((mx - 66, my - 14), (mx - 34, my + 30), (mx + 34, my + 30), (mx + 66, my - 14))
    elif mouth == "frown": S((mx - 56, my + 14), (mx - 20, my - 22), (mx + 20, my - 22), (mx + 56, my + 14))
    elif mouth == "wavy": S((mx - 60, my + 6), (mx - 30, my - 34), (mx + 10, my + 44), (mx + 58, my - 10))
    elif mouth == "wobble": S((mx - 44, my), (mx - 20, my + 34), (mx, my - 40), (mx + 20, my + 34), (mx + 44, my))
    elif mouth == "o": open_(24, 34, False)
    elif mouth == "open": open_(74, 72)
    elif mouth == "grin": open_(74, 44)
    elif mouth == "t1": open_(44, 34, False)
    elif mouth == "t2": open_(56, 16, False)
    k = 1.17 if girl else 1.13; cy = 585; dy = -6 if girl else 26; im = im.resize((1024, 1024), Image.LANCZOS)
    im.transform((1024, 1024), Image.AFFINE, (1 / k, 0, 512 - 512 / k, 0, 1 / k, cy - (cy + dy) / k), Image.BICUBIC).save(fp); return fp
# ---------------------------------------------------------------- papers
def paper(w, h, col=(250, 244, 228), seed=1, lines=0, margin=False):
    r = random.Random(seed); im = Image.new("RGB", (w, h), col); n = Image.effect_noise((w, h), 14).convert("L"); im = Image.blend(im, Image.merge("RGB", [n] * 3), .035); d = ImageDraw.Draw(im)
    for y in range(lines and 150, h, lines or h * 2): d.line([0, y, w, y], fill=(172, 196, 222), width=3)
    if margin: d.line([120, 0, 120, h], fill=(226, 130, 130), width=4)
    return im
def exam(name, who, score, col):
    im = paper(1000, 1400, seed=len(name)); d = ImageDraw.Draw(im); g = (52, 48, 60)
    d.text((70, 60), "MATHEMATICS", font=font("Montserrat-900.ttf", 62), fill=g); d.text((72, 140), "Midterm Examination  ·  Class 2-B", font=font("Montserrat-800.ttf", 30), fill=(120, 112, 118))
    d.line([70, 200, 930, 200], fill=g, width=5); d.text((74, 224), "Name:", font=font("Montserrat-800.ttf", 40), fill=g)
    d.text((230, 200), who, font=font("Caveat.ttf" if who == "Mira" else "GochiHand.ttf", 88, 700 if who == "Mira" else None), fill=(34, 48, 120)); d.line([220, 290, 560, 290], fill=(150, 144, 150), width=3)
    r = random.Random(score)
    for q in range(5):
        y = 540 + q * 168; d.text((74, y), "%d." % (q + 1), font=font("Montserrat-900.ttf", 40), fill=g)
        d.text((140, y + 2), ["Solve for x:   3x² − 12x + 9 = 0", "Find f'(x) when f(x) = x³ − 4x", "Area of a square with side 6", "Simplify:   (2a + b)² − 4ab", "sin 30° + cos 60° ="][q], font=font("Montserrat-800.ttf", 32), fill=g)
        d.text((160, y + 54), ["x = 1  or  x = 3", "f'(x) = 3x² - 4", "36", "4a² + b²", "1"][q], font=font("Caveat.ttf" if who == "Mira" else "GochiHand.ttf", 72, 600 if who == "Mira" else None), fill=(34, 48, 120)); d.line([800, y + 70, 825, y + 100, 885, y + 20], fill=(214, 44, 44), width=9, joint="curve")
    o = Image.new("RGBA", (560, 340), (0, 0, 0, 0)); od = ImageDraw.Draw(o); od.text((280, 160), "%d%%" % score, font=font("GochiHand.ttf", 250), fill=col + (255,), anchor="mm"); od.arc([12, 14, 548, 316], 10, 352, fill=col + (255,), width=11); od.arc([20, 8, 540, 326], 200, 400, fill=col + (255,), width=8)
    o = o.rotate(7, expand=True, resample=Image.BICUBIC); im.paste(o, (420, 190), o); im.save(A + "/%s.png" % name)
def hand(d, xy, text, f, col, wob, upto=1e9, seed=0, lh=None):
    """handwriting: every letter sits a little differently; stops after `upto` letters. returns pen position"""
    r = random.Random(seed); x0, y0 = xy; n = 0; pen = xy; im = d._image
    for li, line in enumerate(text.split("\n")):
        x = x0; y = y0 + li * lh
        for ch in line:
            if n >= upto: return pen
            dy = r.uniform(-wob, wob); w = d.textlength(ch, font=f)
            if ch != " ": d.text((x, y + dy), ch, font=f, fill=col)
            x += w * (1 + r.uniform(-.02, .04)); n += 1; pen = (x, y + f.size * .62)
    return pen
Q1 = "Do you ever feel lonely,\neven when you're\nsurrounded by people?"; A1 = "Only when my friends\nstart talking about\ntheir relationships."; R1 = "You're an idiot.\nBut thanks.\nI needed that."
MIR = (48, 38, 92); NOA = (26, 74, 128)
def note(kind, upto=1e9):
    im = paper(1000, 1250, (252, 246, 230), 7, 112); d = ImageDraw.Draw(im); d._image = im; pen = None
    for x in (500,): d.line([x, 0, x, 1250], fill=(226, 217, 196), width=5); d.line([x + 5, 0, x + 5, 1250], fill=(255, 253, 244), width=4)
    d.line([0, 628, 1000, 628], fill=(226, 217, 196), width=5); d.line([0, 633, 1000, 633], fill=(255, 253, 244), width=4)
    if kind == "q": hand(d, (66, 100), Q1, font("Caveat.ttf", 112, 700), MIR, 2, lh=140); pen = hand(d, (70, 660), A1, font("GochiHand.ttf", 98), NOA, 5, upto, 3, 126)
    elif kind == "r":
        hand(d, (100, 330), R1, font("Caveat.ttf", 156, 700), MIR, 2, lh=190)
    elif kind == "letter":
        d.text((80, 90), "To my favorite stranger,", font=font("Caveat.ttf", 88, 700), fill=MIR)
        for i, s in enumerate(["Today was loud again.", "Everyone wanted something", "from me. Then I found your", "note and laughed out loud", "in the middle of class.", "Same shelf tomorrow?"]): d.text((80, 260 + i * 112), s, font=font("Caveat.ttf", 86, 600), fill=MIR)
    return im, pen
def notes():
    for k in ("r", "letter"): note(k)[0].save(A + "/note_%s.png" % k)
    pens = []; os.makedirs(A + "/w", exist_ok=True); n = len(A1.replace("\n", ""))
    for i in range(n + 1): im, p = note("q", i); im.save(A + "/w/%03d.png" % i, compress_level=1); pens.append(p)
    import json; json.dump(pens, open(A + "/pens.json", "w")); print("letters", n)
# ---------------------------------------------------------------- set dressing
def poster(nm, title, sub, bg, fg, motif):
    im = Image.new("RGB", (600, 850), bg); d = ImageDraw.Draw(im); r = random.Random(nm)
    if motif == "stars":
        for _ in range(110): x, y, s = r.uniform(0, 600), r.uniform(0, 640), r.choice((1.5, 2, 3, 5)); d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 240, 200))
        d.ellipse([190, 200, 410, 420], fill=(246, 214, 140)); d.ellipse([250, 180, 450, 380], fill=bg)
    elif motif == "sun": 
        for k in range(16): a = k * math.pi / 8; d.polygon([(300, 330), (300 + 420 * math.cos(a), 330 + 420 * math.sin(a)), (300 + 420 * math.cos(a + .2), 330 + 420 * math.sin(a + .2))], fill=tuple(min(255, c + 24) for c in bg))
        d.ellipse([170, 200, 430, 460], fill=fg); d.rectangle([0, 640, 600, 850], fill=bg)
    elif motif == "books":
        for k in range(6): d.rounded_rectangle([130 + r.randint(-20, 20), 470 - k * 52, 470 + r.randint(-20, 20), 514 - k * 52], 8, fill=[(188, 62, 58), (56, 92, 140), (222, 170, 80), (74, 128, 98), (120, 70, 120), (232, 226, 210)][k])
    elif motif == "note": 
        for k in range(3): x = 170 + k * 110; d.ellipse([x, 400 - k * 40, x + 74, 456 - k * 40], fill=fg); d.rectangle([x + 62, 230 - k * 40, x + 74, 430 - k * 40], fill=fg)
        d.polygon([(232, 230), (464, 150), (464, 186), (232, 266)], fill=fg)
    fs = 74
    while d.textlength(title, font=font("Montserrat-900.ttf", fs)) > 540: fs -= 2
    d.text((300, 705), title, font=font("Montserrat-900.ttf", fs), fill=fg, anchor="mm"); d.text((300, 778), sub, font=font("Montserrat-800.ttf", 28), fill=fg, anchor="mm"); d.rectangle([14, 14, 586, 836], outline=fg, width=7); im.save(A + "/poster_%s.png" % nm)
def board():
    im = Image.new("RGB", (2048, 900), (40, 84, 66)); s = Image.effect_noise((256, 112), 60).resize((2048, 900), Image.BICUBIC).filter(ImageFilter.GaussianBlur(20)); im = Image.blend(im, Image.merge("RGB", [s] * 3), .10); d = ImageDraw.Draw(im); c = (236, 240, 228)
    d.text((120, 80), "Midterm results today!", font=font("Caveat.ttf", 130, 700), fill=c); d.text((130, 270), "y = ax² + bx + c", font=font("Caveat.ttf", 140, 600), fill=(250, 226, 150)); d.text((1500, 90), "Duty:\nHana / Ken", font=font("Caveat.ttf", 90, 600), fill=c)
    d.line([980, 760, 980, 300], fill=c, width=6); d.line([760, 700, 1400, 700], fill=c, width=6); d.line(bez([(800, 330), (1090, 1120), (1360, 330)]), fill=(250, 170, 150), width=9); im.save(A + "/board.png")
def cover():
    im = Image.new("RGB", (800, 1100), (28, 38, 84)); d = ImageDraw.Draw(im); r = random.Random(4); G = (224, 182, 98)
    for _ in range(170): x, y, s = r.uniform(50, 750), r.uniform(50, 1050), r.choice((1.5, 2, 3, 4)); d.ellipse([x - s, y - s, x + s, y + s], fill=(250, 236, 196))
    d.rounded_rectangle([36, 36, 764, 1064], 26, outline=G, width=9); d.rounded_rectangle([58, 58, 742, 1042], 18, outline=G, width=3)
    for k in (150, 205, 260): d.arc([400 - k, 560 - k * .42, 400 + k, 560 + k * .42], 0, 360, fill=G, width=5)
    d.ellipse([310, 470, 490, 650], fill=(236, 178, 96)); d.arc([210, 500, 590, 620], 0, 180, fill=(255, 226, 160), width=16)
    f = font("DMSerifDisplay-Italic.ttf", 120); d.text((400, 190), "The Night", font=f, fill=G, anchor="mm"); d.text((400, 310), "Sky", font=f, fill=G, anchor="mm"); d.text((400, 900), "AN ATLAS OF STARS", font=font("Montserrat-800.ttf", 40), fill=G, anchor="mm"); im.save(A + "/cover.png")
    sp = Image.new("RGB", (240, 1100), (28, 38, 84)); d = ImageDraw.Draw(sp)
    for y in (70, 100, 980, 1010): d.rectangle([0, y, 240, y + 12], fill=G)
    t = Image.new("RGB", (800, 240), (28, 38, 84)); ImageDraw.Draw(t).text((400, 115), "The Night Sky", font=font("DMSerifDisplay-Italic.ttf", 118), fill=G, anchor="mm"); sp.paste(t.rotate(-90, expand=True), (0, 150)); sp.save(A + "/spine.png")
def crest():
    im = Image.new("RGBA", (400, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = [(30, 30), (370, 30), (370, 250), (200, 440), (30, 250)]; d.polygon(p, fill=(222, 178, 92, 255)); q = [(54, 54), (346, 54), (346, 240), (200, 404), (54, 240)]; d.polygon(q, fill=(126, 30, 48, 255)); d.polygon([(200, 84), (226, 168), (314, 168), (243, 220), (270, 304), (200, 252), (130, 304), (157, 220), (86, 168), (174, 168)], fill=(250, 228, 170, 255)); im.save(A + "/crest.png")
def tie():
    im = Image.new("RGB", (256, 512), (120, 26, 44)); d = ImageDraw.Draw(im)
    for k in range(-6, 14): d.polygon([(0, k * 80), (256, k * 80 - 128), (256, k * 80 - 104), (0, k * 80 + 24)], fill=(222, 184, 110)); d.polygon([(0, k * 80 + 34), (256, k * 80 - 94), (256, k * 80 - 88), (0, k * 80 + 40)], fill=(74, 14, 28))
    im.save(A + "/tie.png")
def clock():
    im = Image.new("RGB", (512, 512), (250, 246, 234)); d = ImageDraw.Draw(im)
    for k in range(12): a = math.radians(k * 30 - 90); d.text((256 + 192 * math.cos(a), 256 + 192 * math.sin(a)), str(k or 12), font=font("Montserrat-800.ttf", 54), fill=(40, 36, 44), anchor="mm")
    d.line([256, 256, 256 - 96, 256 - 66], fill=(40, 36, 44), width=17); d.line([256, 256, 256 + 20, 256 - 168], fill=(40, 36, 44), width=11); d.ellipse([240, 240, 272, 272], fill=(190, 50, 50)); im.save(A + "/clock.png")
if __name__ == "__main__":
    exam("exam_mira", "Mira", 98, (214, 40, 44)); exam("exam_noah", "Noah", 97, (214, 40, 44)); notes(); board(); cover(); crest(); tie(); clock()
    poster("astro", "ASTRONOMY CLUB", "Look up!  Fridays, 5 PM", (30, 36, 84), (250, 226, 170), "stars"); poster("fest", "SCHOOL FESTIVAL", "October 14  ·  Main Courtyard", (206, 84, 62), (255, 232, 190), "sun"); poster("read", "READ MORE", "Library open until 6 PM", (238, 224, 194), (92, 48, 44), "books"); poster("music", "MUSIC CLUB", "Room 3-A  ·  All welcome", (60, 112, 104), (250, 236, 200), "note")
    from PIL import Image as I
    L = [("mira", "smug", (.6, 0), None), ("mira", "smug", (0, 0), "t1"), ("mira", "shy", (.8, .3), None), ("mira", "soft", (0, 0), None), ("mira", "neutral", (0, 0), None), ("noah", "deadpan", (-.6, 0), None), ("noah", "annoyed", (0, 0), "t2"), ("noah", "love", (0, .5), None), ("noah", "think", (.5, -.6), None), ("noah", "curious", (0, .5), None), ("noah", "laugh", (0, 0), None), ("noah", "neutral", (0, 0), None)]
    W = I.new("RGB", (6 * 330, 2 * 330 + 700), (240, 200, 168))
    for i, a in enumerate(L): f = I.open(face(*a)).crop((130, 230, 894, 860)).resize((330, 272)); W.paste(f, (i % 6 * 330, i // 6 * 330), f)
    for i, n in enumerate(["exam_mira", "exam_noah", "w/050", "note_r", "cover"]): f = I.open(A + "/%s.png" % n).convert("RGB"); W.paste(f.resize((390, int(390 * f.size[1] / f.size[0]))), (i * 396, 670))
    W.save("/tmp/claude-0/s/317569253960/scratchpad/ref/art.jpg")
