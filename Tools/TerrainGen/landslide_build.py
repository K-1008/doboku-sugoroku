"""Landslide debris for the 災害マス (heavy rain / earthquake), 2026-09-23.

The old damage was one flat brown rectangle on the slope (Landslide_Scar) plus ten rocks popping up out of the
ground. This builds a real debris mass:

  * SM_LandslideDebris: a tongue-shaped mesh draped on the terrain, from the torn scarp high on the hillside,
    over the 2400-high cliff (as a talus ramp) and fanning out over the berm and the plain.
    Vertex colour: R = thickness above the terrain / 1000, G = distance down the slide / SLIDE_LEN (0..1),
    B = 1 on the bare scarp. The material reveals it top-down with G (the mud "flows"), lifts the front with R
    (a rounded snout instead of a flat edge) and colours the scarp as torn soil.
  * M_LandslideMud (Unlit + fake light from the vertex normal - lit upward surfaces wash out in this level).
  * rocks Landslide_Rock_0..N resting ON the debris surface (the C++ rolls them down from the scarp).

    import landslide_build as L; L.build_material(); L.build_mesh(); L.place()
"""
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = "/Game/Doboroku/Map/Disaster"
MESH = DIR + "/SM_LandslideDebris"
MAT = DIR + "/M_LandslideMud"

TOP = (37900.0, 22400.0)                  # crown of the slide (hillside, z ~4350)
_d = (-0.32, -0.95)
_l = math.hypot(*_d)
DOWN = (_d[0] / _l, _d[1] / _l)           # downhill, perpendicular to the cliff edge
ACROSS = (-DOWN[1], DOWN[0])
SLIDE_LEN = 6000.0
T_EDGE = 2470.0                           # the cliff edge (fill top z 2571)
CLIFF_TOP = 2571.0
STEPS_T, STEPS_V = 110, 64


def ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def world(t, v):
    return (TOP[0] + DOWN[0] * t + ACROSS[0] * v, TOP[1] + DOWN[1] * t + ACROSS[1] * v)


def half_width(t, side=0.0):
    """half width at t; side (-1 / +1) adds an irregular, asymmetric edge"""
    wob = 1.0 + 0.13 * (fbm(t / 700.0, 3.7 + side * 11.0) - 0.5) * 2.0 if side else 1.0
    if t <= 620.0:                                      # rounded crown (the head scarp is the widest bowl)
        k = (620.0 - t) / 620.0
        return max(60.0, 1750.0 * math.sqrt(max(0.0, 1.0 - k * k)) * wob)
    if t >= 5250.0:                                     # rounded front lobe
        k = (t - 5250.0) / (SLIDE_LEN - 5250.0)
        return max(60.0, 2350.0 * math.sqrt(max(0.0, 1.0 - k * k)) * wob)
    return _hw_mid(t) * wob


def _hw_mid(t):
    keys = [(620, 1750), (1900, 1300), (2450, 1500), (3400, 1800), (4500, 2250), (5250, 2350)]
    for (t0, w0), (t1, w1) in zip(keys, keys[1:]):
        if t <= t1:
            a = (t - t0) / (t1 - t0)
            a = a * a * (3 - 2 * a)
            return w0 + (w1 - w0) * a
    return keys[-1][1]


def _hash(ix, iy):
    n = math.sin(ix * 127.1 + iy * 311.7) * 43758.5453
    return n - math.floor(n)


def vnoise(x, y):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy), _hash(ix + 1, iy)
    c, d = _hash(ix, iy + 1), _hash(ix + 1, iy + 1)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy


def fbm(x, y):
    return 0.55 * vnoise(x, y) + 0.3 * vnoise(x * 2.1 + 5.3, y * 2.1 - 1.7) + 0.15 * vnoise(x * 4.3 - 2.2, y * 4.3 + 3.1)


def thickness(t):
    if t < 1500.0:
        return 14.0                                     # bare scarp: only a skin of torn soil
    if t < T_EDGE:
        a = (t - 1500.0) / (T_EDGE - 1500.0)
        return 14.0 + 90.0 * a
    if t < 3600.0:
        return 110.0
    a = min(1.0, (t - 3600.0) / (SLIDE_LEN - 3600.0))
    return 110.0 + 330.0 * math.sin(math.pi * min(1.0, a * 1.15)) * (1.0 - 0.35 * a)


