"""M_RainCurtain v2 (2026-09-23): the heavy-rain curtain (a translucent cylinder the C++ keeps in front of the camera).

v1 moved its streaks along the mesh UV v, and the rain read as falling UP. v2 does not use the mesh UVs at all:
the vertical coordinate is world Z (so it always falls down, and the streak length stays the same however tall
the C++ stretches the cylinder to reach the camera - the whole-town shot is 38000 up) and the horizontal one is
the angle round the cylinder's centre. Three layers of thin streaks (far / mid / near: different width, speed,
length and density) with a bright head and a fading tail, a little wind slant, a faint mist, and soft ends at
ZMin / ZMax (set by the C++ on its dynamic instance).

    import rain_material as R; R.build()
"""
import unreal

MAT = "/Game/Doboroku/Map/Materials/M_RainCurtain"

CODE = """
// v3 (heavy rain): four layers, faster and denser, long streaks, and gusts - broad sheets of heavier rain that sweep
// across the view - so it reads as a downpour rather than ordinary rain
float m = 0.0;
float2 d = WP.xy - OP.xy;
float ang = atan2(d.y, d.x) / 6.2831853 + 0.5;
float yv = -WP.z / 18000.0;                                     // grows downward
float gust = 0.55 + 0.45 * sin(ang * 6.2831853 * 3.0 + yv * 7.0 - Time * 2.6);
gust *= 0.75 + 0.25 * sin(ang * 6.2831853 * 7.0 - yv * 3.0 + Time * 1.3);
for (int L = 0; L < 4; L++)
{
    float tu = (L == 0 ? 2100.0 : (L == 1 ? 1400.0 : (L == 2 ? 900.0 : 560.0))) * ColScale;
    float tv = L == 0 ? 11.0 : (L == 1 ? 8.0 : (L == 2 ? 6.0 : 4.5));
    float sp = Speed * (1.0 + 0.35 * L);
    float u = ang * tu + yv * Slant * tu * 0.015;
    float col = floor(u);
    float h = frac(sin(col * 12.9898 + L * 78.233) * 43758.5453);
    float h2 = frac(h * 91.7 + 0.37);
    float h3 = frac(h * 17.3 + 0.61);
    float x = frac(yv * tv * (0.85 + 0.3 * h2) - Time * sp * (0.85 + 0.3 * h3) + h);
    float len = 0.32 + 0.38 * h2;
    float s = saturate((x - (1.0 - len)) / len);
    s = s * s * (0.45 + 0.55 * s);
    float w = 1.0 - abs(frac(u) - 0.5) * 2.0;
    w = smoothstep(0.45 - 0.1 * L, 1.0, w);
    float on = step(1.0 - saturate(Density * (0.75 + 0.5 * gust) * (1.0 - 0.12 * L)), h3);
    m += s * w * on * (1.0 - 0.18 * L);
}
float edge = smoothstep(ZMin, ZMin + 800.0, WP.z) * (1.0 - smoothstep(ZMax - 2500.0, ZMax, WP.z));
return saturate(m) * edge;
"""


def build():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    m = al.load_asset(MAT)
    mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)

    def scalar(name, val, y):
        p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", val)
        return p

    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, -300)
    op = mel.create_material_expression(m, unreal.MaterialExpressionObjectPositionWS, -900, -200)
    tm = mel.create_material_expression(m, unreal.MaterialExpressionTime, -900, -100)
    speed = scalar("Speed", 3.4, 0)
    dens = scalar("Density", 0.8, 100)
    zmin = scalar("ZMin", -1000.0, 200)
    zmax = scalar("ZMax", 17000.0, 250)
    slant = scalar("Slant", 0.85, 300)
    colscale = scalar("ColScale", 1.0, 350)
    bright = scalar("Brightness", 650.0, 400)
    opac = scalar("Opacity", 0.9, 500)
    mist = scalar("Mist", 0.0, 600)   # a mist on the curtain shows the cylinder edge as a pale disc on the ground
    color = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, 700)
    color.set_editor_property("parameter_name", "RainColor")
    color.set_editor_property("default_value", unreal.LinearColor(0.72, 0.82, 1.0, 1.0))

    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -500, 0)
    cu.set_editor_property("code", CODE)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins = []
    for nm in ("WP", "OP", "Time", "Speed", "Density", "Slant", "ZMin", "ZMax", "ColScale"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    for src, nm in ((wp, "WP"), (op, "OP"), (tm, "Time"), (speed, "Speed"), (dens, "Density"), (slant, "Slant"), (zmin, "ZMin"), (zmax, "ZMax"), (colscale, "ColScale")):
        mel.connect_material_expressions(src, "", cu, nm)

    # emissive = colour * brightness * (0.55 + 0.45 * streak): the mist is dimmer than the drops
    k = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100)
    k.set_editor_property("const_b", 0.45)
    mel.connect_material_expressions(cu, "", k, "A")
    k2 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, -120, 100)
    k2.set_editor_property("const_b", 0.55)
    mel.connect_material_expressions(k, "", k2, "A")
    c1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 0, 300)
    mel.connect_material_expressions(color, "", c1, "A")
    mel.connect_material_expressions(bright, "", c1, "B")
    c2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 150, 200)
    mel.connect_material_expressions(c1, "", c2, "A")
    mel.connect_material_expressions(k2, "", c2, "B")
    mel.connect_material_property(c2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

    # opacity = streak * Opacity + Mist (clamped)
    o1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -120, 450)
    mel.connect_material_expressions(cu, "", o1, "A")
    mel.connect_material_expressions(opac, "", o1, "B")
    o2 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 20, 500)
    mel.connect_material_expressions(o1, "", o2, "A")
    mel.connect_material_expressions(mist, "", o2, "B")
    o3 = mel.create_material_expression(m, unreal.MaterialExpressionSaturate, 150, 500)
    mel.connect_material_expressions(o2, "", o3, "")
    mel.connect_material_property(o3, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    al.save_asset(MAT, False)
    return m
