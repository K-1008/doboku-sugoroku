"""Pave the whole town of the LEFT map (east of the main river), leaving grass only where it is meant to be
(2026-09-24). Runs on the HOST python. Built in the editor by town_fill_build.py.

Inputs  seam_dump.json (seam_dump.py), ground_left.json (ground_dump.py)
Output  town_fill_plan.json, town_fill_preview.png

  town   = closing of every paving piece / lot / building east of X_MIN with radius TOWN_R
           (the town silhouette with its bays filled in)
  grass  = pocket parks (their props' box + PARK_PAD), water, low ground, steep bank slopes
  fill   = town - grass, kept only where it is not deep under existing paving (GROW cells under the edges)
The fill is one draped grid mesh per CHUNK x CHUNK cells: every vertex follows the ground (+LIFT) but stays
CAP_GAP below any paving that covers it, so all existing pieces stay on top. The outline is smoothed so it
does not show the 100 UU grid steps against the grass.

    python town_fill.py            (left map, x > 3500)
    python town_fill.py right      (right map, x < 3500, clipped at x < 3000 so it never meets the left Fill_*;
                                    also paves fully under toggle pieces, 2026-09-25)
    python town_fill.py all        (whole map in one plan, 2026-09-25; what is built now). On top of "right" it
                                    paves the waterside: cells within EXT_R of the town, EXT_W of water, below
                                    EXT_ZMAX and above WATER_EDGE_Z, and allows any slope next to the water
                                    (river banks become paved revetments). Tile pattern yaw per side of the river.
"""
import json
import math
import os
import sys

import pave_seams as P

HERE = os.path.dirname(os.path.abspath(__file__))
X_MIN = 3500.0
RES = 100.0
TOWN_R = 3500.0
PARK_PAD = 450.0
PARK_LINK = 2600.0
LOW_Z = -40.0
MAX_SLOPE = 0.30
GROW = 3
CHUNK = 60
SMOOTH_ITERS = 4
NOT_COVER = ("Upstream_Gorge", "Site_Dam", "Dam")  # far-off planes that are not part of the town
SIDES = {
    "left": dict(side=+1, ground="ground_left.json", plan="town_fill_plan.json", preview="town_fill_preview.png",
                 clip=None),
    "right": dict(side=-1, ground="ground_right.json", plan="town_fill_plan_right.json",
                  preview="town_fill_preview_right.png", clip=3000.0),
}
SIDES["all"] = dict(side=0, ground="ground_all.json", plan="town_fill_plan_all.json",
                    preview="town_fill_preview_all.png", clip=None, ext=True)
CFG = SIDES["left"]
WATER_Z = -150.0          # river / sea surface
WATER_EDGE_Z = -135.0     # pave down to just above the water
EXT_R = 6000.0            # waterside strip: this close to the town...
EXT_W = 5000.0            # ...and this close to the water
EXT_ZMAX = 250.0          # plain level only (hills and the forest stay green)
SLOPE_NEAR_WATER = 0.35      # 2026-09-26: was 3.0 (any bank slope paved, the tiles draped the hillsides by the upper river)
SHORE_GAP = 2000.0        # a waterside strip this close to the water is carried on to it...
SHORE_REACH = 3000.0      # ...up to this much past EXT_R (no thin grass band left at the shore)
SKIRT_Z = -175.0          # the edge goes this far under the water surface...
SKIRT_CELLS = 2           # ...within this many cells of the paved edge
SPLIT_X = 3000.0          # main river: tile pattern of the left map east of it, of the right map west of it


def on_side(x):
    if CFG["side"] == 0:
        return True
    return x > X_MIN if CFG["side"] > 0 else x < X_MIN


def ground_sampler(g):
    x0, y0, st, w, h, zs = g["x0"], g["y0"], g["step"], g["w"], g["h"], g["z"]

    def at(x, y):
        fi, fj = (x - x0) / st, (y - y0) / st
        i, j = int(math.floor(fi)), int(math.floor(fj))
        if i < 0 or j < 0 or i >= w - 1 or j >= h - 1:
            return None
        a, b = zs[j * w + i], zs[j * w + i + 1]
        c, d = zs[(j + 1) * w + i], zs[(j + 1) * w + i + 1]
        if None in (a, b, c, d):
            return None
        u, v = fi - i, fj - j
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
    return at


