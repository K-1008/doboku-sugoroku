"""Import the Tripo FBX models (住宅B/C/D, 擁壁) and bake their real size into the asset.

Unlike the OBJ batch handled by import_models.py + bake_models.py, these FBX arrive ALREADY Z-up and
at 100 UU, so the bake is a uniform scale only (no roll 90). Texture names differ per export flavour:
  *.fbx + *.fbm/<名前>_basecolor.JPEG   (住宅B/C)
  base_basic_pbr.fbx + texture_diffuse.png (住宅D / 擁壁)
Both are matched by the "basecolor|diffuse" filter below.

Run inside the editor (execute_python_code). Import and bake are SLOW - call imp()/bake_fbx() one
model per MCP call or the 30 s timeout hits (the work still finishes; just re-read the asset after).
"""
import unreal, os, time

SRC = r"<extracted zips folder>"        # one subfolder per model
TABLE = [                               # (logical id, subfolder, fbx file, baked size UU)
    ("House_B2",      "HouseB_new",    "tripo_convert_495cf837-b46b-4074-ae96-6b2ccaa82f82.fbx", 2850),
    ("House_C",       "HouseC_new",    "tripo_convert_384faba0-0afe-41e7-bb18-f2aed3aa6201.fbx", 2850),
    ("House_D",       "HouseD_new",    "base_basic_pbr.fbx",                                     2850),
    ("RetainingWall", "RetainingWall", "base_basic_pbr.fbx",                                     6000),
]
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary


def imp(lid, folder, fbxname):
    dst = "/Game/Doboroku/Map/Models/" + lid
    sm_path = dst + "/SM_DT3D_" + lid
    if EAL.does_asset_exist(sm_path):
        print("SKIP", lid); return
    opt = unreal.FbxImportUI()
    opt.set_editor_property("automated_import_should_detect_type", False)
    opt.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    opt.set_editor_property("import_mesh", True)
    opt.set_editor_property("import_as_skeletal", False)
    opt.set_editor_property("import_materials", True)
    opt.set_editor_property("import_textures", True)
    opt.static_mesh_import_data.set_editor_property("combine_meshes", True)
    opt.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, folder, fbxname); t.destination_path = dst
    t.replace_existing = True; t.automated = True; t.save = True; t.options = opt
    t0 = time.time()
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    for p in list(EAL.list_assets(dst, True, False)):
        if EAL.load_asset(p).get_class().get_name() == "StaticMesh":
            EAL.rename_asset(p.split(".")[0], sm_path)
    sm = EAL.load_asset(sm_path); b = sm.get_bounding_box()
    print("IMPORTED", lid, round(time.time()-t0, 1), "s bbox",
          [round(v, 2) for v in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)],
          "tris", sm.get_num_triangles(0))


def bake_fbx(lid, size):
    """Scale the mesh to its real size and give it a MIG_DT3D_* child of M_DT3D. Nanite on: these
    meshes are 120k-500k triangles, 15-130x the older low-poly OBJ houses."""
    d = "/Game/Doboroku/Map/Models/" + lid
    sm = unreal.load_asset(d + "/SM_DT3D_" + lid)
    if EAL.get_metadata_tag(sm, "DT3D_BakedSize") != str(size):
        b = sm.get_bounding_box()
        s = size / max(b.max.x - b.min.x, b.max.y - b.min.y)
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
            sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        unreal.GeometryScript_MeshTransforms.transform_mesh(
            dm, unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(s, s, s)))
        w = unreal.GeometryScriptCopyMeshToAssetOptions()
        w.set_editor_property("replace_materials", False)
        w.set_editor_property("enable_recompute_normals", False)
        w.set_editor_property("enable_recompute_tangents", True)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, w, unreal.GeometryScriptMeshWriteLOD())
        EAL.set_metadata_tag(sm, "DT3D_BakedSize", str(size))
    tex = [p for p in EAL.list_assets(d, False, False) if "basecolor" in p.lower() or "diffuse" in p.lower()]
    mip = d + "/MIG_DT3D_" + lid
    mi = EAL.load_asset(mip) if EAL.does_asset_exist(mip) else \
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "MIG_DT3D_" + lid, d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, unreal.load_asset("/Game/Doboroku/Map/Materials/M_DT3D"))
    MEL.set_material_instance_texture_parameter_value(mi, "BaseColorMap", EAL.load_asset(tex[0]))
    EAL.save_loaded_asset(mi)
    for i in range(len(sm.static_materials)):
        sm.set_material(i, mi)
    ns = sm.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", True)
    sm.set_editor_property("nanite_settings", ns)
    EAL.save_loaded_asset(sm)
    b = sm.get_bounding_box()
    print("BAKED", lid, size, [round(v) for v in (b.max.x-b.min.x, b.max.y-b.min.y, b.min.z, b.max.z)])
