"""Bridge inspection minigame, stage 1: materials, level, bridge geometry and defect candidates.

Screen (design 1920x1080) <-> world, orthographic camera looking -Y:
    X = (x - 960) * S          Z = CAM_Z - (y - 540) * S          S = 3.45 / 1.3 = 2.654 cm/px
Camera at (0, CAM_Y, CAM_Z), ortho width 1920 * S.  Rail top (Z 1550) is at y 258, ground (Z 0) at y 842.
(Stage 1 used S 3.45 / CAM_Z 759; request 40 zoomed in 1.3x and centred the bridge in y 150..950.)

    import build_level as L
    L.materials(); L.meshes()          # assets
    L.new_level(); L.populate()        # level (new_level closes the current map without saving!)
    L.candidates()                     # -> list of dicts; L.write_candidates(gs_path) stores them in the GS
"""
import math

import unreal

ROOT = "/Game/MiniGames/BridgeInspection"
MAT = ROOT + "/Materials"
MAP = ROOT + "/Maps/Lvl_BridgeInspection"

S = 3.45 / 1.3           # request 40 (stage 1: 3.45)
CAM_Z = 634.5            # spec add-2: ground Z 0 at y 779 (request 40: 801.5, stage 1: 759)
CAM_Y = 10000.0
ORTHO_W = 1920 * S

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()

# request 36: screen colours (sRGB 0-255) from mock_defects_game.png / the spec reference colours; the flat
# material is unlit and the post process has no tone curve (BI_PostProcess), so the MI gets the linear value.
COLORS_SRGB = {
    "Concrete": (184, 181, 177),
    "ConcreteDark": (165, 162, 158),
    "Deck": (192, 190, 186),
    "Steel": (151, 169, 181),
    "SteelDark": (125, 143, 157),
    "Rail": (140, 158, 172),
    "Ground": (150, 140, 120),
    "Grass": (120, 155, 90),
    "River": (110, 160, 210),
    "Sky": (170, 210, 240),
}


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


COLORS = {k: tuple(round(_lin(v), 4) for v in c) for k, c in COLORS_SRGB.items()}

DEFECT_HLSL = r"""
float2 p = uv * 2.0 - 1.0;
float r = length(p);
float a = atan2(p.y, p.x);
float3 col = float3(0,0,0);
float m = 0;
int t = (int)round(Type);
if (t == 0) {
  float edge = 0.80 + 0.08 * sin(a * 5.0 + 1.3) + 0.05 * sin(a * 9.0);
  m = step(r, edge);
  col = float3(0.45, 0.32, 0.22);
  float bars = step(abs(frac(p.y * 1.5 + 0.5) - 0.5), 0.11) * step(abs(p.x), 0.72);
  col = lerp(col, float3(0.22, 0.10, 0.05), bars);
} else if (t == 1) {
  float edge = 0.74 + 0.14 * sin(a * 3.0 + 0.5) + 0.08 * sin(a * 7.0 + 2.0);
  m = step(r, edge);
  col = float3(0.34, 0.34, 0.35) - 0.08 * step(r, edge * 0.55);
} else if (t == 2) {
  float edge = 0.86 + 0.05 * sin(a * 6.0);
  m = step(r, edge);
  col = float3(0.90, 0.42, 0.10);
  float sp = step(frac(sin(dot(floor(uv * 6.0), float2(12.9898, 78.233))) * 43758.5453), 0.35);
  col = lerp(col, float3(0.50, 0.20, 0.06), sp * step(r, 0.72));
} else {
  float k = floor(p.x * 2.2 + 0.5);
  float c = step(abs(frac(p.x * 2.2 + 0.5) - 0.5), 0.16) * step(abs(p.x), 0.9);
  float len = 0.8 + 0.9 * frac(sin(k * 37.1 + 3.0) * 91.7);
  m = c * step(-0.9, p.y) * step(p.y, -0.9 + len);
  m = max(m, step(abs(p.y + 0.78), 0.14) * step(abs(p.x), 0.86));
  col = float3(0.97, 0.97, 0.95);
}
return float4(col, m);
"""


def _mat(name):
    return MAT + "/" + name


