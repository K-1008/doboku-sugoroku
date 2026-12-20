"""Close carriageway dead ends by continuing the road (2026-09-25). Runs in the editor.

link(end_no, gap) continues the piece of open end <end_no> (road_ends.json) by <gap> along its heading with copies of
the same mesh / material / width: 1500-long pieces, the last one shortened so it stops at the edge of the road it
meets. The top runs straight from the source piece's top to the top of the piece it meets. Terrain that would poke
through the new piece is lowered to 12 below its top (backup: road_link_backup.json, one entry per link).
New actors: Link_<no>_<i> (folder Town/Links, always loaded). undo(no) deletes them and restores the terrain.

    import road_link_build as L; L.link(24, 2300)
    L.segment("E", ax, ay, bx, by, "Town_Street_011", top_a, top_b)     # free segment between two points
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PIECE = 1500.0
OVERLAP = 20.0                 # new pieces reach this far into the source / target so no seam shows
TERRAIN_BELOW_TOP = 12.0
BACKUP = os.path.join(HERE, "road_link_backup.json")
CUT_SLOPE = 1.0                # cut banks beside a road: 45 degrees
MAX_CUT = 700.0


def _copy_materials(src_comp, dst_comp):
    """every slot: the street tiles have several, and a default material washes out white here"""
    for i in range(src_comp.get_num_materials()):
        dst_comp.set_material(i, src_comp.get_material(i))


def _top(a):
    o, e = a.get_actor_bounds(False)
    return o.z + e.z


def _load_backup():
    return json.load(open(BACKUP)) if os.path.exists(BACKUP) else {}


def link(no, gap, target_label=None):
    ends = json.load(open(os.path.join(HERE, "road_ends.json")))
    e = ends[no]
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    src = A[e["label"]]
    comp = src.static_mesh_component
    mesh, mat = comp.static_mesh, comp.get_material(0)
    rot = src.get_actor_rotation()
    scale = src.get_actor_scale3d()
    along_local_y = mesh.get_name() == "SM_road_009"      # road_009: length along local Y; tiles are square
    dx, dy = e["dir"]
    b = mesh.get_bounds()
    half_len = b.box_extent.y if along_local_y else b.box_extent.x
    top0 = _top(src)
    top1 = _top(A[target_label]) if target_label else top0
    zoff = top0 - src.get_actor_location().z               # actor z -> top
    n = max(1, int(math.ceil((gap - 1.0) / PIECE)))
    total = gap + 2 * OVERLAP
    made = []
    for i in range(n):
        s0 = -OVERLAP + i * total / n
        s1 = -OVERLAP + (i + 1) * total / n
        mid = 0.5 * (s0 + s1)
        t = max(0.0, min(1.0, mid / max(gap, 1.0)))
        top = top0 + (top1 - top0) * t
        x, y = e["x"] + dx * mid, e["y"] + dy * mid
        label = "Link_%d_%d" % (no, i)
        a = A.get(label) or eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, top - zoff), rot)
        a.modify()
        a.set_actor_label(label)
        # tiles are square: choose the local axis that lies along the heading
        sc = unreal.Vector(scale.x, scale.y, scale.z)
        seg = (s1 - s0) / (2.0 * half_len)
        if along_local_y:
            sc.y = seg
        else:
            r = math.radians(rot.yaw)
            if abs(math.cos(r) * dx + math.sin(r) * dy) > 0.7:
                sc.x = seg
            else:
                sc.y = seg
        a.set_actor_location_and_rotation(unreal.Vector(x, y, top - zoff), rot, False, False)
        a.set_actor_scale3d(sc)
        _copy_materials(comp, a.static_mesh_component)
        a.set_folder_path("Town/Links")
        a.set_editor_property("is_spatially_loaded", False)
        made.append(a)
    width = (b.box_extent.x * scale.x) if along_local_y else b.box_extent.x * scale.x
    low = grade(str(no), e["x"], e["y"], dx, dy, gap, width, top0, top1)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    print("CREATED", [a.get_actor_label() for a in made], "from", e["label"], "gap", gap,
          "top", round(top0), "->", round(top1), "terrain lowered", low)
    return made


def grade(key, x0, y0, dx, dy, length, half_w, top0, top1, slope=CUT_SLOPE):
    """lower the terrain along a road: under it to TERRAIN_BELOW_TOP below its top, and outside it back up to the
    old ground with a cut slope (rise per run). Heights only go down. Backup stored under <key>."""
    reach = half_w + 100 + MAX_CUT / slope
    xs = [x0 + dx * s - dy * w for s in (-OVERLAP, length + OVERLAP) for w in (-reach, reach)]
    ys = [y0 + dy * s + dx * w for s in (-OVERLAP, length + OVERLAP) for w in (-reach, reach)]
    ix0, iy0 = int((min(xs) + 100800) // 100) - 1, int((min(ys) + 100800) // 100) - 1
    nx, ny = int((max(xs) - min(xs)) // 100) + 4, int((max(ys) - min(ys)) // 100) + 4
    h = unreal.LandscapeService.get_height_in_region("Landscape", ix0, iy0, nx, ny)
    bk = _load_backup()
    if key not in bk:
        bk[key] = {"ix0": ix0, "iy0": iy0, "nx": nx, "ny": ny, "h": [round(v, 2) for v in h]}
        json.dump(bk, open(BACKUP, "w"))
    new, low = list(h), 0
    for k in range(nx * ny):
        wx, wy = -100800 + (ix0 + k % nx) * 100.0, -100800 + (iy0 + k // nx) * 100.0
        s = (wx - x0) * dx + (wy - y0) * dy
        w = abs(-(wx - x0) * dy + (wy - y0) * dx)
        if not (-OVERLAP <= s <= length + OVERLAP) or w > reach:
            continue
        top = top0 + (top1 - top0) * max(0.0, min(1.0, s / max(length, 1.0)))
        cap = top - TERRAIN_BELOW_TOP + max(0.0, w - half_w - 100) * slope
        if new[k] > cap:
            new[k] = cap
            low += 1
    if low:
        unreal.LandscapeService.set_height_in_region("Landscape", ix0, iy0, nx, ny, new)
    return low


def segment(key, ax, ay, bx, by, src_label, top_a, top_b, z_bias=-2.0):
    """street tiles from A to B (centre line), copied from src_label (a SM_Set_B_Tiles_01 tile), each end carried
    half a tile past A / B so the corner squares of the streets it joins are covered. z_bias keeps it just under
    the street tiles it overlaps (no z-fighting)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    src = A[src_label]
    comp = src.static_mesh_component
    mesh, mat = comp.static_mesh, comp.get_material(0)
    half = mesh.get_bounds().box_extent.x * src.get_actor_scale3d().x
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    sx, sy = ax - dx * half, ay - dy * half
    total = L + 2 * half
    n = max(1, int(math.ceil(total / PIECE - 1e-6)))
    yaw = math.degrees(math.atan2(dy, dx))
    zoff = _top(src) - src.get_actor_location().z
    made = []
    for i in range(n):
        mid = (i + 0.5) * total / n
        top = top_a + (top_b - top_a) * max(0.0, min(1.0, (mid - half) / L)) + z_bias
        x, y = sx + dx * mid, sy + dy * mid
        label = "Link_%s_%d" % (key, i)
        a = A.get(label) or eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, top - zoff), unreal.Rotator(yaw=yaw))
        a.modify()
        a.set_actor_label(label)
        a.set_actor_location_and_rotation(unreal.Vector(x, y, top - zoff), unreal.Rotator(yaw=yaw), False, False)
        sc = src.get_actor_scale3d()
        a.set_actor_scale3d(unreal.Vector(sc.x * (total / n) / (2 * half), sc.y, sc.z))
        _copy_materials(comp, a.static_mesh_component)
        a.set_folder_path("Town/Links")
        a.set_editor_property("is_spatially_loaded", False)
        made.append(a)
    low = grade(key, sx, sy, dx, dy, total, half, top_a, top_b)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    print("CREATED", [a.get_actor_label() for a in made], "len", round(L), "terrain lowered", low)
    return made


