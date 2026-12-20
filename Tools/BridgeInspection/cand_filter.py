"""Spec add-4 section 2 (2026-09-28): keep only candidates whose defect square lies on the right material of the
2D bridge picture (host python, PIL).

    python Tools/BridgeInspection/cand_filter.py [check|image]
Input  : Saved/BridgeInspection/cands_before_add4.json  (build_level.candidates(), written from the editor)
Output : Saved/BridgeInspection/cands_after_add4.json, Saved/BridgeInspection_Candidates.png (image)

Screen (design 1920x1080) -> picture texel. The picture board (BP_BI_BridgeLook.RefBoard: /Engine/BasicShapes/Plane at
X 0 / Z 772, scale 64.33 x 28.04 -> 6433 x 2804 cm) is seen by the ortho camera (S cm/px, centre Z CAM_Z):
    screen x = 960 + X / S,  screen y = 540 + (CAM_Z - Z) / S
    texel u = (X + 3216.5) / 6433 * 1900,  v = (2174 - Z) / 2804 * 828
Pixel classes (spec): alpha < 128 = sky, B - R > 12 = steel, else concrete.
Square per candidate: concrete 110 px (efflorescence size), steel girder 100 px, bearings 58 px.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAVED = os.path.join(ROOT, "Saved")
SRC = os.path.join(ROOT, "SourceArt", "BridgeInspection")
S = 3.45 / 1.3
CAM_Z = 634.5
BOARD = dict(x=0.0, z=772.0, w=6433.0, h=2804.0)
TEX_W, TEX_H = 1900, 828


def s2w(x, y):
    return (x - 960) * S, CAM_Z - (y - 540) * S


def w2t(X, Z):
    return (X + BOARD["w"] / 2 - BOARD["x"]) / BOARD["w"] * TEX_W, (BOARD["z"] + BOARD["h"] / 2 - Z) / BOARD["h"] * TEX_H


def board_screen_rect():
    x0 = 960 + (BOARD["x"] - BOARD["w"] / 2) / S
    y0 = 540 + (CAM_Z - (BOARD["z"] + BOARD["h"] / 2)) / S
    return x0, y0, BOARD["w"] / S, BOARD["h"] / S


def square(c):
    if c["mat"] == 0:
        return 110.0
    return 58.0 if c["size"] < 80 else 100.0


def classify(img, c):
    """counts of sky / steel / concrete texels inside the candidate's screen square"""
    h = square(c) / 2
    X0, Z1 = s2w(c["x"] - h, c["y"] - h)
    X1, Z0 = s2w(c["x"] + h, c["y"] + h)
    u0, v0 = w2t(X0, Z1)
    u1, v1 = w2t(X1, Z0)
    px = img.load()
    n = {"sky": 0, "steel": 0, "concrete": 0}
    for v in range(int(math.floor(v0)), int(math.ceil(v1))):
        for u in range(int(math.floor(u0)), int(math.ceil(u1))):
            if not (0 <= u < TEX_W and 0 <= v < TEX_H):
                n["sky"] += 1
                continue
            r, g, b, a = px[u, v]
            if a < 128:
                n["sky"] += 1
            elif b - r > 12:
                n["steel"] += 1
            else:
                n["concrete"] += 1
    return n


def judge(c, n):
    tot = max(1, sum(n.values()))
    h = square(c) / 2
    why = []
    if c["x"] - h < 0 or c["x"] + h > 1920 or c["y"] - h < 150 or c["y"] + h > 950:
        why.append("outside")
    if n["sky"] / tot >= 0.05:
        why.append("sky %.0f%%" % (100 * n["sky"] / tot))
    own = n["concrete"] if c["mat"] == 0 else n["steel"]
    if own / tot < 0.90:
        why.append("%s %.0f%%" % ("concrete" if c["mat"] == 0 else "steel", 100 * own / tot))
    return why


