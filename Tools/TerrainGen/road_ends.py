"""Find carriageway dead ends (2026-09-25). Host python.

Input road_ends_dump.json (road_ends_dump.py), ground_all.json (ground_dump.py). Output road_ends.json + a list.
  road / dirt pieces : an end is open when a probe PROBE past it lands in no other carriageway piece
  street tiles       : a tile with exactly one connected side is the end of a street (open on the far side);
                       a tile with no connected side is a lone tile
Hidden pieces (paved roads that appear when built) count as carriageway too.

    python road_ends.py
"""
import json
import math
import os

import town_fill as T

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = 200.0
GROW = 60.0


def inside(p, x, y, grow=GROW):
    cx, cy, yaw, hx, hy = p[2], p[3], p[4], p[5], p[6]
    r = math.radians(yaw)
    dx, dy = x - cx, y - cy
    u = dx * math.cos(r) + dy * math.sin(r)
    v = -dx * math.sin(r) + dy * math.cos(r)
    return abs(u) <= hx + grow and abs(v) <= hy + grow


def axis(p, local_x):
    r = math.radians(p[4])
    return (math.cos(r), math.sin(r)) if local_x else (-math.sin(r), math.cos(r))


def main():
    P = json.load(open(os.path.join(HERE, "road_ends_dump.json")))
    g = json.load(open(os.path.join(HERE, "ground_all.json")))
    gz = T.ground_sampler(g)

    def hit(x, y, me):
        return [q[0] for q in P if q is not me and inside(q, x, y)]

    ends = []
    for p in P:
        kind = p[1]
        if kind == "patch":
            continue
        sides = []
        if kind == "street":
            for lx, sgn in ((True, 1), (True, -1), (False, 1), (False, -1)):
                ax = axis(p, lx)
                h = p[5] if lx else p[6]
                sides.append((sgn * ax[0], sgn * ax[1], h))
        else:
            lx = kind == "dirt"                      # Plane: length along local X; road_009: along local Y
            ax = axis(p, lx)
            h = p[5] if lx else p[6]
            sides = [(ax[0], ax[1], h), (-ax[0], -ax[1], h)]
        conn = []
        for (dx, dy, h) in sides:
            x, y = p[2] + dx * (h + PROBE), p[3] + dy * (h + PROBE)
            conn.append(bool(hit(x, y, p)))
        opens = []
        if kind == "street":
            if sum(conn) == 1:
                k = conn.index(True)
                opens = [k ^ 1]
            elif sum(conn) == 0:
                opens = [0, 1, 2, 3]
        else:
            opens = [i for i, c in enumerate(conn) if not c]
        for i in opens:
            dx, dy, h = sides[i]
            ex, ey = p[2] + dx * h, p[3] + dy * h
            ahead = [gz(ex + dx * s, ey + dy * s) for s in (500, 1500, 3000)]
            ends.append({"label": p[0], "kind": kind, "hidden": p[8], "x": round(ex), "y": round(ey),
                         "dir": [round(dx, 3), round(dy, 3)], "lone": kind == "street" and len(opens) == 4,
                         "ahead": [None if z is None else round(z) for z in ahead], "ztop": round(p[7])})
    # nearest other open end
    for e in ends:
        best = None
        for f in ends:
            if f is e or f["label"] == e["label"]:
                continue
            d = math.hypot(f["x"] - e["x"], f["y"] - e["y"])
            if best is None or d < best[0]:
                best = (d, f["label"])
        e["near"] = [round(best[0]), best[1]] if best else None
    json.dump(ends, open(os.path.join(HERE, "road_ends.json"), "w"), indent=0)
    for e in sorted(ends, key=lambda e: (e["x"] < 3000, e["x"])):
        print("%-34s %-6s %s (%6d,%6d) dir(%5.2f,%5.2f) ahead %s near %s" % (
            e["label"], e["kind"], "H" if e["hidden"] else " ", e["x"], e["y"], e["dir"][0], e["dir"][1],
            e["ahead"], e["near"]))
    print(len(ends), "open ends")


if __name__ == "__main__":
    main()
