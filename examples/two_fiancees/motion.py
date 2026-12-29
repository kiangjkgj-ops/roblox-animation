"""python motion.py DIR OUT : 7 moments of every shot side by side, 3 shots per row"""
import sys, os, story
from PIL import Image, ImageDraw
D, O = sys.argv[1:3]; L = [n for n in story.DRAW if os.path.isdir(f"{D}/{n}")]; w, h, c = 94, 167, 7
for p in range(0, len(L), 15):
    S = Image.new("RGB", ((w * c + 10) * 3, (h + 4) * 5))
    for k, n in enumerate(L[p:p + 15]):
        f = sorted(q for q in os.listdir(f"{D}/{n}") if len(q) == 8); x0, y0 = k % 3 * (w * c + 10), k // 3 * (h + 4)
        for j in range(c): S.paste(Image.open(f"{D}/{n}/{f[round(j * (len(f) - 1) / (c - 1))]}").convert("RGB").resize((w, h)), (x0 + j * w, y0))
        ImageDraw.Draw(S).text((x0 + 4, y0 + 3), n, fill="yellow", stroke_width=2, stroke_fill="black")
    S.save(f"{O}{p // 15}.jpg", quality=90)
