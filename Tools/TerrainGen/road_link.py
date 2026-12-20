"""Plan links that close carriageway dead ends (2026-09-25). Host python.

For an open end (road_ends.json) march along its heading until another carriageway piece is hit, and report the
gap, the piece hit, the ground profile and anything in the way (buildings, lots, board cells, park props).

    python road_link.py 24 19 11 ...        (numbers from road_ends_map.png)
"""
import json
import math
import os
import sys

import road_ends as R
import town_fill as T

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = 100.0
MAX_GAP = 14000.0
HALF_W = 750.0            # half width of the carriageway to keep clear


def march(e, pieces, blocks, cells, parks, gz):
    dx, dy = e["dir"]
    hit = None
    prof, obst = [], set()
    s = 0.0
    while s < MAX_GAP:
        s += STEP
        x, y = e["x"] + dx * s, e["y"] + dy * s
        for p in pieces:
            if p[0] != e["label"] and R.inside(p, x, y, 0):
                hit = (round(s), p[0])
                break
        if hit:
            break
        if int(s) % 500 == 0:
            z = gz(x, y)
            prof.append(None if z is None else round(z))
        for ox in (-HALF_W, 0.0, HALF_W):
            px, py = x - dy * ox, y + dx * ox
            for b in blocks:
                if R.inside(["", ""] + b[1:6], px, py, 0):
                    obst.add(b[0].split(":")[0])
            for c in cells:
                if math.hypot(c[0] - px, c[1] - py) < 1400:
                    obst.add("CELL@%d,%d" % (c[0], c[1]))
            for q in parks:
                if math.hypot(q[0] - px, q[1] - py) < 500:
                    obst.add("park prop")
    return hit, prof, sorted(obst)


def main(nums):
    ends = json.load(open(os.path.join(HERE, "road_ends.json")))
    pieces = json.load(open(os.path.join(HERE, "road_ends_dump.json")))
    d = json.load(open(os.path.join(HERE, "seam_dump.json")))
    gz = T.ground_sampler(json.load(open(os.path.join(HERE, "ground_all.json"))))
    blocks = [b for b in d["block"] if not b[0].startswith(("Town_Tree", "Town_Bush"))]
    for n in nums:
        e = ends[n]
        hit, prof, obst = march(e, pieces, blocks, d["cells"], d["parks"], gz)
        print(n, e["label"], "from", (e["x"], e["y"]), "dir", e["dir"])
        print("   hit", hit, "\n   ground every 500:", prof, "\n   in the way:", obst)


if __name__ == "__main__":
    main([int(v) for v in sys.argv[1:]])
