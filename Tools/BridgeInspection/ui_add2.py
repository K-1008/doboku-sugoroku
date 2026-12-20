"""Spec add-2 (2026-09-28): magnifiers, background, new bridge / defect pictures, camera 63 px higher.

    import ui_add2 as A
    A.imports()        # 5 magnifiers (UI), background (World), re-import the bridge picture and the 4 defects in place
    A.camera()         # BI_Camera Z + GS CamZ -> CAM_Z; candidates recomputed with build_level (CAM_Z there too)
    A.background()     # M_BI_Background (+MI), BI_Background board filling the camera view; placeholders hidden
Source files are in SourceArt/BridgeInspection/ (NOT the old SourceArt/BridgeInspection/UI/).
"""
import unreal

import build_level as L

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

SRC = "C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/SourceArt/BridgeInspection/"
ROOT = "/Game/MiniGames/BridgeInspection"
UI = ROOT + "/UI"
TEX = ROOT + "/Textures"
MAT = ROOT + "/Materials"
GS = ROOT + "/Blueprints/BP_GS_BridgeInspection"
MAGS = ["T_BI_Magnifier_1P", "T_BI_Magnifier_2P", "T_BI_Magnifier_3P", "T_BI_Magnifier_4P", "T_BI_Magnifier_Miss"]
DEFECTS = ["T_Defect_RebarExposure", "T_Defect_Spalling", "T_Defect_Corrosion", "T_Defect_Efflorescence"]
CAM_Z = 634.5             # spec add-2 section 3 (was 801.5): ground Z 0 at screen y 780
PLACEHOLDERS = ("BI_GroundL", "BI_GroundR", "BI_GrassL", "BI_GrassR", "BI_RiverBed", "BI_River", "BI_Sky")
BG_Y = -1000.0            # behind the 2D picture board (Y 240) and the defects (Y 250..385), in front of BI_Sky


def _import(src, dst_path, name, replace=True):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", src)
    t.set_editor_property("destination_path", dst_path)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", replace)
    t.set_editor_property("save", False)
    AT.import_asset_tasks([t])
    return list(t.get_editor_property("imported_object_paths"))


def _set(tex, **kw):
    for k, v in kw.items():
        tex.set_editor_property(k, v)


def imports():
    out = []
    for n in MAGS:
        out += _import(SRC + n + ".png", UI, n)
        t = EAL.load_asset(UI + "/" + n)
        _set(t, compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,
             mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, srgb=True)
        EAL.save_asset(UI + "/" + n, only_if_is_dirty=False)
    out += _import(SRC + "T_BI_Background.png", TEX, "T_BI_Background")
    t = EAL.load_asset(TEX + "/T_BI_Background")
    _set(t, compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD,
         mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, srgb=True)
    EAL.save_asset(TEX + "/T_BI_Background", only_if_is_dirty=False)
    # in place: keep each asset's own settings, only the pixels change
    for src, name in [("Ref_BridgeSide_Real.png", "T_BI_RefBridgeSide_Real")] + [("Defects/%s.png" % d, d) for d in DEFECTS]:
        t = EAL.load_asset(TEX + "/" + name)
        keep = {k: t.get_editor_property(k) for k in ("compression_settings", "srgb", "lod_group", "mip_gen_settings", "never_stream")}
        out += _import(SRC + src, TEX, name)
        t = EAL.load_asset(TEX + "/" + name)
        _set(t, **keep)
        EAL.save_asset(TEX + "/" + name, only_if_is_dirty=False)
    return out


def camera():
    cam = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == "BI_Camera"][0]
    l = cam.get_actor_location()
    cam.modify()
    cam.set_actor_location(unreal.Vector(l.x, l.y, CAM_Z), False, True)
    bs = unreal.BlueprintService
    r = [bs.set_variable_default_value(GS, "CamZ", "%.1f" % CAM_Z)]
    L.CAM_Z = CAM_Z
    rep = []
    cands = L.candidates(rep)
    r += L.write_candidates(GS, cands)
    unreal.BlueprintEditorLibrary.compile_blueprint(EAL.load_asset(GS))
    r.append(EAL.save_asset(GS, only_if_is_dirty=False))
    r.append(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    per = {}
    for c in cands:
        per[c["mat"]] = per.get(c["mat"], 0) + 1
    return dict(results=r, count=len(cands), by_mat=per, dropped=len(rep))


def background():
    # material: unlit, opaque, emissive = texture x Brightness (same look path as the 2D picture)
    path = MAT + "/M_BI_Background"
    m = EAL.load_asset(path) if EAL.does_asset_exist(path) else AT.create_asset("M_BI_Background", MAT, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    m.set_editor_property("two_sided", True)
    tx = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    tx.set_editor_property("parameter_name", "BaseTex")
    tx.set_editor_property("texture", EAL.load_asset(TEX + "/T_BI_Background"))
    br = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 250)
    br.set_editor_property("parameter_name", "Brightness")
    br.set_editor_property("default_value", 1.0)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 0)
    MEL.connect_material_expressions(tx, "RGB", mul, "A")
    MEL.connect_material_expressions(br, "", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(path)
    mip = MAT + "/MI_BI_Background"
    mi = EAL.load_asset(mip) if EAL.does_asset_exist(mip) else AT.create_asset("MI_BI_Background", MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, m)
    EAL.save_asset(mip)
    # board: /Engine/BasicShapes/Plane (100 x 100), same rotation as the 2D picture board (roll 90 -> faces +Y camera)
    acts = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
    bg = acts.get("BI_Background")
    if bg is None:
        bg = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, BG_Y, CAM_Z),
                                         unreal.Rotator(pitch=0, yaw=0, roll=90))
        bg.set_actor_label("BI_Background")
    bg.modify()
    bg.set_actor_location_and_rotation(unreal.Vector(0, BG_Y, CAM_Z), unreal.Rotator(pitch=0, yaw=0, roll=90), False, True)
    bg.set_actor_scale3d(unreal.Vector(1920 * L.S / 100.0, 1080 * L.S / 100.0, 1.0))
    c = bg.static_mesh_component
    c.set_material(0, EAL.load_asset(mip))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", False)
    hidden = []
    for n in PLACEHOLDERS:
        if n in acts:
            acts[n].modify()
            acts[n].set_actor_hidden_in_game(True)
            hidden.append(n)
    ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    s = bg.get_actor_scale3d()
    return dict(board=(bg.get_actor_location().to_tuple(), (s.x, s.y)), hidden=hidden, saved=ok,
                parent=str(mi.get_editor_property("parent").get_name()))