def park_boxes(parks):
    """cluster the park props; each cluster's box + pad is kept as grass"""
    pts = [tuple(p) for p in parks if on_side(p[0])]
    groups = []
    for p in pts:
        hit = [g for g in groups if any(math.hypot(p[0] - q[0], p[1] - q[1]) < PARK_LINK for q in g)]
        merged = [p]
        for g in hit:
            merged += g
            groups.remove(g)
        groups.append(merged)
    out = []
    for g in groups:
        xs = [q[0] for q in g]
        ys = [q[1] for q in g]
        out.append((min(xs) - PARK_PAD, min(ys) - PARK_PAD, max(xs) + PARK_PAD, max(ys) + PARK_PAD))
    return out


def plan():
    d = P.load()
    g = json.load(open(os.path.join(HERE, CFG["ground"])))
    gz = ground_sampler(g)
    cover = [c for c in d["cover"] if on_side(c[2]) and not c[0].startswith(NOT_COVER)]
    block = [b for b in d["block"] if on_side(b[1]) and not b[0].startswith(("Town_Tree", "Town_Bush", "Park_"))]
    toggle = [c for c in d.get("toggle", []) if on_side(c[2]) and not c[0].startswith(NOT_COVER)] if CFG["side"] <= 0 else []
    xs = [c[2] for c in cover]
    ys = [c[3] for c in cover]
    # the raster must reach well past the town: the closing below treats cells beyond the raster edge as solid,
    # so a town that touches the edge would keep a straight strip there (2026-09-25). Cells outside the ground
    # dump have no height and turn to grass.
    pad = TOWN_R * 2 + 3000
    x0, y0 = min(xs) - pad, min(ys) - pad
    x1, y1 = max(xs) + pad, max(ys) + pad
    P.RES = RES
    R = P.Raster(x0, y0, x1, y1)
    W, H, n = R.w, R.h, R.w * R.h
    print("grid", W, H)

    top = [None] * n                      # highest paving top over each cell
    low = [None] * n                      # lowest one (the fill has to stay under every state of the cell)
    tog = bytearray(n)                    # cell under a piece that appears / vanishes when something is built
    for c in cover + toggle:
        for k in R.cells(*c[2:7]):
            if top[k] is None or c[7] > top[k]:
                top[k] = c[7]
            if low[k] is None or c[7] < low[k]:
                low[k] = c[7]
    for c in toggle:
        for k in R.cells(*c[2:7]):
            tog[k] = 1
    print("toggle pieces", len(toggle), "cells", sum(tog))
    blocked = bytearray(n)
    for b in block:
        for k in R.cells(*b[1:6]):
            blocked[k] = 1
    solid = [top[k] is not None or blocked[k] for k in range(n)]

    rr = TOWN_R / RES * 3.0
    d1 = P.chamfer(solid, W, H)
    d2 = P.chamfer([v > rr for v in d1], W, H)
    town = [d2[k] > rr for k in range(n)]

    ext = CFG.get("ext", False)
    near_w = bytearray(n)
    if ext:
        zc = [gz(x0 + (k % W + 0.5) * RES, y0 + (k // W + 0.5) * RES) for k in range(n)]
        dwat = P.chamfer([z is not None and z < WATER_Z for z in zc], W, H)
        dtown = P.chamfer(town, W, H)
        rw, rt = EXT_W / RES * 3.0, EXT_R / RES * 3.0
        cand = bytearray(n)
        for k in range(n):
            if dwat[k] <= rw:
                near_w[k] = 1
            if town[k] or not near_w[k] or blocked[k]:
                continue
            # the strip ends at EXT_R, but runs on to the water when the water is only a little further
            if dtown[k] > rt and not (dwat[k] <= SHORE_GAP / RES * 3.0 and dtown[k] <= rt + SHORE_REACH / RES * 3.0):
                continue
            z = zc[k]
            if z is not None and WATER_EDGE_Z <= z < EXT_ZMAX:
                cand[k] = 1
        # keep only the strip that is joined to the town over land (drops rings round the sea rocks)
        st = [k for k in range(n) if town[k]]
        seen = bytearray(n)
        for k in st:
            seen[k] = 1
        added = 0
        while st:
            k = st.pop()
            i, j = k % W, k // W
            for kk in ((k - 1) if i > 0 else -1, (k + 1) if i < W - 1 else -1, (k - W) if j > 0 else -1,
                       (k + W) if j < H - 1 else -1):
                if kk >= 0 and cand[kk] and not seen[kk]:
                    seen[kk] = 1
                    town[kk] = True
                    added += 1
                    st.append(kk)
        print("waterside cells added", added, "of", sum(cand))
        # close again: bays left between the old town outline and the new waterside strip
        d1 = P.chamfer(town, W, H)
        d2 = P.chamfer([v > rr for v in d1], W, H)
        before = sum(town)
        town = [d2[k] > rr or town[k] for k in range(n)]      # a closing never removes cells (chamfer rounding did)
        print("re-closing added", sum(town) - before)
    grass = bytearray(n)
    for (ax, ay, bx, by) in park_boxes(d["parks"]):
        for j in range(max(0, int((ay - y0) / RES)), min(H, int((by - y0) / RES) + 1)):
            for i in range(max(0, int((ax - x0) / RES)), min(W, int((bx - x0) / RES) + 1)):
                grass[j * W + i] = 1
    for k in range(n):
        if grass[k] or not town[k]:
            continue
        i, j = k % W, k // W
        x, y = x0 + (i + 0.5) * RES, y0 + (j + 0.5) * RES
        z = gz(x, y)
        if z is None or z < (WATER_EDGE_Z if ext else LOW_Z):
            grass[k] = 1
            continue
        zx, zy = gz(x + RES, y), gz(x, y + RES)
        if zx is None or zy is None or max(abs(zx - z), abs(zy - z)) / RES > (SLOPE_NEAR_WATER if near_w[k] else MAX_SLOPE):
            grass[k] = 1
    for spec in os.environ.get("FILL_DBG", "").split(";"):          # FILL_DBG="x,y;x,y": why is this cell grass?
        if spec:
            qx, qy = (float(v) for v in spec.split(","))
            k = int((qy - y0) / RES) * W + int((qx - x0) / RES)
            zz = gz(qx, qy)
            print("DBG", spec, "town", town[k], "grass", grass[k], "blocked", blocked[k], "top", top[k], "tog", tog[k],
                  "near_w", near_w[k], "z", zz, "zx", gz(qx + RES, qy), "zy", gz(qx, qy + RES),
                  "park", any(ax <= qx <= bx and ay <= qy <= by for (ax, ay, bx, by) in park_boxes(d["parks"])))
    # cells where the fill is wanted, and the ones we actually mesh (not deep under paving)
    want = [town[k] and not grass[k] and not blocked[k] for k in range(n)]
    if CFG["clip"] is not None:
        for k in range(n):
            if x0 + (k % W + 0.5) * RES >= CFG["clip"]:
                want[k] = False
    open_ = [want[k] and top[k] is None for k in range(n)]
    dd = P.chamfer(open_, W, H)
    fill = [want[k] and (dd[k] <= GROW * 3 or tog[k]) for k in range(n)]
    # drop specks
    fill = drop_small(fill, W, H, 12)
    if ext:
        # skirt: carry the edge a little under the water so no bank face shows between the tiles and the water
        dfill = P.chamfer(fill, W, H)
        skirt = 0
        for k in range(n):
            if (not fill[k] and near_w[k] and not blocked[k] and top[k] is None and dfill[k] <= SKIRT_CELLS * 3
                    and zc[k] is not None and SKIRT_Z <= zc[k] < WATER_EDGE_Z):
                fill[k] = True
                skirt += 1
        print("skirt cells", skirt)
    print("fill cells", sum(fill), "open", sum(open_))
    # masks for other planners (0 = grass, 1 = under existing paving, 2 = new fill)
    json.dump({"x0": x0, "y0": y0, "res": RES, "w": W, "h": H,
               "m": "".join("2" if fill[k] else ("1" if top[k] is not None else "0") for k in range(n))},
              open(os.path.join(HERE, CFG["plan"].replace(".json", "_mask.json")), "w"))

    # ---- mesh: vertices at cell corners -----------------------------------------------------------------------
    yaw_l = dominant_yaw([c for c in cover if c[2] > X_MIN])
    yaw_r = dominant_yaw([c for c in cover if c[2] < X_MIN])
    VW = W + 1
    used = {}
    for k in range(n):
        if fill[k]:
            i, j = k % W, k // W
            for v in (j * VW + i, j * VW + i + 1, (j + 1) * VW + i, (j + 1) * VW + i + 1):
                used[v] = used.get(v, 0) + 1
    pos = {v: [x0 + (v % VW) * RES, y0 + (v // VW) * RES] for v in used}
    # boundary vertices: fewer than 4 filled cells around; smooth them along the outline
    nb = {}
    for k in range(n):
        if not fill[k]:
            continue
        i, j = k % W, k // W
        c = [j * VW + i, j * VW + i + 1, (j + 1) * VW + i + 1, (j + 1) * VW + i]
        sides = [(0, 1, (j - 1, i)), (1, 2, (j, i + 1)), (2, 3, (j + 1, i)), (3, 0, (j, i - 1))]
        for a, b, (jj, ii) in sides:
            if not (0 <= jj < H and 0 <= ii < W and fill[jj * W + ii]):
                nb.setdefault(c[a], set()).add(c[b])
                nb.setdefault(c[b], set()).add(c[a])
    for _ in range(SMOOTH_ITERS):
        new = {}
        for v, ns in nb.items():
            if len(ns) != 2:
                continue
            (a, b) = tuple(ns)
            new[v] = [0.5 * pos[v][0] + 0.25 * (pos[a][0] + pos[b][0]), 0.5 * pos[v][1] + 0.25 * (pos[a][1] + pos[b][1])]
        pos.update(new)
    # cap: highest paving over the vertex's 4 cells (the fill must stay under it)
    cap = {}
    for v in used:
        i, j = v % VW, v // VW
        best = None
        for (ii, jj) in ((i - 1, j - 1), (i, j - 1), (i - 1, j), (i, j)):
            if 0 <= ii < W and 0 <= jj < H:
                t = (low if CFG["side"] <= 0 else top)[jj * W + ii]
                if t is not None and (best is None or t < best):
                    best = t
        cap[v] = best

    chunks = {}
    for k in range(n):
        if not fill[k]:
            continue
        i, j = k % W, k // W
        chunks.setdefault((i // CHUNK, j // CHUNK), []).append(k)
    out = []
    for key in sorted(chunks):
        ks = chunks[key]
        vid, verts, tris = {}, [], []
        for k in ks:
            i, j = k % W, k // W
            q = [j * VW + i, j * VW + i + 1, (j + 1) * VW + i + 1, (j + 1) * VW + i]
            ids = []
            for v in q:
                if v not in vid:
                    vid[v] = len(verts)
                    verts.append([round(pos[v][0], 1), round(pos[v][1], 1), cap[v]])
                ids.append(vid[v])
            tris.append([ids[0], ids[1], ids[2]])
            tris.append([ids[0], ids[2], ids[3]])
        ch = {"name": "%02d_%02d" % key, "verts": verts, "tris": tris}
        if CFG["side"] == 0:
            cx = sum(v[0] for v in verts) / len(verts)
            ch["yaw"] = yaw_l if cx > SPLIT_X else yaw_r
        out.append(ch)
    json.dump({"chunks": out, "yaw": dominant_yaw(cover)}, open(os.path.join(HERE, CFG["plan"]), "w"))
    print("chunks", len(out), "verts", sum(len(c["verts"]) for c in out))

    rgb = bytearray(n * 3)
    for k in range(n):
        col = (40, 90, 40)
        if town[k]: col = (70, 120, 60)
        if grass[k] and town[k]: col = (20, 150, 20)
        if blocked[k]: col = (150, 110, 70)
        if top[k] is not None: col = (170, 170, 170)
        if fill[k] and top[k] is None: col = (230, 60, 60)
        if fill[k] and tog[k]: col = (240, 200, 40)
        rgb[k * 3:k * 3 + 3] = bytes(col)
    P.png(os.path.join(HERE, CFG["preview"]), W, H, rgb)


def drop_small(mask, W, H, min_cells):
    seen = bytearray(W * H)
    out = list(mask)
    for k0 in range(W * H):
        if not mask[k0] or seen[k0]:
            continue
        comp, st = [], [k0]
        seen[k0] = 1
        while st:
            k = st.pop()
            comp.append(k)
            i, j = k % W, k // W
            for kk in ((k - 1) if i > 0 else -1, (k + 1) if i < W - 1 else -1, (k - W) if j > 0 else -1,
                       (k + W) if j < H - 1 else -1):
                if kk >= 0 and mask[kk] and not seen[kk]:
                    seen[kk] = 1
                    st.append(kk)
        if len(comp) < min_cells:
            for k in comp:
                out[k] = False
    return out


def dominant_yaw(cover):
    hist = {}
    for c in cover:
        if c[0].startswith("Band_"):
            a = round(c[4] % 90.0)
            hist[a] = hist.get(a, 0) + c[5] * c[6]
    return float(max(hist, key=hist.get)) if hist else 0.0


if __name__ == "__main__":
    CFG = SIDES[sys.argv[1] if len(sys.argv) > 1 else "left"]
    plan()
