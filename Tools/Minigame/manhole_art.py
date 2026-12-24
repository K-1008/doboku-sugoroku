"""Draws the two textures of the opening of the sewer game (user 2026-12-24: the lid looked like a gear wheel): a Japanese sewer lid and the
road around it. Host Python: python Tools/Minigame/manhole_art.py  -> SourceArt/UI/Manhole/*.png. Light comes from the upper left, baked in."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = 'SourceArt/UI/Manhole/'
FONT = 'SourceArt/UI/Fonts/MPLUSRounded1c/MPLUSRounded1c-ExtraBold.ttf'
rng = np.random.default_rng(4)


def noise(n, cells, seed):
    g = np.random.default_rng(seed).random((cells, cells))
    return np.asarray(Image.fromarray((g * 255).astype('uint8')).resize((n, n), Image.BICUBIC), float) / 255 - 0.5


def shade(col, h, k):
    gy, gx = np.gradient(h)
    return np.clip(col * (1 + k * np.clip(gx + gy, -0.25, 0.25))[..., None], 0, 255)


def lid(n=2048):
    y, x = np.mgrid[0:n, 0:n]; u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    u, v = u / 0.96, v / 0.96                      # the disc of the mesh ends at 0.96
    r, a = np.hypot(u, v), np.arctan2(v, u)
    iron, dark = np.array([104, 108, 112.]), np.array([44, 46, 50.])
    h = np.zeros((n, n)); col = np.ones((n, n, 3)) * dark
    up = lambda m, c: (h.__setitem__(m, 1.0), col.__setitem__(m, c))
    up(r > 0.93, iron); up((r > 0.865) & (r < 0.895), iron)
    # non-slip blocks, three rings of them
    for i, (r0, r1, k) in enumerate(((0.795, 0.85, 56), (0.725, 0.78, 52), (0.655, 0.71, 48))):
        f = (a / (2 * np.pi) * k + 0.5 * (i % 2)) % 1
        up((r > r0) & (r < r1) & (f > 0.14) & (f < 0.86), iron)
    up((r > 0.60) & (r < 0.632), iron)
    # middle: waves (seigaiha) in enamel blue with iron lines
    inner = r < 0.60
    S = 0.23
    done = np.zeros((n, n), bool)
    for row in range(14, -14, -1):                 # lower rows lie in front
        cy = row * S / 2; cx = (np.round(u / (2 * S) - 0.5 * (row % 2)) + 0.5 * (row % 2)) * 2 * S
        d = np.hypot(u - cx, v - cy) / S
        m = inner & ~done & (d < 1.0)
        for lo, hi, c, hh in ((0.88, 1.0, iron * 1.05, 1.0), (0.62, 0.88, np.array([28, 104, 178.]), 0.45), (0.52, 0.62, iron * 1.05, 1.0), (0.26, 0.52, np.array([64, 160, 214.]), 0.45), (0.0, 0.26, iron * 1.05, 1.0)):
            q = m & (d >= lo) & (d < hi); col[q] = c; h[q] = hh
        done |= m
    # the drop
    dv = v + 0.06
    body = np.hypot(u, dv - 0.08) < 0.235
    top = (dv < 0.08) & (dv > -0.40) & (np.abs(u) < 0.235 * np.clip((dv + 0.40) / 0.48, 0, 1) ** 1.25 * 1.0)
    drop = body | top
    rim = np.asarray(Image.fromarray((drop * 255).astype('uint8')).filter(ImageFilter.MaxFilter(45)).filter(ImageFilter.GaussianBlur(6))) > 127
    col[rim] = iron * 1.15; h[rim] = 1.0
    col[drop] = np.array([120, 205, 240.]); h[drop] = 0.6
    low = drop & (np.hypot(u + 0.05, dv - 0.02) > 0.235); col[low] = np.array([72, 170, 224.])
    hi = drop & (((u + 0.10) / 0.045) ** 2 + ((dv - 0.05) / 0.09) ** 2 < 1); col[hi] = np.array([238, 250, 255.])
    # plate with the word, two lifting holes
    img = Image.fromarray((h * 255).astype('uint8')); ci = Image.fromarray(col.astype('uint8')); D, C = ImageDraw.Draw(img), ImageDraw.Draw(ci)
    q = lambda k: int((k * 0.96 + 1) / 2 * n)
    box = (q(-0.40), q(0.60), q(0.40), q(0.885))
    for dr, f1, f2 in ((D, 255, 60), (C, (112, 116, 120), (30, 32, 36))):
        dr.rounded_rectangle(box, 50, fill=f1); dr.rounded_rectangle((box[0] + 14, box[1] + 14, box[2] - 14, box[3] - 14), 38, fill=f2)
    F = ImageFont.truetype(FONT, 215)
    for dr, f in ((D, 255), (C, (240, 243, 246))): dr.text((n // 2, (box[1] + box[3]) // 2 - 8), 'げすい', font=F, fill=f, anchor='mm')
    for s in (-1, 1):
        for dr, f in ((D, 0), (C, (8, 8, 10))): dr.rounded_rectangle((q(s * 0.755) - 42, q(0) - 95, q(s * 0.755) + 42, q(0) + 95), 40, fill=f)
    h = np.asarray(img.filter(ImageFilter.GaussianBlur(3.5)), float) / 255; col = np.asarray(ci, float)
    g = 1 + 0.16 * noise(n, 300, 1) + 0.22 * noise(n, 24, 2) + 0.10 * (rng.random((n, n)) - 0.5)
    ao = 0.62 + 0.38 * np.clip(h * 1.5, 0, 1)
    col = shade(col * g[..., None], h, 5.5) * ao[..., None]
    rust = np.clip(noise(n, 40, 7) * 2.4 - 0.35, 0, 1)[..., None] * (r > 0.63)[..., None] * 0.35
    col = col * (1 - rust) + np.array([112, 74, 48.]) * rust
    Image.fromarray(np.clip(col, 0, 255).astype('uint8')).resize((1024, 1024), Image.LANCZOS).save(OUT + 'T_ManholeLid.png')


def road(n=2048, half=1600.0, hole=345.0):
    y, x = np.mgrid[0:n, 0:n]; u, v = ((x + .5) / n * 2 - 1) * half, ((y + .5) / n * 2 - 1) * half
    r = np.hypot(u, v)
    base = np.ones((n, n, 3)) * np.array([86, 88, 93.])
    grain = rng.random((n, n)); stones = np.asarray(Image.fromarray((grain * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.1)), float) / 255 - 0.5
    tone = 1 + 1.5 * stones + 0.20 * noise(n, 12, 3) + 0.12 * noise(n, 60, 5)
    patch = (np.abs(u) < 640) & (np.abs(v) < 640)                                   # newer asphalt round the frame
    base[patch] *= 0.80
    seam = (np.abs(np.maximum(np.abs(u), np.abs(v)) - 640) < 6); base[seam] *= 0.55
    w = lambda m: base.__setitem__(m & (noise(n, 220, 9) + 0.5 * noise(n, 30, 10) > -0.42), np.array([226, 227, 222.]))
    w((np.abs(u + 900) < 62))                                                       # white line at the left
    w((u > -760) & (v < -1010) & (v > -1500) & (((u + 760) % 420) < 220))             # end of a zebra crossing at the top
    for k in range(3):                                                              # cracks
        t = np.linspace(0, 1, n); path = (620 + 260 * k) + 90 * noise(n, 9, 20 + k)[0] * 2
        d = np.abs(u - path[:, None]); base[(d < 2.6) & (np.abs(v - 500 + 500 * k) < 420)] *= 0.55
    col = base * tone[..., None]
    h = np.zeros((n, n)); f = (r > hole + 4) & (r < hole + 78); h[f] = 1                # iron frame
    col[f] = np.array([112, 116, 121.]) * (1 + 0.25 * noise(n, 200, 11))[f][:, None]
    tick = f & (r > hole + 24) & (r < hole + 62) & (((np.arctan2(v, u) / (2 * np.pi) * 40) % 1) < 0.5); col[tick] *= 0.66; h[tick] = 0.6
    ring = (r >= hole + 78) & (r < hole + 92); col[ring] *= 0.35
    sh = np.clip(1 - (r - hole - 92) / 90, 0, 1) * (r > hole + 92); col *= (1 - 0.30 * sh)[..., None]
    h = np.asarray(Image.fromarray((h * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    col = shade(col, h, 2.6); col[r < hole + 4] = 14
    Image.fromarray(np.clip(col, 0, 255).astype('uint8')).save(OUT + 'T_ManholeRoad.png')


lid(); road()