def surface(t, v):
    """debris top (world z) and its thickness at slide coords (t, v in world units)"""
    x, y = world(t, v)
    terr = ground(x, y)
    # the landscape's own triangles differ from a point sample by tens of units on a steep slope: sit on the
    # highest of a small neighbourhood so the thin scarp skin is not swallowed by the hill
    base = max(terr, ground(x + 60, y), ground(x - 60, y), ground(x, y + 60), ground(x, y - 60))
    hw = half_width(t, 1.0 if v > 0 else -1.0)
    q = min(1.0, abs(v) / hw)
    lat = 1.0 - q ** 2.4                               # 1 on the centre line, 0 at the edge
    rim = 1.0 if q < 0.9 else max(0.0, (1.0 - q) / 0.1) # only the outer tenth drops to the ground (flank)
    z = base + thickness(t) * lat
    if t > T_EDGE:                                      # talus ramp over the cliff, full width, steep flanks
        talus = CLIFF_TOP + 90.0 - (t - T_EDGE) * 0.85
        if talus > base:
            z = max(z, base + (talus - base) * (1.0 - 0.55 * q ** 2.5) * rim)
    amp = 22.0 if t < 1500.0 else 75.0
    z += (fbm(x / 650.0, y / 650.0) - 0.5) * 2.0 * amp * lat
    z = max(z, base + (8.0 if q > 0.97 else 30.0))
    return x, y, z, z - terr


def build_mesh():
    al = unreal.EditorAssetLibrary
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptPrimitiveOptions()
    unreal.GeometryScript_Primitives.append_rectangle_xy(dm, opts, unreal.Transform(), 1.0, 1.0, STEPS_T, STEPS_V)
    n = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
    cols = []
    for vid in range(n):
        p, ok = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, vid)
        t = (p.x + 0.5) * SLIDE_LEN
        v = p.y * 2.0 * half_width(t, 1.0 if p.y > 0 else -1.0)
        x, y, z, th = surface(t, v)
        unreal.GeometryScript_MeshEdits.set_vertex_position(dm, vid, unreal.Vector(x - TOP[0], y - TOP[1], z), True)
        scarp = 1.0 if t < 1400.0 else max(0.0, 1.0 - (t - 1400.0) / 700.0)
        cols.append(unreal.LinearColor(min(1.0, th / 1000.0), t / SLIDE_LEN, scarp, min(1.0, abs(p.y) * 2.0)))
    cl = unreal.GeometryScript_List.convert_array_to_color_list(cols)
    unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(dm, cl)
    nopt = unreal.GeometryScriptCalculateNormalsOptions()
    unreal.GeometryScript_Normals.recompute_normals(dm, nopt)
    if not al.does_asset_exist(MESH):
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", True)
        o.set_editor_property("collision_mode", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        o.set_editor_property("enable_nanite", False)
        o.set_editor_property("enable_recompute_normals", False)
        o.set_editor_property("enable_recompute_tangents", True)
        sm, res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, MESH, o)
    else:
        sm = al.load_asset(MESH)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("enable_recompute_normals", False)
        co.set_editor_property("enable_recompute_tangents", True)
        co.set_editor_property("replace_materials", False)
        lod = unreal.GeometryScriptMeshWriteLOD()
        _, res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, lod)
    mat = al.load_asset(MAT)
    if mat:
        sm.set_material(0, mat)
    al.save_asset(MESH, False)
    return n, str(res)


# ------------------------------------------------------------------------------------------------ material
_NOISE = """
float2 q = P; float n = 0.0; float amp = 0.5;
for (int i = 0; i < OCT; i++) {
  float2 ip = floor(q); float2 f = frac(q); f = f * f * (3.0 - 2.0 * f);
  float a = frac(sin(dot(ip, float2(127.1, 311.7))) * 43758.5453);
  float b = frac(sin(dot(ip + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
  float c = frac(sin(dot(ip + float2(0, 1), float2(127.1, 311.7))) * 43758.5453);
  float d = frac(sin(dot(ip + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
  n += amp * lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y); q = q * 2.03 + 17.1; amp *= 0.5; }
"""

