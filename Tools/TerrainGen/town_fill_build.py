"""Build the draped town paving planned by town_fill.py (2026-09-24). Runs in the editor.

Actors Fill_<chunk> (folder Town/Fill), meshes /Game/Doboroku/Map/Patches/Fill/SM_Fill_<chunk>, MI_Tile_Block.
Every vertex = max ground around it + LIFT, but CAP_GAP under the paving piece that covers it.
Only adds actors; clear() removes them. clear_left_seams() removes the older Seam_* slabs this replaces.

    import town_fill_build as F; F.clear_left_seams(); F.build(0, 12); F.build(12, 12); ...
Right map (2026-09-25): actors FillR_<chunk>, plan town_fill_plan_right.json
    F.clear_right_seams(); F.build(0, 12, "right"); ...      F.clear("right") undoes it
"""
import json
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = "/Game/Doboroku/Map/Patches/Fill"
MAT = "/Game/Doboroku/Map/Materials/CC/MI_Tile_Block"
LABEL = "Fill_"
LIFT = 2.0
CAP_GAP = 1.5
PROBE = 60.0
UV_SIZE = 375.0
X_MIN = 3500.0
SIDES = {"left": ("Fill_", "town_fill_plan.json"), "right": ("FillR_", "town_fill_plan_right.json"),
         "all": ("Fill_", "town_fill_plan_all.json")}     # "all" (2026-09-25) replaces both: clear() + clear("right") first


def _g(x, y):
    r = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return r.height if r.valid else None


def set_tangents(sm):
    """GeometryScript meshes are built without tangents, so the tile material's normal map shaded them flat and
    the fill read lighter than the Band_* tiles next to it (2026-09-26 report). Recompute them like the pack's."""
    ss = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    b = ss.get_lod_build_settings(sm, 0)
    if not b.get_editor_property("recompute_tangents"):
        b.set_editor_property("recompute_tangents", True)
        ss.set_lod_build_settings(sm, 0, b)


def fix_tangents(folder="/Game/Doboroku/Map/Patches", start=0, count=60):
    """recompute_tangents on every mesh under folder (recursive); returns how many were changed"""
    al = unreal.EditorAssetLibrary
    ss = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    paths = sorted(p for p in al.list_assets(folder, True, False) if "/SM_" in p)
    n = 0
    for p in paths[start:start + count]:
        sm = al.load_asset(p)
        if isinstance(sm, unreal.StaticMesh) and not ss.get_lod_build_settings(sm, 0).get_editor_property("recompute_tangents"):
            set_tangents(sm)
            al.save_asset(p.split(".")[0], False)
            n += 1
    return n, len(paths)


def clear(side="left"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(SIDES[side][0])]
    for a in gone:
        eas.destroy_actor(a)
    return len(gone)


def clear_left_seams():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in eas.get_all_level_actors()
            if a.get_actor_label().startswith("Seam_") and a.get_actor_location().x > X_MIN]
    for a in gone:
        eas.destroy_actor(a)
    return len(gone)


def clear_right_seams():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in eas.get_all_level_actors()
            if a.get_actor_label().startswith("Seam_") and a.get_actor_location().x < X_MIN]
    for a in gone:
        eas.destroy_actor(a)
    return len(gone)


def build(start=0, count=12, side="left"):
    prefix, plan_name = SIDES[side]
    plan = json.load(open(os.path.join(HERE, plan_name)))
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    have = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    mat = al.load_asset(MAT)
    made = []
    for ch in plan["chunks"][start:start + count]:
        yaw = ch.get("yaw", plan["yaw"])
        label = prefix + ch["name"]
        vs = ch["verts"]
        cx = sum(v[0] for v in vs) / len(vs)
        cy = sum(v[1] for v in vs) / len(vs)
        pts = []
        for x, y, cap in vs:
            zs = [z for z in (_g(x, y), _g(x + PROBE, y), _g(x - PROBE, y), _g(x, y + PROBE), _g(x, y - PROBE))
                  if z is not None]
            z = (max(zs) if zs else 0.0) + LIFT
            if cap is not None:
                z = min(z, cap - CAP_GAP)
            pts.append(unreal.Vector(x - cx, y - cy, z))
        dm = None
        for flip in (False, True):          # keep the winding whose face normal points up
            dm = unreal.DynamicMesh()
            unreal.GeometryScript_MeshEdits.add_vertices_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_vector_list(pts))
            tris = [unreal.IntVector(t[0], t[2], t[1]) if flip else unreal.IntVector(t[0], t[1], t[2]) for t in ch["tris"]]
            unreal.GeometryScript_MeshEdits.add_triangles_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_triangle_list(tris))
            nrm = unreal.GeometryScript_MeshQueries.get_triangle_face_normal(dm, 0)
            nrm = nrm[0] if isinstance(nrm, tuple) else nrm
            if nrm.z > 0:
                break
        unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
        unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
            dm, 0, unreal.Transform(unreal.Vector(-cx, -cy, 0), unreal.Rotator(yaw=yaw), unreal.Vector(UV_SIZE, UV_SIZE, 1.0)),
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
        sm.set_material(0, mat)
        set_tangents(sm)
        al.save_asset(path, False)
        a = have.get(label)
        if a is None:
            a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, 0), unreal.Rotator())
            a.set_actor_label(label)
        a.modify()
        a.set_actor_location(unreal.Vector(cx, cy, 0), False, False)
        a.set_folder_path("Town/Fill")
        a.set_editor_property("is_spatially_loaded", False)
        c = a.static_mesh_component
        c.set_static_mesh(sm)
        c.set_material(0, mat)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        made.append(a)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(made)
