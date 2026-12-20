# Crops the 16:9 Content area (centred, scaled by the viewport height) from a PIE screenshot of any size.
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
w, h = im.size
cw = h * 16 / 9
x0 = (w - cw) / 2
im.crop((round(x0), 0, round(x0 + cw), h)).resize((1920, 1080), Image.LANCZOS).save(sys.argv[2])
