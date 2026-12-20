import unreal, os, glob, time
S = r"C:\Users\kinosita\AppData\Local\Temp\claude\C--Users-kinosita-Documents-Unreal-Projects-doboroku-dev\c2b34114-cb66-41d5-b331-c7241ecc4228\scratchpad\models"
TABLE = [
 ("Breakwater_Lighthouse","breakwater_lighthouse_3d_model"),("Bridge_Normal","bridge_3d_model_"),("Bridge_Reinforced","bridge_v2_3d_model"),
 ("CityHall","city_hall_3d_model"),("Concrete_Seawall","concrete_seawall_3d_model"),("Dam_Normal","dam_3d_model"),("Dam_Gate","dam_gate_3d_model"),
 ("Building_Damaged_Concrete","damaged_concrete_building_3d_model"),("House_Damaged","damaged_house_3d_model"),("Harbor","harbor_port_3d_model"),
 ("House_B","houseB_3d_model"),("Lighthouse","lighthouse_3d_model"),("House_LowPoly","low_poly_house_model"),
 ("Apartment_LowPoly","low-poly_apartment_3d_model"),("Office_LowPoly_Normal","low-poly_office_building_3d_model"),
 ("Apartment_Modern","modern_apartment_building_3d_model"),("Building_Modern","modern_building_3d_model"),
 ("OfficeBuilding_Normal","office_building_3d_model_"),("OfficeBuilding_Reinforced","office_building_v2_3d_model"),
 ("Pier_Lighthouse","pier_with_lighthouse_3d_model"),("Port_ContainerYard","port_container_yard_3d_model"),
 ("House_Stylized","stylized_house_3d_model"),("TunnelEntrance","tunnel_entrance_3d_model"),("SewagePlant","industrial_plant_3d_model"),
 ("ConvenienceStore","ConvenienceStore"),("Bakery","Bakery"),("Guardrail","Guardrail"),("StopSign","StopSign"),
 ("WaterGate","WaterGateModel"),("Bridge_Reinforced2","BridgeReinforced2"),("Bridge_Damaged2","BridgeDamaged2")]
EAL = unreal.EditorAssetLibrary
def run(ids, src=None):
    base_dir = src or S
    for lid, folder in TABLE:
        if lid not in ids: continue
        dst = "/Game/Doboroku/Map/Models/" + lid
        sm_path = dst + "/SM_DT3D_" + lid
        if EAL.does_asset_exist(sm_path): print("SKIP", lid); continue
        obj = glob.glob(os.path.join(base_dir, folder, "*.obj"))[0]
        t = unreal.AssetImportTask(); t.filename = obj; t.destination_path = dst
        t.replace_existing = True; t.automated = True; t.save = True
        t0 = time.time(); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        for p in EAL.list_assets(dst, False, False):
            a = EAL.load_asset(p); cn = a.get_class().get_name(); base = p.rsplit("/",1)[0]
            if cn == "StaticMesh": EAL.rename_asset(p.split(".")[0], sm_path)
            elif cn == "MaterialInstanceConstant": EAL.rename_asset(p.split(".")[0], dst + "/MI_DT3D_" + lid)
        sm = EAL.load_asset(sm_path); b = sm.get_bounding_box()
        print("IMPORTED", lid, round(time.time()-t0,1), "s bbox", [round(v,2) for v in (b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)], "tris", sm.get_num_triangles(0))
