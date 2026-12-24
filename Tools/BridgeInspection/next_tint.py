"""Colours that make the defects sit in the evening / night picture (2026-12-23). Host python (numpy, PIL).
    python -B Tools/BridgeInspection/next_tint.py
Every place gets a tint = colour of the wall there / colour of the wall the defect picture was made for (linear).
Writes Saved/BridgeInspection/Next/tints.json {art: {steel|conc: [[r,g,b]...]}} and bridge_art/T_Defect_Corrosion_Green2.png
(the old paint of the green rust picture brought to the colour of the evening girder).
"""
import json
import os

import numpy as np
from PIL import Image

import next_cands as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "Saved", "ChatRoles", "bridge_art")
DAY = os.path.join(ROOT, "Saved", "ChatRoles", "確認用", "橋", "今の昼の絵.png")
PIC = {1: "T_BI_Background_EveningArch.png", 2: "T_BI_Background_NightSuspension2.png"}


LO = {1: .30, 2: .18}


def lin(a):
    a = np.asarray(a, np.float64) / 255
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055) * 255


def rgb(p):
    return np.asarray(Image.open(p).convert("RGB"))


def med(im, x, y, s):
    b = im[max(0, int(y - s / 2)):int(y + s / 2), max(0, int(x - s / 2)):int(x + s / 2)].reshape(-1, 3)
    return lin(np.median(b, 0))


def paint(name, orig):
    """median colour of the old paint in a rust picture (mask from the blue-grey original)"""
    o = np.asarray(Image.open(os.path.join(ART, orig)).convert("RGBA")).astype(float)
    m = (o[..., 2] - o[..., 0] > 5) & (o[..., 3] > 200)
    return lin(np.median(np.asarray(Image.open(os.path.join(ART, name)).convert("RGB"))[m], 0)), m


day = rgb(DAY)
conc0 = np.median([med(day, x, y, 90) for x, y in ((120, 385), (280, 400), (1560, 400), (1770, 390), (520, 690), (1410, 650))], 0)
pics = {a: rgb(os.path.join(ART, f)) for a, f in PIC.items()}
gird = {a: np.median([med(pics[a], x, y, s) for x, y, s in C.CANDS[a]["steel"]], 0) for a in PIC}
# green: scale the paint part of the picture to the girder colour
pg, _ = paint("T_Defect_Corrosion_Green.png", "T_Defect_Corrosion.png")
o = np.asarray(Image.open(os.path.join(ART, "T_Defect_Corrosion.png")).convert("RGBA")).astype(np.float64)
w = np.clip((o[..., 2] - o[..., 0] + 25.5) / 25.5, 0, 1)[..., None]
g = np.asarray(Image.open(os.path.join(ART, "T_Defect_Corrosion_Green.png")).convert("RGBA")).astype(np.float64)
g[..., :3] = srgb(lin(g[..., :3]) * (1 - w + w * gird[1] / pg))
Image.fromarray((g + .5).clip(0, 255).astype("uint8")).save(os.path.join(ART, "T_Defect_Corrosion_Green2.png"))
base = {1: paint("T_Defect_Corrosion_Green2.png", "T_Defect_Corrosion.png")[0], 2: paint("T_Defect_Corrosion_Cream.png", "T_Defect_Corrosion.png")[0]}
out = {}
for a in PIC:
    out[a] = {"steel": [(med(pics[a], x, y, s) / base[a]).clip(LO[a], 1.15).round(3).tolist() for x, y, s in C.CANDS[a]["steel"]],
              "conc": [(med(pics[a], x, y, s) / conc0).clip(LO[a], 1.15).round(3).tolist() for x, y, s in C.CANDS[a]["conc"]]}
json.dump(out, open(os.path.join(ROOT, "Saved", "BridgeInspection", "Next", "tints.json"), "w"))
print("day concrete", srgb(conc0).round(), "girders", {a: srgb(v).round() for a, v in gird.items()}, "paint", {a: srgb(v).round() for a, v in base.items()}, "green before", srgb(pg).round())
for a in out:
    for k in out[a]:
        print(a, k, out[a][k])
