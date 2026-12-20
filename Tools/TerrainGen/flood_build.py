"""River flood (heavy-rain damage 0) and sewer backflow (damage 2) visuals, 2026-09-23.

River: the old damage was six translucent brown planes at different yaws (seams and wedges where they overlapped).
Now one surface follows Water_River_Main's spline, flat across and level with the flood, wide enough to spill into
the town: wherever the terrain is lower than the flood the water shows, so the flooded shoreline comes from the
terrain itself. Vertex colour: R = distance downstream 0..1 (the surge front reveals it), G = distance from the
centre / distance to the levee line (with the levee built the water is kept inside G < 1), B = water depth / 400
(shallow edge: foam, fading out).

Sewer: a flat pool plane per gushing manhole (radial reveal from its centre), a geyser material for the jets.

    import flood_build as F; F.build_river_material(); F.build_river_mesh(); F.place_river()
    F.build_pool_material(); F.build_geyser_material(); F.place_sewer()
"""
import math

import unreal

DIR = "/Game/Doboroku/Map/Disaster"
RIVER_MESH = DIR + "/SM_FloodRiver"
RIVER_MAT = DIR + "/M_FloodRiver"
POOL_MAT = DIR + "/M_SewerPool"
GEYSER_MAT = DIR + "/M_SewerGeyser"

FLOOD_Z = 190.0            # flood surface (the river is at -150)
KEY0, KEY1 = 3.4, 10.6     # spline input keys covered (upstream of the town .. the bay)
STEPS_T, STEPS_V = 140, 56
SPILL = 2200.0             # how far past the bank rim the surface reaches (the terrain decides where it shows)

# 2026-09-26: the flood level (190) is above the bridge deck (~40), so the surge covered the bridge. Around the bridge
# the surface now dips under the deck and runs beneath it (measured from SM_DT3D_Bridge_Normal: deck z ~40, half
# width ~1850, half length ~5450; the reinforced model's deck is matched to it).
BRIDGE_ACTOR, BRIDGE_COMP = "Facility_Bridge", "NormalMesh"
BRIDGE_DIP_Z = -60.0       # water level under the bridge (deck ~40)
BRIDGE_HALF_W = 1850.0 + 150.0   # across the deck (= along the river), dipped fully inside this
BRIDGE_RAMP_W = 1200.0           # back up to FLOOD_Z over this distance up/downstream
BRIDGE_HALF_L = 5450.0 + 300.0   # along the deck
BRIDGE_RAMP_L = 1000.0


def _smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def _bridge_frame():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    br = [a for a in eas.get_all_level_actors() if a.get_actor_label() == BRIDGE_ACTOR]
    if not br:
        return None
    comp = [c for c in br[0].get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == BRIDGE_COMP][0]
    loc, yaw = comp.get_world_location(), math.radians(comp.get_world_rotation().yaw)
    return (loc.x, loc.y), (math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw))


def _surface_z(x, y, bf):
    """Flood surface height at (x, y): FLOOD_Z, dipping under the bridge deck."""
    if bf is None:
        return FLOOD_Z
    (cx, cy), ax, ay = bf
    u = abs((x - cx) * ax[0] + (y - cy) * ax[1])
    w = abs((x - cx) * ay[0] + (y - cy) * ay[1])
    k = (1.0 - _smooth(BRIDGE_HALF_W, BRIDGE_HALF_W + BRIDGE_RAMP_W, w)) * (1.0 - _smooth(BRIDGE_HALF_L, BRIDGE_HALF_L + BRIDGE_RAMP_L, u))
    return FLOOD_Z + (BRIDGE_DIP_Z - FLOOD_Z) * k


def ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else -500.0


def _river():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    r = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Water_River_Main"][0]
    return r.get_component_by_class(unreal.SplineComponent), r.get_component_by_class(unreal.WaterBodyComponent)


def _frame(sp, wb, key):
    ws = unreal.SplineCoordinateSpace.WORLD
    p = sp.get_location_at_spline_input_key(key, ws)
    d = sp.get_direction_at_spline_input_key(key, ws)
    dl = math.hypot(d.x, d.y) or 1.0
    d = (d.x / dl, d.y / dl)
    # river width is stored per spline point; interpolate between the two points
    k0 = int(math.floor(key))
    k1 = min(k0 + 1, sp.get_number_of_spline_points() - 1)
    w0 = wb.get_river_width_at_spline_input_key(k0)
    w1 = wb.get_river_width_at_spline_input_key(k1)
    width = w0 + (w1 - w0) * (key - k0)
    half = width / 5.4                     # carve half-width (carve_rivers.py): spline width = 5.4 x half
    return (p.x, p.y), d, 2.2 * half       # bank rim / levee line


