import unreal
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
# nominal size (UU) baked into each Tripo mesh; actors then use scale ~1 and yaw only
SIZE = {"House_B": 2850, "House_LowPoly": 2850, "House_Stylized": 2850, "House_Damaged": 2850,
        "Apartment_LowPoly": 4500, "Apartment_Modern": 4500,
        "Office_LowPoly_Normal": 4750, "OfficeBuilding_Normal": 4750, "OfficeBuilding_Reinforced": 4750,
        "Building_Modern": 4750, "Building_Damaged_Concrete": 4750, "CityHall": 5000,
        "Harbor": 12000, "Breakwater_Lighthouse": 8500, "Lighthouse": 5000, "TunnelEntrance": 5000,
        "Pier_Lighthouse": 8000, "Port_ContainerYard": 10000, "Concrete_Seawall": 8000,
        "Bridge_Normal": 10000, "Bridge_Reinforced": 10000, "Bridge_Reinforced2": 10000, "Bridge_Damaged2": 10000, "Dam_Normal": 15000, "Dam_Gate": 15000, "SewagePlant": 9000,
        "ConvenienceStore": 4200, "Bakery": 3000, "Guardrail": 1500, "StopSign": 1300, "WaterGate": 7300}
BASE = unreal.load_asset("/Game/Doboroku/Map/Materials/M_DT3D")
def bake(lid):
    d = "/Game/Doboroku/Map/Models/" + lid; path = d + "/SM_DT3D_" + lid
    sm = unreal.load_asset(path); size = SIZE[lid]
    if EAL.get_metadata_tag(sm, "DT3D_BakedSize") != str(size):
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        unreal.GeometryScript_MeshTransforms.transform_mesh(dm, unreal.Transform(unreal.Vector(0,0,0), unreal.Rotator(roll=90, pitch=0, yaw=0), unreal.Vector(size,size,size)))
        w = unreal.GeometryScriptCopyMeshToAssetOptions(); w.set_editor_property("replace_materials", False)
        w.set_editor_property("enable_recompute_normals", False); w.set_editor_property("enable_recompute_tangents", True)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, w, unreal.GeometryScriptMeshWriteLOD())
        EAL.set_metadata_tag(sm, "DT3D_BakedSize", str(size))
    # material: M_DT3D child with this model's base color texture
    tex = [p for p in EAL.list_assets(d, False, False) if "basecolor" in p.lower()]
    mip = d + "/MIG_DT3D_" + lid
    mi = EAL.load_asset(mip) if EAL.does_asset_exist(mip) else unreal.AssetToolsHelpers.get_asset_tools().create_asset("MIG_DT3D_" + lid, d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, BASE)
    MEL.set_material_instance_texture_parameter_value(mi, "BaseColorMap", EAL.load_asset(tex[0]))
    EAL.save_loaded_asset(mi)
    for i in range(len(sm.static_materials)): sm.set_material(i, mi)
    EAL.save_loaded_asset(sm)
    b = sm.get_bounding_box()
    print("BAKED", lid, size, "parent", mi.get_editor_property("parent").get_name(), [round(v) for v in (b.max.x-b.min.x, b.max.y-b.min.y, b.min.z, b.max.z)])
