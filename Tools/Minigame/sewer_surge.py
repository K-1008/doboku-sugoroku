"""Sewer-pipe minigame: assets for the flood surge show (ADoborokuSewerSurge, C++). 2026-09-29.

    import sys; sys.path.append(r".../Tools/Minigame"); import sewer_surge as S
    S.build_mesh()       # SM_SewerSurgeSheet: flat grid, local X 0..100 (flow), Y -50..50 (across), up = +Z
    S.build_material()   # M_SewerSurge: translucent unlit water sheet (flow streaks, foam crest, WPO crest + ripples)
    S.build_drop()       # M_SewerDrop: opaque unlit droplet (stretched spheres)
    S.place()            # Show_SewerSurge in the open level (Lvl_PipeCleaner)

The water sheets are meshes/materials; the Niagara splash is the pack actor BP_SplineVFX_WaterSplash spawned by the
C++ (a bare Niagara component does not render here, the actor with its own BeginPlay timeline does). Everything is driven by world position so the sheets can be stretched freely from C++.
"""
import unreal

DIR = "/Game/MiniGames/PipeCleaner/Wave"
MESH = DIR + "/SM_SewerSurgeSheet"
MAT = DIR + "/M_SewerSurge"
DROP = DIR + "/M_SewerDrop"

NOISE = """
struct FSN {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float n(float2 p) { float2 i = floor(p); float2 f = frac(p); f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
};
FSN fn;
float3 d = normalize(FlowDir);
float3 pd = normalize(PerpDir);
// ragged front: the leading edge wobbles across the pipe instead of being a straight line
float jag = (fn.n(float2(dot(WP, pd) / 420.0, Time * 0.6)) - 0.5) * 520.0;
float along = dot(WP - FrontPos, d) + jag;
float fromStart = dot(WP - StartPos, d);
float2 q = float2(dot(WP, d) - Time * Speed, dot(WP, pd));
float n1 = fn.n(q * float2(1.0 / 340.0, 1.0 / 75.0));
float n2 = fn.n(q * float2(1.0 / 130.0, 1.0 / 38.0) + 17.3);
float n3 = fn.n(float2(dot(WP, d) - Time * Speed * 1.5, dot(WP, pd)) / 55.0 + 3.1);
float streak = saturate((n1 * 0.65 + n2 * 0.35 - 0.5) * 4.0);
float behind = max(-along, 0.0);
float cf = saturate(1.0 - behind / CrestLen);
float crestFoam = cf * cf * (0.55 + 0.9 * n3) * saturate(CrestH / 60.0 + Churn);
float fleck = smoothstep(0.62, 0.9, fn.n(float2(dot(WP, d) - Time * Speed * 1.3, dot(WP, pd) * 4.0) / 240.0 + 3.1));
float foam = saturate(max(crestFoam, streak * (0.3 + 0.35 * Churn)) + fleck * 0.25 * (0.4 + Churn));
"""

COLOR = NOISE + """
float fres = pow(1.0 - saturate(abs(dot(normalize(V), cross(d, pd) * (Vertical > 0.5 ? 1.0 : 0.0) + float3(0, 0, Vertical > 0.5 ? 0.0 : 1.0)))), 3.0);
float3 water = WaterColor * (0.7 + 0.6 * n1) + fres * 0.18;
// darkens in the end tunnels (outside main X 0..12614 / branch |Y| 4600), like M_SewerWall
float dout = max(max(max(-WP.x, WP.x - 12614.0), abs(WP.y) - 4600.0), 0.0);
return lerp(water, FoamColor, foam) * Brightness * exp(-dout / 1400.0);
"""

OPACITY = NOISE + """
float ahead = saturate(1.0 - max(along, 0.0) / FrontFadeLen);
float startFade = saturate(fromStart / 250.0);
float a = 0.58 + 0.34 * foam + 0.12 * n1;
return saturate(a * ahead * startFade) * Opacity;
"""

WPO = NOISE + """
float up = smoothstep(0.0, 240.0, behind);
float fall = exp(-max(behind - 240.0, 0.0) / max(CrestLen * 0.9, 1.0));
float crest = CrestH * up * fall * (0.5 + 0.9 * fn.n(float2(dot(WP, pd) / 300.0, Time * 0.8) + 7.7));
float r = (fn.n(q / 190.0) - 0.5) * 2.0 * RippleH + sin(dot(WP, d) / 160.0 - Time * 9.0) * RippleH * 0.45;
float3 nrm = Vertical > 0.5 ? cross(d, pd) : float3(0, 0, 1);
float sink = min(max(along, 0.0), FrontFadeLen) * 0.35 * (1.0 - Vertical);
return nrm * (crest + r) - float3(0, 0, sink);
"""

SCALARS = {"CrestH": 0.0, "CrestLen": 750.0, "Speed": 1500.0, "Opacity": 1.0, "Brightness": 1.4, "RippleH": 16.0,
           "FrontFadeLen": 220.0, "Vertical": 0.0, "Churn": 0.3}