def _create(name, path, cls, factory):
    full = path + "/" + name
    if EAL.does_asset_exist(full):
        return EAL.load_asset(full)
    a = AT.create_asset(name, path, cls, factory)
    print("CREATED", full)
    return a


def materials():
    m = _create("M_BI_Flat", MAT, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    vp = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0)
    vp.set_editor_property("parameter_name", "Color")
    vp.set_editor_property("default_value", unreal.LinearColor(0.7, 0.7, 0.7, 1))
    MEL.connect_material_property(vp, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    for n, c in COLORS.items():
        mi = _create("MI_BI_" + n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, m)
        MEL.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(c[0], c[1], c[2], 1))
        EAL.save_asset(mi.get_path_name().split(".")[0])
    EAL.save_asset(_mat("M_BI_Flat"))

    d = _create("M_BI_Defect", MAT, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(d)
    d.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    d.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    d.set_editor_property("two_sided", True)
    tc = MEL.create_material_expression(d, unreal.MaterialExpressionTextureCoordinate, -700, 0)
    tp = MEL.create_material_expression(d, unreal.MaterialExpressionScalarParameter, -700, 150)
    tp.set_editor_property("parameter_name", "Type")
    cu = MEL.create_material_expression(d, unreal.MaterialExpressionCustom, -400, 0)
    cu.set_editor_property("code", DEFECT_HLSL)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    ins = []
    for nm in ("uv", "Type"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    MEL.connect_material_expressions(tc, "", cu, "uv")
    MEL.connect_material_expressions(tp, "", cu, "Type")
    rgb = MEL.create_material_expression(d, unreal.MaterialExpressionComponentMask, -150, 0)
    rgb.set_editor_property("r", True); rgb.set_editor_property("g", True); rgb.set_editor_property("b", True)
    rgb.set_editor_property("a", False)
    al = MEL.create_material_expression(d, unreal.MaterialExpressionComponentMask, -150, 150)
    for k in "rgb":
        al.set_editor_property(k, False)
    al.set_editor_property("a", True)
    MEL.connect_material_expressions(cu, "", rgb, "")
    MEL.connect_material_expressions(cu, "", al, "")
    MEL.connect_material_property(rgb, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(al, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(d)
    EAL.save_asset(_mat("M_BI_Defect"))
    for t in range(4):
        mi = _create("MI_BI_Defect_%d" % t, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, d)
        MEL.set_material_instance_scalar_parameter_value(mi, "Type", float(t))
        EAL.save_asset(_mat("MI_BI_Defect_%d" % t))
    return "ok"


def _find_rot(src_to):
    """Rotator whose rotate_vector maps each (local -> world) pair in src_to (checked on roll/pitch/yaw steps of 90)."""
    for p in (0, 90, -90, 180):
        for yw in (0, 90, -90, 180):
            for rl in (0, 90, -90, 180):
                r = unreal.Rotator(pitch=p, yaw=yw, roll=rl)
                ok = True
                for a, b in src_to:
                    ax = {(1, 0, 0): r.get_forward_vector, (0, 1, 0): r.get_right_vector, (0, 0, 1): r.get_up_vector}[tuple(a)]
                    v = ax()
                    if abs(v.x - b[0]) + abs(v.y - b[1]) + abs(v.z - b[2]) > 1e-3:
                        ok = False
                        break
                if ok:
                    return r
    return None


# local X -> X, local Y -> Z, local Z (extrusion) -> -Y : polygons drawn in (X, Z), extruded toward the back
ROT_EXTRUDE = None
# plane: local X -> X, local Y -> -Z (UV v runs down the screen), normal +Z -> +Y (toward the camera)
ROT_PLANE = None


def rots():
    global ROT_EXTRUDE, ROT_PLANE
    ROT_EXTRUDE = _find_rot([((1, 0, 0), (1, 0, 0)), ((0, 1, 0), (0, 0, 1)), ((0, 0, 1), (0, -1, 0))])
    ROT_PLANE = _find_rot([((1, 0, 0), (1, 0, 0)), ((0, 1, 0), (0, 0, -1)), ((0, 0, 1), (0, 1, 0))])
    return ROT_EXTRUDE, ROT_PLANE


def _poly_mesh(name, pts, depth):
    path = ROOT + "/Meshes/" + name
    if EAL.does_asset_exist(path):
        return EAL.load_asset(path)
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptPrimitiveOptions()
    poly = [unreal.Vector2D(x, y) for x, y in pts]
    unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
        dm, opts, unreal.Transform(), poly, depth, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    print("CREATED", path, res)
    return EAL.load_asset(path)


# abutment lower part, left: outer edge X -3070 (top, Z 700) -> -3170 (bottom, Z 0); inner edge X -2360
ABUT_L = [(-3170, 0), (-2360, 0), (-2360, 700), (-3070, 700)]


def meshes():
    EAL.make_directory(ROOT + "/Meshes")
    _poly_mesh("SM_BI_AbutmentL", ABUT_L, 800)
    _poly_mesh("SM_BI_AbutmentR", [(-x, z) for x, z in reversed(ABUT_L)], 800)
    return "ok"


def new_level():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if EAL.does_asset_exist(MAP):
        return les.load_level(MAP)
    return les.new_level(MAP, False)


# ---------------------------------------------------------------- bridge layout (world cm)
# (label, X0, X1, Z0, Z1, front Y, depth, colour)
def boxes():
    b = []
    b.append(("Deck", -3000, 3000, 1270, 1390, 420, 840, "Deck"))
    b.append(("PCGirderL", -2680, -1170, 880, 1270, 380, 700, "Concrete"))
    b.append(("PCGirderR", 1170, 2680, 880, 1270, 380, 700, "Concrete"))
    # steel girder: web (recessed), flanges, 5 stiffeners (6 panels)
    b.append(("SteelWeb", -1170, 1170, 800, 1230, 330, 600, "Steel"))
    b.append(("SteelFlangeTop", -1170, 1170, 1230, 1270, 380, 700, "SteelDark"))
    b.append(("SteelFlangeBottom", -1170, 1170, 760, 800, 380, 700, "SteelDark"))
    for k in range(7):
        x = -1170 + k * 390
        x0, x1 = (x, x + 30) if k == 0 else ((x - 30, x) if k == 6 else (x - 15, x + 15))
        b.append(("SteelStiffener%d" % k, x0, x1, 800, 1230, 370, 600, "SteelDark"))
    for s in (-1, 1):
        n = "L" if s < 0 else "R"
        cx = 1190 * s
        b.append(("PierColumn" + n, cx - 320, cx + 320, 0, 500, 250, 500, "ConcreteDark"))
        b.append(("PierCap" + n, cx - 370, cx + 370, 500, 700, 280, 560, "Concrete"))
        b.append(("BreastWall" + n, *sorted((3070 * s, 2680 * s)), 700, 1390, 380, 700, "ConcreteDark"))
        # bearings: abutment (under PC girder), pier (under PC girder), pier (under steel girder)
        b.append(("BearingAbut" + n, *sorted((2660 * s, 2380 * s)), 700, 880, 300, 400, "SteelDark"))
        b.append(("BearingPierPC" + n, *sorted((1480 * s, 1200 * s)), 700, 880, 300, 400, "SteelDark"))
        b.append(("BearingPierSteel" + n, *sorted((1120 * s, 870 * s)), 700, 760, 300, 400, "SteelDark"))
    # guard rail: two bars + posts
    b.append(("RailBarTop", -2980, 2980, 1515, 1550, 430, 20, "Rail"))
    b.append(("RailBarMid", -2980, 2980, 1440, 1470, 430, 20, "Rail"))
    for i in range(16):
        x = -2960 + i * (5920 / 15.0)
        b.append(("RailPost%02d" % i, x - 18, x + 18, 1390, 1550, 432, 24, "Rail"))
    # ground, grass, river, sky
    b.append(("GroundL", -5000, -900, -2000, 0, 900, 2800, "Ground"))
    b.append(("GroundR", 900, 5000, -2000, 0, 900, 2800, "Ground"))
    b.append(("GrassL", -5000, -900, -45, 0, 905, 20, "Grass"))
    b.append(("GrassR", 900, 5000, -45, 0, 905, 20, "Grass"))
    b.append(("RiverBed", -900, 900, -2000, -260, 900, 2800, "Ground"))
    b.append(("River", -900, 900, -260, -70, 910, 30, "River"))
    b.append(("Sky", -8000, 8000, -3000, 6000, -3000, 20, "Sky"))
    return b


def _px(X, Z):
    return 960 + X / S, 540 + (CAM_Z - Z) / S


def populate():
    rots()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("BI_"):
            eas.destroy_actor(a)
    cube = EAL.load_asset("/Engine/BasicShapes/Cube")
    plane = EAL.load_asset("/Engine/BasicShapes/Plane")
    made = []

    def mi(c):
        return EAL.load_asset(_mat("MI_BI_" + c))

    for label, x0, x1, z0, z1, yf, dep, col in boxes():
        a = eas.spawn_actor_from_object(cube, unreal.Vector((x0 + x1) / 2, yf - dep / 2, (z0 + z1) / 2))
        a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, dep / 100, (z1 - z0) / 100))
        a.set_actor_label("BI_" + label)
        a.set_folder_path("Bridge")
        a.static_mesh_component.set_material(0, mi(col))
        a.static_mesh_component.set_editor_property("cast_shadow", False)
        made.append(a)
    for n in "LR":
        sm = EAL.load_asset(ROOT + "/Meshes/SM_BI_Abutment" + n)
        a = eas.spawn_actor_from_object(sm, unreal.Vector(0, 380, 0), ROT_EXTRUDE)
        a.set_actor_label("BI_Abutment" + n)
        a.set_folder_path("Bridge")
        a.static_mesh_component.set_material(0, mi("Concrete"))
        made.append(a)
    # defect planes (placed off screen, moved by the GameState)
    for i in range(20):
        a = eas.spawn_actor_from_object(plane, unreal.Vector(0, 400, -5000), ROT_PLANE)
        a.set_actor_label("BI_Defect%02d" % i)
        a.set_folder_path("Defects")
        a.tags = ["BIDefect"]
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_material(0, EAL.load_asset(_mat("MI_BI_Defect_0")))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("cast_shadow", False)
        a.set_actor_hidden_in_game(True)
        made.append(a)
    # camera
    cam = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, CAM_Y, CAM_Z), unreal.Rotator(pitch=0, yaw=-90, roll=0))
    cam.set_actor_label("BI_Camera")
    cc = cam.camera_component
    cc.set_editor_property("projection_mode", unreal.CameraProjectionMode.ORTHOGRAPHIC)
    cc.set_editor_property("ortho_width", ORTHO_W)
    cc.set_editor_property("constrain_aspect_ratio", True)
    cc.set_editor_property("aspect_ratio", 1920.0 / 1080.0)
    cc.set_editor_property("auto_calculate_ortho_planes", False)
    cc.set_editor_property("ortho_near_clip_plane", 0.0)
    cc.set_editor_property("ortho_far_clip_plane", 40000.0)
    made.append(cam)
    # post process: fixed exposure, no vignette / bloom
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_actor_label("BI_PostProcess")
    ppv.set_editor_property("unbound", True)
    s = ppv.get_editor_property("settings")
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_bias", 0.0),
                 ("auto_exposure_apply_physical_camera_exposure", False), ("vignette_intensity", 0.0),
                 ("bloom_intensity", 0.0)):
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)
    made.append(ppv)
    ws = world.get_world_settings()
    gm = unreal.load_object(None, ROOT + "/Blueprints/BP_GM_BridgeInspection.BP_GM_BridgeInspection_C")
    ws.set_editor_property("default_game_mode", gm)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(made)


