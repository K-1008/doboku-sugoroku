# Pocket parks on the big empty paved areas (2026-09-26, map sweep: the town fill made wide bare squares by the coast,
# around the goal and on the river banks). Host python:  python plan_plazas.py  -> plazas_plan.json + plazas_preview.png
#
# A spot must be in town (within TOWN_R of a building / road), on flat dry ground (z > -30, max-min < 120 over the lawn), at least CLEAR from
# every placed thing (roads, walks, buildings, props, trees: obstacle_dump.json) and CELL_CLEAR from every board cell.
# Spots are picked greedily from the emptiest outwards, at least SPACING apart. Trees are left out where the park lies
# south of a cell within the game camera's view (the camera looks north from the south: tall props there hide the board).
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAR = 1900.0          # lawn half-size 1300 + margin
CELL_CLEAR = 3500.0
SPACING = 5500.0
LAWN = 2600.0
MAX_PARKS = 40
TOWN_R = 6000.0


def main():
    obs = json.load(open(os.path.join(HERE, "obstacle_dump.json")))
    m = json.load(open(os.path.join(HERE, "town_fill_plan_all_mask.json")))
    g = json.load(open(os.path.join(HERE, "ground_all.json")))
    cells = json.load(open(os.path.join(HERE, "cells_now.json")))
    x0, y0, res, w, h, mm = m["x0"], m["y0"], m["res"], m["w"], m["h"], m["m"]

    def ground(x, y):
        i = int(round((x - g["x0"]) / g["step"])); j = int(round((y - g["y0"]) / g["step"]))
        if 0 <= i < g["w"] and 0 <= j < g["h"]:
            return g["z"][j * g["w"] + i]
        return None

    # obstacle raster (every box, flat or not), grown by nothing: distance transform gives the clearance
    occ = bytearray(w * h)
    for lab, cx, cy, yaw, hx, hy, zt in obs:
        if hx * hy > 4e8:
            continue
        r = math.radians(yaw); c, s = math.cos(r), math.sin(r)
        R = math.hypot(hx, hy)
        for j in range(max(0, int((cy - R - y0) / res)), min(h, int((cy + R - y0) / res) + 2)):
            for i in range(max(0, int((cx - R - x0) / res)), min(w, int((cx + R - x0) / res) + 2)):
                px = x0 + i * res - cx; py = y0 + j * res - cy
                if abs(px * c + py * s) <= hx and abs(-px * s + py * c) <= hy:
                    occ[j * w + i] = 1
    INF = 10 ** 9
    d = [0 if occ[k] else INF for k in range(w * h)]
    # "in town": within TOWN_R of a building / house / road piece
    town = [(cx, cy) for lab, cx, cy, yaw, hx, hy, zt in obs if lab.startswith(("Town_Bld", "Town_House", "Town_Street", "Town_Road", "HouseLot", "Lot_Base", "Center_", "Town_Mid"))]
    for j in range(h):
        for i in range(w):
            k = j * w + i
            if i > 0: d[k] = min(d[k], d[k - 1] + 1)
            if j > 0: d[k] = min(d[k], d[k - w] + 1)
            if i > 0 and j > 0: d[k] = min(d[k], d[k - w - 1] + 1.4142)
            if i < w - 1 and j > 0: d[k] = min(d[k], d[k - w + 1] + 1.4142)
    for j in range(h - 1, -1, -1):
        for i in range(w - 1, -1, -1):
            k = j * w + i
            if i < w - 1: d[k] = min(d[k], d[k + 1] + 1)
            if j < h - 1: d[k] = min(d[k], d[k + w] + 1)
            if i < w - 1 and j < h - 1: d[k] = min(d[k], d[k + w + 1] + 1.4142)
            if i > 0 and j < h - 1: d[k] = min(d[k], d[k + w - 1] + 1.4142)
    cand = []
    for j in range(0, h, 2):
        for i in range(0, w, 2):
            k = j * w + i
            if d[k] * res < CLEAR:
                continue
            x, y = x0 + i * res, y0 + j * res
            if min(math.hypot(x - cx, y - cy) for cx, cy in town) > TOWN_R:
                continue
            if min(math.hypot(x - cx, y - cy) for cx, cy in cells) < CELL_CLEAR:
                continue
            zs = [ground(x + ox, y + oy) for ox in (-1300, 0, 1300) for oy in (-1300, 0, 1300)]
            if any(z is None or z < -30 for z in zs) or max(zs) - min(zs) > 120:
                continue
            cand.append((d[k], x, y, max(zs)))
    cand.sort(reverse=True)
    picked = []
    for dd, x, y, z in cand:
        if all(math.hypot(x - a["x"], y - a["y"]) >= SPACING for a in picked):
            # trees only when no cell is north of it within the camera's view corridor
            south_of_cell = any(0 < cy - y < 11000 and abs(cx - x) < 4000 for cx, cy in cells)
            picked.append(dict(x=round(x), y=round(y), z=round(z, 1), clear=round(dd * res), trees=not south_of_cell))
            if len(picked) >= MAX_PARKS:
                break
    json.dump(picked, open(os.path.join(HERE, "plazas_plan.json"), "w"), indent=1)
    try:
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (w, h), (20, 40, 20)); px = img.load()
        for k in range(w * h):
            if mm[k] == "1":
                px[k % w, k // w] = (90, 90, 90) if occ[k] else (170, 170, 170)
        dr = ImageDraw.Draw(img)
        for p in picked:
            i, j = (p["x"] - x0) / res, (p["y"] - y0) / res
            dr.rectangle([i - 13, j - 13, i + 13, j + 13], outline=(0, 200, 0) if p["trees"] else (200, 200, 0), width=3)
        img.transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(HERE, "plazas_preview.png"))
    except Exception as e:
        print("preview", e)
    print(len(picked), "parks;", sum(p["trees"] for p in picked), "with trees")


if __name__ == "__main__":
    main()
