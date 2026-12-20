"""Sewage plant outfall made readable (2026-09-25 user request: the discharge was too weak to notice).

- MI_Outfall_Water (the jet in the channel mouth, parent M_DamWater): faster, more foam.
- Sewage_Outfall_Plume: a new plane in the sea from the channel mouth, M_OutfallPlume (unlit translucent,
  Custom HLSL): a widening cone of foam with surge rings pushed outward, fading into the sea.
  It appears after the sewage plant construction show, with the jets (BuiltSwitch_SewagePlant.ShowAfterBuilt).

build_material() -> place()   (run inside the editor, separate calls)
"""
import math
import unreal

MAT = "/Game/Doboroku/Map/Materials/Sewage/M_OutfallPlume"
JET_MI = "/Game/Doboroku/Map/Materials/MI_Outfall_Water"
LABEL = "Sewage_Outfall_Plume"
JET = "Sewage_Outfall_Water_1"
LENGTH = 3000.0
WIDTH = 2200.0
Z = -95.0            # 55 above the sea: at -142 the PIE waves covered it
YAW = -100.0         # into the open water between the harbor pier and the beach (the crane hides yaw ~ -20)
MOUTH = (-31635.4, -12570.4)   # where the chute meets the sea (rebuild_outfall: CHUTE_END)

# UV.x: 0 at the outfall mouth -> 1 far out in the sea, UV.y: 0..1 across
HLSL_COLOR = r"""
float x = UV.x; float y = (UV.y - 0.5) * 2.0;
float w = 0.18 + 0.82 * sqrt(saturate(x));
float lat = abs(y) / w;
float ang = y / max(w, 0.05);
float lane = floor((ang + 1.0) * 14.0);
float h = frac(sin(lane * 12.9898) * 43758.5453);
float streak = smoothstep(0.55, 1.0, frac(x * 5.0 - T * Speed * (0.8 + 0.4 * h) + h)) * (1.0 - x);
float ring = smoothstep(0.82, 1.0, frac(x * 4.0 - T * Speed * 0.55)) * (1.0 - lat);
float mouth = exp(-x * 5.0);
float foam = saturate(0.15 + mouth * 1.3 + streak * 1.0 + ring * 0.9);
float3 water = float3(0.10, 0.42, 0.68);
float3 white = float3(0.95, 0.97, 1.0);
return lerp(water, white, foam) * B;
"""

HLSL_OPACITY = r"""
float x = UV.x; float y = (UV.y - 0.5) * 2.0;
float w = 0.18 + 0.82 * sqrt(saturate(x));
float lat = abs(y) / w;
float inside = 1.0 - smoothstep(0.55, 1.0, lat);
float fadeFar = 1.0 - smoothstep(0.45, 1.0, x);
float fadeNear = smoothstep(0.0, 0.03, x);
float ring = smoothstep(0.82, 1.0, frac(x * 4.0 - T * Speed * 0.55));
float mouth = exp(-x * 5.0);
return saturate(inside * fadeFar * fadeNear * (0.55 + 0.45 * saturate(mouth + ring * 0.8)));
"""


def _custom(MEL, m, code, x, y, names):
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    cu.set_editor_property("code", code)
    ins = []
    for n in names:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); ins.append(ci)
    cu.set_editor_property("inputs", ins)
    return cu


