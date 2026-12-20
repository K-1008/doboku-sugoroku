"""Fit the terrain around the moved water gate (2026-09-27, user requests).

1st request "地形を変形させてもよいのでフィットさせて": the side walls / downstream wing walls floated over the bank
slopes -> raise the ground under them to just under the wall bottoms (-350).
2nd request "正面から見て左（東岸）が道路に接している": the gate was shifted 900 west (Facility_WaterGate scale 0.64),
so the terrain must also
  - fill the strip of river left between the east wall and the east bank (the gate's east abutment), and
  - dig the west bank out from under the west gate opening, so water passes through both openings.
There are no Fill_* paving tiles in the dug area (checked with town_fill_plan_all_mask.json).

Zones are given in the model's own units (unscaled mesh space) and scaled by the actor scale.
u = along the model's local +X (points WEST here), v = along local +Y (downstream).

    import watergate_fit as F
    F.apply()   # backup -> watergate_fit_backup.json (only the first time)
    F.undo()
"""
import json
import math
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "watergate_fit_backup.json")
LAND = "Landscape"
ORIGIN = -100800.0      # world x/y of vertex 0
STEP = 100.0

# (kind, u0, u1, v0, v1, target, blend, inward_steepness)   -- u/v in mesh units; blend in world units
#   raise: new = max(old, target) blended;  lower: new = min(old, target) blended
OPS = [
    # dig under the west opening (mesh u 600..1800) and a little up/downstream of the gate body
    ("lower", 300.0, 2060.0, -3300.0, 1600.0, -900.0, 700.0, 1.0),
    # side walls of the gate body (both sides)
    ("raise", 2060.0, 3660.0, -2170.0, 370.0, -340.0, 450.0, 4.0),
    ("raise", -3660.0, -2060.0, -2170.0, 370.0, -340.0, 450.0, 4.0),
    # downstream wing walls (both sides)
    ("raise", 2340.0, 3370.0, 370.0, 2170.0, -340.0, 450.0, 4.0),
    ("raise", -3370.0, -2340.0, 370.0, 2170.0, -340.0, 450.0, 4.0),
    # east abutment: fill the river between the east wall / wing and the east bank
    ("raise", -9000.0, -3370.0, -2170.0, 2170.0, -5.0, 900.0, 1.0),
]


def _gate():
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == "Facility_WaterGate":
            return a
    return None


def _dist(u, v, op, s):
    _, u0, u1, v0, v1, _, _, steep = op
    u0, u1, v0, v1 = u0 * s, u1 * s, v0 * s, v1 * s
    dv = max(v0 - v, 0.0, v - v1)
    # the side nearer the river centre (u = 0) drops steeply: a gentle blend there shows as a pale shelf in the water
    if u0 >= 0:
        du = max((u0 - u) * steep, 0.0, u - u1)
    elif u1 <= 0:
        du = max(u0 - u, 0.0, (u - u1) * steep)
    else:
        du = max(u0 - u, 0.0, u - u1)
    return math.hypot(du, dv)


def _region(g):
    l = g.get_actor_location()
    r = 5200.0
    x0 = int(math.floor((l.x - r - ORIGIN) / STEP))
    y0 = int(math.floor((l.y - r - ORIGIN) / STEP))
    n = int(2 * r / STEP) + 2
    return x0, y0, n


def plan(old=None):
    g = _gate()
    l = g.get_actor_location()
    s = g.get_actor_scale3d().x
    yaw = math.radians(g.get_actor_rotation().yaw)
    ax, ay = math.cos(yaw), math.sin(yaw)          # model local +X in world
    bx, by = -math.sin(yaw), math.cos(yaw)         # model local +Y (downstream)
    x0, y0, n = _region(g)
    if old is None:
        old = list(unreal.LandscapeService.get_height_in_region(LAND, x0, y0, n, n))
    new = list(old)
    for kind in ("lower", "raise"):          # dig first, then seat the walls on top
        for op in OPS:
            if op[0] != kind:
                continue
            target, blend = op[5], op[6]
            for j in range(n):
                for i in range(n):
                    wx = ORIGIN + (x0 + i) * STEP - l.x
                    wy = ORIGIN + (y0 + j) * STEP - l.y
                    u = wx * ax + wy * ay
                    v = wx * bx + wy * by
                    d = _dist(u, v, op, s)
                    if d >= blend:
                        continue
                    t = 1.0 if d <= 0 else 0.5 + 0.5 * math.cos(math.pi * d / blend)
                    h = new[j * n + i]
                    want = h + (target - h) * t
                    if kind == "raise" and want > h:
                        new[j * n + i] = want
                    elif kind == "lower" and want < h:
                        new[j * n + i] = want
    changed = sum(1 for a, b in zip(old, new) if abs(a - b) > 1.0)
    return x0, y0, n, old, new, changed


