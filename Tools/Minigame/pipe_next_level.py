"""Look of the NEXT sewer minigame: dresses Lvl_PipeCleaner_Next (2026-12-23). The level must be open, PIE stopped.

    import pipe_next_level as L
    L.dress()        # materials, lights, dirt / robot looks, props, post process; safe to run again; saves the level

Only instances placed in the Next level are changed (component overrides), never the shared blueprints.
New actors: label PL_*, tag PNLook, folder NextLook, no collision, no navigation, no shadow.
"""
import collections
import math

import unreal

NEXT = "/Game/MiniGames/PipeCleaner/Next/"
LVL = NEXT + "Lvl_PipeCleaner_Next"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CH = ((3150.0, 1), (6300.0, -1), (9450.0, 1))               # manhole chambers: x, side of the branch
DRAINS = ((550, 1), (1550, -1), (4600, 1), (4700, -1), (7600, 1), (7700, -1), (11500, 1), (11550, -1), (12350, 1))
WARM, COOL = (1.0, 0.82, 0.60), (0.66, 0.90, 1.0)
SWAP = {"MI_PipeWall": "M_SewerWall_Next", "MI_PipeJoint": "M_SewerRing_Next", "MI_PipeCap": "MI_SewerIron_Next",
        "MI_SewerIron": "MI_SewerIron_Next", "MI_SewerBlack": "M_DrainHole_Next"}
LAMP_X = (-3500, -2500, -1500, -500, 500, 1500, 4500, 7500, 10500, 11500, 12500, 13500, 14500, 15500, 16500)
LIGHT_X = (450, 1400, 2250, 4150, 5250, 7300, 8400, 10450, 11400, 12500)
EXPOSURE, LAMP_CD, DAY_CD, BRANCH_CD, HEAD_CD = 0.0, 800.0, 3200.0, 700.0, 60.0


def V(x, y, z):
    return unreal.Vector(x, y, z)


def asset(n):
    a = unreal.load_asset(NEXT + n)
    if a is None:
        raise RuntimeError(n)
    return a


def check():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split(".")[0] != LVL:
        raise RuntimeError("open level is " + w.get_path_name())
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE is running")


def acts():
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def _finish(a, label):
    a.set_actor_label("PL_" + label)
    a.set_folder_path("NextLook")
    a.set_editor_property("tags", ["PNLook"])
    return a


def mesh(label, sm, loc, rot=None, scale=None, mat=None, movable=False):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot or unreal.Rotator())
    c = a.static_mesh_component
    if movable:
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("static_mesh", asset(sm))
    if mat:
        c.set_material(0, asset(mat))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for k in ("can_ever_affect_navigation", "cast_shadow"):
        c.set_editor_property(k, False)
    if scale:
        a.set_actor_scale3d(scale)
    return _finish(a, label)


def light(label, cls, loc, cd, radius, col, rot=None, src=25.0, cone=None, spec=1.0):
    a = eas.spawn_actor_from_class(cls, loc, rot or unreal.Rotator())
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_light_color(unreal.LinearColor(col[0], col[1], col[2], 1.0))
    c.set_cast_shadows(False)
    c.set_editor_property("source_radius", src)
    c.set_editor_property("specular_scale", spec)
    c.set_editor_property("cast_volumetric_shadow", False)
    c.set_editor_property("volumetric_scattering_intensity", 0.0)
    if cone:
        c.set_editor_property("inner_cone_angle", cone[0])
        c.set_editor_property("outer_cone_angle", cone[1])
    return _finish(a, label)


def wall_rot(xaxis):
    return unreal.MathLibrary.make_rot_from_xz(unreal.Vector(*xaxis), V(0, 0, 1))


def main_wall(x, side, z):
    """point on the round wall of the main pipe and the rotation that looks at the axis"""
    y = math.sqrt(1250.0 ** 2 - (z - 350.0) ** 2)
    return V(x, side * y, z), wall_rot((0.0, -side * y / 1250.0, -(z - 350.0) / 1250.0))


def branch_wall(cx, sx, y, z):
    dx = math.sqrt(1000.0 ** 2 - (z - 600.0) ** 2)
    return V(cx + sx * dx, y, z), wall_rot((-sx * dx / 1000.0, 0.0, -(z - 600.0) / 1000.0))


def clear():
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("PL_"):
            eas.destroy_actor(a)
            n += 1
    return n