VECTORS = {"FlowDir": (1, 0, 0), "PerpDir": (0, 1, 0), "FrontPos": (100000, 0, 0), "StartPos": (-100000, 0, 0),
           "WaterColor": (0.16, 0.30, 0.24), "FoamColor": (0.86, 0.93, 0.90)}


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


def _new_material(path):
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(path):
        m = al.load_asset(path)
        mel.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(path.split("/")[-1], DIR, unreal.Material,
                                                                   unreal.MaterialFactoryNew())
    return m


def update_code():
    """Rewrites the three Custom nodes in place. Use this for code changes: delete_all_material_expressions on the
    existing M_SewerSurge hit an !IsRooted() assertion (2026-09-29)."""
    m = unreal.load_asset(MAT)
    n = 0
    for c in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if c.get_outer() != m:
            continue
        code = c.get_editor_property("code")
        for key, new in (("fres", COLOR), ("startFade", OPACITY), ("sink", WPO)):
            if key in code:
                c.set_editor_property("code", new)
                n += 1
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(MAT, False)
    print("MODIFIED:", MAT, n, "nodes")


def build_material():
    mel = unreal.MaterialEditingLibrary
    m = _new_material(MAT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    src = {
        "WP": mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, -400),
        "Time": mel.create_material_expression(m, unreal.MaterialExpressionTime, -1100, -340),
        "V": mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -1100, -280),
    }
    y = -200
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
    common = ["WP", "Time", "FlowDir", "PerpDir", "FrontPos", "StartPos", "Speed", "CrestLen", "CrestH", "Churn"]
    cin = common + ["V", "Vertical", "WaterColor", "FoamColor", "Brightness"]
    oin = common + ["FrontFadeLen", "Opacity"]
    win = common + ["RippleH", "Vertical", "FrontFadeLen"]
    T = unreal.CustomMaterialOutputType
    for code, otype, ins, prop, yy in ((COLOR, T.CMOT_FLOAT3, cin, unreal.MaterialProperty.MP_EMISSIVE_COLOR, -300),
                                       (OPACITY, T.CMOT_FLOAT1, oin, unreal.MaterialProperty.MP_OPACITY, 0),
                                       (WPO, T.CMOT_FLOAT3, win, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET, 300)):
        c = _custom(mel, m, code, otype, ins, -400, yy)
        for nm in ins:
            mel.connect_material_expressions(src[nm], "", c, nm)
        mel.connect_material_property(c, "", prop)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(MAT, False)
    print("MODIFIED:", MAT)
    return m


DROP_CODE = """
float f = pow(1.0 - saturate(abs(dot(normalize(V), normalize(N)))), 2.0);
return lerp(FoamColor, WaterColor, f * 0.7) * Brightness;
"""


def build_drop():
    mel = unreal.MaterialEditingLibrary
    m = _new_material(DROP)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    src = {"V": mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -900, -200),
           "N": mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -900, -140)}
    y = -60
    for name, val in (("WaterColor", (0.22, 0.40, 0.33)), ("FoamColor", (0.88, 0.95, 0.92))):
        p = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", unreal.LinearColor(val[0], val[1], val[2], 1.0))
        src[name] = p
        y += 60
    p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
    p.set_editor_property("parameter_name", "Brightness")
    p.set_editor_property("default_value", 1.3)
    src["Brightness"] = p
    ins = ["V", "N", "WaterColor", "FoamColor", "Brightness"]
    c = _custom(mel, m, DROP_CODE, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ins, -400, 0)
    for nm in ins:
        mel.connect_material_expressions(src[nm], "", c, nm)
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(DROP, False)
    print("MODIFIED:", DROP)
    return m


def build_mesh(steps_x=160, steps_y=12):
    al = unreal.EditorAssetLibrary
    if al.does_asset_exist(MESH):
        print("exists:", MESH)
        return al.load_asset(MESH)
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptPrimitiveOptions()
    xf = unreal.Transform(location=unreal.Vector(50.0, 0.0, 0.0))
    unreal.GeometryScript_Primitives.append_rectangle_xy(dm, opts, xf, 100.0, 100.0, steps_x, steps_y)
    o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in (("enable_collision", False), ("enable_nanite", False), ("enable_recompute_tangents", True)):
        try:
            o.set_editor_property(k, v)
        except Exception as e:
            print("opt", k, e)
    sm, outcome = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, MESH, o)
    print("CREATED:", MESH, outcome)
    al.save_asset(MESH, False)
    return sm


def place():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "Show_SewerSurge":
            print("exists")
            return a
    a = eas.spawn_actor_from_class(unreal.DoborokuSewerSurge, unreal.Vector(6300, 0, 0))
    a.set_actor_label("Show_SewerSurge")
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("CREATED: Show_SewerSurge")
    return a
