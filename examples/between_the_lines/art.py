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
IRIS = dict(noah=((58, 34, 26), (112, 66, 44)), mira=((62, 31, 24), (134, 82, 54)), old=((66, 62, 60), (120, 116, 112)))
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
    soft=(.86, -8, 10, "smile", .55, .12), love=(.92, -10, 16, "smile", 1, .15), think=(.9, -7, 8, "small", 0, 0), curious=(1.08, -6, 22, "o", 0, 0), sad=(.8, -20, 4, "small", 0, 0), laugh=("arc", -8, 18, "open", .7, 0), shy=(.7, -14, 8, "wobble", 1.3, .15), happy=(1, -6, 14, "grin", .3, .1), closed=("shut", 0, 4, "smile", .4, 0),
    shock=(1.2, -14, 40, "o", 0, 0), horror=(1.2, -20, 46, "scream", 0, 0), furious=(.62, 30, -34, "grit", .35, .2), scheme=(.6, 14, 4, "smirk", 0, .15), proud=("shut", -4, 18, "grin", .35, 0), sus=(.40, 16, -10, "small", 0, .3), narrow=(.30, 20, -14, "flat", 0, .35),
    flush=(1.12, -18, 30, "wobble", 2, 0), nervous=(1.0, -20, 22, "wobble", .5, 0), blank=(1.05, 0, 14, "flat", 0, 0), fading=(.9, -10, 6, "small", 0, 0), hurt=(.72, -24, 0, "small", 0, .05), teary=(.86, -26, 8, "wobble", .7, .12), relief=(.72, -22, 12, "smile", .9, .2), tender=(.8, -14, 14, "smile", 1.5, .15), kind=("arc", 0, 6, "smile", .5, 0))
