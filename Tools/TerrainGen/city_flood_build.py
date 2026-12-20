"""Urban flooding (heavy-rain damage 1, "町が水びたし") surface, 2026-09-25.

The old damage was one flat beige plane that rose from below: it read as sand, ended in a big blurred oval and had no
source. Now the muddy water comes over the east bank of the main river (the breach, where the levee would stand) and
spreads through the town:

  * M_CityFlood (unlit, translucent): the water is revealed out to `Reveal` UU from (BreachX, BreachY) with a noisy
    front and a foam line; the depth under the surface (SceneDepth - PixelDepth) gives a soft waterline against every
    building, kerb and slope, with foam in the shallows; flow streaks run away from the breach; rain rings; a grey sky
    sheen at grazing angles.
  * Flood_City: one plane over the whole riverside town, level `FLOOD_Z` (the terrain decides where water shows).

ADoborokuRainDisaster drives Reveal / Brightness / Opacity (see its "Rain|CityFlood" settings).

    import city_flood_build as C; C.build_material(); C.place()
"""
import unreal

import flood_build as FB

MAT = FB.DIR + "/M_CityFlood"
BREACH = (2600.0, 7000.0)
FLOOD_Z = 110.0
CENTER = (15000.0, 6500.0)
SCALE = (270.0, 160.0)          # the engine Plane is 100 x 100


FLOW = FB._VN + """
float fl(float2 q, float2 dir, float rate, float t) {
  float p0 = frac(t * rate); float p1 = frac(t * rate + 0.5);
  float a = vn(q - dir * p0 * 1.5); float b = vn(q - dir * p1 * 1.5 + 0.37);
  return lerp(a, b, abs(0.5 - p0) * 2.0); }
"""

COLOR = """
struct F { """ + FLOW + """ };
F f;
float2 d = WP.xy - float2(BreachX, BreachY);
float r = length(d);
float2 dir = d / max(r, 1.0);
float thick = max(SD - PD, 0.0) * saturate(V.z);
// muddy water, lighter where it churns; streaks run away from the breach
float n1 = f.fl(WP.xy / 650.0, dir, 0.35, Time);
float n2 = f.fl(WP.xy / 240.0 + 5.2, dir, 0.6, Time);
float n3 = f.fl(WP.xy / 90.0 + 1.7, dir, 0.9, Time);
float sw = f.vn(WP.xy / 2600.0 + float2(Time * 0.03, -Time * 0.05));
float3 deep = float3(0.25, 0.155, 0.055);
float3 mid = float3(0.44, 0.30, 0.12);
float3 col = lerp(deep, mid, saturate(n1 * 0.55 + sw * 0.45));
col += float3(0.16, 0.11, 0.05) * smoothstep(0.55, 0.85, n2);
col *= 0.82 + 0.3 * f.vn(WP.xy / 5200.0 + 3.1);            // large murky patches
// a grey sky sheen where the surface is seen at a low angle
float fr = pow(1.0 - saturate(V.z), 3.0);
col = lerp(col, float3(0.50, 0.45, 0.38), fr * 0.3);
// foam: in the shallows (against walls and kerbs) and along the advancing front
float sh = 1.0 - smoothstep(3.0, 18.0, thick);
float e = f.vn(WP.xy / 1300.0) * 0.7 + f.vn(WP.xy / 420.0) * 0.3;
float R = min(Reveal, MaxRadius);
float edge = R + (e - 0.5) * 2600.0 * saturate(R / 3000.0);
float front = (1.0 - smoothstep(0.0, 520.0, abs(r - edge + 260.0))) * (1.0 - step(MaxRadius * 0.985, Reveal));
float foam = saturate(sh * smoothstep(0.30, 0.65, n3) * 1.1 + front * smoothstep(0.25, 0.6, n2) * 0.95);
col = lerp(col, float3(0.76, 0.67, 0.50), foam * 0.65);
""" + FB._RIPPLES + """
col += rip * 0.13;
return col * Bright;
"""

OPACITY = """
struct F { """ + FB._VN + """ };
F f;
float2 d = WP.xy - float2(BreachX, BreachY);
float r = length(d);
float thick = max(SD - PD, 0.0) * saturate(V.z);
float e = f.vn(WP.xy / 1300.0) * 0.7 + f.vn(WP.xy / 420.0) * 0.3;
float R = min(Reveal, MaxRadius);
float edge = R + (e - 0.5) * 2600.0 * saturate(R / 3000.0);
float inside = 1.0 - smoothstep(edge - 380.0, edge, r);
float contact = smoothstep(0.0, 22.0, thick);             // soft waterline on walls, kerbs and slopes
float body = lerp(0.84, 0.98, saturate(thick / 70.0));    // only the thinnest water lets the street show through
float border = smoothstep(0.0, 0.035, UV.x) * smoothstep(0.0, 0.035, 1.0 - UV.x)
             * smoothstep(0.0, 0.035, UV.y) * smoothstep(0.0, 0.035, 1.0 - UV.y);
return saturate(Opacity * body) * inside * contact * border;
"""

PARAMS = {"BreachX": BREACH[0], "BreachY": BREACH[1], "Reveal": 0.0, "MaxRadius": 24000.0,
          "Brightness": 1200.0, "Opacity": 0.95}


def build_material():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        mel.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(MAT.split("/")[-1], FB.DIR, unreal.Material,
                                                                   unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    src = {
        "WP": mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, -300),
        "Time": mel.create_material_expression(m, unreal.MaterialExpressionTime, -900, -240),
        "UV": mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, -180),
        "V": mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -900, -120),
        "SD": mel.create_material_expression(m, unreal.MaterialExpressionSceneDepth, -900, -60),
        "PD": mel.create_material_expression(m, unreal.MaterialExpressionPixelDepth, -900, 0),
    }
    y = 150
    for name, val in PARAMS.items():
        p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", val)
        src[name] = p
        y += 60
    src["Bright"] = src["Brightness"]
    cin = ["WP", "Time", "V", "SD", "PD", "BreachX", "BreachY", "Reveal", "MaxRadius", "Bright"]
    oin = ["WP", "UV", "V", "SD", "PD", "BreachX", "BreachY", "Reveal", "MaxRadius", "Opacity"]
    cc = FB._custom(mel, m, COLOR, unreal.CustomMaterialOutputType.CMOT_FLOAT3, cin, 0)
    for nm in cin:
        mel.connect_material_expressions(src[nm], "", cc, nm)
    oc = FB._custom(mel, m, OPACITY, unreal.CustomMaterialOutputType.CMOT_FLOAT1, oin, 300)
    for nm in oin:
        mel.connect_material_expressions(src[nm], "", oc, nm)
    mel.connect_material_property(cc, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(oc, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    al.save_asset(MAT, False)
    return m


def place():
    """Flood_City: one plane over the riverside town, with M_CityFlood (Movable, always loaded)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = [x for x in eas.get_all_level_actors() if x.get_actor_label() == "Flood_City"][0]
    a.modify()
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.modify()
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    a.set_actor_location(unreal.Vector(CENTER[0], CENTER[1], FLOOD_Z), False, False)
    a.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0), False)
    a.set_actor_scale3d(unreal.Vector(SCALE[0], SCALE[1], 1.0))
    c.set_material(0, unreal.load_asset(MAT))
    c.set_editor_property("cast_shadow", False)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
    return a.get_actor_location(), a.get_actor_scale3d()
