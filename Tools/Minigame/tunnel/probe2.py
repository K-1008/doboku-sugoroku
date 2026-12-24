import unreal, traceback, collections
L=[]
try:
    for n in ["/Game/Doboroku/Map/Foliage/FT_Tree_01","/Game/Doboroku/Map/Foliage/FT_Tree_02","/Game/Doboroku/Map/Foliage/FT_Tree_06","/Game/Doboroku/Map/Foliage/FT_Tree_07"]:
        f=unreal.load_asset(n); m=f.get_editor_property("mesh"); b=m.get_bounding_box(); L.append(f"{n} {m.get_path_name()} {m.get_num_triangles(0)} {[round(x) for x in b.min.to_tuple()]} {[round(x) for x in b.max.to_tuple()]} mats={[s.material_interface.get_path_name() for s in m.static_materials]}")
    for n in ["House_LowPoly","House_B","House_C","House_D","Bakery","ConvenienceStore"]:
        for a in unreal.EditorAssetLibrary.list_assets("/Game/Doboroku/Map/Models/"+n,True):
            o=unreal.load_asset(a)
            if isinstance(o,unreal.StaticMesh): b=o.get_bounding_box(); L.append(f"{a} {o.get_num_triangles(0)} {[round(x) for x in b.min.to_tuple()]} {[round(x) for x in b.max.to_tuple()]}")
    for i in range(1,5):
        m=unreal.load_asset(f"/Game/Doboroku/Characters/Result/P{i}/SK_Result_P{i}"); b=m.get_imported_bounds() if hasattr(m,"get_imported_bounds") else m.get_bounds(); L.append(f"P{i} ext={b.box_extent.to_tuple()} org={b.origin.to_tuple()}")
    from unreal import AssetRegistryHelpers
    for a in ["/Game/UI/T_MinigameResultBG","/Game/UI/T_RaceIntroBG"]:
        t=unreal.load_asset(a); L.append(f"{a} {t.blueprint_get_size_x()}x{t.blueprint_get_size_y()}")
except Exception: L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir()+"ChatRoles/minigame4/probe2.txt","w",encoding="utf-8").write("\n".join(L))
