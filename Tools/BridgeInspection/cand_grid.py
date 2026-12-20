"""Request 57 (2026-09-28): defect candidates on a 20 px screen grid + 100 precomputed layouts (host python, PIL).

    python Tools/BridgeInspection/cand_grid.py
Output (Saved/BridgeInspection/):
    grid_cands.json   [{x, y, mat 0 concrete / 1 steel, size (GS CandSize: 100 or 58), yf, member}]
    grid_layouts.json {"layouts": [[5 steel cand idx, then 15 concrete cand idx], ...], "tries": n, ...}
Images: Saved/BridgeInspection_Candidates.png (all candidates as dots), Saved/BridgeInspection_Layout_1..3.png

Rules (spec add-4 2(a)(b), request 57): square = concrete 110 px, steel girder 100 px, bearing 58 px (a steel point is a
bearing candidate when it lies on a bearing of the basic-shape bridge, else a girder candidate); texels of the 2D
picture inside the square: alpha < 128 sky, B - R > 12 steel, else concrete; keep if own material >= 90 %, sky < 5 %,
the whole square inside x 0..1920 and y 150..950. Layout: 5 steel + 15 concrete, every pair >= 100 px apart; two
layouts sharing 10 or more candidates count as the same one.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cand_filter as F  # noqa: E402  (screen <-> texel mapping, same board / camera numbers)

OUT = os.path.join(F.SAVED, "BridgeInspection")
STEP = 20
GAP = 100.0
N_STEEL, N_CONC, N_LAYOUTS, SAME = 5, 15, 100, 10
MAX_TRIES = 2_000_000
YF = 390.0            # defect plane Y (in front of the picture board at Y 240); GS adds 5
# bearings of the basic-shape bridge (X range, Z range, cm), from build_level.candidate_faces / face_sizes
BEARINGS = [((2380, 2660), (700, 880)), ((1200, 1480), (700, 880)), ((870, 1120), (700, 760))]


def px(X, Z):
    return 960 + X / F.S, 540 + (F.CAM_Z - Z) / F.S


def bearing_rects(margin=20):
    out = []
    for (x0, x1), (z0, z1) in BEARINGS:
        for s in (-1, 1):
            a, b = sorted((x0 * s, x1 * s))
            ax, ay = px(a, z1)
            bx, by = px(b, z0)
            out.append((ax - margin, ay - margin, bx + margin, by + margin))
    return out


def integral(img):
    """three summed-area tables (sky, steel, concrete) over the texture, (W+1) x (H+1)"""
    W, H = img.size
    p = img.load()
    tabs = {k: [[0] * (W + 1) for _ in range(H + 1)] for k in ("sky", "steel", "concrete")}
    for v in range(H):
        rs = {"sky": 0, "steel": 0, "concrete": 0}
        rows = {k: tabs[k][v + 1] for k in tabs}
        prev = {k: tabs[k][v] for k in tabs}
        for u in range(W):
            r, g, b, a = p[u, v]
            k = "sky" if a < 128 else ("steel" if b - r > 12 else "concrete")
            rs[k] += 1
            for kk in tabs:
                rows[kk][u + 1] = prev[kk][u + 1] + rs[kk]
    return tabs


def count(tabs, x, y, side):
    """texel counts inside the screen square centred (x, y); texels outside the picture count as sky"""
    h = side / 2
    X0, Z1 = F.s2w(x - h, y - h)
    X1, Z0 = F.s2w(x + h, y + h)
    u0, v0 = F.w2t(X0, Z1)
    u1, v1 = F.w2t(X1, Z0)
    u0, v0, u1, v1 = int(math.floor(u0)), int(math.floor(v0)), int(math.ceil(u1)), int(math.ceil(v1))
    total = (u1 - u0) * (v1 - v0)
    cu0, cv0, cu1, cv1 = max(0, u0), max(0, v0), min(F.TEX_W, u1), min(F.TEX_H, v1)
    n = {}
    for k, t in tabs.items():
        n[k] = t[cv1][cu1] - t[cv0][cu1] - t[cv1][cu0] + t[cv0][cu0] if cu1 > cu0 and cv1 > cv0 else 0
    n["sky"] += total - sum(n.values())
    return n, total


def ok(x, y, side, n, total, own):
    h = side / 2
    if x - h < 0 or x + h > 1920 or y - h < 150 or y + h > 950:
        return False
    return n["sky"] / total < 0.05 and n[own] / total >= 0.90


def candidates(tabs):
    brs = bearing_rects()
    out = []
    for y in range(150, 951, STEP):
        for x in range(0, 1921, STEP):
            n, t = count(tabs, x, y, 110)
            if ok(x, y, 110, n, t, "concrete"):
                out.append(dict(x=float(x), y=float(y), mat=0, size=100.0, side=110, yf=YF, member="concrete"))
                continue
            on_bearing = any(a <= x <= c and b <= y <= d for a, b, c, d in brs)
            side = 58 if on_bearing else 100
            n, t = count(tabs, x, y, side)
            if ok(x, y, side, n, t, "steel"):
                out.append(dict(x=float(x), y=float(y), mat=1, size=float(side), side=side, yf=YF,
                                member="bearing" if on_bearing else "girder"))
    return out


def far(c, chosen):
    return all(math.hypot(c["x"] - d["x"], c["y"] - d["y"]) >= GAP for d in chosen)


def layouts(cands, seed=57):
    rnd = random.Random(seed)
    steel = [i for i, c in enumerate(cands) if c["mat"] == 1]
    conc = [i for i, c in enumerate(cands) if c["mat"] == 0]
    found, tries, fails = [], 0, 0
    while len(found) < N_LAYOUTS and tries < MAX_TRIES:
        tries += 1
        chosen = []
        for pool, need in ((steel, N_STEEL), (conc, N_CONC)):
            p = pool[:]
            rnd.shuffle(p)
            got = 0
            for i in p:
                if far(cands[i], [cands[j] for j in chosen]):
                    chosen.append(i)
                    got += 1
                    if got == need:
                        break
        if len(chosen) != N_STEEL + N_CONC:
            fails += 1
            continue
        s = set(chosen)
        if any(len(s & set(L)) >= SAME for L in found):
            continue
        found.append(chosen)
    return found, tries, fails


def base_image():
    img = Image.open(os.path.join(F.SRC, "Ref_BridgeSide_Real.png")).convert("RGBA")
    bg = Image.open(os.path.join(F.SRC, "T_BI_Background.png")).convert("RGBA").resize((1920, 1080))
    x0, y0, w, h = F.board_screen_rect()
    F._paste(bg, img.resize((round(w), round(h)), Image.BICUBIC), x0, y0)
    return bg


COL = {0: (255, 140, 0, 255), 1: (0, 220, 255, 255)}


def draw_cands(cands, path):
    im = base_image()
    d = ImageDraw.Draw(im)
    for c in cands:
        r = 3 if c["member"] != "bearing" else 2
        d.ellipse([c["x"] - r, c["y"] - r, c["x"] + r, c["y"] + r], fill=COL[c["mat"]])
    im.convert("RGB").save(path)


def draw_layout(cands, L, path):
    im = base_image()
    d = ImageDraw.Draw(im)
    for i in L:
        c = cands[i]
        q = c["side"] / 2
        d.rectangle([c["x"] - q, c["y"] - q, c["x"] + q, c["y"] + q], outline=COL[c["mat"]], width=3)
    im.convert("RGB").save(path)


def main():
    img = Image.open(os.path.join(F.SRC, "Ref_BridgeSide_Real.png")).convert("RGBA")
    tabs = integral(img)
    cands = candidates(tabs)
    nc = sum(1 for c in cands if c["mat"] == 0)
    ns = len(cands) - nc
    print("candidates concrete %d steel %d (girder %d, bearing %d)" % (
        nc, ns, sum(1 for c in cands if c["member"] == "girder"), sum(1 for c in cands if c["member"] == "bearing")))
    found, tries, fails = layouts(cands)
    used = set(i for L in found for i in L)
    print("layouts found %d in %d tries (%d tries could not place 20)" % (len(found), tries, fails))
    unused = [c for i, c in enumerate(cands) if i not in used]
    print("candidates used by at least one layout: %d / %d" % (len(used), len(cands)))
    json.dump(cands, open(os.path.join(OUT, "grid_cands.json"), "w"), indent=0)
    json.dump({"layouts": found, "tries": tries, "fails": fails, "unused": [i for i in range(len(cands)) if i not in used]},
              open(os.path.join(OUT, "grid_layouts.json"), "w"))
    draw_cands(cands, os.path.join(F.SAVED, "BridgeInspection_Candidates.png"))
    for k in range(min(3, len(found))):
        draw_layout(cands, found[k], os.path.join(F.SAVED, "BridgeInspection_Layout_%d.png" % (k + 1)))
    return cands, found, unused


if __name__ == "__main__":
    main()
