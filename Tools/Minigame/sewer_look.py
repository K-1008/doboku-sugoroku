"""Sewer-pipe minigame: sewer look (2026-09-29).

    import sys; sys.path.append(r".../Tools/Minigame"); import sewer_look as L
    L.build()          # M_SewerWall + MI_SewerSludge / MI_SewerIron / MI_SewerBlack, reparents MI_PipeWall/Joint/Cap
    L.muddy()          # muddy floor water (MI_PipeFloor) and droplets (M_SewerDrop)
    L.update_code()    # rewrite the Custom nodes of M_SewerWall in place (never delete_all_material_expressions:
                       # that hit an !IsRooted() assertion on M_SewerSurge)

M_SewerWall (lit): procedural bricks projected tri-planar from world position, grime and a water line near the floor,
vertical drip streaks, wet (low roughness) near the floor. Mode 0 = brick wall, 1 = rusty iron, 2 = dark sludge floor,
3 = black (drain holes). Everything darkens to black outside the lit play area (main pipe X 0..12614, branch ends at
|Y| 4600), so the end tunnels look like they continue into the dark.
"""
import unreal

DIR = "/Game/MiniGames/PipeCleaner/Materials"
MAT = DIR + "/M_SewerWall"

PRE = """
struct FSW {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float n(float2 p) { float2 i = floor(p); float2 f = frac(p); f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  // brick pattern: xyz = brick colour variation seed, w = brick (1) vs mortar (0)
  float4 brick(float2 p) {
    float2 s = float2(260.0, 115.0);
    float row = floor(p.y / s.y);
    p.x += (frac(row * 0.5) > 0.25 ? 0.5 : 0.0) * s.x;
    float2 f = frac(p / s); float2 id = floor(p / s);
    float mx = smoothstep(0.0, 0.035, f.x) * smoothstep(1.0, 0.965, f.x);
    float my = smoothstep(0.0, 0.08, f.y) * smoothstep(1.0, 0.92, f.y);
    return float4(h(id), h(id + 7.1), h(id + 3.3), mx * my);
  }
};
FSW sw;
float3 an = abs(normalize(N));
float3 w = pow(an, 4.0); w /= (w.x + w.y + w.z);
float4 bX = sw.brick(float2(WP.y, WP.z));
float4 bY = sw.brick(float2(WP.x, WP.z));
float4 bZ = sw.brick(float2(WP.x, WP.y));
float4 b = bX * w.x + bY * w.y + bZ * w.z;
float2 q = float2(WP.x + WP.y, WP.z);
float grain = sw.n(q / 23.0) * 0.5 + sw.n(q / 7.0) * 0.5;
float streak = saturate((sw.n(float2((WP.x + WP.y) / 70.0, WP.z / 900.0)) - 0.45) * 2.2);
float low = 1.0 - smoothstep(120.0, 520.0, WP.z);
float wline = smoothstep(150.0, 185.0, WP.z) * (1.0 - smoothstep(200.0, 240.0, WP.z));
float dout = max(max(max(-WP.x, WP.x - 12614.0), abs(WP.y) - 4600.0), 0.0);
float dark = exp(-dout / DarkLen);
"""

COLOR = PRE + """
float3 c;
if (Mode < 0.5) {
  float3 brickC = lerp(BrickA, BrickB, b.x) * (0.75 + 0.35 * b.y) * (0.85 + 0.3 * grain);
  c = lerp(Mortar, brickC, b.w);
  c = lerp(c, c * float3(0.55, 0.62, 0.45), streak * 0.6);
  c = lerp(c, Grime, low * 0.75);
  c = lerp(c, Grime * 1.7, wline * 0.6);
} else if (Mode < 1.5) {
  float rust = saturate(sw.n(q / 60.0) * 1.3 - 0.2);
  c = lerp(Iron, Rust, rust) * (0.8 + 0.4 * grain);
  c = lerp(c, Grime, low * 0.5);
} else if (Mode < 2.5) {
  c = Grime * (0.7 + 0.5 * grain);
} else {
  c = float3(0.0, 0.0, 0.0);
}
return c * Tint * dark;
"""

ROUGH = PRE + """
float r = Mode < 0.5 ? lerp(0.85, 0.55, 1.0 - b.w) : (Mode < 1.5 ? 0.6 : 0.3);
r = lerp(r, 0.22, low);
return r;
"""

SPEC = PRE + """
return (Mode > 2.5 ? 0.0 : 0.5) * dark;
"""

SCALARS = {"Mode": 0.0, "DarkLen": 1400.0}
VECTORS = {"BrickA": (0.23, 0.12, 0.07), "BrickB": (0.16, 0.13, 0.10), "Mortar": (0.07, 0.07, 0.065),
           "Grime": (0.055, 0.05, 0.028), "Iron": (0.10, 0.09, 0.08), "Rust": (0.24, 0.10, 0.04), "Tint": (1, 1, 1)}