for _k in range(6): E_["cry%d" % _k] = (.80, -26, 8, "wobble" if _k < 4 else "smile", .8, .15)
SAD = dict(sad=20, hurt=26, fading=14, teary=20, relief=10, shock=8, tender=14); SAD.update({"cry%d" % k: 20 for k in range(6)})   # eyelids droop outwards, brows sit lower so the fringe cannot hide them
PUP = dict(shock=.60, horror=.42, flush=.80, blank=.62, nervous=.8)          # small irises = fright
def face(who, expr, look=(0, 0), mouth=None, blink=False):
    nm = "%s_%s_%d_%d_%s%s.png" % (who, expr, round(look[0] * 10), round(look[1] * 10), mouth or "d", "_b" if blink else ""); fp = os.path.join(A, "faces", nm)
    if os.path.exists(fp): return fp
    op, ba, bl, dm, blush, lid = E_[expr]; mouth = mouth or dm; girl = who == "mira"
    im = Image.new("RGBA", (1024 * SS, 1024 * SS), (22, 14, 16, 0))
    if blush:
        b = Image.new("RGBA", im.size, (240, 84, 84, 0)); bd = ImageDraw.Draw(b)
        for s in (-1, 1): bd.ellipse([(512 + s * 218 - 84) * SS, 566 * SS, (512 + s * 218 + 84) * SS, 652 * SS], fill=(240, 84, 84, int(min(1, blush) * 165)))
        if blush > 1.2: bd.rounded_rectangle([330 * SS, 575 * SS, 694 * SS, 628 * SS], 40, fill=(240, 84, 84, 120))
        if blush >= 2:
            ga = Image.new("L", (1024, 1)); ga.putdata([int(128 * max(0, min(1, (250 - abs(x - 512)) / 110))) for x in range(1024)]); rd = Image.new("RGBA", im.size, (236, 62, 58, 0)); rd.putalpha(ga.resize(im.size)); im = Image.alpha_composite(im, rd)
        if blush >= 2: pass; [bd.ellipse([(512 + s * 218 - 100) * SS, 550 * SS, (512 + s * 218 + 100) * SS, 664 * SS], fill=(226, 44, 48, 190)) for s in (-1, 1)]
        b = b.filter(ImageFilter.GaussianBlur(24 * SS)); im = Image.alpha_composite(im, b)
    if expr in ("horror", "blank"):                                          # anime gloom: blue shade with lines over the forehead
        b = Image.new("RGBA", im.size, (70, 84, 150, 0)); bd = ImageDraw.Draw(b)
        for k in range(60): bd.rectangle([0, (180 + k * 6) * SS, 1024 * SS, (186 + k * 6) * SS], fill=(70, 84, 150, int((150 if expr == "horror" else 90) * (1 - k / 60))))
        for k in range(13): x = 236 + k * 46; bd.line([x * SS, 180 * SS, x * SS, (330 + 46 * (k * 7 % 3)) * SS], fill=(44, 50, 104, 170), width=6 * SS)
        im = Image.alpha_composite(im, b)
    if who == "old":
        b = ImageDraw.Draw(im)
        for s in (-1, 1): stroke(b, bez([(512 + s * 96, 602), (512 + s * 150, 628), (512 + s * 214, 604)]), 7, 4, (120, 72, 58, 200)); stroke(b, bez([(512 + s * 92, 640), (512 + s * 128, 682), (512 + s * 112, 730)]), 7, 4, (120, 72, 58, 200))
    d = ImageDraw.Draw(im)
    if blush >= .9:
        for s in (-1, 1):
            for k in (-1, 0, 1): stroke(d, [(512 + s * 218 + k * 34 + 11, 588), (512 + s * 218 + k * 34 - 11, 628)], 7, 5, (196, 48, 56, 235))
    ex, ey, rx, ry = (150, 500, 62, 88) if girl else (146, 498, 54, 78)
    tl = SAD.get(expr, 0); bl -= 34 if tl > 12 else 0
    for s in (-1, 1):
        cx = 512 + s * ex
        if op in ("arc", "shut") or blink:
            up = -1 if op == "arc" else 1; y0 = ey + (26 if up < 0 else 34)
            stroke(d, bez([(cx - rx * 1.12, y0), (cx - rx * .5, y0 + up * 62), (cx + rx * .5, y0 + up * 62), (cx + rx * 1.12, y0)]), 20)
            if girl: stroke(d, [(cx + s * rx * 1.05, y0), (cx + s * rx * 1.55, y0 - 24 * (1 if up < 0 else -.3))], 13, 4)
        else:
            o = min(1, op); top = ey - ry * (2 * o - 1); bot = ey + ry * (1 - lid * .8)
            m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m); md.ellipse([(cx - rx * 1.16) * SS, (ey - ry * op ** .1) * SS, (cx + rx * 1.16) * SS, (ey + ry) * SS], fill=255)
            md.polygon([(0, 0), (im.size[0], 0), (im.size[0], (top + tl * s * (1024 - cx) / 64) * SS), (0, (top - tl * s * cx / 64) * SS)], fill=0); md.rectangle([0, bot * SS, im.size[0], im.size[1]], fill=0)
            e = Image.new("RGBA", im.size, (252, 247, 240, 255)); ed = ImageDraw.Draw(e); ix, iy = cx + look[0] * 24, ey + look[1] * 18
            c0, c1 = IRIS[who]; pk = PUP.get(expr, 1); rx0, ry0 = rx, ry; rx, ry = rx * pk, ry * pk
            for k in range(40):
                q = k / 39; r = 1 - q * .45
                c = tuple(int(c0[j] + (c1[j] - c0[j]) * q) for j in range(3)); ed.ellipse([(ix - rx * .93 * r) * SS, (iy - ry * .98 * r + 26 * q) * SS, (ix + rx * .93 * r) * SS, (iy + ry * .98 * r + 14 * q) * SS], fill=c + (255,) if k else INK)
            ed.ellipse([(ix - rx * .46) * SS, (iy - ry * .58) * SS, (ix + rx * .46) * SS, (iy + ry * .42) * SS], fill=INK)
            ed.ellipse([(ix - rx * .62) * SS, (iy - ry * .72) * SS, (ix - rx * .02) * SS, (iy - ry * .16) * SS], fill=(255, 255, 255, 255)); ed.ellipse([(ix + rx * .22) * SS, (iy + ry * .22) * SS, (ix + rx * .55) * SS, (iy + ry * .52) * SS], fill=(255, 236, 214, 235)); rx, ry = rx0, ry0
            if expr.startswith(("teary", "cry")): ed.ellipse([(cx - rx * 1.1) * SS, (bot - 26) * SS, (cx + rx * 1.1) * SS, (bot + 34) * SS], fill=(214, 236, 252, 255)); ed.ellipse([(cx - rx * .2) * SS, (bot - 14) * SS, (cx + rx * .5) * SS, (bot - 2) * SS], fill=(255, 255, 255, 255))
            im.paste(e, (0, 0), m); d = ImageDraw.Draw(im)
            w = rx * 1.2 * math.sqrt(max(.35, 1 - ((top - ey) / ry) ** 2)) if o < .97 else rx * 1.08; dip = 26 if o >= .97 else 10; yy = top + (18 if o >= .97 else 2)
            stroke(d, bez([(cx - w, yy + 14 - s * tl), (cx - w * .5, yy - dip - s * tl * .5), (cx + w * .5, yy - dip + s * tl * .5), (cx + w, yy + 14 + s * tl)]), 23 if girl else 21)
            if girl:
                for q in ((1.02, 12, 1.62, -14), (.98, 24, 1.62, 16)): stroke(d, [(cx + s * w * q[0], yy + q[1] - 4 + tl), (cx + s * w * q[2], yy + q[3] + tl)], 15, 3)
            stroke(d, bez([(cx - rx * .62, bot + 1), (cx, bot + 7), (cx + rx * .62, bot + 1)]), 7)
        by = ey - ry - 40 - bl; a = math.tan(math.radians(ba)); L = 66; asym = 12 if expr in ("smug", "curious") and s > 0 else 0
        stroke(d, bez([(cx - s * L, by + a * L - asym), (cx, by - 14 - asym), (cx + s * L, by - a * L * .8 + 6 - asym)]), 11 if girl else 20, 6 if girl else 10)
    mx, my = 512, 690
    if expr.startswith("cry") and expr != "cry0":                            # one tear rolls down the cheek
        k = int(expr[3]); L_ = Image.new("RGBA", im.size, (190, 226, 250, 0)); ld = ImageDraw.Draw(L_); x = 512 + ex + 34; y = 566 + k * 44
        ld.line([x * SS, 560 * SS, x * SS, y * SS], fill=(214, 238, 255, 150), width=15 * SS); ld.ellipse([(x - 17) * SS, (y - 22) * SS, (x + 17) * SS, (y + 20) * SS], fill=(196, 230, 252, 250)); ld.ellipse([(x - 9) * SS, (y - 10) * SS, (x - 1) * SS, (y + 2) * SS], fill=(255, 255, 255, 255)); im = Image.alpha_composite(im, L_)
    if expr in ("furious", "nervous"):
        q = ImageDraw.Draw(im); x, y = 690, 330
        if expr == "furious":
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): stroke(q, bez([(x + a * 44, y + b * 12), (x + a * 13, y + b * 13), (x + a * 12, y + b * 44)]), 13, 9, (206, 30, 40, 255))
        else:
            for x, y, z in ((728, 420, 1), (292, 480, .8)): q.polygon([(x * SS, (y - 60 * z) * SS), ((x + 24 * z) * SS, y * SS), ((x - 24 * z) * SS, y * SS)], fill=(168, 214, 246, 255)); q.ellipse([(x - 25 * z) * SS, (y - 22 * z) * SS, (x + 25 * z) * SS, (y + 28 * z) * SS], fill=(168, 214, 246, 255)); q.ellipse([(x - 12 * z) * SS, (y - 6 * z) * SS, (x - 2 * z) * SS, (y + 10 * z) * SS], fill=(255, 255, 255, 255))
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
    elif mouth == "scream":
        q = ImageDraw.Draw(im); a, b_ = 58, 74; q.ellipse([(mx - a) * SS, (my - 46) * SS, (mx + a) * SS, (my - 46 + 2 * b_) * SS], fill=(92, 16, 24, 255), outline=INK, width=15 * SS); q.ellipse([(mx - 34) * SS, (my + 42) * SS, (mx + 34) * SS, (my + 90) * SS], fill=(226, 104, 104, 255))
    elif mouth == "grit":
        w, h = 74, 26; q = ImageDraw.Draw(im); q.rounded_rectangle([(mx - w) * SS, (my - h) * SS, (mx + w) * SS, (my + h) * SS], 18 * SS, fill=(255, 252, 246, 255), outline=INK, width=13 * SS); q.line([(mx - w) * SS, my * SS, (mx + w) * SS, my * SS], fill=INK, width=7 * SS); [q.line([(mx + k * 28) * SS, (my - h) * SS, (mx + k * 28) * SS, (my + h) * SS], fill=INK, width=7 * SS) for k in (-1.5, -.5, .5, 1.5)]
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
        d.text((160, y + 54), ["x = 1  or  x = 3", "f'(x) = 3x² - 4" if score > 90 else "f'(x) = 3x² + 4", "36", "4a² + b²", "1" if score > 90 else "0.87"][q], font=font("Caveat.ttf" if who == "Mira" else "GochiHand.ttf", 72, 600 if who == "Mira" else None), fill=(34, 48, 120)); bad = score < 90 and q in (1, 4); d.line([800, y + 70, 825, y + 100, 885, y + 20], fill=(214, 44, 44), width=9, joint="curve") if not bad else [d.line([806, y + 24 + 70 * k, 880, y + 94 - 70 * k], fill=(214, 44, 44), width=11) for k in (0, 1)]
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
OWE = "You don't owe anyone\na perfect version\nof yourself.\n\nWhoever you really are,\nI'm glad I met you."
MORE = dict(dis=("Sometimes I wish I could\ndisappear for a day.\n\nNot forever. Just long\nenough to stop being\nwhoever everyone\nexpects me to be.", 1, 104, 128, (74, 176)), too=("Whoever you\nreally are,\nI'm glad I\nmet you too.", 1, 184, 210, (92, 220)), took=("Took you long\nenough to figure\nit out, idiot.", 1, 158, 206, (78, 330)))
def note(kind, upto=1e9):
    im = paper(1000, 1250, (252, 246, 230), 7, 112); d = ImageDraw.Draw(im); d._image = im; pen = None
    for x in (500,): d.line([x, 0, x, 1250], fill=(226, 217, 196), width=5); d.line([x + 5, 0, x + 5, 1250], fill=(255, 253, 244), width=4)
    d.line([0, 628, 1000, 628], fill=(226, 217, 196), width=5); d.line([0, 633, 1000, 633], fill=(255, 253, 244), width=4)
    if kind == "q": hand(d, (66, 100), Q1, font("Caveat.ttf", 112, 700), MIR, 2, lh=140); pen = hand(d, (70, 660), A1, font("GochiHand.ttf", 98), NOA, 5, upto, 3, 126)
    elif kind == "r":
        hand(d, (100, 330), R1, font("Caveat.ttf", 156, 700), MIR, 2, lh=190)
    elif kind in MORE: t, _, fs, lh, xy = MORE[kind]; hand(d, xy, t, font("Caveat.ttf", fs, 700), MIR, 2, lh=lh)
    elif kind == "owe": pen = hand(d, (62, 200), OWE, font("GochiHand.ttf", 86), NOA, 4, upto, 5, 140)
    elif kind == "letter":
        d.text((80, 90), "To my favorite stranger,", font=font("Caveat.ttf", 88, 700), fill=MIR)
        for i, s in enumerate(["Today was loud again.", "Everyone wanted something", "from me. Then I found your", "note and laughed out loud", "in the middle of class.", "Same shelf tomorrow?"]): d.text((80, 260 + i * 112), s, font=font("Caveat.ttf", 86, 600), fill=MIR)
    return im, pen
