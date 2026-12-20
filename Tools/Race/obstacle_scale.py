"""Straight-course obstacle scale (2026-09-27, morning request 6a). Host python, reads Saved/race_course/obstacles_0927.json.

    python Tools/Race/obstacle_scale.py
For Asphalt / Snow: every static obstacle keeps its position and gets actor scale x k (uniform). Finds the largest k
(<= 2) such that every free gap across the road in each row (between obstacles, and obstacle-to-wall) stays >= 2 x the
widest machine (Bulldozer visual width 67 x 6 = 402 UU). Rows = obstacles whose along-road extents overlap.
Moving snowmen are not scaled and not counted in rows (they sweep across the road by design).
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
HALF = 2400.0
WIDEST = 402.0
NEED = 2 * WIDEST
C = {"Asphalt": 0.0, "Snow": 7000.0}


def ext(o, k):
    """(along, across) full extents of the obstacle at extra scale k (box extent x relative scale x actor scale)"""
    name, e, rs, rl = o["boxes"][0]
    lx, ly = 2 * e[0] * rs[0] * o["scale"][0] * k, 2 * e[1] * rs[1] * o["scale"][1] * k
    c, s = abs(math.cos(math.radians(o["yaw"]))), abs(math.sin(math.radians(o["yaw"])))
    return lx * c + ly * s, lx * s + ly * c


def rows(obs, k):
    items = sorted(obs, key=lambda o: o["loc"][0])
    groups = []
    for o in items:
        a, _ = ext(o, k)
        lo, hi = o["loc"][0] - a / 2, o["loc"][0] + a / 2
        if groups and lo <= groups[-1]["hi"]:
            groups[-1]["obs"].append(o)
            groups[-1]["hi"] = max(groups[-1]["hi"], hi)
        else:
            groups.append(dict(lo=lo, hi=hi, obs=[o]))
    return groups


def gaps(row, crs, k):
    bl = sorted((o["loc"][1] - C[crs] - ext(o, k)[1] / 2, o["loc"][1] - C[crs] + ext(o, k)[1] / 2) for o in row)
    out, lo = [], -HALF
    for a, b in bl:
        out.append(a - lo)
        lo = max(lo, b)
    out.append(HALF - lo)
    return out


def course(crs):
    d = json.load(open(os.path.join(OUT, "obstacles_0927.json")))
    return [o for o in d if "RaceObstacle" in o["cls"] and abs(o["loc"][1] - C[crs]) < 3000]


def ok(obs, crs, k):
    return all(min(gaps(g["obs"], crs, k)) >= NEED for g in rows(obs, k))


def main():
    for crs in C:
        obs = course(crs)
        base = [(round(g["lo"]), [round(x) for x in gaps(g["obs"], crs, 1.0)]) for g in rows(obs, 1.0)]
        k = 1.0
        while k + 0.01 <= 2.0 + 1e-9 and ok(obs, crs, round(k + 0.01, 2)):
            k = round(k + 0.01, 2)
        print(crs, "obstacles", len(obs), "k_max", k if ok(obs, crs, 1.0) else "k=1 already fails")
        print("  rows at k=1 (x, gaps):", base)
        print("  rows at k   (x, gaps):", [(round(g["lo"]), [round(x) for x in gaps(g["obs"], crs, k)]) for g in rows(obs, k)])
        print("  sizes at k:", sorted({tuple(round(v) for v in ext(o, k)) for o in obs}))


if __name__ == "__main__":
    main()
