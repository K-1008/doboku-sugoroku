"""Fit the Rodin model's front silhouette onto the basic-shape bridge (host Python, no Unreal).

Input : Saved/bridge_look_model_front.json (ray-cast silhouette of SM_BI_RodinBridge seen from +Y, mesh-local units)
Output: best (mirror, sx, sz, ox, oz) for   X = ox + sx * (+/-x),   Z = oz + sz * z
    python Tools/BridgeInspection/align_model.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
M = json.load(open(os.path.join(ROOT, "Saved", "bridge_look_model_front.json")))
ROWS = M["rows"]
NX, NZ = len(ROWS[0]), len(ROWS)

# basic-shape bridge in front view (world X, Z): boxes from build_level.boxes() + abutment trapezoids
BOXES = [(-3000, 3000, 1270, 1390), (-2680, -1170, 880, 1270), (1170, 2680, 880, 1270),
         (-1170, 1170, 760, 1270), (-2980, 2980, 1515, 1550), (-2980, 2980, 1440, 1470)]
for s in (-1, 1):
    cx = 1190 * s
    BOXES += [(cx - 320, cx + 320, 0, 500), (cx - 370, cx + 370, 500, 700)]
    BOXES.append(tuple(sorted((3070 * s, 2680 * s))) + (700, 1390))
    BOXES.append(tuple(sorted((2660 * s, 2380 * s))) + (700, 880))
    BOXES.append(tuple(sorted((1480 * s, 1200 * s))) + (700, 880))
    BOXES.append(tuple(sorted((1120 * s, 870 * s))) + (700, 760))
for i in range(16):
    x = -2960 + i * (5920 / 15.0)
    BOXES.append((x - 18, x + 18, 1390, 1550))


def in_abut(X, Z):
    if not (0 <= Z <= 700):
        return False
    ax = abs(X)
    outer = 3170 - 100 * Z / 700.0
    return 2360 <= ax <= outer


def base(X, Z):
    if in_abut(X, Z):
        return True
    for x0, x1, z0, z1 in BOXES:
        if x0 <= X <= x1 and z0 <= Z <= z1:
            return True
    return False


STEP = 20.0
GRID = [(-3300 + i * STEP, -100 + j * STEP) for i in range(int(6600 / STEP) + 1) for j in range(int(1800 / STEP) + 1)]
BASE = [base(X, Z) for X, Z in GRID]


def model(x, z):
    ix = int(round((x - M["x0"]) / M["dx"]))
    iz = int(round((z - M["z0"]) / M["dz"]))
    if 0 <= ix < NX and 0 <= iz < NZ:
        return ROWS[iz][ix] is not None
    return False


def iou(p):
    mir, sx, sz, ox, oz = p
    inter = uni = 0
    for (X, Z), b in zip(GRID, BASE):
        x = (X - ox) / sx * mir
        z = (Z - oz) / sz
        m = model(x, z)
        if b or m:
            uni += 1
            if b and m:
                inter += 1
    return inter / float(uni)


def fit(mir, uniform):
    p = [mir, 33.4, 33.4, 0.0, 0.0]
    best = iou(p)
    steps = [(1, 1.0), (2, 1.0), (3, 60.0), (4, 60.0)]
    for scale in (1.0, 0.5, 0.25, 0.1, 0.05):
        improved = True
        while improved:
            improved = False
            for k, st in steps:
                if uniform and k == 2:
                    continue
                for d in (-1, 1):
                    q = list(p)
                    q[k] += d * st * scale
                    if uniform and k == 1:
                        q[2] = q[1]
                    v = iou(q)
                    if v > best + 1e-6:
                        best, p, improved = v, q, True
    return best, p


if __name__ == "__main__":
    out = {}
    for mir in (1, -1):
        for uni in (True, False):
            b, p = fit(mir, uni)
            out["mir%d_%s" % (mir, "uniform" if uni else "free")] = (round(b, 4), [round(v, 3) for v in p])
            print(mir, uni, round(b, 4), [round(v, 3) for v in p])
    json.dump(out, open(os.path.join(ROOT, "Saved", "bridge_look_fit.json"), "w"), indent=1)
