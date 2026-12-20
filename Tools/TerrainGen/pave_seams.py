"""Close the small seams of the town paving (2026-09-24). Runs on the HOST python (no unreal).

Input  seam_dump.json (from seam_dump.py in the editor).
Output pave_seams_plan.json + pave_seams_preview.png.

1. Rasterise every flat paving piece (cover) and every lot / building (block) at RES.
2. Band_ pieces that cross another Band_ at a different angle (the fan shapes at junctions) are dropped
   when most of them lies on other paving anyway; the area they covered is re-filled in step 3.
3. Morphological closing of (cover | block) with radius CLOSE_R: every uncovered cell inside the closed
   shape is a seam -- a grass sliver narrower than 2*CLOSE_R between two paved things.
4. Seams in parks, next to dirt roads, on board cells or touching the map edge are skipped.
5. Each connected seam region gets the yaw of the paving piece it touches most, so the fill's tile
   pattern runs the same way as its neighbour.

    python pave_seams.py
"""
import json
import math
import os
import struct
import zlib
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
RES = 100.0
CLOSE_R = 1000.0
GROW = 3                # cells: the fill reaches this far under the paving, so no grass line shows
PARK_R = 1500.0
CELL_R = 1350.0
DIRT = ("Town_DirtRoad", "Route_CarDirt", "Town_DirtShoulder", "Town_DirtConnector", "Upstream_Gorge", "Site_",
        "Patch_GravelFill")
TOWN = ("Band_", "Town_Street", "Town_Sidewalk", "RM_", "Fix_", "River_Walk", "Center_", "Lot_Base", "Patch_Walk")
MIN_REGION = 6          # cells
DROP_SHARE = 0.55       # drop a crossing band when this share of it is on other paving


def load():
    return json.load(open(os.path.join(HERE, "seam_dump.json")))


