"""Road paving show clean-up (2026-09-26). Runs in the editor.

1. The dead-end shoulder by cell 6 (Town_DirtShoulder_Paving) made the roller drive out and REVERSE back
   (FRollerTile.bBackGap). It is now paved from the start: its paved piece leaves the BuiltSwitch lists and stays
   visible, the dirt plane is deleted. RollerPathCount 13 -> 12.
2. Paved_Route_Gap / Paved_Route_CarDirt_06 were lane-marked SM_road_009 tiles joined to the flat asphalt strips
   (Strip_CarRoad_2_6 -> shoulder). They get flat asphalt unit meshes of the same kind (M_Asphalt_Dark_Gray_Dark,
   world-planar UV 1500 like road_strip), so the paved car road reads as one road.

Unit mesh: local x -750..750 (width), y -750..750 (length, the roller grows scale Y), top at z 0, skirt 60 on all
four sides; UVs baked for the actor's own yaw / scale so the texture lines up with the neighbouring strips.
Backup: paving_unify_backup.json.  undo() restores lists, meshes, materials, z (the deleted dirt plane is respawned).
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "paving_unify_backup.json")
ASPHALT = "/Game/Doboroku/Map/Materials/CC/M_Asphalt_Dark_Gray_Dark"
DIR = "/Game/Doboroku/Map/Patches/Strips"
SKIRT = 60.0
UV_SIZE = 1500.0
SWITCH = "BuiltSwitch_RoadPaving"
SHOULDER_PAVED = "Paved_Town_DirtShoulder_Paving"
SHOULDER_DIRT = "Town_DirtShoulder_Paving"
RETILE = {"Paved_Route_Gap": ("RouteGapPaved", 15.0), "Paved_Route_CarDirt_06": ("CarDirt06Paved", 24.0)}


def _acts():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def _smc(a):
    return a.get_component_by_class(unreal.StaticMeshComponent)


def unit_mesh(name, yaw, sy):
    """flat asphalt unit tile whose planar UVs match world space for an actor with this yaw and Y scale"""
    al = unreal.EditorAssetLibrary
    hw, hl = 750.0, 750.0 * sy                     # built in world size first, UV-projected, then unscaled
    verts, tris = [], []
    top = [(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)]
    for x, y in top:
        verts.append(unreal.Vector(x, y, 0.0))
    for x, y in top:
        verts.append(unreal.Vector(x, y, -SKIRT))
    tris += [(0, 2, 1), (0, 3, 2)]                 # top (winding fixed below if it faces down)
    for i in range(4):
        j = (i + 1) % 4
        tris += [(i, j, 4 + i), (j, 4 + j, 4 + i)]  # skirt
    dm = None
    for flip in (False, True):
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_MeshEdits.add_vertices_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_vector_list(verts))
        tl = [unreal.IntVector(t[0], t[2], t[1]) if flip else unreal.IntVector(*t) for t in tris]
        unreal.GeometryScript_MeshEdits.add_triangles_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_triangle_list(tl))
        nrm = unreal.GeometryScript_MeshQueries.get_triangle_face_normal(dm, 0)
        nrm = nrm[0] if isinstance(nrm, tuple) else nrm
        if nrm.z > 0:
            break
    # rotate into world orientation, project, rotate back, then scale the length back to one tile
    T = unreal.GeometryScript_MeshTransforms
    T.transform_mesh(dm, unreal.Transform(unreal.Vector(), unreal.Rotator(yaw=yaw), unreal.Vector(1, 1, 1)))
    so = unreal.GeometryScriptSplitNormalsOptions()
    so.set_editor_property("split_by_opening_angle", True)
    so.set_editor_property("opening_angle_deg", 30.0)
    unreal.GeometryScript_Normals.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())
    unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
        dm, 0, unreal.Transform(unreal.Vector(), unreal.Rotator(), unreal.Vector(UV_SIZE, UV_SIZE, 1.0)),
        unreal.GeometryScriptMeshSelection())
    T.transform_mesh(dm, unreal.Transform(unreal.Vector(), unreal.Rotator(yaw=-yaw), unreal.Vector(1, 1, 1)))
    T.transform_mesh(dm, unreal.Transform(unreal.Vector(), unreal.Rotator(), unreal.Vector(1, 1.0 / sy, 1)))
    path = DIR + "/SM_Strip_" + name
    if al.does_asset_exist(path):
        sm = al.load_asset(path)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        co.set_editor_property("enable_recompute_normals", False)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        o.set_editor_property("enable_recompute_normals", False)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    st = ses.get_lod_build_settings(sm, 0)
    st.set_editor_property("recompute_normals", False)
    st.set_editor_property("recompute_tangents", True)     # GeometryScript meshes: tangents or they shade flat
    ses.set_lod_build_settings(sm, 0, st)
    sm.set_material(0, al.load_asset(ASPHALT))
    al.save_asset(path, False)
    return sm


def backup():
    A = _acts()
    bs = A[SWITCH]
    d = {"rpc": bs.get_editor_property("roller_path_count"),
         "show": [a.get_actor_label() if a else None for a in bs.get_editor_property("show_when_built")],
         "hide": [a.get_actor_label() if a else None for a in bs.get_editor_property("hide_when_built")],
         "retile": {}}
    for n in RETILE:
        a = A[n]
        c = _smc(a)
        l = a.get_actor_location()
        d["retile"][n] = {"mesh": c.static_mesh.get_path_name(), "z": l.z,
                          "mats": [m.get_path_name() if m else None for m in c.get_materials()]}
    s = A[SHOULDER_DIRT]
    l, r, sc = s.get_actor_location(), s.get_actor_rotation(), s.get_actor_scale3d()
    c = _smc(s)
    d["dirt"] = {"mesh": c.static_mesh.get_path_name(), "loc": [l.x, l.y, l.z], "yaw": r.yaw,
                 "scale": [sc.x, sc.y, sc.z], "mats": [m.get_path_name() if m else None for m in c.get_materials()],
                 "folder": str(s.get_folder_path())}
    if not os.path.exists(BACKUP):
        with open(BACKUP, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    return d


def apply():
    backup()
    A = _acts()
    bs = A[SWITCH]
    bs.modify()
    show = list(bs.get_editor_property("show_when_built"))
    hide = list(bs.get_editor_property("hide_when_built"))
    ks = [i for i, a in enumerate(show) if a and a.get_actor_label() == SHOULDER_PAVED]
    if ks:                                          # idempotent: already removed on a re-run
        k = ks[0]
        assert hide[k] and hide[k].get_actor_label() == SHOULDER_DIRT
        del show[k]
        del hide[k]
        bs.set_editor_property("show_when_built", show)
        bs.set_editor_property("hide_when_built", hide)
        bs.set_editor_property("roller_path_count", bs.get_editor_property("roller_path_count") - 1)
        print("MODIFIED:", SWITCH, "removed index", k)

    p = A[SHOULDER_PAVED]
    p.modify()
    p.set_actor_hidden_in_game(False)
    p.set_is_temporarily_hidden_in_editor(False)
    print("MODIFIED:", SHOULDER_PAVED, "always visible")

    for n, (mesh_name, z) in RETILE.items():
        a = A[n]
        a.modify()
        c = _smc(a)
        c.modify()
        sm = unit_mesh(mesh_name, a.get_actor_rotation().yaw, a.get_actor_scale3d().y)
        c.set_static_mesh(sm)
        c.set_editor_property("override_materials", [])
        c.set_material(0, unreal.EditorAssetLibrary.load_asset(ASPHALT))
        l = a.get_actor_location()
        a.set_actor_location(unreal.Vector(l.x, l.y, z), False, False)
        print("MODIFIED:", n, "->", sm.get_name(), "z", z)

    pkgs = [bs.get_package(), p.get_package()] + [A[n].get_package() for n in RETILE]
    unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if SHOULDER_DIRT in A:
        eas.destroy_actor(A[SHOULDER_DIRT])
    print("DELETED:", SHOULDER_DIRT)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def undo():
    with open(BACKUP, encoding="utf-8") as f:
        d = json.load(f)
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = _acts()
    if SHOULDER_DIRT not in A:
        b = d["dirt"]
        s = eas.spawn_actor_from_object(al.load_asset(b["mesh"]), unreal.Vector(*b["loc"]), unreal.Rotator(yaw=b["yaw"]))
        s.set_actor_label(SHOULDER_DIRT)
        s.set_actor_scale3d(unreal.Vector(*b["scale"]))
        s.set_folder_path(b["folder"])
        s.set_editor_property("is_spatially_loaded", False)
        for i, m in enumerate(b["mats"]):
            _smc(s).set_material(i, al.load_asset(m))
        _smc(s).set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        A = _acts()
    bs = A[SWITCH]
    bs.modify()
    bs.set_editor_property("show_when_built", [A[n] if n else None for n in d["show"]])
    bs.set_editor_property("hide_when_built", [A[n] if n else None for n in d["hide"]])
    bs.set_editor_property("roller_path_count", d["rpc"])
    for n, r in d["retile"].items():
        a = A[n]
        a.modify()
        c = _smc(a)
        c.set_static_mesh(al.load_asset(r["mesh"]))
        for i, m in enumerate(r["mats"]):
            c.set_material(i, al.load_asset(m))
        l = a.get_actor_location()
        a.set_actor_location(unreal.Vector(l.x, l.y, r["z"]), False, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