def apply():
    g = _gate()
    x0, y0, n = _region(g)
    cur = list(unreal.LandscapeService.get_height_in_region(LAND, x0, y0, n, n))
    if os.path.exists(BACKUP):
        with open(BACKUP) as f:
            b = json.load(f)
        if (b["x0"], b["y0"], b["n"]) != (x0, y0, n):
            raise RuntimeError("backup region differs: undo() first, delete the backup, then apply()")
        base = b["heights"]                  # always plan from the ORIGINAL terrain
    else:
        base = cur
        with open(BACKUP, "w") as f:
            json.dump({"x0": x0, "y0": y0, "n": n, "heights": base}, f)
    _, _, _, _, new, changed = plan(base)
    ok = unreal.LandscapeService.set_height_in_region(LAND, x0, y0, n, n, new)
    return {"ok": ok, "changed_vertices": changed, "region": (x0, y0, n)}


def undo():
    with open(BACKUP) as f:
        d = json.load(f)
    return unreal.LandscapeService.set_height_in_region(LAND, d["x0"], d["y0"], d["n"], d["n"], d["heights"])


PAVING_PREFIX = ("Fill_", "Band_", "Seam", "Patch_", "Lot_", "Park_", "RM_", "Town_Sidewalk", "Town_Street",
                 "Town_Road", "Fix_", "SeamCorner", "HouseLot", "Strip_", "Link_", "Route_")


def paving_hits(points, pad=200.0):
    """{(x, y): (label, z)} for world points that lie under a flat paving / road mesh.
    Ray-casts the meshes themselves: the Fill_* tiles have no collision (line traces pass through them) and the
    town_fill mask file can be older than the tiles."""
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    bx0, bx1, by0, by1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    out = {}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(PAVING_PREFIX):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            o, e = a.get_actor_bounds(False)
            if o.x + e.x < bx0 or o.x - e.x > bx1 or o.y + e.y < by0 or o.y - e.y > by1:
                continue
            sm = c.get_editor_property("static_mesh")
            if not sm or not c.is_visible():
                continue
            dm = unreal.DynamicMesh()
            unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
                sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
            bvh = [x for x in unreal.GeometryScript_MeshSpatial.build_bvh_for_mesh(dm) if isinstance(x, unreal.GeometryScriptDynamicMeshBVH)][0]
            t = c.get_world_transform()
            inv = t.inverse()
            opts = unreal.GeometryScriptSpatialQueryOptions()
            for (px, py) in points:
                if (px, py) in out:
                    continue
                if not (o.x - e.x <= px <= o.x + e.x and o.y - e.y <= py <= o.y + e.y):
                    continue
                top = inv.transform_location(unreal.Vector(px, py, 20000))
                bot = inv.transform_location(unreal.Vector(px, py, -20000))
                d = bot - top
                ln = d.length()
                d = d / ln
                r = unreal.GeometryScript_MeshSpatial.find_nearest_ray_intersection_with_mesh(dm, bvh, top, d, opts)
                hit = [x for x in r if isinstance(x, unreal.GeometryScriptRayHitResult)][0]
                if hit.get_editor_property("hit"):
                    wp = t.transform_location(hit.get_editor_property("hit_position"))
                    out[(px, py)] = (lab, round(wp.z))
    return out


# ---------------------------------------------------------------------------------------------------------------
# 3rd request "地形を変形してもいいので、もう少し自然な形で": the gate was shifted 900 west of the river, so the river
# jogged around it. realign() moves the RIVER instead: the original terrain is copied sideways by SHIFT (the
# channel centre at the gate section is 850 east of the gate) over |v| <= FULL_V, easing back to the original bed
# by |v| = END_V. Only the channel and its bank slopes (below CHANNEL_Z) change; road ground is left alone.
# The west-bank Fill_* tiles must be rebuilt afterwards (town_fill pipeline), see HANDOFF §0.94.
REALIGN_BACKUP = os.path.join(HERE, "watergate_realign_backup.json")
SHIFT = 850.0
FULL_V = 2500.0
END_V = 6500.0
U_FULL = 3000.0
U_END = 4200.0
CHANNEL_Z = -50.0
WALL_OPS = [op for op in OPS if op[0] == "raise" and op[5] == -340.0]