def build_river_mesh():
    sp, wb = _river()
    bf = _bridge_frame()
    al = unreal.EditorAssetLibrary
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_rectangle_xy(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 1.0, 1.0, STEPS_T, STEPS_V)
    n = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
    cols = []
    origin = None
    for vid in range(n):
        p, ok = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, vid)
        s = p.x + 0.5                       # 0 upstream .. 1 downstream
        key = KEY0 + (KEY1 - KEY0) * s
        c, d, rim = _frame(sp, wb, key)
        across = (-d[1], d[0])
        reach = rim + SPILL
        v = p.y * 2.0 * reach
        x, y = c[0] + across[0] * v, c[1] + across[1] * v
        if origin is None:
            origin = (0.0, 0.0)
        z = _surface_z(x, y, bf)
        depth = z - ground(x, y)
        unreal.GeometryScript_MeshEdits.set_vertex_position(dm, vid, unreal.Vector(x, y, z), True)
        cols.append(unreal.LinearColor(s, min(4.0, abs(v) / rim) / 4.0, max(0.0, min(1.0, depth / 400.0)), 1.0 - abs(p.y) * 2.0))
    unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(dm, unreal.GeometryScript_List.convert_array_to_color_list(cols))
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    if not al.does_asset_exist(RIVER_MESH):
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        o.set_editor_property("enable_nanite", False)
        sm, res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, RIVER_MESH, o)
    else:
        sm = al.load_asset(RIVER_MESH)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        _, res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    m = al.load_asset(RIVER_MAT)
    if m:
        sm.set_material(0, m)
    al.save_asset(RIVER_MESH, False)
    return n, str(res)


# ------------------------------------------------------------------------------------------------ materials
_VN = """
float vn(float2 q) {
  float2 ip = floor(q); float2 f = frac(q); f = f * f * (3.0 - 2.0 * f);
  float a = frac(sin(dot(ip, float2(127.1, 311.7))) * 43758.5453);
  float b = frac(sin(dot(ip + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
  float c = frac(sin(dot(ip + float2(0, 1), float2(127.1, 311.7))) * 43758.5453);
  float d = frac(sin(dot(ip + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
  return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y); }
"""

# rain ripples: expanding rings in random cells
_RIPPLES = """
float rip = 0.0;
for (int k = 0; k < 2; k++) {
  float2 g = WP.xy / (k == 0 ? 170.0 : 260.0) + k * 7.3;
  float2 ci = floor(g); float2 cf = frac(g) - 0.5;
  float h = frac(sin(dot(ci, float2(12.9898, 78.233))) * 43758.5453);
  float ph = frac(Time * (0.9 + 0.6 * h) + h);
  float r = length(cf - (float2(frac(h * 13.1), frac(h * 7.7)) - 0.5) * 0.4);
  rip += (1.0 - smoothstep(0.0, 0.05, abs(r - ph * 0.45))) * (1.0 - ph);
}
"""

RIVER_COLOR = """
struct F { """ + _VN + """ };
F f;
float2 fl = float2(0.12, -1.0);                       // the river runs south
float2 ac = float2(1.0, 0.12);
float along = dot(WP.xy, fl) / 520.0 + Time * Speed * 1.7;
float acr = dot(WP.xy, ac) / 120.0;
float n1 = f.vn(float2(acr, along));
float n2 = f.vn(float2(acr * 2.3 + 5.1, along * 1.7 - Time * Speed * 0.6));
float swirl = f.vn(WP.xy / 1500.0 + float2(Time * 0.05, -Time * 0.08));
float3 deep = float3(0.42, 0.28, 0.13);
float3 mud = float3(0.63, 0.46, 0.25);
float3 col = lerp(deep, mud, saturate(swirl * 1.2 - 0.1));
float foam = smoothstep(0.58, 0.95, n1 * 0.6 + n2 * 0.5) * 0.7;
foam = max(foam, (1.0 - smoothstep(0.0, 0.35, VC.b)) * (0.55 + 0.45 * n2));      // shallow edge
float front = 1.0 - smoothstep(0.0, 0.035, Reveal - VC.r);                       // the surge front
foam = max(foam, front * (0.6 + 0.4 * n1));
""" + _RIPPLES + """
col = lerp(col, float3(0.76, 0.70, 0.60), saturate(foam * 0.75));
col += rip * 0.18;
return col * Bright;
"""

RIVER_OPACITY = """
struct F { """ + _VN + """ };
F f;
float e = f.vn(WP.xy / 420.0);
float reveal = step(VC.r, Reveal + (e - 0.5) * 0.03);
float levee = 1.0 - step(MaxAcross, VC.g * 4.0 - (e - 0.5) * 0.08);
float edge = smoothstep(0.0, 0.18, VC.b);                                          // fade into the shallows
float outer = smoothstep(0.0, 0.22, VA + (e - 0.5) * 0.12)                         // the mesh's own edge and ends
            * smoothstep(0.0, 0.03, VC.r) * (1.0 - smoothstep(0.96, 1.0, VC.r));
return saturate(Opacity * lerp(0.35, 1.0, edge)) * reveal * levee * outer * step(0.002, VC.b);
"""