def corners(cx, cy, yaw, hx, hy):
    r = math.radians(yaw)
    ux, uy = math.cos(r), math.sin(r)
    vx, vy = -uy, ux
    return [(cx + ux * a * hx + vx * b * hy, cy + uy * a * hx + vy * b * hy) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


class Raster:
    def __init__(s, x0, y0, x1, y1):
        s.x0, s.y0 = x0, y0
        s.w = int((x1 - x0) / RES) + 1
        s.h = int((y1 - y0) / RES) + 1

    def cells(s, cx, cy, yaw, hx, hy, grow=0.0):
        """indices of the cells whose centre lies in the oriented box (grown by grow)"""
        r = math.radians(yaw)
        ux, uy = math.cos(r), math.sin(r)
        hx += grow
        hy += grow
        ext = abs(ux) * hx + abs(uy) * hy, abs(uy) * hx + abs(ux) * hy
        i0 = max(0, int((cx - ext[0] - s.x0) / RES))
        i1 = min(s.w - 1, int((cx + ext[0] - s.x0) / RES) + 1)
        j0 = max(0, int((cy - ext[1] - s.y0) / RES))
        j1 = min(s.h - 1, int((cy + ext[1] - s.y0) / RES) + 1)
        out = []
        for j in range(j0, j1 + 1):
            py = s.y0 + (j + 0.5) * RES - cy
            for i in range(i0, i1 + 1):
                px = s.x0 + (i + 0.5) * RES - cx
                if abs(px * ux + py * uy) <= hx and abs(-px * uy + py * ux) <= hy:
                    out.append(j * s.w + i)
        return out


def chamfer(mask, w, h):
    """distance (in cells, 3-4 chamfer / 3) from every cell to the nearest True cell"""
    INF = 1 << 30
    d = [0 if m else INF for m in mask]
    for j in range(h):
        row = j * w
        for i in range(w):
            k = row + i
            v = d[k]
            if v == 0:
                continue
            if i > 0 and d[k - 1] + 3 < v: v = d[k - 1] + 3
            if j > 0:
                u = k - w
                if d[u] + 3 < v: v = d[u] + 3
                if i > 0 and d[u - 1] + 4 < v: v = d[u - 1] + 4
                if i < w - 1 and d[u + 1] + 4 < v: v = d[u + 1] + 4
            d[k] = v
    for j in range(h - 1, -1, -1):
        row = j * w
        for i in range(w - 1, -1, -1):
            k = row + i
            v = d[k]
            if v == 0:
                continue
            if i < w - 1 and d[k + 1] + 3 < v: v = d[k + 1] + 3
            if j < h - 1:
                u = k + w
                if d[u] + 3 < v: v = d[u] + 3
                if i < w - 1 and d[u + 1] + 4 < v: v = d[u + 1] + 4
                if i > 0 and d[u - 1] + 4 < v: v = d[u - 1] + 4
            d[k] = v
    return d


def png(path, w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[j * w * 3:(j + 1) * w * 3]) for j in range(h - 1, -1, -1))

    def chunk(t, data):
        c = struct.pack(">I", len(data)) + t + data
        return c + struct.pack(">I", zlib.crc32(t + data) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def plan():
    d = load()
    cover = [c for c in d["cover"] if not c[0].startswith(DIRT)]
    dirt = [c for c in d["cover"] if c[0].startswith(DIRT)]
    town = [c for c in cover if c[0].startswith(TOWN)]
    xs = [c[2] for c in town]
    ys = [c[3] for c in town]
    R = Raster(min(xs) - 4000, min(ys) - 4000, max(xs) + 4000, max(ys) + 4000)
    n = R.w * R.h
    print("grid", R.w, R.h)

    # --- band crossings ---------------------------------------------------------------------------------------
    owner = [[] for _ in range(n)]
    band_cells = {}
    for idx, c in enumerate(cover):
        cs = R.cells(*c[2:7])
        if c[0].startswith("Band_"):
            band_cells[idx] = cs
        for k in cs:
            owner[k].append(idx)
    drop = set()
    for idx in sorted(band_cells, key=lambda i: len(band_cells[i])):
        cs = band_cells[idx]
        if not cs:
            continue
        yaw = cover[idx][4]
        crossed, shared = False, 0
        for k in cs:
            others = [o for o in owner[k] if o != idx and o not in drop]
            if others:
                shared += 1
                for o in others:
                    if cover[o][0].startswith("Band_"):
                        dd = abs((cover[o][4] - yaw + 90.0) % 180.0 - 90.0)
                        if dd > 2.0:
                            crossed = True
        if crossed and shared >= DROP_SHARE * len(cs):
            drop.add(idx)
    print("crossing bands dropped", len(drop))

    covered = bytearray(n)
    for idx, c in enumerate(cover):
        if idx in drop:
            continue
        for k in owner_cells(R, c):
            covered[k] = 1
    blocked = bytearray(n)
    for b in d["block"]:
        for k in R.cells(*b[1:6]):
            blocked[k] = 1
    solid = [covered[k] or blocked[k] for k in range(n)]

    # --- closing ------------------------------------------------------------------------------------------------
    rr = CLOSE_R / RES * 3.0
    d1 = chamfer(solid, R.w, R.h)
    dil = [v <= rr for v in d1]
    d2 = chamfer([not v for v in dil], R.w, R.h)
    closed = [d2[k] > rr for k in range(n)]
    seam = bytearray(n)
    for k in range(n):
        if closed[k] and not solid[k]:
            seam[k] = 1

    # --- exclusions ---------------------------------------------------------------------------------------------
    parks = {}
    for (x, y) in d["parks"]:
        pass
    excl = bytearray(n)
    for (x, y) in d["parks"]:
        for k in R.cells(x, y, 0.0, 1.0, 1.0, PARK_R):
            excl[k] = 1
    for (x, y) in d["cells"]:
        for k in R.cells(x, y, 0.0, 1.0, 1.0, CELL_R):
            excl[k] = 1
    for c in dirt:
        for k in R.cells(*c[2:7], grow=400.0):
            excl[k] = 1
    for k in range(n):
        if excl[k]:
            seam[k] = 0

    # --- regions --------------------------------------------------------------------------------------------------
    seen = bytearray(n)
    regions = []
    for k0 in range(n):
        if not seam[k0] or seen[k0]:
            continue
        q = deque([k0])
        seen[k0] = 1
        cells, edge = [], False
        touch = {}
        while q:
            k = q.popleft()
            cells.append(k)
            i, j = k % R.w, k // R.w
            if i in (0, R.w - 1) or j in (0, R.h - 1):
                edge = True
            for kk in ((k - 1) if i > 0 else -1, (k + 1) if i < R.w - 1 else -1, (k - R.w) if j > 0 else -1,
                       (k + R.w) if j < R.h - 1 else -1):
                if kk < 0:
                    continue
                if seam[kk] and not seen[kk]:
                    seen[kk] = 1
                    q.append(kk)
                elif covered[kk]:
                    for o in owner[kk]:
                        if o not in drop:
                            touch[o] = touch.get(o, 0) + 1
        if edge or len(cells) < MIN_REGION or not touch:
            continue
        best = max(touch, key=lambda o: touch[o] * (2 if cover[o][0].startswith(("Band_", "Town_Sidewalk", "RM_Walk")) else 1))
        regions.append({"yaw": cover[best][4], "ref": cover[best][0], "cells": cells})
    print("regions", len(regions), "cells", sum(len(r["cells"]) for r in regions))

    # --- preview ----------------------------------------------------------------------------------------------------
    rgb = bytearray(n * 3)
    for k in range(n):
        col = (40, 90, 40)
        if blocked[k]: col = (150, 110, 70)
        if covered[k]: col = (170, 170, 170)
        if excl[k] and not covered[k] and not blocked[k]: col = (30, 60, 30)
        rgb[k * 3:k * 3 + 3] = bytes(col)
    for idx in drop:
        for k in band_cells[idx]:
            if not covered[k]:
                rgb[k * 3:k * 3 + 3] = b"\xff\x90\x00"
    for r in regions:
        for k in r["cells"]:
            rgb[k * 3:k * 3 + 3] = b"\xff\x20\x20"
    png(os.path.join(HERE, "pave_seams_preview.png"), R.w, R.h, rgb)

    patches = []
    for n_, r in enumerate(regions):
        poly = region_poly(R, grow_set(set(r["cells"]), R.w, R.h, GROW))
        if poly:
            patches.append({"name": "Seam_%03d" % n_, "kind": "seam", "yaw": r["yaw"], "ref": r["ref"], "poly": poly,
                            "ztop": None})
    patches += corner_patches(cover)
    out = {"drop": [cover[i][0] for i in sorted(drop)], "patches": patches}
    json.dump(out, open(os.path.join(HERE, "pave_seams_plan.json"), "w"))
    print("patches", len(patches), "corners", sum(p["kind"] == "corner" for p in patches))
    return out


# ------------------------------------------------------------------------------------------------------------
# outlines

def trace(inside, w, h, x0, y0, res):
    """outer boundary loops (world xy) of a set of cells: chain the cell sides between inside and outside"""
    inside = set(inside)
    changed = True
    while changed:                      # cells touching only at a corner would give a vertex two exits
        changed = False
        for k in list(inside):
            i, j = k % w, k // w
            for di in (-1, 1):
                d = (j + 1) * w + i + di
                if 0 <= i + di < w and j + 1 < h and d in inside and (j + 1) * w + i not in inside \
                        and j * w + i + di not in inside:
                    inside.add((j + 1) * w + i)
                    changed = True
    nxt = {}
    for k in inside:
        i, j = k % w, k // w
        # CCW around each cell; keep a side only when the neighbour across it is outside
        if (j - 1) * w + i not in inside or j == 0:
            nxt[(i, j)] = (i + 1, j)
        if j * w + i + 1 not in inside or i == w - 1:
            nxt[(i + 1, j)] = (i + 1, j + 1)
        if (j + 1) * w + i not in inside or j == h - 1:
            nxt[(i + 1, j + 1)] = (i, j + 1)
        if j * w + i - 1 not in inside or i == 0:
            nxt[(i, j + 1)] = (i, j)
    loops = []
    while nxt:
        start = next(iter(nxt))
        p, loop = start, []
        while p in nxt:
            loop.append(p)
            p = nxt.pop(p)
        loops.append([(x0 + a * res, y0 + b * res) for a, b in loop])
    return loops


def area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


def simplify(pts, tol):
    """Douglas-Peucker on a closed loop"""
    if len(pts) < 4:
        return pts
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)

    def dp(a):
        if len(a) < 3:
            return a
        (ax, ay), (bx, by) = a[0], a[-1]
        L = math.hypot(bx - ax, by - ay) or 1e-9
        best, bi = -1.0, 0
        for i in range(1, len(a) - 1):
            dd = abs((bx - ax) * (ay - a[i][1]) - (ax - a[i][0]) * (by - ay)) / L
            if dd > best:
                best, bi = dd, i
        if best <= tol:
            return [a[0], a[-1]]
        return dp(a[:bi + 1])[:-1] + dp(a[bi:])
    half1 = dp(pts[:far + 1])
    half2 = dp(pts[far:] + [pts[0]])
    return half1[:-1] + half2[:-1]