CODE_COLOR = """
float2 P = WP.xy / 420.0;
""" + _NOISE.replace("OCT", "4") + """
float2 cell = floor(WP.xy / 90.0);
float pb = frac(sin(dot(cell, float2(12.9898, 78.233))) * 43758.5453);
float2 off = float2(frac(pb * 17.3), frac(pb * 31.7)) * 0.5 + 0.25;
float rad = 0.12 + 0.22 * frac(pb * 7.1);
float stone = step(0.72, pb) * (1.0 - smoothstep(rad * 0.7, rad, length(frac(WP.xy / 90.0) - off)));
float3 col = lerp(float3(0.19, 0.115, 0.055), float3(0.40, 0.27, 0.14), saturate(n * 1.35 - 0.2));
col = lerp(col, float3(0.26, 0.23, 0.20) * (0.8 + 0.4 * frac(pb * 3.3)), stone * (1.0 - VC.b));
float bands = 0.5 + 0.5 * sin(WP.z / 85.0 + n * 5.0);
float3 soil = lerp(float3(0.40, 0.20, 0.09), float3(0.56, 0.34, 0.17), bands) * (0.8 + 0.4 * n);
col = lerp(col, soil, VC.b);
float rimT = VC.g * 6000.0;
float lip = max(smoothstep(0.82, 1.0, VA), 1.0 - smoothstep(60.0, 380.0, rimT));
col *= lerp(1.0, 0.45, lip * VC.b);
col = lerp(col, col * float3(0.60, 0.57, 0.55), Wet);
float3 Nn = normalize(N);
float3 L = normalize(float3(-0.35, -0.55, 0.76));
float shade = 0.40 + 0.70 * saturate(dot(Nn, L));
float spec = pow(saturate(dot(Nn, normalize(L + float3(0.0, -0.7, 0.4)))), 20.0) * 0.30 * Wet;
return (col * shade + spec) * Bright;
"""

CODE_MASK = """
float2 P = WP.xy / 320.0;
""" + _NOISE.replace("OCT", "2") + """
return step(0.0, Reveal + (n - 0.5) * 0.05 - G) ;
"""

CODE_WPO = """
float k = saturate((Reveal - VC.g) / 0.07);
return float3(0.0, 0.0, -VC.r * 1000.0 * (1.0 - k) * (1.0 - k));
"""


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