def polyline(prefix, plan_file, src_label, folder="Town/Road"):
    """SM_road_009 pieces from a plan of straight chords [{a, b, len, yaw, top}] (goal_road.py), copied from
    src_label (width, materials). Terrain under each piece is graded like link()."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    src = A[src_label]
    comp = src.static_mesh_component
    mesh = comp.static_mesh
    half_len = mesh.get_bounds().box_extent.y
    half_w = mesh.get_bounds().box_extent.x * src.get_actor_scale3d().x
    zoff = _top(src) - src.get_actor_location().z
    plan = json.load(open(os.path.join(HERE, plan_file)))
    made, low = [], 0
    for i, p in enumerate(plan):
        (ax, ay), (bx, by) = p["a"], p["b"]
        cx, cy = 0.5 * (ax + bx), 0.5 * (ay + by)
        label = "%s%02d" % (prefix, i)
        loc = unreal.Vector(cx, cy, p["top"] - zoff)
        rot = unreal.Rotator(yaw=p["yaw"] - 90.0)
        a = A.get(label) or eas.spawn_actor_from_object(mesh, loc, rot)
        a.modify()
        a.set_actor_label(label)
        a.set_actor_location_and_rotation(loc, rot, False, False)
        sc = src.get_actor_scale3d()
        a.set_actor_scale3d(unreal.Vector(sc.x, p["len"] / (2 * half_len), sc.z))
        _copy_materials(comp, a.static_mesh_component)
        a.set_folder_path(folder)
        a.set_editor_property("is_spatially_loaded", False)
        made.append(a)
        L = max(p["len"], 1.0)
        low += grade("%s%02d" % (prefix, i), ax, ay, (bx - ax) / L, (by - ay) / L, L, half_w, p["top"], p["top"])
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    print("CREATED", len(made), "pieces", prefix, "terrain lowered", low)
    return made


def undo(no):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("Link_%s_" % no):
            eas.destroy_actor(a)
    bk = _load_backup()
    if str(no) in bk:
        r = bk.pop(str(no))
        unreal.LandscapeService.set_height_in_region("Landscape", r["ix0"], r["iy0"], r["nx"], r["ny"], r["h"])
        json.dump(bk, open(BACKUP, "w"))
