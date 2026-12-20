"""Cut the baked-in background out of a speech-bubble PNG (host Python: numpy + scipy + Pillow).

AI image tools draw "transparent" as a grey checkerboard inside RGB (no alpha), sometimes plain black. The bubble
has a thick saturated outline (blue / orange), so that outline is used as a wall: everything connected to the image
border without crossing a saturated pixel is background (this also swallows the slightly tinted noise the generator
leaves next to the outline). The white fill and the text are enclosed by the outline and never reached. The pixels
just outside the wall get a soft alpha from their saturation (anti-aliasing of the outline).

    python key_checker_bubble.py in.png out.png
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

WALL_CHROMA = 90.0


def key(src, dst):
    rgb = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    chroma = mx - mn
    wall = chroma > WALL_CHROMA
    lab, _ = ndimage.label(~wall)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])
    alpha = np.where(bg, 0.0, 255.0)
    # anti-aliased outline edge: background pixels touching the wall keep part of their saturation as alpha
    near = ndimage.binary_dilation(wall, iterations=2) & bg
    alpha[near] = np.clip((chroma[near] - 25.0) / (WALL_CHROMA - 25.0), 0.0, 1.0) * 255.0
    out = np.dstack([rgb, alpha]).astype(np.uint8)
    out[alpha == 0, :3] = 0                                   # no stray colour under transparent pixels
    Image.fromarray(out, "RGBA").save(dst)
    print(dst, "transparent %.1f%%" % (100.0 * (alpha == 0).mean()))


if __name__ == "__main__":
    key(sys.argv[1], sys.argv[2])
