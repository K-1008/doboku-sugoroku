"""Map fixes of 2026-09-26 (user screenshots 1 and 2). Runs in the editor.

    import map_fix_0926 as M
    M.road_bed()      # screenshot 1: the east N-S street Link_E_* (x~47500). Its tiles are flat steps on a graded cut,
                      # so the uphill end of every tile was under the grass -> ragged edge. Ground under each street
                      # tile (+MARGIN) is lowered to that tile's top - BELOW.
    M.flatten_mound() # screenshot 2: a landscape mound (~1600 high) at (44000,-18000) poked through the town tiles
                      # near the east coast. Lowered to a plane interpolated from the heights round the region.
    M.undo(key)       # write a backup back ("road_bed" / "mound")

Heights only ever go down. Backups in map_fix_0926_backup.json. Rebuild the Fill_* tiles afterwards
(ground_dump -> python town_fill.py all -> town_fill_build.build(..., "all")).
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "map_fix_0926_backup.json")
LAND = "Landscape"
ORIGIN = -100800.0
STEP = 100.0

ROAD_BOX = (45500.0, -10500.0, 50500.0, 500.0)      # street tiles whose centre lies in here
ROAD_PREFIX = ("Link_E_", "Link_17_", "Link_20_", "Patch_Corner_E_")
MARGIN = 150.0
BELOW = 25.0

MOUND = (41500.0, -20500.0, 46500.0, -15500.0)      # x0, y0, x1, y1
MOUND_LIFT = 0.0


def _bk():
    return json.load(open(BACKUP)) if os.path.exists(BACKUP) else {}


def _region(x0, y0, x1, y1):
    ix0, iy0 = int((x0 - ORIGIN) // STEP), int((y0 - ORIGIN) // STEP)
    nx, ny = int((x1 - x0) // STEP) + 2, int((y1 - y0) // STEP) + 2
    return ix0, iy0, nx, ny


def _read(key, ix0, iy0, nx, ny):
    h = list(unreal.LandscapeService.get_height_in_region(LAND, ix0, iy0, nx, ny))
    bk = _bk()
    if key not in bk:
        bk[key] = {"ix0": ix0, "iy0": iy0, "nx": nx, "ny": ny, "h": [round(v, 2) for v in h]}
        json.dump(bk, open(BACKUP, "w"))
    return h


def undo(key):
    r = _bk()[key]
    unreal.LandscapeService.set_height_in_region(LAND, r["ix0"], r["iy0"], r["nx"], r["ny"], r["h"])


def road_bed():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    tiles = []
    for a in eas.get_all_level_actors():
        if not a.get_actor_label().startswith(ROAD_PREFIX):
            continue
        p = a.get_actor_location()
        if not (ROAD_BOX[0] <= p.x <= ROAD_BOX[2] and ROAD_BOX[1] <= p.y <= ROAD_BOX[3]):
            continue
        c = a.static_mesh_component
        lo, hi = c.get_local_bounds()
        s = a.get_actor_scale3d()
        yaw = math.radians(a.get_actor_rotation().yaw)
        o, e = a.get_actor_bounds(False)
        tiles.append(dict(cx=p.x + (lo.x + hi.x) * 0.5 * s.x * math.cos(yaw) - (lo.y + hi.y) * 0.5 * s.y * math.sin(yaw),
                          cy=p.y + (lo.x + hi.x) * 0.5 * s.x * math.sin(yaw) + (lo.y + hi.y) * 0.5 * s.y * math.cos(yaw),
                          hx=(hi.x - lo.x) * 0.5 * abs(s.x) + MARGIN, hy=(hi.y - lo.y) * 0.5 * abs(s.y) + MARGIN,
                          c=math.cos(yaw), s=math.sin(yaw), top=o.z + e.z, label=a.get_actor_label()))
    xs = [t["cx"] for t in tiles]
    ys = [t["cy"] for t in tiles]
    r = max(max(t["hx"], t["hy"]) for t in tiles) * 1.5
    ix0, iy0, nx, ny = _region(min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)
    h = _read("road_bed", ix0, iy0, nx, ny)
    new, low, most = list(h), 0, 0.0
    for k in range(nx * ny):
        wx, wy = ORIGIN + (ix0 + k % nx) * STEP, ORIGIN + (iy0 + k // nx) * STEP
        cap = None
        for t in tiles:
            dx, dy = wx - t["cx"], wy - t["cy"]
            u, v = dx * t["c"] + dy * t["s"], -dx * t["s"] + dy * t["c"]
            if abs(u) <= t["hx"] and abs(v) <= t["hy"]:
                cz = t["top"] - BELOW
                cap = cz if cap is None else min(cap, cz)
        if cap is not None and new[k] > cap:
            most = max(most, new[k] - cap)
            new[k] = cap
            low += 1
    if low:
        unreal.LandscapeService.set_height_in_region(LAND, ix0, iy0, nx, ny, new)
    return len(tiles), low, round(most, 1)


BEND_A = ["Town_Street_092", "Town_Street_093", "Town_Street_094"]
BEND_B = ["Town_Street_032", "Town_Street_031", "Town_Street_030"]
BEND_OLD = ["Town_Street_Corner_030_0", "Town_Street_Corner_030_1", "Town_Street_Corner_030_2",
            "Fix_StreetGap_05", "Fix_StreetGap_06", "SeamCorner_Town_Street_Corner_030_2"]


MOUTH_INTO = 40.0      # the mouth reaches this far past A's edge onto A (hides the joint)
MOUTH_BACK = 40.0      # ...and starts this far back on B's last tile


def _street(labels, A):
    """centre line of a straight run of street tiles: (end point at the junction side, unit dir INTO the junction,
    half width, top). labels are ordered away -> towards the junction."""
    import road_finish as F
    first = F._axes(A[labels[0]])
    last = F._axes(A[labels[-1]])
    run = (last[0][0] - first[0][0], last[0][1] - first[0][1])
    L = math.hypot(*run)
    d = (run[0] / L, run[1] / L)
    ax, ay = last[1], last[2]
    along, side = (ax, ay) if abs(ax[0] * d[0] + ax[1] * d[1]) > abs(ay[0] * d[0] + ay[1] * d[1]) else (ay, ax)
    end = (last[0][0] + d[0] * along[2], last[0][1] + d[1] * along[2])
    top = max(F.footprint(A[l])[1] for l in labels)
    return end, d, side[2], top


def _meet(p, d, q, e):
    """intersection of lines p + t d and q + s e"""
    den = d[0] * e[1] - d[1] * e[0]
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t), t


def bend(dry=False):
    """screenshot 4: the 52 degree bend where street 092-094 turns into 030-032 (x~14800, y~4600). It was a fan of three
    rotated copies of the tile plus two gap fillers under a raster-traced asphalt slab whose sloping edges came out
    as stairs. The fan / fillers / slab are hidden (not deleted) and one mitred asphalt piece joins the two runs."""
    import junction_fix as J
    import road_finish as F
    A = F._acts()
    # A (092-094) runs straight on; B (030-032) ends ~1100 short of A's side at 53 degrees (an oblique T).
    ca, (ax, ay, aw), (bx, by, bw) = F._axes(A[BEND_A[-1]])
    run = F._axes(A[BEND_A[0]])[0]
    da = (ca[0] - run[0], ca[1] - run[1])
    L = math.hypot(*da)
    da = (da[0] / L, da[1] / L)
    wa = aw if abs(ax * da[0] + ay * da[1]) < 0.5 else bw          # half width = the axis across the run
    pb, db, wb, tb = _street(BEND_B, A)                               # db points from 032 towards the junction
    ta = max(F.footprint(A[l])[1] for l in BEND_A)
    na = (-da[1], da[0])
    side = 1.0 if (pb[0] - ca[0]) * na[0] + (pb[1] - ca[1]) * na[1] > 0 else -1.0
    edge = (ca[0] + na[0] * (wa - MOUTH_INTO) * side, ca[1] + na[1] * (wa - MOUTH_INTO) * side)   # just inside A's kerb
    nb = (-db[1], db[0])
    poly, ts = [], []
    for s in (1.0, -1.0):
        e = (pb[0] + nb[0] * wb * s - db[0] * MOUTH_BACK, pb[1] + nb[1] * wb * s - db[1] * MOUTH_BACK)
        x, t = _meet(e, db, edge, da)
        poly.append(e)
        ts.append(round(t))
        poly.append(x)
    poly = [poly[0], poly[1], poly[3], poly[2]]
    info = dict(a_centre=ca, b_end=pb, wa=wa, wb=wb, reach=ts, poly=[(round(x), round(y)) for x, y in poly])
    if dry:
        return info
    made = []
    J.patch_mesh("Bend_030", poly, max(ta, tb) + 1.0, J.ASPHALT, made)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = []
    for l in BEND_OLD:
        a = A.get(l)
        if a:
            p, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
            gone.append(dict(label=l, mesh=a.static_mesh_component.static_mesh.get_path_name(),
                             mats=[m.get_path_name() if m else None for m in a.static_mesh_component.get_materials()],
                             loc=[p.x, p.y, p.z], rot=[r.pitch, r.yaw, r.roll], scale=[s.x, s.y, s.z],
                             folder=str(a.get_folder_path())))
            eas.destroy_actor(a)
    bk = _bk()
    bk.setdefault("bend_removed", gone)
    json.dump(bk, open(BACKUP, "w"))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    info["removed"] = [g["label"] for g in gone]
    return info


def flatten_mound():
    ix0, iy0, nx, ny = _region(*MOUND)
    h = _read("mound", ix0, iy0, nx, ny)

    def at(i, j):
        return h[j * nx + i]
    new, low, most = list(h), 0, 0.0
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            u, v = i / (nx - 1.0), j / (ny - 1.0)
            # Coons patch of the four border rows: a smooth surface that meets the untouched ground all round
            base = ((1 - v) * at(i, 0) + v * at(i, ny - 1) + (1 - u) * at(0, j) + u * at(nx - 1, j)
                    - ((1 - u) * (1 - v) * at(0, 0) + u * (1 - v) * at(nx - 1, 0)
                       + (1 - u) * v * at(0, ny - 1) + u * v * at(nx - 1, ny - 1))) + MOUND_LIFT
            k = j * nx + i
            if new[k] > base:
                most = max(most, new[k] - base)
                new[k] = base
                low += 1
    if low:
        unreal.LandscapeService.set_height_in_region(LAND, ix0, iy0, nx, ny, new)
    return low, round(most, 1)
