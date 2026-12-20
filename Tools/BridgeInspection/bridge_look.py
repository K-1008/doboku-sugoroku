"""Request 38: switch the bridge look (basic shapes / Rodin model / 2D picture) with one level setting.

    import bridge_look as BL
    BL.enum(); BL.materials()          # E_BI_BridgeLook, M_BI_Model (+MI), M_BI_RefImage (+MI)
    BL.set_model_look(0.3, (0.99, 1.02, 1.01), 1.34)   # the tuned model colour (HANDOFF 0.94)
    BL.raycast_front(260, 440, 1, "_a") ...           # model front view per screen px -> look_compare.py

BP_BI_BridgeLook itself was built by hand calls (HANDOFF 0.94): components Root -> RodinModel / RefBoard,
construction script + BeginPlay set their visibility from Look, BeginPlay hides actors tagged BASE_TAG.
"""
import unreal

import bi_util as U

ROOT = "/Game/MiniGames/BridgeInspection"
MAT = ROOT + "/Materials"
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BS = unreal.BlueprintService

ENUM = ROOT + "/Blueprints/E_BI_BridgeLook"
BP = ROOT + "/Blueprints/BP_BI_BridgeLook"
MODEL_MESH = ROOT + "/Meshes/SM_BI_RodinBridge"
MODEL_TEX = ROOT + "/Meshes/T_BI_RodinBridge_Diffuse"
REF_TEX = ROOT + "/Textures/T_BI_RefBridgeSide"
BASE_TAG = "BIBaseBridge"

# the basic-shape bridge (everything but ground / river / sky / camera / defects)
BASE_PREFIXES = ("BI_Deck", "BI_PCGirder", "BI_Steel", "BI_Pier", "BI_BreastWall", "BI_Bearing", "BI_Rail",
                 "BI_Abutment")

MODEL_HLSL = r"""
float l = dot(Tex, float3(0.2126, 0.7152, 0.0722));
return lerp(float3(l, l, l), Tex, Saturation) * Tint * Brightness;
"""


def _create(name, path, cls, factory):
    full = path + "/" + name
    if EAL.does_asset_exist(full):
        return EAL.load_asset(full)
    a = AT.create_asset(name, path, cls, factory)
    print("CREATED", full)
    return a


def enum():
    ES = unreal.EnumStructService
    if not ES.enum_exists(ENUM):
        p = ES.create_enum(ROOT + "/Blueprints", "E_BI_BridgeLook")
        print("CREATED", p)
        for v in ("基本形", "Rodinの模型", "2Dの絵"):
            ES.add_enum_value(ENUM, v)
    return [v.name for v in ES.get_enum_info(ENUM).values]


def _param(m, cls, name, x, y, default):
    e = MEL.create_material_expression(m, cls, x, y)
    e.set_editor_property("parameter_name", name)
    if default is not None:
        e.set_editor_property("default_value", default)
    return e