def _ease(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def realign():
    g = _gate()
    l = g.get_actor_location()
    s = g.get_actor_scale3d().x
    yaw = math.radians(g.get_actor_rotation().yaw)
    ax, ay = math.cos(yaw), math.sin(yaw)
    bx, by = -math.sin(yaw), math.cos(yaw)
    r = 8600.0
    x0 = int(math.floor((l.x - r - ORIGIN) / STEP))
    y0 = int(math.floor((l.y - r - ORIGIN) / STEP))
    n = int(2 * r / STEP) + 2
    if os.path.exists(REALIGN_BACKUP):
        with open(REALIGN_BACKUP) as f:
            b = json.load(f)
        base = b["heights"]
        x0, y0, n = b["x0"], b["y0"], b["n"]
    else:
        base = list(unreal.LandscapeService.get_height_in_region(LAND, x0, y0, n, n))
        with open(REALIGN_BACKUP, "w") as f:
            json.dump({"x0": x0, "y0": y0, "n": n, "heights": base}, f)

    def orig(wx, wy):     # bilinear sample of the ORIGINAL terrain at a world point
        fx = (wx - ORIGIN) / STEP - x0
        fy = (wy - ORIGIN) / STEP - y0
        i, j = int(math.floor(fx)), int(math.floor(fy))
        if i < 0 or j < 0 or i + 1 >= n or j + 1 >= n:
            return None
        tx, ty = fx - i, fy - j
        h00, h10 = base[j * n + i], base[j * n + i + 1]
        h01, h11 = base[(j + 1) * n + i], base[(j + 1) * n + i + 1]
        return (h00 * (1 - tx) + h10 * tx) * (1 - ty) + (h01 * (1 - tx) + h11 * tx) * ty

    new = list(base)
    for j in range(n):
        for i in range(n):
            wx = ORIGIN + (x0 + i) * STEP
            wy = ORIGIN + (y0 + j) * STEP
            u = (wx - l.x) * ax + (wy - l.y) * ay
            v = (wx - l.x) * bx + (wy - l.y) * by
            k = (1.0 - _ease(FULL_V, END_V, abs(v))) * (1.0 - _ease(U_FULL, U_END, abs(u)))
            if k <= 0.0:
                continue
            d = SHIFT * k                    # sample from this far EAST (-u): the channel moves west by d
            h0 = base[j * n + i]
            w = orig(wx - d * ax, wy - d * ay)
            if w is None or (h0 > CHANNEL_Z and w > CHANNEL_Z):
                continue
            new[j * n + i] = w
    # seat the gate walls on the new banks
    for op in WALL_OPS:
        target, blend = op[5], op[6]
        for j in range(n):
            for i in range(n):
                wx = ORIGIN + (x0 + i) * STEP - l.x
                wy = ORIGIN + (y0 + j) * STEP - l.y
                u = wx * ax + wy * ay
                v = wx * bx + wy * by
                dd = _dist(u, v, op, s)
                if dd >= blend:
                    continue
                t = 1.0 if dd <= 0 else 0.5 + 0.5 * math.cos(math.pi * dd / blend)
                h = new[j * n + i]
                want = h + (target - h) * t
                if want > h:
                    new[j * n + i] = want
    ok = unreal.LandscapeService.set_height_in_region(LAND, x0, y0, n, n, new)
    raised = sum(1 for a, b2 in zip(base, new) if b2 - a > 1)
    lowered = sum(1 for a, b2 in zip(base, new) if a - b2 > 1)
    return {"ok": ok, "region": (x0, y0, n), "raised": raised, "lowered": lowered}


def realign_undo():
    with open(REALIGN_BACKUP) as f:
        d = json.load(f)
    return unreal.LandscapeService.set_height_in_region(LAND, d["x0"], d["y0"], d["n"], d["n"], d["heights"])


def update_ground_all(pad=9500.0):
    """re-sample ground_all.json (the town_fill planner's terrain) around the gate only, so the plan changes
    nowhere else"""
    p = os.path.join(HERE, "ground_all.json")
    gd = json.load(open(p))
    l = _gate().get_actor_location()
    st = gd["step"]
    cnt = 0
    for j in range(gd["h"]):
        y = gd["y0"] + j * st
        if abs(y - l.y) > pad:
            continue
        for i in range(gd["w"]):
            x = gd["x0"] + i * st
            if abs(x - l.x) > pad:
                continue
            r = unreal.LandscapeService.get_height_at_location(LAND, x, y)
            gd["z"][j * gd["w"] + i] = round(r.height, 1) if r.valid else None
            cnt += 1
    json.dump(gd, open(p, "w"))
    return cnt
