"""M_DustPuff (2026-09-23): a soft dust puff for the earthquake landslide, drawn on /Engine/BasicShapes/Sphere.

NS_Ground_Dust (the roller's Niagara dust) never showed when spawned at a location for the landslide, and Niagara
cannot be authored from this project's tooling, so the dust is plain spheres the C++ grows, lifts and fades.
Unlit + translucent; the opacity falls off toward the silhouette (normal . camera) so a sphere reads as a cloud.

    import dust_material as D; D.build()
"""
import unreal

MAT = "/Game/Doboroku/Map/Disaster/M_DustPuff"

CODE = """
float facing = abs(dot(normalize(N), normalize(V)));   // the engine sphere draws inside-out: two-sided + abs
float2 p = WP.xy / 230.0 + WP.z / 310.0;
float2 ip = floor(p); float2 f = frac(p); f = f * f * (3.0 - 2.0 * f);
float a = frac(sin(dot(ip, float2(127.1, 311.7))) * 43758.5453);
float b = frac(sin(dot(ip + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
float c = frac(sin(dot(ip + float2(0, 1), float2(127.1, 311.7))) * 43758.5453);
float d = frac(sin(dot(ip + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
float n = lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
return saturate(pow(facing, 2.2) * (0.35 + 1.1 * n) * 1.9) * Fade;   // soft, broken edge: no sphere outline
"""


def build():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        mel.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_DustPuff", "/Game/Doboroku/Map/Disaster",
                                                                    unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)   # one-sided, the puff on /Engine/BasicShapes/Sphere did not render at all
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, -100)
    col.set_editor_property("parameter_name", "DustColor")
    col.set_editor_property("default_value", unreal.LinearColor(0.62, 0.53, 0.42, 1.0))
    br = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 0)
    br.set_editor_property("parameter_name", "Brightness")
    br.set_editor_property("default_value", 1600.0)
    fade = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 100)
    fade.set_editor_property("parameter_name", "Fade")
    fade.set_editor_property("default_value", 0.6)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, -50)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(br, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    nrm = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -700, 200)
    cam = mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -700, 300)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -700, 400)
    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -400, 200)
    cu.set_editor_property("code", CODE)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins = []
    for nm in ("N", "V", "WP", "Fade"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    mel.connect_material_expressions(nrm, "", cu, "N")
    mel.connect_material_expressions(cam, "", cu, "V")
    mel.connect_material_expressions(wp, "", cu, "WP")
    mel.connect_material_expressions(fade, "", cu, "Fade")
    mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    al.save_asset(MAT, False)
    return m
