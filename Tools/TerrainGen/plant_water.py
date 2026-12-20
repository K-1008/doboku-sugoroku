"""Animated water for the sewage plant tanks (2026-09-25). Niagara systems cannot be authored from this project's
tooling (no NiagaraToolset_System), so the motion is a translucent unlit material on flat planes laid on the
model's water surfaces (z ~640 at plant scale 0.45):
  Mode 0 = round clarifier: outward ripples, slowly rotating skimmer arm, weir foam ring
  Mode 1 = aeration tank: rising / popping bubbles
build_material() once, then place() (idempotent) -> Sewage_Site_Water_* actors, added to the plant show."""
import unreal

MAT = "/Game/Doboroku/Map/Materials/Sewage/M_PlantWater"
MI = "/Game/Doboroku/Map/Materials/Sewage/MI_PlantWater_%s"
# world placement (x, y, z, size_x, size_y, mode). Measured by ray-casting the plant mesh (GeometryScript BVH):
# the clarifiers' inner surface is at z 725 inside an 807 rim (radius ~600, centre column 920-964); the aeration
# basin's water is at 783 inside 851-864 walls. Move these together with Facility_SewagePlant.
TANKS = {
    "C1": (-34200.0, -12000.0, 733.0, 1120.0, 1120.0, 0),
    "C2": (-35600.0, -12000.0, 733.0, 1120.0, 1120.0, 0),
    "Aer": (-35000.0, -10700.0, 790.0, 1380.0, 780.0, 1),
}

HLSL = r"""
float2 p = UV - 0.5;
float r = length(p) * 2.0;
float3 deep = float3(0.07, 0.30, 0.44);
float3 col; float a;
if (Mode < 0.5) {
    float ang = atan2(p.y, p.x);
    float ring = 0.5 + 0.5 * sin(r * 36.0 - T * 2.0);
    float sheen = 0.5 + 0.5 * sin((p.x - p.y) * 22.0 + T * 1.1);
    col = deep * (0.8 + 0.3 * ring) + float3(0.75, 0.88, 1.0) * 0.16 * sheen * ring;
    float arm = pow(saturate(cos(ang - T * ArmSpeed)), 900.0) * step(0.1, r) * (1.0 - step(0.9, r));
    col = lerp(col, float3(0.10, 0.10, 0.12), arm);
    col += float3(1.0, 1.0, 1.0) * 0.45 * smoothstep(0.84, 0.90, r) * (1.0 - smoothstep(0.90, 0.95, r));
    col = lerp(col, float3(0.25, 0.25, 0.27), smoothstep(0.0, 0.07, 0.1 - r));
    a = (1.0 - smoothstep(0.95, 1.0, r)) * 0.93;
} else {
    float b = 0.0;
    for (int i = 0; i < 3; i++) {
        float2 g = UV * float2(20.0, 11.0) * (1.0 + i * 0.6) + float2(0.0, T * (0.35 + i * 0.2));
        float2 c = floor(g); float2 f = frac(g) - 0.5;
        float h = frac(sin(dot(c, float2(12.9898, 78.233))) * 43758.5453);
        float s = 0.14 + 0.16 * h;
        b += (1.0 - smoothstep(s - 0.07, s, length(f + (h - 0.5) * 0.35))) * (0.55 + 0.45 * sin(T * 5.0 + h * 30.0));
    }
    col = deep * 1.15 + float3(0.9, 0.96, 1.0) * saturate(b) * 0.6;
    float2 e = min(UV, 1.0 - UV);
    a = smoothstep(0.0, 0.025, min(e.x, e.y)) * 0.92;
}
return float4(col, a);
"""


def build_material():
    al = unreal.EditorAssetLibrary
    MEL = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_PlantWater", "/Game/Doboroku/Map/Materials/Sewage", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    tm = MEL.create_material_expression(m, unreal.MaterialExpressionTime, -900, 120)
    mode = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 220)
    mode.set_editor_property("parameter_name", "Mode")
    spd = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 320)
    spd.set_editor_property("parameter_name", "ArmSpeed"); spd.set_editor_property("default_value", 0.35)
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -600, 100)
    cu.set_editor_property("code", HLSL)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    ins = []
    for n in ("UV", "T", "Mode", "ArmSpeed"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    cu.set_editor_property("inputs", ins)
    MEL.connect_material_expressions(uv, "", cu, "UV")
    MEL.connect_material_expressions(tm, "", cu, "T")
    MEL.connect_material_expressions(mode, "", cu, "Mode")
    MEL.connect_material_expressions(spd, "", cu, "ArmSpeed")
    rgb = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -350, 60)
    rgb.set_editor_property("r", True); rgb.set_editor_property("g", True); rgb.set_editor_property("b", True)
    al_ = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -350, 200)
    al_.set_editor_property("a", True)
    MEL.connect_material_expressions(cu, "", rgb, "")
    MEL.connect_material_expressions(cu, "", al_, "")
    br = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -350, -80)
    br.set_editor_property("parameter_name", "Brightness"); br.set_editor_property("default_value", 700.0)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 40)
    MEL.connect_material_expressions(rgb, "", mul, "A")
    MEL.connect_material_expressions(br, "", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(al_, "", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    al.save_asset(MAT, False)
    for k, (x, y, z, sx, sy, md) in TANKS.items():
        path = MI % k
        mi = al.load_asset(path) if al.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            path.split("/")[-1], "/Game/Doboroku/Map/Materials/Sewage", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, m)
        MEL.set_material_instance_scalar_parameter_value(mi, "Mode", float(md))
        MEL.set_material_instance_scalar_parameter_value(mi, "ArmSpeed", 0.35 if k == "C1" else -0.3)
        al.save_asset(path, False)
    return m


def place():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    al = unreal.EditorAssetLibrary
    plane = al.load_asset("/Engine/BasicShapes/Plane")
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("Sewage_Site_Water_"):
            eas.destroy_actor(a)
    made = []
    for k, (x, y, z, sx, sy, md) in TANKS.items():
        a = eas.spawn_actor_from_object(plane, unreal.Vector(x, y, z), unreal.Rotator(pitch=0, yaw=0, roll=0))
        a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, 1))
        a.set_actor_label("Sewage_Site_Water_" + k)
        a.set_folder_path("Facilities/SewageSite")
        a.set_editor_property("is_spatially_loaded", False)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_material(0, al.load_asset(MI % k))
        c.set_cast_shadow(False)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        a.set_actor_hidden_in_game(True)
        made.append(a)
    L = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    bs = L["BuiltSwitch_SewagePlant"]
    bs.modify()
    show = [x for x in bs.get_editor_property("show_when_built") if x and not x.get_actor_label().startswith("Sewage_Site_Water_")]
    i = [x.get_actor_label() for x in show].index("Facility_SewagePlant") + 1
    bs.set_editor_property("show_when_built", show[:i] + made + show[i:])
    return made
