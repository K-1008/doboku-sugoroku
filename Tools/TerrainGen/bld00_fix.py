"""Right map, cells 8-9: the green-roof building Town_Bld_00 stood rotated 46 deg with its lot base
(Lot_Base_Bld_00) poking into the bakery's apron (2026-09-29). Now: building and lot square to the bakery
(yaw 0), moved east; a flat tile patch (Patch_OldLot_Bld00) paves the ground the old rotated base covered.

    import bld00_fix as B; B.apply()      # B.undo() restores from bld00_fix_backup.json
"""
import json
import math
import os

import unreal

import junction_fix as J

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "bld00_fix_backup.json")
NAMES = ["Town_Bld_00", "Lot_Base_Bld_00", "RM_Path_Bld00", "Town_Tree_15", "Resident_LeveeAfter"]
TILE = "/Game/Doboroku/Map/Materials/CC/MI_Tile_Block"

BLD = (-6100.0, 1850.0)
LOT = (-7640.0, -465.0, -4700.0, 5100.0)      # x0, y0, x1, y1
PATH_Y = 1150.0
PATH_X0, PATH_X1 = -11100.0, LOT[0]


def _acts():
    return {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def _rect(cx, cy, yaw, hx, hy):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]


def _tile_patch(name, poly, z, made):
    """flat MI_Tile_Block slab with world-aligned planar UVs (375 per repeat, like the Seam_ patches) + tangents"""
    al = unreal.EditorAssetLibrary
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    area = sum(J.cross(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
    pts = poly if area > 0 else list(reversed(poly))
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
        dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(unreal.Vector(0, 0, -20.0), unreal.Rotator(), unreal.Vector(1, 1, 1)),
        [unreal.Vector2D(p[0] - cx, p[1] - cy) for p in pts], 20.0, 0, True)
    unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
        dm, 0, unreal.Transform(unreal.Vector(-cx, -cy, 0), unreal.Rotator(), unreal.Vector(375.0, 375.0, 1.0)),
        unreal.GeometryScriptMeshSelection())
    path = J.PATCH_DIR + "/SM_Patch_" + name
    if al.does_asset_exist(path):
        sm = al.load_asset(path)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    bs = ses.get_lod_build_settings(sm, 0)
    bs.set_editor_property("recompute_tangents", True)
    ses.set_lod_build_settings(sm, 0, bs)
    sm.set_material(0, al.load_asset(TILE))
    al.save_asset(path, False)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = _acts().get("Patch_" + name)
    if a is None:
        a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, z), unreal.Rotator())
        a.set_actor_label("Patch_" + name)
    a.modify()
    a.set_actor_location(unreal.Vector(cx, cy, z), False, False)
    a.set_folder_path("Town/Patches")
    a.set_editor_property("is_spatially_loaded", False)
    c = a.static_mesh_component
    c.set_static_mesh(sm)
    c.set_material(0, al.load_asset(TILE))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    made.append(a)


def apply():
    A = _acts()
    keep = {}
    for n in NAMES:
        a = A[n]
        l, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
        keep[n] = {"loc": [l.x, l.y, l.z], "yaw": r.yaw, "scale": [s.x, s.y, s.z]}
    if not os.path.exists(BACKUP):
        json.dump(keep, open(BACKUP, "w"), indent=1)
    keep = json.load(open(BACKUP))
    made = []
    # pave the old rotated base footprint (cube 100 x scale)
    ob = keep["Lot_Base_Bld_00"]
    poly = _rect(ob["loc"][0], ob["loc"][1], ob["yaw"], 50.0 * ob["scale"][0] + 60, 50.0 * ob["scale"][1] + 60)
    zs = [_ground(x, y) for x, y in poly] + [_ground(ob["loc"][0], ob["loc"][1])]
    _tile_patch("OldLot_Bld00", poly, max(zs) + 3.0, made)
    # building + lot square to the bakery
    b = A["Town_Bld_00"]
    b.modify()
    b.set_actor_location_and_rotation(unreal.Vector(BLD[0], BLD[1], keep["Town_Bld_00"]["loc"][2]), unreal.Rotator(yaw=0.0), False, False)
    lot = A["Lot_Base_Bld_00"]
    lot.modify()
    lot.set_actor_location_and_rotation(unreal.Vector((LOT[0] + LOT[2]) / 2, (LOT[1] + LOT[3]) / 2, ob["loc"][2]),
                                        unreal.Rotator(yaw=0.0), False, False)
    lot.set_actor_scale3d(unreal.Vector((LOT[2] - LOT[0]) / 100.0, (LOT[3] - LOT[1]) / 100.0, ob["scale"][2]))
    # path from the street to the lot, straight along +X
    p = A["RM_Path_Bld00"]
    ps = keep["RM_Path_Bld00"]["scale"]
    p.modify()
    p.set_actor_location_and_rotation(unreal.Vector((PATH_X0 + PATH_X1) / 2, PATH_Y, keep["RM_Path_Bld00"]["loc"][2]),
                                      unreal.Rotator(yaw=90.0), False, False)
    p.set_actor_scale3d(unreal.Vector(ps[0], (PATH_X1 - PATH_X0) / 1500.0, ps[2]))
    t = A["Town_Tree_15"]
    t.modify()
    t.set_actor_location(unreal.Vector(-8050.0, 4600.0, _ground(-8050, 4600) - 30.0), False, False)
    r = A["Resident_LeveeAfter"]
    rl = keep["Resident_LeveeAfter"]["loc"]
    r.modify()
    r.set_actor_location(unreal.Vector(rl[0], -800.0, rl[2]), False, False)
    made += [b, lot, p, t, r]
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return [(round(x), round(y)) for x, y in poly]


def undo():
    keep = json.load(open(BACKUP))
    A = _acts()
    made = []
    for n, k in keep.items():
        a = A[n]
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(*k["loc"]), unreal.Rotator(yaw=k["yaw"]), False, False)
        a.set_actor_scale3d(unreal.Vector(*k["scale"]))
        made.append(a)
    p = A.get("Patch_OldLot_Bld00")
    if p:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(p)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
