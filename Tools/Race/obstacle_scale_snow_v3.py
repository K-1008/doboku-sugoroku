"""Snow obstacle scale v3 (2026-09-27, request 16). Host python.

    python Tools/Race/obstacle_scale_snow_v3.py     # prints the plan, writes Saved/race_course/obstacle_scale_snow_v3.json
Starts from the current layout (obstacle_scale_v2.json, k 1.12). Target k = 2.0 of the ORIGINAL size
(obstacles_0927.json). Obstacles may move sideways only (along-road position and yaw are kept), and each row keeps
its left-to-right order:
  1. an obstacle whose gap to a wall would be < 804 is made flush with that wall (gap 0);
  2. two neighbours whose gap is between 0 and 804 are pushed apart, each by half the shortfall (a flush obstacle
     stays on its wall and the other one takes the whole move);
  3. every gap in every row must then be 0 or >= 804. If not, k is lowered in 0.01 steps.
Rows = obstacles whose along-road extents overlap at that k (same rule as v2).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obstacle_scale_v2 as V  # noqa: E402

CRS = "Snow"
C = V.C[CRS]


def plan_at(obs, k):
    obs = [dict(o) for o in obs]
    for _ in range(4):
        for g in V.rows(obs, k):
            items = sorted(((V.box(o, k), o) for o in g["b_obs"]), key=lambda t: t[0][1])
            # 1. walls
            for b, o in items:
                off = b[1] - o["y"]
                lo, hi = b[1] - C - b[3] / 2, b[1] - C + b[3] / 2
                if lo + V.HALF < V.NEED:
                    o["y"] = C - V.HALF + b[3] / 2 - off
                    o["flush"] = -1
                elif V.HALF - hi < V.NEED:
                    o["y"] = C + V.HALF - b[3] / 2 - off
                    o["flush"] = +1
            # 2. neighbours
            items = sorted(((V.box(o, k), o) for o in g["b_obs"]), key=lambda t: t[0][1])
            for (b1, o1), (b2, o2) in zip(items, items[1:]):
                gap = (b2[1] - b2[3] / 2) - (b1[1] + b1[3] / 2)
                if 0.5 < gap < V.NEED or gap < -0.5:
                    need = V.NEED + 2 - gap
                    if o1.get("flush") == -1:
                        o2["y"] += need
                    elif o2.get("flush") == +1:
                        o1["y"] -= need
                    else:
                        o1["y"] -= need / 2
                        o2["y"] += need / 2
    return obs


def rows_ok(obs, k):
    for g in V.rows(obs, k):
        for x in V.gaps(g["b"], CRS):
            if 0.5 < x < V.NEED or x < -0.5:
                return False
    return True


def _rows(obs, k):
    items = sorted(((V.box(o, k), o) for o in obs), key=lambda t: t[0][0])
    groups = []
    for b, o in items:
        lo, hi = b[0] - b[2] / 2, b[0] + b[2] / 2
        if groups and lo <= groups[-1]["hi"]:
            groups[-1]["b"].append(b)
            groups[-1]["b_obs"].append(o)
            groups[-1]["hi"] = max(groups[-1]["hi"], hi)
        else:
            groups.append(dict(lo=lo, hi=hi, b=[b], b_obs=[o]))
    return groups


V.rows = _rows


def main():
    d = json.load(open(os.path.join(V.OUT, "obstacles_0927.json")))
    cur = {a["label"]: a["y"] for a in json.load(open(os.path.join(V.OUT, "obstacle_scale_v2.json")))[CRS]["actors"]}
    obs = [dict(o, y=cur[o["label"]]) for o in d if "RaceObstacle" in o["cls"] and abs(o["loc"][1] - C) < 3000]
    k = 2.0
    while k > 1.0:
        lay = plan_at(obs, k)
        if rows_ok(lay, k):
            break
        k = round(k - 0.01, 2)
    print(CRS, "k", k)
    for g in V.rows(lay, k):
        print("   row x %d..%d gaps %s" % (g["lo"], g["hi"], V.gaps(g["b"], CRS)))
    out = []
    for o in lay:
        dy = o["y"] - cur[o["label"]]
        out.append(dict(label=o["label"], y=o["y"], dy=dy, scale=[v * k for v in o["scale"]]))
        print("   %s  y %.1f -> %.1f  (dy %+.1f, lateral %.1f)" % (o["label"], cur[o["label"]], o["y"], dy, o["y"] - C))
    json.dump(dict(k=k, actors=out), open(os.path.join(V.OUT, "obstacle_scale_snow_v3.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