def build_material():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        mel.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_LandslideMud", DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
    nws = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -900, 150)
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -900, 300)
    def scalar(name, val, y):
        p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", val)
        return p
    reveal = scalar("Reveal", 1.2, 450)
    wet = scalar("Wetness", 0.0, 550)
    bright = scalar("Brightness", 650.0, 650)   # 1500 read pale beige in PIE (auto exposure)
    cc = _custom(mel, m, CODE_COLOR, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ["WP", "N", "VC", "VA", "Wet", "Bright"], -400, 0)
    mel.connect_material_expressions(wp, "", cc, "WP")
    mel.connect_material_expressions(nws, "", cc, "N")
    mel.connect_material_expressions(vc, "", cc, "VC")
    mel.connect_material_expressions(vc, "A", cc, "VA")
    mel.connect_material_expressions(wet, "", cc, "Wet")
    mel.connect_material_expressions(bright, "", cc, "Bright")
    mk = _custom(mel, m, CODE_MASK, unreal.CustomMaterialOutputType.CMOT_FLOAT1, ["WP", "G", "Reveal"], -400, 300)
    mel.connect_material_expressions(wp, "", mk, "WP")
    mel.connect_material_expressions(vc, "G", mk, "G")
    mel.connect_material_expressions(reveal, "", mk, "Reveal")
    wo = _custom(mel, m, CODE_WPO, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ["VC", "Reveal"], -400, 500)
    mel.connect_material_expressions(vc, "", wo, "VC")
    mel.connect_material_expressions(reveal, "", wo, "Reveal")
    mel.connect_material_property(cc, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(mk, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.connect_material_property(wo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    mel.recompile_material(m)
    al.save_asset(MAT, False)
    return m


# ------------------------------------------------------------------------------------------------ placement
ROCK_MESHES = ["/Game/BluBlu/FreeLowpolyPack/Models/SM_Rock_13", "/Game/BluBlu/FreeLowpolyPack/Models/SM_Rock_10",
               "/Game/BluBlu/FreeLowpolyPack/Models/SM_Rock_07"]
ROCK_MAT = "/Game/Doboroku/Map/Disaster/MI_Landslide_Rock"   # darker: upward rock faces wash out here
TREE_MESH = "/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_01"
TREE_MATS = ["/Game/Doboroku/Map/Materials/MI_WW_Leaves", "/Game/Doboroku/Map/Materials/MI_WW_Bark"]
N_ROCKS = 20
# (t range, share of |v| within the half width, scale range) per zone: the big boulders run furthest
ZONES = [((1700, 2350), 0.55, (0.14, 0.22), 3), ((2600, 3300), 0.7, (0.22, 0.34), 4),
         ((3400, 5700), 0.8, (0.26, 0.46), 10), ((4200, 5400), 0.5, (0.62, 0.85), 3)]
TREES = [(4250.0, -700.0, 35.0), (4950.0, 900.0, -20.0)]     # t, v, yaw offset from downhill


def _rng(seed):
    s = [seed]

    def r():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return s[0] / 0x7FFFFFFF
    return r


def _prep(a, folder="Disaster/Landslide"):
    a.set_folder_path(folder)
    a.set_editor_property("is_spatially_loaded", False)
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return c


def place():
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    rnd = _rng(20260923)
    made = []
    rock_mat = al.load_asset(ROCK_MAT)
    meshes = [al.load_asset(p) for p in ROCK_MESHES]
    specs = []
    for (t0, t1), share, (s0, s1), n in ZONES:
        for _ in range(n):
            specs.append((t0 + (t1 - t0) * rnd(), share, s0 + (s1 - s0) * rnd()))
    specs = specs[:N_ROCKS]
    rocks = []
    for i, (t, share, sc) in enumerate(specs):
        hw = half_width(t)
        v = (rnd() * 2.0 - 1.0) * hw * share
        x, y, z, th = surface(t, v)
        mesh = meshes[i % len(meshes)]
        b = mesh.get_bounds()
        lab = "Landslide_Rock_%d" % i
        a = A.get(lab)
        if a is None:
            a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator())
            a.set_actor_label(lab)
        c = _prep(a)
        c.set_static_mesh(mesh)
        c.set_material(0, rock_mat)
        s = sc * (0.9 + 0.2 * rnd())
        a.set_actor_scale3d(unreal.Vector(s, s * (0.85 + 0.3 * rnd()), s * (0.75 + 0.3 * rnd())))
        zz = z + (b.box_extent.z * 0.6 - b.origin.z) * s
        a.set_actor_location(unreal.Vector(x, y, zz), False, False)
        a.set_actor_rotation(unreal.Rotator(pitch=rnd() * 40 - 20, yaw=rnd() * 360, roll=rnd() * 40 - 20), False)
        rocks.append(a)
        made.append(a)
    tree_mesh = al.load_asset(TREE_MESH)
    trees = []
    down_yaw = math.degrees(math.atan2(DOWN[1], DOWN[0]))
    for i, (t, v, yo) in enumerate(TREES):
        x, y, z, th = surface(t, v)
        lab = "Landslide_Tree_%d" % i
        a = A.get(lab)
        if a is None:
            a = eas.spawn_actor_from_object(tree_mesh, unreal.Vector(x, y, z), unreal.Rotator())
            a.set_actor_label(lab)
        c = _prep(a)
        for k, mp in enumerate(TREE_MATS):
            c.set_material(k, al.load_asset(mp))
        a.set_actor_scale3d(unreal.Vector(2.3, 2.3, 2.3))
        # fallen over downhill: the trunk (local +Z) lies along the slide, a little buried
        a.set_actor_location(unreal.Vector(x, y, z - 90.0), False, False)
        a.set_actor_rotation(unreal.Rotator(pitch=-82.0, yaw=down_yaw + yo, roll=0.0), False)
        trees.append(a)
        made.append(a)
    deb = A["Landslide_Debris"]
    _prep(deb)
    deb.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    made.append(deb)
    old = A.get("Landslide_Scar")
    rd = A["Disaster_Rain"]
    views = rd.get_editor_property("views")
    v3 = views[3]
    v3.set_editor_property("Actors", [deb] + rocks + trees)
    views[3] = v3
    rd.modify()
    rd.set_editor_property("views", views)
    made.append(rd)
    if old:
        eas.destroy_actor(old)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    if old:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(rocks), len(trees)