def region_poly(R, cells):
    loops = trace(cells, R.w, R.h, R.x0, R.y0, RES)
    loops = [l for l in loops if area(l) > 0]                   # CCW = outer boundaries
    if not loops:
        return None
    outer = max(loops, key=area)
    poly = simplify(outer, RES * 2.5)
    return [[round(x, 1), round(y, 1)] for x, y in poly] if len(poly) >= 3 else None


STREET = ("Town_Street", "RM_Street", "Fix_StreetGap")


def corner_patches(cover):
    """street tiles fanned round a corner overlap at different angles: cover each fan with one asphalt slab"""
    fine = 40.0
    streets = [c for c in cover if c[0].startswith(STREET)]
    polys = {c[0]: corners(*c[2:7]) for c in streets}
    link = {c[0]: set() for c in streets}
    for a in range(len(streets)):
        for b in range(a + 1, len(streets)):
            A, B = streets[a], streets[b]
            if math.hypot(A[2] - B[2], A[3] - B[3]) > math.hypot(A[5], A[6]) + math.hypot(B[5], B[6]):
                continue
            if abs((A[4] - B[4] + 90.0) % 180.0 - 90.0) <= 2.0:
                continue
            if overlap_area(A, B) > 150000.0:
                link[A[0]].add(B[0])
                link[B[0]].add(A[0])
    seen, out = set(), []
    for c in streets:
        if c[0] in seen or not link[c[0]]:
            continue
        group, q = [], [c[0]]
        seen.add(c[0])
        while q:
            x = q.pop()
            group.append(x)
            for y in link[x]:
                if y not in seen:
                    seen.add(y)
                    q.append(y)
        mem = [s for s in streets if s[0] in group]
        pts = [p for s in mem for p in polys[s[0]]]
        x0, y0 = min(p[0] for p in pts) - 200, min(p[1] for p in pts) - 200
        w = int((max(p[0] for p in pts) + 200 - x0) / fine) + 1
        h = int((max(p[1] for p in pts) + 200 - y0) / fine) + 1
        inside = set()
        for s in mem:
            cx, cy, yaw, hx, hy = s[2:7]
            r = math.radians(yaw)
            ux, uy = math.cos(r), math.sin(r)
            for j in range(h):
                py = y0 + (j + 0.5) * fine - cy
                for i in range(w):
                    px = x0 + (i + 0.5) * fine - cx
                    if abs(px * ux + py * uy) <= hx and abs(-px * uy + py * ux) <= hy:
                        inside.add(j * w + i)
        inside = close_set(inside, w, h, 4)             # round off the notches between the fanned tiles
        loops = [l for l in trace(inside, w, h, x0, y0, fine) if area(l) > 0]
        outer = max(loops, key=area)
        poly = simplify(outer, fine * 1.6)
        main = max(mem, key=lambda s: s[5] * s[6])
        out.append({"name": "Corner_" + main[0], "kind": "corner", "yaw": main[4], "ref": main[0],
                    "members": group, "poly": [[round(x, 1), round(y, 1)] for x, y in poly],
                    "ztop": max(s[7] for s in mem)})
    return out