# ---------------------------------------------------------------- defect candidates (design px)
def _grid(lo, hi):
    ln = hi - lo
    if ln < 1:
        return [(lo + hi) / 2]
    n = int(ln // 40) + 1
    if n == 1:
        return [(lo + hi) / 2]
    return [lo + ln * i / (n - 1) for i in range(n)]


# visible part of the defect pictures (T_Defect_*.png, 512 px): x 16..494 (94 %), y 92..418 (64 %)
PIC_W, PIC_H = 0.94, 0.64


def candidate_faces():
    """(label, material 0=concrete 1=steel, X0, X1, Z0, Z1, front Y, image square px, half-extent x, half-extent y)

    image square (request 36): concrete / steel girder 100 px, bearings 58 px; the efflorescence picture is drawn
    1.1x (GS TypeSizeDiv).  The half-extents are the VISIBLE picture (94 % wide, 64 % tall), for the larger size a
    face can get (concrete: efflorescence 110 px wide, rebar/spalling 100 px tall), so the picture stays on the member."""
    cx, cy = round(110 * PIC_W / 2), round(100 * PIC_H / 2)      # 52, 32
    sx, sy = round(100 * PIC_W / 2), round(100 * PIC_H / 2)      # 47, 32
    bx, by = round(58 * PIC_W / 2), round(58 * PIC_H / 2)        # 27, 19
    f = []
    for s, n in ((-1, "L"), (1, "R")):
        f.append(("PCGirder" + n, 0, *sorted((2680 * s, 1170 * s)), 880, 1270, 380, 100, cx, cy))
        # abutment lower part: use the narrower top width so the plate never leaves the sloped face
        f.append(("Abutment" + n, 0, *sorted((3070 * s, 2360 * s)), 0, 700, 380, 100, cx, cy))
        f.append(("BreastWall" + n, 0, *sorted((3070 * s, 2680 * s)), 700, 1390, 380, 100, cx, cy))
        f.append(("PierColumn" + n, 0, 1190 * s - 320, 1190 * s + 320, 0, 500, 250, 100, cx, cy))
        f.append(("BearingAbut" + n, 1, *sorted((2660 * s, 2380 * s)), 700, 880, 300, 58, bx, by))
        f.append(("BearingPierPC" + n, 1, *sorted((1480 * s, 1200 * s)), 700, 880, 300, 58, bx, by))
    f.append(("SteelGirder", 1, -1170, 1170, 760, 1270, 380, 100, sx, sy))
    return f


def candidates(report=None):
    """grid points 40 px apart on each face, inset by the visible picture; request 40: drop every spot whose picture
    would leave the 1920x1080 screen or whose centre the magnifier cannot reach (y 150..950)."""
    out = []
    for label, mat, x0, x1, z0, z1, yf, size, hx, hy in candidate_faces():
        px0, py1 = _px(x0, z0)
        px1, py0 = _px(x1, z1)
        for y in _grid(py0 + hy, py1 - hy):
            for x in _grid(px0 + hx, px1 - hx):
                if x - hx < 0 or x + hx > 1920 or y - hy < 0 or y + hy > 1080 or not 150 <= y <= 950:
                    if report is not None:
                        report.append((label, round(x), round(y)))
                    continue
                out.append(dict(face=label, mat=mat, x=round(x, 1), y=round(y, 1), size=size, yf=yf))
    return out


def face_sizes():
    """screen size (px) of the main members, for the report"""
    rows = [("鋼桁の側面", -1170, 1170, 760, 1270), ("左右の桁の側面", -2680, -1170, 880, 1270),
            ("橋台の下の部分(上辺/下辺)", -3070, -2360, 0, 700), ("橋台の胸壁", -3070, -2680, 700, 1390),
            ("橋脚の柱", -1510, -870, 0, 500), ("橋脚の梁", -1560, -820, 500, 700),
            ("床版の側面", -3000, 3000, 1270, 1390), ("支承(コンクリートの桁の下)", -1480, -1200, 700, 880),
            ("支承(鋼桁の下)", -1120, -870, 700, 760)]
    return [(n, round((x1 - x0) / S), round((z1 - z0) / S)) for n, x0, x1, z0, z1 in rows]


def write_candidates(gs_path, cands):
    BS = unreal.BlueprintService
    pos = ",".join("(X=%.1f,Y=%.1f)" % (c["x"], c["y"]) for c in cands)
    res = [BS.set_variable_default_value(gs_path, "CandPos", "(%s)" % pos),
           BS.set_variable_default_value(gs_path, "CandMat", "(%s)" % ",".join(str(c["mat"]) for c in cands)),
           BS.set_variable_default_value(gs_path, "CandSize", "(%s)" % ",".join("%.1f" % c["size"] for c in cands)),
           BS.set_variable_default_value(gs_path, "CandY", "(%s)" % ",".join("%.1f" % c["yf"] for c in cands))]
    return res
