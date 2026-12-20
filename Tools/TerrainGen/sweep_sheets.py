# Contact sheets of the map sweep: 4 tiles (2x2) per sheet, labelled with the tile id (row = south->north, col =
# east->west). Host python:  python sweep_sheets.py   -> Saved/VibeUE/Captures/sheet_NN.png
import os
from PIL import Image, ImageDraw

CAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "VibeUE", "Captures")
W, H = 960, 504

tiles = [f"{r}{c}" for r in range(10) for c in range(10)]
for s in range(0, 100, 4):
    sheet = Image.new("RGB", (W * 2, H * 2), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for k, t in enumerate(tiles[s:s + 4]):
        p = os.path.join(CAP, f"sweep_{t}.png")
        x, y = (k % 2) * W, (k // 2) * H
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y))
        d.rectangle([x, y, x + 70, y + 34], fill=(0, 0, 0))
        d.text((x + 8, y + 8), t, fill=(255, 255, 0))
    sheet.save(os.path.join(CAP, f"sheet_{s // 4:02d}.png"))
print("ok")
