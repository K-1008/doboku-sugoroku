"""Straight-course obstacle scale v2 (2026-09-27, morning answer 18). Host python.

    python Tools/Race/obstacle_scale_v2.py        # prints the plan, writes Saved/race_course/obstacle_scale_v2.json
Obstacles whose wall gap was < 804 at the original size are made flush with that wall (gap 0) at every scale.
Then the largest uniform scale k <= 2 (vs the ORIGINAL size in obstacles_0927.json) is found such that every free
gap across the road in each row (rows = obstacles overlapping along the road, merged) is either 0 (closed) or
>= 2 x the widest machine (804). The collision box's relative location is included.
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
HALF = 2400.0
NEED = 804.0
C = {"Asphalt": 0.0, "Snow": 7000.0}


def box(o, k):
    """(centre x, centre lateral y, extent along, extent across) at extra scale k and lateral override"""
    name, e, rs, rl = o["boxes"][0]
    s = [v * k for v in o["scale"]]
    c, sn = math.cos(math.radians(o["yaw"])), math.sin(math.radians(o["yaw"]))
    lx, ly = 2 * e[0] * rs[0] * s[0], 2 * e[1] * rs[1] * s[1]
    ox, oy = rl[0] * s[0], rl[1] * s[1]
    cx = o["loc"][0] + c * ox - sn * oy
    cy = o.get("y", o["loc"][1]) + sn * ox + c * oy
    return cx, cy, abs(lx * c) + abs(ly * sn), abs(lx * sn) + abs(ly * c)


def layout(obs, crs, k, flush):
    out = []
    for o in obs:
        o = dict(o)
        o.pop("y", None)
        side = flush.get(o["label"])
        if side:
            cx, cy, a, w = box(o, k)
            off = cy - o["loc"][1]                       # box centre offset from the actor
            target = C[crs] + side * (HALF - w / 2)
            o["y"] = target - off
        out.append(o)
    return out


def rows(obs, k):
    items = sorted(((box(o, k), o) for o in obs), key=lambda t: t[0][0])
    groups = []
    for b, o in items:
        lo, hi = b[0] - b[2] / 2, b[0] + b[2] / 2
        if groups and lo <= groups[-1]["hi"]:
            groups[-1]["b"].append(b)
            groups[-1]["hi"] = max(groups[-1]["hi"], hi)
        else:
            groups.append(dict(lo=lo, hi=hi, b=[b]))
    return groups


def gaps(bs, crs):
    bl = sorted((b[1] - C[crs] - b[3] / 2, b[1] - C[crs] + b[3] / 2) for b in bs)
    out, lo = [], -HALF
    for a, b in bl:
        out.append(round(a - lo, 1))
        lo = max(lo, b)
    out.append(round(HALF - lo, 1))
    return out


def ok(obs, crs, k):
    for g in rows(obs, k):
        for x in gaps(g["b"], crs):
            if 0.5 < x < NEED:
                return False
    return True


def main():
    d = json.load(open(os.path.join(OUT, "obstacles_0927.json")))
    plan = {}
    for crs in C:
        obs = [o for o in d if "RaceObstacle" in o["cls"] and abs(o["loc"][1] - C[crs]) < 3000]
        flush = {}
        for o in obs:
            cx, cy, a, w = box(o, 1.0)
            y = cy - C[crs]
            if 0 < y - w / 2 + HALF < NEED:
                flush[o["label"]] = -1
            if 0 < HALF - (y + w / 2) < NEED:
                flush[o["label"]] = +1
        k = 1.0
        while k + 0.01 <= 2.0 + 1e-9 and ok(layout(obs, crs, round(k + 0.01, 2), flush), crs, round(k + 0.01, 2)):
            k = round(k + 0.01, 2)
        lay = layout(obs, crs, k, flush)
        print(crs, "flush", flush, "k", k)
        for g in rows(lay, k):
            print("   row x %d..%d gaps %s" % (g["lo"], g["hi"], gaps(g["b"], crs)))
        plan[crs] = dict(k=k, flush=flush, actors=[dict(label=o["label"], y=o.get("y", o["loc"][1]), scale=[v * k for v in o["scale"]],
                                                        moved=o["label"] in flush, dy=o.get("y", o["loc"][1]) - o["loc"][1]) for o in lay])
        for a in plan[crs]["actors"]:
            if a["moved"]:
                print("   moved", a["label"], "dy", round(a["dy"], 1), "new y", round(a["y"] - C[crs], 1))
    json.dump(plan, open(os.path.join(OUT, "obstacle_scale_v2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