def notes():
    for k in ("r", "letter", "dis", "too", "took", "owe"): note(k)[0].save(A + "/note_%s.png" % k)
    pens = []; os.makedirs(A + "/w", exist_ok=True); n = len(A1.replace("\n", ""))
    for i in range(n + 1): im, p = note("q", i); im.save(A + "/w/%03d.png" % i, compress_level=1); pens.append(p)
    import json; json.dump(pens, open(A + "/pens.json", "w")); print("letters", n)
    pens = []; os.makedirs(A + "/v", exist_ok=True); n = len(OWE.replace("\n", "")); k0 = n - len("I'm glad I met you.") - 6
    for i in range(k0, n + 1): im, p = note("owe", i); im.save(A + "/v/%03d.png" % (i - k0), compress_level=1); pens.append(p)
    json.dump(pens, open(A + "/pens_v.json", "w")); print("letters", n - k0)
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
def stick(d, x, y, s, c, hair=0, w=7):
    d.ellipse([x - 26 * s, y - 60 * s, x + 26 * s, y - 8 * s], outline=c, width=w); d.line([x, y - 8 * s, x, y + 60 * s], fill=c, width=w); d.line([x - 40 * s, y + 20 * s, x + 40 * s, y + 6 * s], fill=c, width=w); d.line([x - 30 * s, y + 112 * s, x, y + 60 * s, x + 30 * s, y + 112 * s], fill=c, width=w)
    if hair == 1: [d.line([x + k * 12 * s, y - 56 * s, x + k * 17 * s, y - 84 * s], fill=c, width=w) for k in (-1.6, -.6, .5, 1.6)]
    if hair == 2: [d.arc([x + q * 30 * s - 16 * s, y - 56 * s, x + q * 30 * s + 16 * s, y + 30 * s], 90 if q < 0 else -90, 270 if q < 0 else 90, fill=c, width=w) for q in (-1, 1)]
