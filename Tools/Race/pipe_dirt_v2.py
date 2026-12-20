"""Pipe-cleaner dirt layout v2 (2026-09-27, morning request 10a). Host python (PIL): writes
Saved/race_course/pipe_dirt_v2.json (per-type section/cell assignment + one sample layout) and pipe_dirt_v2.png.

    python Tools/Race/pipe_dirt_v2.py
Sections (same table as BP_GS_PipeCleaner.SecX0..SecRows): 6 equal main sections x 700..12500, y -950..950 (4 x 2 cells),
3 branches x bx-600..bx+600, y 1750..4450 (-Y for x 6300), 2 x 12 cells. Per main section: Root 1, Grease 3, Sediment 3,
Debris 1 (17 pts); per branch: Root 3, Grease 9, Sediment 8, Debris 3 (50 pts). One dirt per cell; at runtime the game
rotates the cell order by a random shift per section and picks a random point in the cell (margin 80) at least
AvoidRadius 600 from every robot (20 random tries, then the 4 cell corners; best kept). This script draws one such sample (seeded) for the level / figure.
"""
import json
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
W = 11800 / 6.0
SECS = [(700 + k * W, 700 + (k + 1) * W, -950, 950, 4, 2) for k in range(6)] + \
       [(2550, 3750, 1750, 4450, 2, 12), (5700, 6900, -4450, -1750, 2, 12), (8850, 10050, 1750, 4450, 2, 12)]
PTS = {"Root": 6, "Grease": 2, "Sediment": 1, "Debris": 2}
MAIN = ["Root", "Grease", "Sediment", "Grease", "Sediment", "Debris", "Grease", "Sediment"]        # 8 cells
BRANCH = ["Grease", "Sediment", "Root", "Grease", "Sediment", "Debris", "Grease", "Sediment", "Grease", "Root", "Sediment",
          "Grease", "Debris", "Sediment", "Grease", "Sediment", "Root", "Grease", "Debris", "Sediment", "Grease", "Grease", "Sediment"]  # 23
ROBOTS = [(1200, -600), (11400, -600), (1200, 600), (11400, 600)]
MARGIN, AVOID = 80.0, 600.0
BRANCH_MOUTH = [(3150, 1250), (6300, -1250), (9450, 1250)]      # where each branch meets the main pipe wall


def cell_rect(s, cell):
    x0, x1, y0, y1, cols, rows = SECS[s]
    cx, cy = cell % cols, cell // cols
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    return x0 + cx * cw + MARGIN, x0 + (cx + 1) * cw - MARGIN, y0 + cy * ch + MARGIN, y0 + (cy + 1) * ch - MARGIN


def sample(rng):
    items = []
    for s in range(9):
        types = MAIN if s < 6 else BRANCH
        cols, rows = SECS[s][4], SECS[s][5]
        shift = rng.randrange(cols * rows)
        for c, t in enumerate(types):
            xa, xb, ya, yb = cell_rect(s, (c + shift) % (cols * rows))
            best, bd = None, -1
            for k in range(24):
                p = (rng.uniform(xa, xb), rng.uniform(ya, yb)) if k < 20 else ((xb if k % 2 else xa), (yb if (k // 2) % 2 else ya))
                d = min(math.hypot(p[0] - rx, p[1] - ry) for rx, ry in ROBOTS)
                if d > bd:
                    best, bd = p, d
                if bd >= AVOID:
                    break
            items.append(dict(type=t, sec=s, cell=c, x=round(best[0]), y=round(best[1]), yaw=round(rng.uniform(0, 360)), robot_dist=round(bd)))
    return items


def draw(items):
    from PIL import Image, ImageDraw
    s = 0.07
    Wd, H = int(13200 * s), int(10000 * s)
    img = Image.new("RGB", (Wd, H + 40), (250, 250, 247)); dr = ImageDraw.Draw(img)
    P = lambda x, y: ((x + 300) * s, H / 2 - y * s)
    dr.rectangle([P(600, 1200), P(12600, -1200)], fill=(215, 215, 208), outline=(90, 90, 90))
    for bx, side in ((3150, 1), (6300, -1), (9450, 1)):
        y0, y1 = 1250 * side, 4550 * side
        dr.rectangle([P(bx - 800, max(y0, y1)), P(bx + 800, min(y0, y1))], fill=(215, 215, 208), outline=(90, 90, 90))
    for x0, x1, y0, y1, cols, rows in SECS:
        dr.rectangle([P(x0, y1), P(x1, y0)], outline=(150, 120, 200))
    col = {"Sediment": (160, 120, 60), "Grease": (40, 40, 40), "Debris": (60, 90, 220), "Root": (30, 160, 40)}
    for it in items:
        x, y = P(it["x"], it["y"]); r = 3 + PTS[it["type"]]
        dr.ellipse([x - r, y - r, x + r, y + r], fill=col[it["type"]])
    pc = [(220, 40, 40), (40, 90, 220), (230, 190, 0), (40, 170, 60)]
    for i, (rx, ry) in enumerate([ROBOTS[0], ROBOTS[1], ROBOTS[2], ROBOTS[3]]):
        x, y = P(rx, ry); dr.rectangle([x - 6, y - 6, x + 6, y + 6], outline=pc[i], width=3)
        dr.text((x + 8, y - 6), "%dP" % (i + 1), fill=pc[i])
    dr.text((6, H + 6), "pipe dirt v2 sample: brown=sediment(1) black=grease(2) blue=debris(2) green=root(6); purple = sections; squares = robot starts", fill=(0, 0, 0))
    dr.text((6, H + 22), "main 6 x 17 pts, branches 3 x 50 pts; 117 dirt / 252 pts; one dirt per cell, random point per game", fill=(0, 0, 0))
    img.save(os.path.join(OUT, "pipe_dirt_v2.png"))


def main():
    items = sample(random.Random(20260927))
    from collections import Counter
    per = Counter(); cnt = Counter(it["type"] for it in items)
    for it in items:
        per[it["sec"]] += PTS[it["type"]]
    print("items", len(items), "points", sum(PTS[i["type"]] for i in items), dict(cnt))
    print("points per section", dict(per))
    print("west half (x<6600) main", sum(PTS[i["type"]] for i in items if i["sec"] < 3), "east", sum(PTS[i["type"]] for i in items if 3 <= i["sec"] < 6))
    print("min robot distance", min(i["robot_dist"] for i in items))
    for i, (rx, ry) in enumerate(ROBOTS):
        d = [(round(math.hypot(rx - mx, ry - my)), bx) for bx, (mx, my) in zip((3150, 6300, 9450), BRANCH_MOUTH)]
        print("robot %d start (%d,%d) nearest branch mouth" % (i, rx, ry), min(d))
    json.dump(dict(items=items), open(os.path.join(OUT, "pipe_dirt_v2.json"), "w"), indent=1)
    draw(items)


if __name__ == "__main__":
    main()