def swap_materials():
    n = collections.Counter()
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("PL_"):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_material(0)
            k = m.get_name() if m else ""
            if k in SWAP:
                a.modify()
                c.modify()
                c.set_material(0, asset(SWAP[k]))
                n[k] += 1
    return dict(n)


def old_lights_off():
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() in ("BP_PipeStraight_C", "BP_PipeBranch_C", "BP_Manhole_C"):
            for c in a.get_components_by_class(unreal.PointLightComponent):
                if c.get_editor_property("visible"):
                    a.modify()
                    c.modify()
                    c.set_visibility(False)     # set_editor_property re-runs the construction script, which turns the others on again
                    n += 1
    return n


def lights():
    P, S = unreal.PointLight, unreal.SpotLight
    down = unreal.Rotator(0, -90, 0)
    for x in LIGHT_X:
        light("Lamp_%d" % x, P, V(x, 0, 760), LAMP_CD, 2000, WARM, src=30, spec=0.8)
    for i, (cx, s) in enumerate(CH):
        light("Day_%d" % i, S, V(cx, 0, 1640), DAY_CD, 2600, COOL, down, 60, (24, 50), 0.7)
        for k, y in enumerate((2400, 3700)):
            light("Branch_%d_%d" % (i, k), P, V(cx, s * y, 860), BRANCH_CD, 1700, WARM, src=30, spec=0.8)
        mesh("Shaft_%d" % i, "SM_ManholeShaft_Next", V(cx, 0, 0))
    A = acts()
    a = A["PN_ShaftLamp"]
    a.modify()
    c = a.get_component_by_class(unreal.PointLightComponent)
    c.modify()
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", 130.0)
    c.set_light_color(unreal.LinearColor(COOL[0], COOL[1], COOL[2], 1.0))
    c.set_cast_shadows(False)


def props():
    A = acts()
    n = collections.Counter()
    for l, a in A.items():                                   # copies that hang above the picture (z 845..1010): replaced below
        if l.startswith(("SD_Pipe_", "SD_Brk_")):
            eas.destroy_actor(a)
            n["old pipes removed"] += 1
    for x in LAMP_X:
        for s in (1, -1):
            p, r = main_wall(x, s, 712.0)
            mesh("LampM_%d_%d" % (x, s), "SM_SewerLamp_Next", p, r, V(1.25, 1.25, 1.25))
    for i, (cx, s) in enumerate(CH):
        for y in (2400, 3600, 4800, 6000):
            for sx in (1, -1):
                p, r = branch_wall(cx, sx, s * y, 720.0)
                mesh("LampB_%d_%d_%d" % (i, y, sx), "SM_SewerLamp_Next", p, r, V(1.25, 1.25, 1.25))
        back = -s * 1550.0
        r = wall_rot((0.0, float(s), 0.0))
        mesh("Steps_%d" % i, "SM_SewerSteps_Next", V(cx - 560, back, 0), r)
        mesh("Valve_%d" % i, "SM_SewerValve_Next", V(cx + 420, back, 0), r)
        mesh("Cabinet_%d" % i, "SM_SewerCabinet_Next", V(cx - 60, back, 330), r)
    # pipe bundle on one wall, handrail on the other
    for (x0, x1, s) in ((-4500, 2150, 1), (4150, 5300, -1), (7300, 8450, 1), (10450, 17100, -1)):
        k = max(1, int(round((x1 - x0) / 600.0)))
        f = (x1 - x0) / k / 600.0
        for j in range(k):
            p, r = main_wall(x0 + (j + 0.5) * (x1 - x0) / k, s, 590.0)
            mesh("Pipes_%d_%d" % (x0, j), "SM_SewerPipes_Next", p, r, V(1, f, 1))
        x = x0 + 190.0
        while x < x1 - 150:
            if all(abs(x - d) > 330 for d, ds in DRAINS if ds == -s) and abs((x + 500) % 1000 - 500) > 185:
                p, r = main_wall(x, -s, 300.0)
                mesh("Rail_%d" % x, "SM_SewerRail_Next", p, r)
                n["rails"] += 1
                x += 330
            else:
                x += 20
    return dict(n)


DIRT = {"BP_Dirt_Sediment_C": ("SM_Dirt_Sediment_Next", 3.0), "BP_Dirt_Grease_C": ("SM_Dirt_Grease_Next", 2.2),
        "BP_Dirt_Debris_C": ("SM_Dirt_Debris_Next", 2.4), "BP_Dirt_Root_C": ("SM_Dirt_Root_Next", 2.4)}