def arrow(d, p, c, w=9):
    q = bez(p); d.line(q, fill=c, width=w, joint="curve"); (x, y), (a, b) = q[-1], q[-4]; t = math.atan2(y - b, x - a); [d.line([x, y, x - 34 * math.cos(t + k), y - 34 * math.sin(t + k)], fill=c, width=w) for k in (-.5, .5)]
def plan(who):
    n = who == "noah"; bg = (34, 66, 74) if n else (70, 48, 76); im = Image.new("RGB", (1500, 1500), bg); s = Image.effect_noise((150, 150), 60).resize((1500, 1500), Image.BICUBIC).filter(ImageFilter.GaussianBlur(24)); im = Image.blend(im, Image.merge("RGB", [s] * 3), .12); d = ImageDraw.Draw(im); W_, Y, P, B_ = (240, 242, 232), (252, 224, 130), (250, 164, 160), (150, 214, 240); f = lambda z, b=0: font("GochiHand.ttf" if n else "Caveat.ttf", z * (1 if n else 1.18), None if n else 700)
    d.text((750, 110), "OPERATION: REVEAL", font=f(134), fill=Y, anchor="mm"); d.line([230, 190, 1270, 180], fill=Y, width=8)
    for k in range(3): d.rectangle([80, 330 + k * 130, 480, 450 + k * 130], outline=W_, width=7); [d.rectangle([96 + q * 46, 350 + k * 130 + (q * 13 % 30), 130 + q * 46, 446 + k * 130], outline=[W_, B_, P][(q + k) % 3], width=5) for q in range(8)]
    d.rectangle([276, 480, 326, 578], fill=Y); d.ellipse([236, 444, 366, 610], outline=P, width=9); d.text((280, 770), "the book", font=f(76), fill=P, anchor="mm")
    stick(d, 700, 420, 1.35, B_, 1 if n else 2); d.text((700, 610), "ME", font=f(84), fill=B_, anchor="mm"); arrow(d, [(640, 420), (560, 330), (400, 460)] if n else [(400, 520), (520, 620), (640, 450)], B_); d.rectangle([800, 350, 890, 420], outline=W_, width=7); d.line([800, 350, 845, 392, 890, 350], fill=W_, width=6)
    stick(d, 1240, 420, 1.35, P, 2 if n else 1); d.text((1240, 612), "HER ???" if n else "HIM ???", font=f(84), fill=P, anchor="mm"); arrow(d, [(1150, 440), (1020, 300), (910, 380)], P)
    d.text((100, 870), "arrive 3:10  (she: 3:40)" if n else "arrive 2:55  (he: 3:30)", font=f(80), fill=W_); d.text((100, 980), "P(caught) = 0.0001%" if n else "P(caught) = 0%", font=f(92), fill=Y); d.text((100, 1110), "distance = 4.2 m" if n else "patience = 100%", font=f(80), fill=B_)
    
    d.text((120, 1230), "Risk:  none", font=f(80), fill=W_); d.rounded_rectangle([90, 1335, 720, 1455], 20, outline=Y, width=9); d.text((405, 1392), "FLAWLESS", font=f(108), fill=Y, anchor="mm"); im.save(A + "/plan_%s.png" % who)
