"""How visible the defects are outside the magnifier (opacity 0.2) and inside (1.0): RMS of the change on screen, 0..255.
    python -B Tools/BridgeInspection/next_contrast.py"""
import json

import numpy as np
from PIL import Image

import next_cands as C
import next_tint as T

TX = {0: "T_Defect_RebarExposure.png", 1: "T_Defect_Spalling.png", 3: "T_Defect_Efflorescence.png"}
RUST = {0: "T_Defect_Corrosion.png", 1: "T_Defect_Corrosion_Green2.png", 2: "T_Defect_Corrosion_Cream.png"}
tex = {}


def load(n, s):
    if (n, s) not in tex:
        a = np.asarray(Image.open(T.ART + "/" + n).convert("RGBA").resize((s, s), Image.LANCZOS)).astype(float)
        tex[n, s] = T.lin(a[..., :3]), a[..., 3:] / 255
    return tex[n, s]


def rms(pic, x, y, s, name, tint, boost, gain, fade):
    s = int(s)
    x0, y0 = max(0, min(1920 - s, int(x - s / 2))), int(y - s / 2)
    bg = T.lin(pic[y0:y0 + s, x0:x0 + s])
    c, a = load(name, s)
    lit = lambda v: v * gain / (1 + (gain - 1) * v)  # noqa: E731
    c = np.clip(c * np.array(tint) * boost, 0, 8)
    if gain > 1:
        bg, c = lit(bg), lit(c)
    d = T.srgb(bg * (1 - a * fade) + c * a * fade) - T.srgb(bg)
    return float(np.sqrt((d ** 2).mean()))


DAYP = {"steel": [(600, 370, 100), (760, 410, 100), (1160, 390, 100)], "conc": [(120, 385, 100), (460, 380, 100), (1560, 400, 100), (440, 650, 100), (1410, 650, 100)]}


def table(boost, gain=3.0):
    tj = json.load(open(T.ROOT + "/Saved/BridgeInspection/Next/tints.json"))
    out = {}
    for art in (0, 1, 2):
        for t in range(4):
            k = "steel" if t == 2 else "conc"
            P = DAYP[k] if art == 0 else C.CANDS[art][k]
            Q = [(1, 1, 1)] * len(P) if art == 0 else tj[str(art)][k]
            pic = T.day if art == 0 else T.pics[art]
            n = RUST[art] if t == 2 else TX[t]
            o = [rms(pic, *p, n, q, boost[art], 1, .2) for p, q in zip(P, Q)]
            i = [rms(pic, *p, n, q, 1, gain if art == 2 else 1, 1.0) for p, q in zip(P, Q)]
            out[art, t] = "out %.1f (min %.1f)  in %.0f (min %.0f)" % (np.mean(o), min(o), np.mean(i), min(i))
    return out


if __name__ == "__main__":
    for b in ((1, 1, 1), (1, 1.3, 1.7)):
        print("boost", b)
        for (a, t), v in table(b).items():
            print("  ", ("day", "evening", "night")[a], ("rebar", "spall", "rust", "efflo")[t], v)
