"""Make the extra expressive faces that replace the plain ones (user 2026-12-17: no generic Roblox faces in any shot).

    python tools/make_expressive_faces.py      -> assets/generated/faces/smile.png

smile: the warm face. The happy eyes, the raised eyebrows from grin, and the happy smile drawn 1.12x wider and a
little deeper, so a kind moment still reads as an expression and not the default face.
Run tools/make_face_variants.py afterwards to make its blink and talking versions.
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES = os.path.join(ROOT, "assets", "generated", "faces")


def load(name):
    return Image.open(os.path.join(FACES, name + ".png")).convert("RGBA")


def smile():
    happy, grin = load("happy"), load("grin")
    W, H = happy.size
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(happy.crop((0, 0, W, int(H * 0.66))), (0, 0))          # eyes
    out.alpha_composite(grin.crop((0, 0, W, int(H * 0.27))), (0, 0))           # raised brows
    bl = np.array(load("blushing")).astype(np.float32)                      # soft rosy cheeks (pink pixels only)
    pink = (bl[..., 0] > 180) & (bl[..., 1] < 170) & (bl[..., 3] > 20)
    cheeks = np.zeros_like(bl)
    cheeks[pink] = bl[pink]
    cheeks[..., 3] *= 0.55
    out.alpha_composite(Image.fromarray(cheeks.astype(np.uint8), "RGBA"))
    mouth = happy.crop((0, int(H * 0.66), W, H))                               # the smile, widened + deepened
    a = np.array(mouth)[..., 3] > 20
    ys, xs = np.where(a)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    m = mouth.crop(box)
    m = m.resize((int(m.width * 1.12), int(m.height * 1.15)), Image.LANCZOS)
    cx = (box[0] + box[2]) // 2
    out.alpha_composite(m, (cx - m.width // 2, int(H * 0.66) + box[1] - int(m.height * 0.1)))
    return out


if __name__ == "__main__":
    smile().save(os.path.join(FACES, "smile.png"))
    print("smile.png")