def build_material():
    al = unreal.EditorAssetLibrary
    MEL = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_OutfallPlume", "/Game/Doboroku/Map/Materials/Sewage", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    tm = MEL.create_material_expression(m, unreal.MaterialExpressionTime, -900, 120)
    spd = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 220)
    spd.set_editor_property("parameter_name", "Speed"); spd.set_editor_property("default_value", 0.9)
    br = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 320)
    br.set_editor_property("parameter_name", "Brightness"); br.set_editor_property("default_value", 900.0)
    col = _custom(MEL, m, HLSL_COLOR, -500, 0, ("UV", "T", "Speed", "B"))
    col.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    op = _custom(MEL, m, HLSL_OPACITY, -500, 250, ("UV", "T", "Speed"))
    op.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    for cu, ins in ((col, ("UV", "T", "Speed", "B")), (op, ("UV", "T", "Speed"))):
        src = {"UV": uv, "T": tm, "Speed": spd, "B": br}
        for n in ins:
            MEL.connect_material_expressions(src[n], "", cu, n)
    MEL.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(op, "", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    al.save_asset(MAT, False)
    # the jet in the channel mouth: faster streaks, foam over more of its length
    jet = al.load_asset(JET_MI)
    MEL.set_material_instance_scalar_parameter_value(jet, "Speed", 2.6)
    MEL.set_material_instance_scalar_parameter_value(jet, "FoamStart", 0.35)
    MEL.set_material_instance_scalar_parameter_value(jet, "Brightness", 1000.0)
    al.save_asset(JET_MI, False)
    return m


# ---------------------------------------------------------------- 2026-09-25 (2): more water out of the plant
# The old channel (1176 x 700) was buried in the ground and its water plate (1232 x 672) sat inside it, so almost
# nothing flowed out of the plant. Now: a flat concrete channel from the plant wall, then a steep chute down the
# beach slope into the sea, with flowing water on both (twice as wide), and the plume starting where it enters.
AXIS_O = (-32325.0, -12450.0)      # old channel centre, t = 0 along the axis
AXIS_YAW = -9.9                    # plant wall -> sea
FLAT = (-250.0, 350.0)             # t range of the flat channel (plant wall at t ~ -150)
CHUTE_END = 700.0                  # the chute reaches the sea level here
TOP_Z = 22.0                       # above Sewage_Site_Base (z 13), which hid the channel
SEA_Z = -140.0
CH_W = 1400.0
WATER_W = 1200.0
CHUTE = "Sewage_Outfall_Chute"


def _axis(t, lateral=0.0):
    a = math.radians(AXIS_YAW)
    return (AXIS_O[0] + math.cos(a) * t - math.sin(a) * lateral, AXIS_O[1] + math.sin(a) * t + math.cos(a) * lateral)


def rebuild_outfall():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    al = unreal.EditorAssetLibrary
    L = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    flat_len = FLAT[1] - FLAT[0]
    tc = (FLAT[0] + FLAT[1]) * 0.5
    x, y = _axis(tc)
    ch = L["Sewage_Outfall_Channel"]
    for k in ("Sewage_Outfall_Channel", "Sewage_Outfall_Water_0", JET, "BuiltSwitch_SewagePlant"):
        L[k].modify()          # without modify() the moves are not saved (lost at the next editor start)
    ch.set_actor_location_and_rotation(unreal.Vector(x, y, TOP_Z - 100.0), unreal.Rotator(pitch=0, yaw=AXIS_YAW, roll=0), False, False)
    ch.set_actor_scale3d(unreal.Vector(flat_len / 100.0, CH_W / 100.0, 2.0))
    w0 = L["Sewage_Outfall_Water_0"]
    w0.set_actor_location_and_rotation(unreal.Vector(x, y, TOP_Z + 3.0), unreal.Rotator(pitch=0, yaw=AXIS_YAW, roll=0), False, False)
    w0.set_actor_scale3d(unreal.Vector(flat_len / 100.0, WATER_W / 100.0, 1.0))
    # the chute: from (FLAT[1], TOP_Z) down to (CHUTE_END, SEA_Z)
    run = CHUTE_END - FLAT[1]
    drop = TOP_Z - SEA_Z
    pitch = -math.degrees(math.atan2(drop, run))
    slen = math.hypot(run, drop)
    cx, cy = _axis((FLAT[1] + CHUTE_END) * 0.5)
    cz = (TOP_Z + SEA_Z) * 0.5
    nrm_down = 100.0 / math.cos(math.radians(pitch))       # half thickness below the sloped top
    if CHUTE in L:
        eas.destroy_actor(L[CHUTE])
    cu = eas.spawn_actor_from_object(al.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector(cx, cy, cz - nrm_down),
                                     unreal.Rotator(pitch=pitch, yaw=AXIS_YAW, roll=0))
    cu.set_actor_scale3d(unreal.Vector(slen / 100.0 + 0.4, CH_W / 100.0, 2.0))
    cu.set_actor_label(CHUTE)
    cu.set_folder_path("Facilities/SewageSite")
    cu.set_editor_property("is_spatially_loaded", False)
    c = cu.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_material(0, ch.static_mesh_component.get_material(0))
    cu.set_actor_hidden_in_game(True)
    w1 = L[JET]
    w1.set_actor_location_and_rotation(unreal.Vector(cx, cy, cz + 3.0), unreal.Rotator(pitch=pitch, yaw=AXIS_YAW, roll=0), False, False)
    w1.set_actor_scale3d(unreal.Vector(slen / 100.0, WATER_W / 100.0, 1.0))
    bs = L["BuiltSwitch_SewagePlant"]
    bs.modify()
    show = [a for a in bs.get_editor_property("show_when_built") if a and a.get_actor_label() != CHUTE and a.get_actor_label()]
    labels = [a.get_actor_label() for a in show]
    i = labels.index("Sewage_Outfall_Channel") + 1
    bs.set_editor_property("show_when_built", show[:i] + [cu] + show[i:])
    unreal.EditorLoadingAndSavingUtils.save_packages([L[k].get_package() for k in ("Sewage_Outfall_Channel", "Sewage_Outfall_Water_0", JET, "BuiltSwitch_SewagePlant")] + [cu.get_package()], False)
    return {"pitch": round(pitch, 1), "chute_len": round(slen), "mouth": _axis(CHUTE_END)}


def place():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    al = unreal.EditorAssetLibrary
    L = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    if LABEL in L:
        eas.destroy_actor(L[LABEL])
    jet = L[JET]
    d = (math.cos(math.radians(YAW)), math.sin(math.radians(YAW)))
    cx = MOUTH[0] + d[0] * (LENGTH * 0.5 - 250.0)
    cy = MOUTH[1] + d[1] * (LENGTH * 0.5 - 250.0)
    yaw = YAW
    jet.modify()
    a = eas.spawn_actor_from_object(al.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(cx, cy, Z),
                                    unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(unreal.Vector(LENGTH / 100.0, WIDTH / 100.0, 1))
    a.set_actor_label(LABEL)
    a.set_folder_path("Facilities/SewageSite")
    a.set_editor_property("is_spatially_loaded", False)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_material(0, al.load_asset(MAT))
    c.set_cast_shadow(False)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_hidden_in_game(True)
    bs = L["BuiltSwitch_SewagePlant"]
    bs.modify()
    # shown after the construction show, like the jets (Sewage_Outfall_Water_0/1)
    after = [x for x in bs.get_editor_property("show_after_built") if x and x.get_actor_label() != LABEL]
    bs.set_editor_property("show_after_built", after + [a])
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package(), bs.get_package(), jet.get_package()], False)
    return [x.get_actor_label() for x in bs.get_editor_property("show_after_built")]