def dirt():
    n = collections.Counter()
    for a in eas.get_all_level_actors():
        k = a.get_class().get_name()
        if k not in DIRT:
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name() == "DirtModel":
                a.modify()
                c.modify()
                # set_editor_property would re-run the construction script and leave c stale: use the plain setters
                c.set_static_mesh(asset(DIRT[k][0]))
                c.set_material(0, asset("MI_SewerDirt_Next"))
                c.set_material(1, asset("M_SewerStain_Next"))
                c.set_cast_shadow(False)
                n[k] += 1
    return dict(n)


def robots():
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "BP_CleanerRobot_C":
            continue
        i = a.get_editor_property("PlayerIndex")
        t = a.get_actor_transform()
        yaw = a.get_actor_rotation().yaw
        rt = unreal.Rotator(0, 0, yaw)
        K = unreal.AttachmentRule.KEEP_WORLD
        b = mesh("Beam_%d" % i, "SM_RobotBeam_Next", t.transform_location(V(95, 0, -66)), rt, movable=True)
        s = mesh("RShadow_%d" % i, "SM_RobotShadow_Next", t.transform_location(V(0, 0, -69)), rt, movable=True)
        g = mesh("Gear_%d" % i, "SM_RobotGear_Next", t.transform_location(V(0, 0, -70)), rt, movable=True)
        l = light("Head_%d" % i, unreal.SpotLight, t.transform_location(V(90, 0, 40)), HEAD_CD, 1300, (1.0, 0.90, 0.70),
                  unreal.Rotator(0, -11, yaw), 10, (14, 34), 0.5)
        for x in (b, s, g, l):
            x.attach_to_actor(a, "", K, K, K, False)
    for a in eas.get_all_level_actors():                       # last: this re-runs the construction script of the robot
        if a.get_class().get_name() == "BP_CleanerRobot_C":
            a.modify()                                         # not instance-editable: written through the C++ helper, saved with the level
            v = ",".join("/Script/Engine.MaterialInstanceConstant'%sMI_RobotBody_P%d_Next.MI_RobotBody_P%d_Next'" % (NEXT, k, k) for k in (1, 2, 3, 4))
            if not unreal.DoborokuDebugLibrary.set_property_by_name(a, "ColorMaterials", "(%s)" % v):
                raise RuntimeError("ColorMaterials")


def post():
    a = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(6300, 0, 800))
    _finish(a, "Post")
    a.set_editor_property("unbound", True)
    s = a.get_editor_property("settings")
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_bias", EXPOSURE),
                 ("auto_exposure_apply_physical_camera_exposure", False), ("vignette_intensity", 0.35), ("bloom_intensity", 0.35),
                 ("color_saturation", unreal.Vector4(1.08, 1.08, 1.08, 1.0)), ("color_contrast", unreal.Vector4(1.06, 1.06, 1.06, 1.0))):
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    a.set_editor_property("settings", s)
    # the opening shot in the street keeps the automatic exposure it was made with
    c = acts()["PN_IntroCam"]
    c.modify()
    cc = c.camera_component
    cc.modify()
    s = cc.get_editor_property("post_process_settings")
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM), ("auto_exposure_bias", 1.0)):
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    cc.set_editor_property("post_process_settings", s)


def surge():
    """the reward flood runs with clear water here (Show_SewerSurge of this level only)"""
    a = acts()["Show_SewerSurge"]
    a.modify()
    for k, v in (("water_material", asset("M_SewerSurge_Next")), ("drop_material", asset("MI_SewerDrop_Next")),
                 ("water_color", unreal.LinearColor(0.012, 0.115, 0.115, 1)), ("foam_color", unreal.LinearColor(0.52, 0.72, 0.70, 1)),
                 ("mist_color", unreal.LinearColor(0.00016, 0.00023, 0.00023, 1)), ("drop_size", 20.0)):
        a.set_editor_property(k, v)


def save():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def dress():
    check()
    print("cleared", clear())
    print("materials", swap_materials())
    print("old lights off", old_lights_off())
    lights()
    print("props", props())
    print("dirt", dirt())
    robots()
    post()
    surge()
    print("actors", len(eas.get_all_level_actors()), "saved", save())
