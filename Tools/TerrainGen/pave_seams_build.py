"""Build the seam / corner patches planned by pave_seams.py (2026-09-24). Runs in the editor.

  Seam_NNN    flat MI_Tile_Block slab UNDER the paving, filling a grass sliver between paved pieces
  SeamCorner_ asphalt slab ON TOP of street tiles that were fanned round a corner (their crossing edges showed)
Only adds actors (folder Town/Seams, meshes /Game/Doboroku/Map/Patches/Seams); clear() removes them all.

    import pave_seams_build as S; S.build(0, 40); S.build(40, 40); ...
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = "/Game/Doboroku/Map/Patches/Seams"
MAT = {"seam": "/Game/Doboroku/Map/Materials/CC/MI_Tile_Block",
       "corner": "/Game/Doboroku/Map/Materials/CC/M_Asphalt_Dark_Gray_Dark"}
UV = {"seam": 375.0, "corner": 1500.0}
LABEL = {"seam": "Seam_", "corner": "SeamCorner_"}
MIN_GROUND = -60.0


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else None


def _samples(poly, step=300.0):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    pts = [tuple(p) for p in poly]
    y = min(ys) + step / 2
    while y < max(ys):
        x = min(xs) + step / 2
        while x < max(xs):
            if _inside(poly, x, y):
                pts.append((x, y))
            x += step
        y += step
    return pts


def _inside(poly, x, y):
    c = False
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(tuple(LABEL.values())):
            eas.destroy_actor(a)
            n += 1
    return n


def build(start=0, count=40):
    plan = json.load(open(os.path.join(HERE, "pave_seams_plan.json")))["patches"]
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    have = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    mats = {k: al.load_asset(v) for k, v in MAT.items()}
    made, skipped = [], []
    for p in plan[start:start + count]:
        kind, poly = p["kind"], p["poly"]
        label = LABEL[kind] + p["name"].split("_", 1)[1]
        cx = sum(q[0] for q in poly) / len(poly)
        cy = sum(q[1] for q in poly) / len(poly)
        if kind == "seam":
            zs = [_ground(x, y) for x, y in _samples(poly)]
            zs = [z for z in zs if z is not None]
            if not zs or min(zs) < MIN_GROUND:
                skipped.append(label)
                continue
            z = max(zs) + 3.0
        else:
            z = p["ztop"] + 2.0
        dm = unreal.DynamicMesh()
        verts = [unreal.Vector2D(q[0] - cx, q[1] - cy) for q in poly]
        unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
            dm, unreal.GeometryScriptPrimitiveOptions(),
            unreal.Transform(unreal.Vector(0, 0, -20.0), unreal.Rotator(), unreal.Vector(1, 1, 1)), verts, 20.0, 0, True)
        s = UV[kind]
        unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
            dm, 0, unreal.Transform(unreal.Vector(-cx, -cy, 0), unreal.Rotator(yaw=p["yaw"]), unreal.Vector(s, s, 1.0)),
            unreal.GeometryScriptMeshSelection())
        path = DIR + "/SM_" + label
        if al.does_asset_exist(path):
            sm = al.load_asset(path)
            co = unreal.GeometryScriptCopyMeshToAssetOptions()
            co.set_editor_property("replace_materials", False)
            unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
        else:
            o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
            o.set_editor_property("enable_collision", False)
            sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
        sm.set_material(0, mats[kind])
        al.save_asset(path, False)
        a = have.get(label)
        if a is None:
            a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, z), unreal.Rotator())
            a.set_actor_label(label)
        a.modify()
        a.set_actor_location(unreal.Vector(cx, cy, z), False, False)
        a.set_folder_path("Town/Seams")
        a.set_editor_property("is_spatially_loaded", False)
        c = a.static_mesh_component
        c.set_static_mesh(sm)
        c.set_material(0, mats[kind])
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        made.append(a)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(made), skipped
