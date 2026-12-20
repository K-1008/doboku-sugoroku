"""Carry the right map's outer carriageway on to the goal (2026-09-25). Host python. -> goal_road_plan.json

The car road runs 2000 to the LEFT of the board route, which from cell 25 on is the harbour water, so the original
plan (plan_corridor.py) dropped it after Town_Road_235. The inside of the route is land all the way to the goal, so:
  from the end of Town_Road_235 (east side, next to cell 25) an S-bend crosses the walk between cells 25 and 26,
  then the road follows the walk on its west / inner side round the corner at cell 27 and stops at the goal plaza,
  short of the 3600-square GOAL cell. The centre line is Chaikin-smoothed and cut into straight SM_road_009 pieces
  that overlap a little at each joint.

    python goal_road.py
"""
import json
import math
import os

import town_fill as T

HERE = os.path.dirname(os.path.abspath(__file__))
C = {25: (-39674.0, -14626.0), 26: (-36870.0, -18365.0), 27: (-34533.0, -22197.0), 28: (-38926.0, -25655.0)}
START = (-37961.0, -13589.0)          # open end of Town_Road_235
START_DIR = (0.405, -0.914)           # ...and its heading
LEAD = 800.0
OFF = -2000.0                         # inner side
S_BEND = (900.0, 3800.0)              # along 25 -> 26: where the road changes side
GOAL_CLEAR = 1800.0 + 750.0 + 250.0   # stop this far (along the last leg) before the goal cell centre
PIECE = 1500.0
MAX_TURN = 7.0                        # degrees per piece joint (longer pieces on straights)
HALF_W = 750.0
CELL_R = 1300.0
FILLET_R = 2200.0


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return dx / L, dy / L, L


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def centreline():
    # leave on Town_Road_235's own heading, then blend into the route frame
    lead = (START[0] + START_DIR[0] * LEAD, START[1] + START_DIR[1] * LEAD)
    pts = [START, lead]
    ux, uy, L = unit(C[25], C[26])
    nx, ny = -uy, ux
    s0 = (lead[0] - C[25][0]) * ux + (lead[1] - C[25][1]) * uy
    w0 = (lead[0] - C[25][0]) * nx + (lead[1] - C[25][1]) * ny
    s = s0
    while s < L:
        s = min(L, s + 200.0)
        w = w0 + (OFF - w0) * smoothstep((s - S_BEND[0]) / (S_BEND[1] - S_BEND[0]))
        pts.append((C[25][0] + ux * s + nx * w, C[25][1] + uy * s + ny * w))
    # offset polyline 26 -> 27 -> 28 with a mitred corner (smoothed below)
    corners = []
    for k in (26, 27):
        pu = unit(C[k - 1], C[k])
        qu = unit(C[k], C[k + 1])
        bx, by = -pu[1] - qu[1], pu[0] + qu[0]              # sum of the two left normals
        bl = math.hypot(bx, by)
        cos_half = (-pu[1] * bx + pu[0] * by) / bl
        m = OFF / cos_half
        corners.append((C[k][0] + bx / bl * m, C[k][1] + by / bl * m))
    ux, uy, L = unit(C[27], C[28])
    nx, ny = -uy, ux
    end = (C[27][0] + ux * (L - GOAL_CLEAR) + nx * OFF, C[27][1] + uy * (L - GOAL_CLEAR) + ny * OFF)
    # the 83-degree corner at cell 27: a real fillet arc (Chaikin alone rounds it far too tight)
    V, P, Q = corners[1], corners[0], end
    d1 = unit(P, V)
    d2 = unit(V, Q)
    theta = math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1])))
    t = min(FILLET_R * math.tan(theta / 2), 0.9 * d2[2], 0.9 * d1[2])
    r = t / math.tan(theta / 2)
    t1 = (V[0] - d1[0] * t, V[1] - d1[1] * t)
    t2 = (V[0] + d2[0] * t, V[1] + d2[1] * t)
    turn = 1.0 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else -1.0
    cx, cy = t1[0] - d1[1] * r * turn, t1[1] + d1[0] * r * turn
    a0 = math.atan2(t1[1] - cy, t1[0] - cx)
    arc = [(cx + r * math.cos(a0 + turn * theta * k / 24), cy + r * math.sin(a0 + turn * theta * k / 24)) for k in range(25)]
    pts = pts[:-1] + [corners[0]] + arc + [end]
    # light Chaikin for what is left (the S-bend is already smooth), keeping the two ends
    for _ in range(2):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        out.append(pts[-1])
        pts = out
    return pts


def resample(pts, step=100.0):
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        t = step - acc
        while t <= L:
            out.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L))
            t += step
        acc = L - (t - step)
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def main():
    gz = T.ground_sampler(json.load(open(os.path.join(HERE, "ground_all.json"))))
    dense = resample(centreline())
    # cut into straight pieces: grow a piece while the heading stays within MAX_TURN and length <= PIECE
    pieces, i = [], 0
    while i < len(dense) - 1:
        j = i + 1
        h0 = math.atan2(dense[j][1] - dense[i][1], dense[j][0] - dense[i][0])
        while j + 1 < len(dense):
            hj = math.atan2(dense[j + 1][1] - dense[j][1], dense[j + 1][0] - dense[j][0])
            if abs(math.degrees((hj - h0 + math.pi) % (2 * math.pi) - math.pi)) > MAX_TURN or \
                    math.hypot(dense[j + 1][0] - dense[i][0], dense[j + 1][1] - dense[i][1]) > PIECE:
                break
            j += 1
        a, b = dense[i], dense[j]
        pieces.append((a, b))
        i = j
    out, worst = [], 1e9
    heads = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in pieces]
    for n, (a, b) in enumerate(pieces):
        ux, uy, L = unit(a, b)
        def ext(h0, h1):
            d = abs((h1 - h0 + math.pi) % (2 * math.pi) - math.pi)
            return HALF_W * math.tan(d / 2) + 20.0
        e0 = ext(heads[n - 1], heads[n]) if n > 0 else 0.0
        e1 = ext(heads[n], heads[n + 1]) if n + 1 < len(pieces) else 0.0
        a = (a[0] - ux * e0, a[1] - uy * e0)
        b = (b[0] + ux * e1, b[1] + uy * e1)
        L += e0 + e1
        zs = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            for w in (-HALF_W, 0.0, HALF_W):
                z = gz(a[0] + (b[0] - a[0]) * t - uy * w, a[1] + (b[1] - a[1]) * t + ux * w)
                if z is not None:
                    zs.append(z)
        top = max(24.0, max(zs) + 22.0) + (n % 2) * 1.0      # alternate +1 so overlapping joints never z-fight
        for k, c in C.items():
            for t in (0.0, 0.5, 1.0):
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                worst = min(worst, math.hypot(x - c[0], y - c[1]) - (CELL_R if k != 28 else 1800 * 1.414))
        out.append({"a": [round(a[0], 1), round(a[1], 1)], "b": [round(b[0], 1), round(b[1], 1)],
                    "len": round(L, 1), "yaw": round(math.degrees(math.atan2(uy, ux)), 2), "top": round(top, 1)})
    json.dump(out, open(os.path.join(HERE, "goal_road_plan.json"), "w"), indent=0)
    print("pieces", len(out), "length", round(sum(p["len"] for p in out)), "closest centre line to a cell edge", round(worst))
    for p in out:
        print(p)


if __name__ == "__main__":
    main()
