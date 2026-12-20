"""Shortest drivable path on the S courses (2026-09-27, request 29). Host python (numpy).

    python Tools/Race/s_shortest.py [Mud|Gravel]      # lengths from the 4 start lanes, current layout
Reads Saved/race_course/s_obstacles_now.json (rocks as world boxes, written from the editor).

Model
- Course-local coordinates: X as in the level, y = world Y - C (C 14000 mud / 26000 gravel). Centre line = s_design.centre.
- Free space: perpendicular distance to the centre line <= HALF - VEH_R, x in [XS + VEH_R, ...], and the distance to every
  rock box (rotated rectangle) >= VEH_R. VEH_R = half the widest machine (402 / 2).
- Vehicle: starts at (200, lane) heading +X, drives forward only, curvature |k| <= 1 / R_MIN (R_MIN = 2400 / 105 deg/s
  = 1309, the full-speed turning radius after request 28; the same as before because speed and turn rate both x1.5).
- Hybrid A*: motion primitives of STEP length with curvature in K_SET, states binned on a (x, y, heading) grid.
  Goal: x >= GOAL_X. Cost = arc length. Heuristic = GOAL_X - x (admissible).
"""
import heapq
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s_design import centre, X0, X1, HALF, XS  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
C = {"Mud": 14000.0, "Gravel": 26000.0}
VEH_R = 201.0
R_MIN = 2400.0 / math.radians(105.0)
GOAL_X = 11800.0
LANES = (-900.0, -300.0, 300.0, 900.0)
STEP = 120.0
K_SET = (-1.0, -0.5, 0.0, 0.5, 1.0)
RES, HBINS = 60.0, 72
GRID = 25.0
Y_LO, Y_HI = -2600.0, 7600.0


def rocks_of(crs, override=None):
    items = json.load(open(os.path.join(OUT, "s_obstacles_now.json")))
    out = []
    for o in items:
        if "Rock" not in o["cls"] or abs(o["loc"][1] - C[crs]) > 8000:
            continue
        for (bx, by, ex, ey, yaw) in o["boxes"]:
            dy = 0.0
            if override and o["label"] in override:
                dx_, dy = override[o["label"]]
                bx += dx_
            out.append(dict(label=o["label"], x=bx, y=by - C[crs] + dy, ex=ex, ey=ey, yaw=yaw))
    return out


def free_map(rocks):
    xs = np.arange(XS, GOAL_X + 400, GRID)
    ys = np.arange(Y_LO, Y_HI, GRID)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    # perpendicular distance to the centre line (dense polyline)
    cx = np.arange(XS - 3000, GOAL_X + 3000, 20.0)
    cy = centre(cx)
    d = np.full(X.shape, 1e9)
    for i in range(0, len(cx), 40):
        px, py = cx[i:i + 40], cy[i:i + 40]
        near = (X > px[0] - 2700) & (X < px[-1] + 2700)
        if not near.any():
            continue
        dd = np.sqrt((X[near][:, None] - px[None, :]) ** 2 + (Y[near][:, None] - py[None, :]) ** 2).min(axis=1)
        d[near] = np.minimum(d[near], dd)
    free = (d <= HALF - VEH_R) & (X >= XS + VEH_R)
    for r in rocks:
        c, s = math.cos(math.radians(r["yaw"])), math.sin(math.radians(r["yaw"]))
        lx = (X - r["x"]) * c + (Y - r["y"]) * s
        ly = -(X - r["x"]) * s + (Y - r["y"]) * c
        qx = np.maximum(np.abs(lx) - r["ex"], 0)
        qy = np.maximum(np.abs(ly) - r["ey"], 0)
        free &= np.sqrt(qx * qx + qy * qy) >= VEH_R
    return xs, ys, free


def plan(free_info, lane):
    xs, ys, free = free_info

    def ok(x, y):
        i = int(round((x - xs[0]) / GRID)); j = int(round((y - ys[0]) / GRID))
        return 0 <= i < free.shape[0] and 0 <= j < free.shape[1] and free[i, j]

    start = (200.0, lane, 0.0)
    openq = [(GOAL_X - 200.0, 0.0, start, None)]
    best = {}
    parent = {}
    while openq:
        f, g, (x, y, h), par = heapq.heappop(openq)
        key = (int(x // RES), int(y // RES), int((h % (2 * math.pi)) / (2 * math.pi) * HBINS) % HBINS)
        if key in best and best[key] <= g + 1e-6:
            continue
        best[key] = g
        parent[(x, y, h)] = par
        if x >= GOAL_X:
            path = [(x, y)]
            p = par
            while p is not None:
                path.append((p[0], p[1])); p = parent[p]
            return g, path[::-1]
        for kk in K_SET:
            k = kk / R_MIN
            nx, ny, nh = x, y, h
            good = True
            n_sub = 4
            for _ in range(n_sub):
                ds = STEP / n_sub
                if abs(k) < 1e-9:
                    nx += ds * math.cos(nh); ny += ds * math.sin(nh)
                else:
                    nh2 = nh + k * ds
                    nx += (math.sin(nh2) - math.sin(nh)) / k; ny += (math.cos(nh) - math.cos(nh2)) / k; nh = nh2
                if not ok(nx, ny):
                    good = False; break
            if not good or abs(nh) > math.radians(100):
                continue
            ng = g + STEP
            heapq.heappush(openq, (ng + max(0.0, GOAL_X - nx), ng, (nx, ny, nh), (x, y, h)))
    return None, []


def lengths(crs, override=None, verbose=True):
    rocks = rocks_of(crs, override)
    fi = free_map(rocks)
    out = []
    for lane in LANES:
        L, path = plan(fi, lane)
        out.append(L)
        if verbose:
            print("  %s lane %+5.0f : %s" % (crs, lane, "blocked" if L is None else "%.0f" % L))
    ok = [v for v in out if v]
    if verbose and ok:
        print("  spread %.2f%% (max/min - 1)" % ((max(ok) / min(ok) - 1) * 100))
    return out


if __name__ == "__main__":
    for crs in (sys.argv[1:] or ["Mud", "Gravel"]):
        lengths(crs)