def grow_set(cells, w, h, r):
    out = set(cells)
    for _ in range(r):
        for k in list(out):
            i, j = k % w, k // w
            if i > 0: out.add(k - 1)
            if i < w - 1: out.add(k + 1)
            if j > 0: out.add(k - w)
            if j < h - 1: out.add(k + w)
    return out


def close_set(cells, w, h, r):
    """morphological closing of a cell set with a disk of r cells"""
    m = [0] * (w * h)
    for k in cells:
        m[k] = 1
    rr = r * 3
    d1 = chamfer(m, w, h)
    d2 = chamfer([v > rr for v in d1], w, h)
    return {k for k in range(w * h) if d2[k] > rr}


def overlap_area(A, B, step=100.0):
    cx, cy, yaw, hx, hy = B[2:7]
    r = math.radians(yaw)
    ux, uy = math.cos(r), math.sin(r)
    n = 0
    for (px, py) in grid_points(A, step):
        dx, dy = px - cx, py - cy
        if abs(dx * ux + dy * uy) <= hx and abs(-dx * uy + dy * ux) <= hy:
            n += 1
    return n * step * step


def grid_points(A, step):
    cx, cy, yaw, hx, hy = A[2:7]
    r = math.radians(yaw)
    ux, uy = math.cos(r), math.sin(r)
    a = -hx + step / 2
    while a < hx:
        b = -hy + step / 2
        while b < hy:
            yield cx + ux * a - uy * b, cy + uy * a + ux * b
            b += step
        a += step


def owner_cells(R, c):
    return R.cells(*c[2:7])


if __name__ == "__main__":
    plan()