def _custom(mel, m, code, otype, inputs, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", otype)
    ins = []
    for nm in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    e.set_editor_property("inputs", ins)
    return e


def build():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        print("exists:", MAT, "(use update_code)")
        m = al.load_asset(MAT)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_SewerWall", DIR, unreal.Material,
                                                                   unreal.MaterialFactoryNew())
        src = {"WP": mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, -400),
               "N": mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1100, -340)}
        y = -260
        for name, val in SCALARS.items():
            p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1100, y)
            p.set_editor_property("parameter_name", name)
            p.set_editor_property("default_value", val)
            src[name] = p
            y += 60
        for name, val in VECTORS.items():
            p = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1100, y)
            p.set_editor_property("parameter_name", name)
            p.set_editor_property("default_value", unreal.LinearColor(val[0], val[1], val[2], 1.0))
            src[name] = p
            y += 60
        common = ["WP", "N", "DarkLen"]
        T = unreal.CustomMaterialOutputType
        for code, otype, ins, prop, yy in (
                (COLOR, T.CMOT_FLOAT3, common + ["Mode", "Tint"] + [k for k in VECTORS if k != "Tint"],
                 unreal.MaterialProperty.MP_BASE_COLOR, -300),
                (ROUGH, T.CMOT_FLOAT1, common + ["Mode"], unreal.MaterialProperty.MP_ROUGHNESS, 0),
                (SPEC, T.CMOT_FLOAT1, common + ["Mode"], unreal.MaterialProperty.MP_SPECULAR, 300)):
            c = _custom(mel, m, code, otype, ins, -400, yy)
            for nm in ins:
                mel.connect_material_expressions(src[nm], "", c, nm)
            mel.connect_material_property(c, "", prop)
        mel.recompile_material(m)
        al.save_asset(MAT, False)
        print("CREATED:", MAT)
    # instances
    for name, mode in (("MI_SewerSludge", 2.0), ("MI_SewerIron", 1.0), ("MI_SewerBlack", 3.0)):
        path = DIR + "/" + name
        if al.does_asset_exist(path):
            mi = al.load_asset(path)
        else:
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DIR, unreal.MaterialInstanceConstant,
                                                                        unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, m)
        mel.set_material_instance_scalar_parameter_value(mi, "Mode", mode)
        al.save_asset(path, False)
        print("MI:", path, mi.get_editor_property("parent").get_name())
    # the pipe BPs' own instances follow the new look
    for name, mode in (("MI_PipeWall", 0.0), ("MI_PipeJoint", 1.0), ("MI_PipeCap", 1.0)):
        path = DIR + "/" + name
        mi = al.load_asset(path)
        mel.set_material_instance_parent(mi, m)
        mel.set_material_instance_scalar_parameter_value(mi, "Mode", mode)
        al.save_asset(path, False)
        print("REPARENTED:", path, mi.get_editor_property("parent").get_name())


def update_code():
    m = unreal.load_asset(MAT)
    n = 0
    for c in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if c.get_outer() != m:
            continue
        o = c.get_editor_property("output_type")
        code = c.get_editor_property("code")
        if o == unreal.CustomMaterialOutputType.CMOT_FLOAT3:
            c.set_editor_property("code", COLOR); n += 1
        elif "float r =" in code:
            c.set_editor_property("code", ROUGH); n += 1
        else:
            c.set_editor_property("code", SPEC); n += 1
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(MAT, False)
    print("MODIFIED:", MAT, n)


def _set_vec_default(mat_path, values):
    m = unreal.load_asset(mat_path)
    for e in unreal.ObjectIterator(unreal.MaterialExpressionVectorParameter):
        if e.get_outer() == m and str(e.get_editor_property("parameter_name")) in values:
            v = values[str(e.get_editor_property("parameter_name"))]
            e.set_editor_property("default_value", unreal.LinearColor(v[0], v[1], v[2], 1.0))
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(mat_path, False)


def muddy():
    mel = unreal.MaterialEditingLibrary
    mi = unreal.load_asset(DIR + "/MI_PipeFloor")
    mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(0.075, 0.058, 0.03, 1.0))
    unreal.EditorAssetLibrary.save_asset(DIR + "/MI_PipeFloor", False)
    _set_vec_default("/Game/MiniGames/PipeCleaner/Wave/M_SewerDrop",
                     {"WaterColor": (0.22, 0.16, 0.08), "FoamColor": (0.62, 0.55, 0.42)})
    print("MODIFIED: MI_PipeFloor, M_SewerDrop")