def materials():
    # ---- Rodin model: unlit texture colour, saturation / tint / brightness
    m = _create("M_BI_Model", MAT, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    tx = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    tx.set_editor_property("parameter_name", "BaseTex")
    tx.set_editor_property("texture", EAL.load_asset(MODEL_TEX))
    sat = _param(m, unreal.MaterialExpressionScalarParameter, "Saturation", -700, 250, 1.0)
    tint = _param(m, unreal.MaterialExpressionVectorParameter, "Tint", -700, 350, unreal.LinearColor(1, 1, 1, 1))
    br = _param(m, unreal.MaterialExpressionScalarParameter, "Brightness", -700, 550, 1.0)
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -350, 0)
    cu.set_editor_property("code", MODEL_HLSL)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for nm in ("Tex", "Saturation", "Tint", "Brightness"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    MEL.connect_material_expressions(tx, "RGB", cu, "Tex")
    MEL.connect_material_expressions(sat, "", cu, "Saturation")
    MEL.connect_material_expressions(tint, "", cu, "Tint")
    MEL.connect_material_expressions(br, "", cu, "Brightness")
    MEL.connect_material_property(cu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(MAT + "/M_BI_Model")
    mi = _create("MI_BI_Model", MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, m)
    EAL.save_asset(MAT + "/MI_BI_Model")

    # ---- 2D picture: unlit, translucent, alpha from the texture
    r = _create("M_BI_RefImage", MAT, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(r)
    r.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    r.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    r.set_editor_property("two_sided", True)
    t2 = MEL.create_material_expression(r, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t2.set_editor_property("parameter_name", "BaseTex")
    t2.set_editor_property("texture", EAL.load_asset(REF_TEX))
    b2 = _param(r, unreal.MaterialExpressionScalarParameter, "Brightness", -700, 250, 1.0)
    mul = MEL.create_material_expression(r, unreal.MaterialExpressionMultiply, -350, 0)
    MEL.connect_material_expressions(t2, "RGB", mul, "A")
    MEL.connect_material_expressions(b2, "", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(t2, "A", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(r)
    EAL.save_asset(MAT + "/M_BI_RefImage")
    mi2 = _create("MI_BI_RefImage", MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi2, r)
    EAL.save_asset(MAT + "/MI_BI_RefImage")
    return [str(mi.get_editor_property("parent")), str(mi2.get_editor_property("parent"))]


def set_model_look(saturation, tint, brightness):
    mi = EAL.load_asset(MAT + "/MI_BI_Model")
    MEL.set_material_instance_scalar_parameter_value(mi, "Saturation", float(saturation))
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    MEL.set_material_instance_scalar_parameter_value(mi, "Brightness", float(brightness))
    return EAL.save_asset(MAT + "/MI_BI_Model")


# ---------------------------------------------------------------- analysis helpers
# model transform in the level (component of BP_BI_BridgeLook, actor at the origin)
MODEL_LOC = (0.0, 136.36, -60.0)
MODEL_SCALE = (34.29, 5.0, 34.19)


def raycast_front(y0=260, y1=800, step=1, tag=""):
    """Front view of the placed model on the 1920x1080 design screen (3.45 cm/px, centre = X 0 / Z 759).
    Writes Saved/bridge_look_model_screen.json: rows[py - y0][px] = world Y of the nearest model surface, or -1."""
    import json
    sm = EAL.load_asset(MODEL_MESH)
    GS = unreal.GeometryScript_MeshSpatial
    dm = unreal.DynamicMesh()
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    dm = [x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, unreal.DynamicMesh)][0]
    b = GS.build_bvh_for_mesh(dm)
    bvh = [x for x in (b if isinstance(b, tuple) else (b,)) if isinstance(x, unreal.GeometryScriptDynamicMeshBVH)][0]
    opt = unreal.GeometryScriptSpatialQueryOptions()
    d = unreal.Vector(0, -1, 0)
    rows = []
    for py in range(y0, y1, step):
        z = 759 - (py - 540) * 3.45
        lz = (z - MODEL_LOC[2]) / MODEL_SCALE[2]
        row = []
        for px in range(0, 1920, step):
            lx = (px - 960) * 3.45 / MODEL_SCALE[0]
            res = GS.find_nearest_ray_intersection_with_mesh(dm, bvh, unreal.Vector(lx, 100, lz), d, opt)
            hit = [x for x in res if isinstance(x, unreal.GeometryScriptRayHitResult)][0]
            if hit.hit:
                row.append(round(MODEL_LOC[1] + MODEL_SCALE[1] * (100 - hit.ray_parameter), 1))
            else:
                row.append(-1)
        rows.append(row)
    path = unreal.Paths.project_saved_dir() + "bridge_look_model_screen%s.json" % tag
    json.dump({"y0": y0, "step": step, "rows": rows}, open(path, "w"))
    return path