def menu():
    im = Image.new("RGB", (1400, 700), (38, 52, 50)); d = ImageDraw.Draw(im); d.text((700, 90), "TODAY'S LUNCH", font=font("Montserrat-900.ttf", 96), fill=(250, 222, 150), anchor="mm")
    for i, (a, b) in enumerate((("Curry rice", "4.50"), ("Katsu sandwich", "3.80"), ("Miso soup", "1.20"), ("Chocolate milk", "1.00"))): d.text((90, 190 + i * 118), a, font=font("Caveat.ttf", 104, 700), fill=(244, 242, 230)); d.text((1310, 250 + i * 118), b, font=font("Caveat.ttf", 104, 700), fill=(250, 180, 150), anchor="rm")
    im.save(A + "/menu.png")
def carton(nm, c, t1, t2):
    im = Image.new("RGB", (400, 520), (250, 244, 232)); d = ImageDraw.Draw(im); d.rectangle([0, 300, 400, 520], fill=c); d.polygon([(0, 300), (90, 262), (200, 306), (310, 262), (400, 300), (400, 330), (0, 330)], fill=c); d.text((200, 100), t1, font=font("Montserrat-900.ttf", 74 if len(t1) < 8 else 58), fill=c, anchor="mm"); d.text((200, 190), t2, font=font("Montserrat-900.ttf", 88), fill=(60, 34, 30), anchor="mm"); d.ellipse([130, 350, 270, 480], fill=(255, 250, 240)); d.ellipse([160, 380, 188, 408], fill=(40, 28, 28)); d.ellipse([212, 380, 240, 408], fill=(40, 28, 28)); d.arc([172, 396, 228, 446], 10, 170, fill=(40, 28, 28), width=8); im.save(A + "/carton_%s.png" % nm)
