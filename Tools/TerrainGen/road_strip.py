"""Seamless road strips (2026-09-25). Runs in the editor.

A road is ONE mesh along a centre-line polyline: flat asphalt top (same material as the street tiles) that follows
the given heights, mitered at the polyline's corners, with a skirt hanging SKIRT below both edges. There are no
tile joints, so bends and long runs read as one road.

  strip(name, pts, zs, half_w=750)   pts: [(x, y)], zs: top height per point (same length)
Actors Strip_<name> (folder Town/Strips, always loaded), meshes /Game/Doboroku/Map/Patches/Strips/SM_Strip_<name>.
"""
import math

import unreal

ASPHALT = "/Game/Doboroku/Map/Materials/CC/M_Asphalt_Dark_Gray_Dark"
DIR = "/Game/Doboroku/Map/Patches/Strips"
SKIRT = 60.0
STEP = 300.0
UV_SIZE = 1500.0


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return dx / L, dy / L, L


def densify(pts, zs):
    """points every <= STEP along the polyline; each keeps the index of the original vertex (or -1)"""
    out = []
    for i in range(len(pts) - 1):
        dx, dy, L = _unit(pts[i], pts[i + 1])
        n = max(1, int(math.ceil(L / STEP)))
        for k in range(n):
            t = k / n
            out.append((pts[i][0] + dx * L * t, pts[i][1] + dy * L * t, zs[i] + (zs[i + 1] - zs[i]) * t, i if k == 0 else -1))
    out.append((pts[-1][0], pts[-1][1], zs[-1], len(pts) - 1))
    return out


def edges(pts, half_w):
    """left / right edge offset (mitered) for every densified point"""
    segs = [_unit(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]

    def offset(k, seg_idx, at_vertex):
        d = segs[seg_idx]
        n = (-d[1], d[0])
        if at_vertex and 0 < k < len(pts) - 1:
            a, b = segs[k - 1], segs[k]
            na, nb = (-a[1], a[0]), (-b[1], b[0])
            m = (na[0] + nb[0], na[1] + nb[1])
            ml = math.hypot(*m)
            m = (m[0] / ml, m[1] / ml)
            c = m[0] * na[0] + m[1] * na[1]
            return m[0] * half_w / c, m[1] * half_w / c
        return n[0] * half_w, n[1] * half_w
    return offset, segs


def hard_normals(dm):
    """split normals at the top / skirt edge: the top vertices are shared with the skirt, and smooth normals tilt
    the whole top outwards, which renders the road darker than the street tiles next to it"""
    so = unreal.GeometryScriptSplitNormalsOptions()
    so.set_editor_property("split_by_opening_angle", True)
    so.set_editor_property("opening_angle_deg", 30.0)
    unreal.GeometryScript_Normals.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())


def refix(path):
    """re-apply hard normals + tangents to an existing strip mesh asset"""
    al = unreal.EditorAssetLibrary
    sm = al.load_asset(path)
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    hard_normals(dm)
    co = unreal.GeometryScriptCopyMeshToAssetOptions()
    co.set_editor_property("replace_materials", False)
    co.set_editor_property("enable_recompute_normals", False)
    co.set_editor_property("enable_recompute_tangents", True)
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    st = ses.get_lod_build_settings(sm, 0)
    st.set_editor_property("recompute_normals", False)
    st.set_editor_property("recompute_tangents", True)
    ses.set_lod_build_settings(sm, 0, st)
    al.save_asset(path, False)


def strip(name, pts, zs, half_w=750.0, made=None):
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    offset, segs = edges(pts, half_w)
    dense = densify(pts, zs)
    cx = sum(p[0] for p in dense) / len(dense)
    cy = sum(p[1] for p in dense) / len(dense)
    L, R, LS, RS = [], [], [], []
    seg = 0
    for x, y, z, vi in dense:
        if vi >= 0:
            seg = min(vi, len(segs) - 1)
        ox, oy = offset(vi if vi >= 0 else 0, seg, vi >= 0)
        L.append(unreal.Vector(x + ox - cx, y + oy - cy, z))
        R.append(unreal.Vector(x - ox - cx, y - oy - cy, z))
        LS.append(unreal.Vector(x + ox - cx, y + oy - cy, z - SKIRT))
        RS.append(unreal.Vector(x - ox - cx, y - oy - cy, z - SKIRT))
    n = len(dense)
    verts = L + R + LS + RS             # indices: L 0..n-1, R n..2n-1, LS 2n.., RS 3n..
    tris = []
    for i in range(n - 1):
        l0, l1, r0, r1 = i, i + 1, n + i, n + i + 1
        tris += [(l0, r0, l1), (l1, r0, r1)]                             # top
        a0, a1 = 2 * n + i, 2 * n + i + 1
        tris += [(l0, l1, a0), (l1, a1, a0)]                             # left skirt
        b0, b1 = 3 * n + i, 3 * n + i + 1
        tris += [(r0, b0, r1), (r1, b0, b1)]                             # right skirt
    dm = None
    for flip in (False, True):                                           # keep the winding whose top faces up
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_MeshEdits.add_vertices_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_vector_list(verts))
        tl = [unreal.IntVector(t[0], t[2], t[1]) if flip else unreal.IntVector(*t) for t in tris]
        unreal.GeometryScript_MeshEdits.add_triangles_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_triangle_list(tl))
        nrm = unreal.GeometryScript_MeshQueries.get_triangle_face_normal(dm, 0)
        nrm = nrm[0] if isinstance(nrm, tuple) else nrm
        if nrm.z > 0:
            break
    hard_normals(dm)
    unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
        dm, 0, unreal.Transform(unreal.Vector(-cx, -cy, 0), unreal.Rotator(), unreal.Vector(UV_SIZE, UV_SIZE, 1.0)),
        unreal.GeometryScriptMeshSelection())
    path = DIR + "/SM_Strip_" + name
    if al.does_asset_exist(path):
        sm = al.load_asset(path)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    bs = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    st = bs.get_lod_build_settings(sm, 0)
    st.set_editor_property("recompute_tangents", True)
    bs.set_lod_build_settings(sm, 0, st)
    sm.set_material(0, al.load_asset(ASPHALT))
    al.save_asset(path, False)
    label = "Strip_" + name
    a = {x.get_actor_label(): x for x in eas.get_all_level_actors()}.get(label)
    if a is None:
        a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, 0), unreal.Rotator())
        a.set_actor_label(label)
    a.modify()
    a.static_mesh_component.set_static_mesh(sm)
    a.set_actor_location(unreal.Vector(cx, cy, 0), False, False)
    a.set_folder_path("Town/Strips")
    a.set_editor_property("is_spatially_loaded", False)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
    if made is not None:
        made.append(a)
    print("CREATED", label, "points", n, "len", round(sum(s[2] for s in segs)))
    return a
