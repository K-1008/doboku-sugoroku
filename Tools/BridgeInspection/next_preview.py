"""Preview of the night bridge without the editor: same sums as the materials (tint, light in the magnifier, opacity 0.2 / 1).
    python -B Tools/BridgeInspection/next_preview.py out.jpg
HUD plates are cut from a real capture of the game; the other three pictures are real captures."""
import json
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import next_cands as C
import next_contrast as K
import next_tint as T

CAP = T.ROOT + "/Saved/VibeUE/Captures/capture-game-20261223-%s.png"
HUD = [(25, 24, 318, 124), (342, 24, 636, 124), (802, 38, 1116, 126), (1283, 24, 1577, 124), (1601, 24, 1895, 124),
       (258, 962, 599, 1062), (613, 962, 954, 1062), (968, 962, 1309, 1062), (1323, 962, 1664, 1062)]


def cap(n):
    return Image.open(CAP % n).convert("RGB").crop((74, 0, 1841, 994)).resize((1920, 1080), Image.LANCZOS)


def night(seed=5, boxes=True):
    tj = json.load(open(T.ROOT + "/Saved/BridgeInspection/Next/tints.json"))["2"]
    tint = {tuple(q): t for k in ("steel", "conc") for q, t in zip(C.CANDS[2][k], tj[k])}
    im = T.lin(T.pics[2])
    q = C.draw(2, random.Random(seed))
    lens = [next(p for p, t in q if t == k) for k in (2, 0, 3, 1)]
    yy, xx = np.mgrid[0:1080, 0:1920]
    m = np.zeros((1080, 1920))
    for x, y, _ in lens:
        d = np.hypot(xx - x, yy - y)
        e = np.clip((d - 74 * .93) / (74 * .07), 0, 1)
        m = np.maximum(m, 1 - e * e * (3 - 2 * e))
    m = m[..., None]
    lit = lambda c, w: c * (1 - w) + w * c * 3 / (1 + 2 * c)  # noqa: E731
    im = lit(im, m)
    for p, t in q:
        x, y, s = p
        s = int(round(s * (1.1 if t == 3 else 1)))
        c, a = K.load(K.RUST[2] if t == 2 else K.TX[t], s)
        x0, y0 = int(x - s / 2), int(y - s / 2)
        f = 1.0 if p in lens else .2
        w = m[y0:y0 + s, x0:x0 + s]
        c = lit(c * np.array(tint[p]) * (1 if p in lens else 1.7), w)
        im[y0:y0 + s, x0:x0 + s] = im[y0:y0 + s, x0:x0 + s] * (1 - a * f) + c * a * f
    im = Image.fromarray((T.srgb(im) + .5).astype("uint8"))
    d = ImageDraw.Draw(im)
    if boxes:
        for k, col in (("steel", (0, 220, 255)), ("conc", (255, 130, 40))):
            for x, y, s in C.CANDS[2][k]:
                d.rectangle([x - s / 2, y - s / 2, x + s / 2, y + s / 2], outline=col, width=2)
    for (x, y, _), col in zip(lens, ((255, 20, 20), (0, 110, 255), (255, 200, 0), (0, 200, 40))):
        d.ellipse([x - 78, y - 78, x + 78, y + 78], outline=(20, 20, 30), width=13)
        d.ellipse([x - 76, y - 76, x + 76, y + 76], outline=col, width=9)
    h, mk = cap("130106"), Image.new("L", (1920, 1080), 0)
    for r in HUD:
        ImageDraw.Draw(mk).rounded_rectangle(r, 30 if r[1] < 500 else 14, fill=255)
    im.paste(h, (0, 0), mk)
    return im


if __name__ == "__main__":
    f = ImageFont.truetype(r"C:\Windows\Fonts\meiryob.ttc", 34)
    P = [("昼（ゲームの画面）", cap("130038")), ("夕方（ゲームの画面）", cap("130034")), ("夜・前（ゲームの画面）", cap("130106")),
         ("夜・約1.2倍に寄せた案（計算で作った見本。枠 = 傷みの置き場所）", night())]
    w, h, t = 1280, 720, 52
    s = Image.new("RGB", (2 * w + 10, 2 * (h + t)), (25, 25, 30))
    for i, (n, im) in enumerate(P):
        x, y = (i % 2) * (w + 10), i // 2 * (h + t)
        ImageDraw.Draw(s).text((x + 12, y + 3), n, font=f, fill=(255, 230, 90))
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y + t))
    s.save(sys.argv[1], quality=90)