def vend(nm, c):
    im = Image.new("RGB", (600, 1000), c); d = ImageDraw.Draw(im); d.rounded_rectangle([40, 110, 430, 800], 16, fill=(236, 246, 250)); r = random.Random(nm); d.text((300, 56), "DRINKS", font=font("Montserrat-900.ttf", 70), fill=(255, 255, 255), anchor="mm")
    for j in range(5):
        for i in range(5): x, y = 62 + i * 74, 134 + j * 132; k = r.choice([(214, 70, 60), (60, 130, 190), (240, 180, 60), (90, 160, 90), (240, 240, 236), (120, 70, 50)]); d.rounded_rectangle([x, y, x + 50, y + 92], 12, fill=k); d.rectangle([x + 4, y + 34, x + 46, y + 58], fill=(255, 255, 255))
        d.rectangle([44, 234 + j * 132, 426, 246 + j * 132], fill=(170, 184, 192))
    d.rounded_rectangle([466, 260, 566, 420], 10, fill=(40, 46, 56)); d.rectangle([484, 470, 548, 484], fill=(30, 30, 36)); d.rounded_rectangle([70, 850, 400, 950], 12, fill=(36, 40, 50)); im.save(A + "/vend_%s.png" % nm)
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
    exam("exam_mira", "Mira", 98, (214, 40, 44)); exam("exam_noah", "Noah", 97, (214, 40, 44)); exam("exam_84", "Mira", 84, (214, 40, 44)); plan("noah"); plan("mira"); menu(); vend("a", (196, 62, 54)); vend("b", (52, 104, 158)); carton("choc", (122, 76, 50), "CHOCO", "MILK"); carton("straw", (232, 128, 150), "BERRY", "MILK"); carton("plain", (90, 150, 200), "FRESH", "MILK"); notes(); board(); cover(); crest(); tie(); clock()
    poster("astro", "ASTRONOMY CLUB", "Look up!  Fridays, 5 PM", (30, 36, 84), (250, 226, 170), "stars"); poster("fest", "SCHOOL FESTIVAL", "October 14  ·  Main Courtyard", (206, 84, 62), (255, 232, 190), "sun"); poster("read", "READ MORE", "Library open until 6 PM", (238, 224, 194), (92, 48, 44), "books"); poster("music", "MUSIC CLUB", "Room 3-A  ·  All welcome", (60, 112, 104), (250, 236, 200), "note")
    from PIL import Image as I
    L = [("noah", "shock"), ("noah", "horror"), ("noah", "flush"), ("noah", "nervous"), ("noah", "scheme"), ("noah", "proud"), ("noah", "sus"), ("mira", "furious"), ("mira", "horror"), ("mira", "sus"), ("mira", "narrow"), ("mira", "fading"), ("mira", "hurt"), ("mira", "teary"), ("mira", "cry2"), ("mira", "cry5"), ("mira", "relief"), ("mira", "tender"), ("mira", "scheme"), ("mira", "proud"), ("noah", "blank"), ("mira", "blank"), ("old", "kind"), ("old", "neutral")]
    W = I.new("RGB", (8 * 250, 3 * 210 + 560), (240, 200, 168))
    for i, a in enumerate(L): f = I.open(face(*a)).crop((130, 230, 894, 860)).resize((250, 206)); W.paste(f, (i % 8 * 250, i // 8 * 210), f)
    for i, n in enumerate(["exam_84", "note_dis", "note_too", "note_took", "note_owe", "plan_noah", "plan_mira", "vend_a"]): f = I.open(A + "/%s.png" % n).convert("RGB"); W.paste(f.resize((248, int(248 * f.size[1] / f.size[0]))), (i * 250, 640))
    W.save("/tmp/claude-0/s/317569253960/scratchpad/ref/art.jpg")