def feasible(kept, trials=2000, seed=1):
    """can 15 concrete + 5 steel be chosen >= 100 px apart? random greedy like PickSet; returns successes"""
    rnd = random.Random(seed)
    conc = [c for c in kept if c["mat"] == 0]
    steel = [c for c in kept if c["mat"] == 1]
    ok = 0
    for _ in range(trials):
        chosen = []
        for pool, need in ((steel, 5), (conc, 15)):
            p = pool[:]
            rnd.shuffle(p)
            got = 0
            for c in p:
                if all(math.hypot(c["x"] - d["x"], c["y"] - d["y"]) >= 100 for d in chosen):
                    chosen.append(c)
                    got += 1
                    if got == need:
                        break
        ok += len(chosen) == 20
    return ok, trials


def run(image=True):
    cands = json.load(open(os.path.join(SAVED, "BridgeInspection", "cands_before_add4.json")))
    img = Image.open(os.path.join(SRC, "Ref_BridgeSide_Real.png")).convert("RGBA")
    kept, dropped = [], []
    for c in cands:
        n = classify(img, c)
        why = judge(c, n)
        c2 = dict(c, counts=n, why=why)
        (dropped if why else kept).append(c2)
    json.dump([{k: v for k, v in c.items() if k not in ("counts", "why")} for c in kept],
              open(os.path.join(SAVED, "BridgeInspection", "cands_after_add4.json"), "w"), indent=0)
    json.dump(dropped, open(os.path.join(SAVED, "BridgeInspection", "cands_dropped_add4.json"), "w"), indent=0, default=str)
    if image:
        bg = Image.open(os.path.join(SRC, "T_BI_Background.png")).convert("RGBA").resize((1920, 1080))
        x0, y0, w, h = board_screen_rect()
        pic = img.resize((round(w), round(h)), Image.BICUBIC)
        bg.alpha_composite(pic, (round(x0), round(y0))) if x0 >= 0 and y0 >= 0 else _paste(bg, pic, x0, y0)
        d = ImageDraw.Draw(bg)
        for c in dropped:
            q = square(c) / 2
            d.rectangle([c["x"] - q, c["y"] - q, c["x"] + q, c["y"] + q], outline=(255, 0, 0, 255), width=2)
        for c in kept:
            q = square(c) / 2
            col = (255, 140, 0, 255) if c["mat"] == 0 else (0, 220, 255, 255)
            d.rectangle([c["x"] - q, c["y"] - q, c["x"] + q, c["y"] + q], outline=col, width=2)
        d.line([(0, 150), (1920, 150)], fill=(255, 255, 255, 160), width=1)
        d.line([(0, 950), (1920, 950)], fill=(255, 255, 255, 160), width=1)
        bg.convert("RGB").save(os.path.join(SAVED, "BridgeInspection_Candidates.png"))
    return cands, kept, dropped


def _paste(bg, pic, x0, y0):
    """alpha-composite a picture whose origin may be negative"""
    ox, oy = round(x0), round(y0)
    cx, cy = max(0, -ox), max(0, -oy)
    crop = pic.crop((cx, cy, min(pic.width, cx + 1920 - max(0, ox)), min(pic.height, cy + 1080 - max(0, oy))))
    bg.alpha_composite(crop, (max(0, ox), max(0, oy)))


if __name__ == "__main__":
    from collections import Counter
    cands, kept, dropped = run(image=(sys.argv[1:] or ["image"])[0] == "image")
    cnt = lambda lst: (sum(1 for c in lst if c["mat"] == 0), sum(1 for c in lst if c["mat"] == 1))
    print("before concrete/steel", cnt(cands), "after", cnt(kept), "dropped", cnt(dropped))
    print("dropped by face:", dict(Counter(c["face"] for c in dropped)))
    print("reasons:", dict(Counter(("outside" if "outside" in c["why"] else "") + ("|sky" if any(w.startswith("sky") for w in c["why"]) else "")
                                   + ("|material" if any(w.startswith(("concrete", "steel")) for w in c["why"]) else "") for c in dropped)))
    for c in dropped:
        print("  %-14s mat %d (%6.1f,%6.1f) %s %s" % (c["face"], c["mat"], c["x"], c["y"], c["why"], c["counts"]))
    print("feasible 15+5 at 100 px:", feasible(kept))
    print("board on screen x0 %.1f y0 %.1f w %.1f h %.1f" % board_screen_rect())