POOL_COLOR = """
struct F { """ + _VN + """ };
F f;
float2 d = UV - 0.5;
float r = length(d) * 2.0;
float n = f.vn(WP.xy / 300.0 + Time * 0.1);
float3 col = lerp(float3(0.20, 0.17, 0.10), float3(0.40, 0.34, 0.22), n);
float bub = f.vn(WP.xy / 90.0 + float2(Time * 0.7, -Time * 0.5));
float center = 1.0 - smoothstep(0.0, 0.25, r);
col = lerp(col, float3(0.75, 0.72, 0.62), smoothstep(0.62, 0.8, bub) * (0.35 + 0.65 * center));
float ring = 1.0 - smoothstep(0.0, 0.06, abs(r - Reveal));                        // the spreading rim
col = lerp(col, float3(0.70, 0.66, 0.56), ring * 0.6);
""" + _RIPPLES + """
col += rip * 0.15;
return col * Bright;
"""

POOL_OPACITY = """
struct F { """ + _VN + """ };
F f;
float2 d = UV - 0.5;
float r = length(d) * 2.0;
float e = f.vn(WP.xy / 380.0);
float inside = 1.0 - smoothstep(Reveal - 0.08, Reveal, r + (e - 0.5) * 0.18);
return inside * Opacity;
"""

GEYSER_COLOR = """
struct F { """ + _VN + """ };
F f;
float2 d = WP.xy - OP.xy;
float ang = atan2(d.y, d.x) / 6.2831853 + 0.5;
float h = WP.z - OP.z;
float s = f.vn(float2(ang * 14.0, h / 120.0 - Time * 6.0));
float s2 = f.vn(float2(ang * 31.0 + 3.0, h / 60.0 - Time * 9.0));
float up = saturate(h / 1400.0 + 0.5);                       // murky at the foot, foaming white higher up
float3 col = lerp(float3(0.30, 0.25, 0.16), float3(0.90, 0.88, 0.82), saturate(s * 0.6 + s2 * 0.5 + up * 0.5 - 0.35));
return col * Bright;
"""

GEYSER_OPACITY = """
struct F { """ + _VN + """ };
F f;
float2 d = WP.xy - OP.xy;
float ang = atan2(d.y, d.x) / 6.2831853 + 0.5;
float h = WP.z - OP.z;
float s = f.vn(float2(ang * 18.0, h / 90.0 - Time * 7.0));
float facing = abs(dot(normalize(N), normalize(V)));
return saturate((0.65 + 0.7 * s) * pow(facing, 0.35)) * Opacity;
"""


def _custom(mel, m, code, otype, inputs, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -400, y)
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", otype)
    ins = []
    for nm in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    e.set_editor_property("inputs", ins)
    return e


def _material(path, color_code, color_in, opac_code, opac_in, params, two_sided=False):
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(path):
        m = al.load_asset(path)
        mel.delete_all_material_expressions(m)
    else:
        name = path.split("/")[-1]
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", two_sided)
    src = {
        "WP": mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, -300),
        "OP": mel.create_material_expression(m, unreal.MaterialExpressionObjectPositionWS, -900, -240),
        "Time": mel.create_material_expression(m, unreal.MaterialExpressionTime, -900, -180),
        "VC": mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -900, -120),
        "UV": mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, -60),
        "N": mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -900, 0),
        "V": mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -900, 60),
    }
    y = 150
    for name, val in params.items():
        p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", val)
        src[name] = p
        y += 60
    alias = {"Bright": "Brightness"}
    cc = _custom(mel, m, color_code, unreal.CustomMaterialOutputType.CMOT_FLOAT3, color_in, 0)
    for nm in color_in:
        mel.connect_material_expressions(src[alias.get(nm, nm)], "", cc, nm)
    oc = _custom(mel, m, opac_code, unreal.CustomMaterialOutputType.CMOT_FLOAT1, opac_in, 300)
    for nm in opac_in:
        if nm == "VA":
            mel.connect_material_expressions(src["VC"], "A", oc, nm)   # the default VertexColor output is RGB only
        else:
            mel.connect_material_expressions(src[alias.get(nm, nm)], "", oc, nm)
    mel.connect_material_property(cc, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(oc, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    al.save_asset(path, False)
    return m


def build_river_material():
    return _material(RIVER_MAT, RIVER_COLOR, ["WP", "Time", "VC", "Reveal", "Speed", "Bright"],
                     RIVER_OPACITY, ["WP", "VC", "VA", "Reveal", "MaxAcross", "Opacity"],
                     {"Reveal": 1.1, "Speed": 0.55, "Brightness": 620.0, "MaxAcross": 99.0, "Opacity": 0.95})


def build_pool_material():
    return _material(POOL_MAT, POOL_COLOR, ["WP", "UV", "Time", "Reveal", "Bright"],
                     POOL_OPACITY, ["WP", "UV", "Reveal", "Opacity"],
                     {"Reveal": 1.0, "Brightness": 380.0, "Opacity": 0.9})


def build_geyser_material():
    return _material(GEYSER_MAT, GEYSER_COLOR, ["WP", "OP", "Time", "Bright"],
                     GEYSER_OPACITY, ["WP", "OP", "Time", "N", "V", "Opacity"],
                     {"Brightness": 950.0, "Opacity": 0.95}, two_sided=True)
