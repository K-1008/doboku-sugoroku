"""Request 36 (spec add-1): the defect pictures replace the stage-1 procedural defects.

    import defect_art as D
    D.material()        # M_BI_DefectTex: unlit, translucent, colour = texture RGB, opacity = texture alpha
    D.instances()       # MI_BI_Defect_0..3 re-parented to it, one picture each (GS DefectMIs keeps the same assets)

Textures (T_Defect_*) were imported to /Game/MiniGames/BridgeInspection/Textures with Default compression, sRGB,
mipmaps from the texture group, group World (spec add-1, section 2).
Type order = GS TypePoints / TypeNames: 0 rebar exposure, 1 spalling, 2 corrosion, 3 efflorescence.
"""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()

ROOT = "/Game/MiniGames/BridgeInspection"
MAT = ROOT + "/Materials"
TEX = ROOT + "/Textures"
PICS = ["T_Defect_RebarExposure", "T_Defect_Spalling", "T_Defect_Corrosion", "T_Defect_Efflorescence"]


def material():
    path = MAT + "/M_BI_DefectTex"
    if EAL.does_asset_exist(path):
        m = EAL.load_asset(path)
    else:
        m = AT.create_asset("M_BI_DefectTex", MAT, unreal.Material, unreal.MaterialFactoryNew())
        print("CREATED", path)
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    tx = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
    tx.set_editor_property("parameter_name", "DefectTex")
    tx.set_editor_property("texture", EAL.load_asset(TEX + "/" + PICS[0]))
    MEL.connect_material_property(tx, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(tx, "A", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    return EAL.save_asset(path)


def instances():
    parent = EAL.load_asset(MAT + "/M_BI_DefectTex")
    out = []
    for i, pic in enumerate(PICS):
        p = MAT + "/MI_BI_Defect_%d" % i
        mi = EAL.load_asset(p)
        MEL.set_material_instance_parent(mi, parent)
        MEL.set_material_instance_texture_parameter_value(mi, "DefectTex", EAL.load_asset(TEX + "/" + pic))
        EAL.save_asset(p)
        out.append((p, str(mi.get_editor_property("parent").get_name()),
                    MEL.get_material_instance_texture_parameter_value(mi, "DefectTex").get_name()))
    return out
