"""Water gate (防災「水門」) rebuilt across the branch river, 2026-09-24.

The first version stood on the west bank beside the river. This one spans the channel of Water_River_Branch at
y ~ 6500: two piers standing in the river, two closed blue steel leaves between them and the banks, a service
bridge with railings on top, the machine house in the middle, and wing walls on both banks. Everything is
/Engine/BasicShapes/Cube with the project's concrete / steel / roof materials. Piece order in
BuiltSwitch_WaterGate.ShowWhenBuilt is bottom-up, so the gate rises from the riverbed in a sensible order.

    import watergate_build as W; W.build()
"""
import math

import unreal

CUBE = "/Engine/BasicShapes/Cube"
M_CON = "/Game/Doboroku/Map/Materials/Lot/MI_Lot_Concrete"
M_STEEL = "/Game/Doboroku/Map/Materials/Lot/MI_Gate_Steel"
M_ROOF = "/Game/Doboroku/Map/Materials/Lot/MI_Gate_Roof"

P1 = (-19299.0, 10327.0)
P2 = (-18271.0, 4719.0)
Y_AT = 6500.0
BED = -760.0
TOP = 1300.0
SPAN = 3600.0           # between the bank rims


def _frame():
    t = (P1[1] - Y_AT) / (P1[1] - P2[1])
    c = (P1[0] + (P2[0] - P1[0]) * t, Y_AT)
    f = (P2[0] - P1[0], P2[1] - P1[1])
    l = math.hypot(*f)
    f = (f[0] / l, f[1] / l)            # downstream
    u = (-f[1], f[0])                    # across (local X of every piece)
    return c, u, f


def pieces():
    """(label, material, (u, v, z) centre, (size_u, size_v, size_z))"""
    h = SPAN / 2
    out = [
        ("WaterGate_WingL", M_CON, (-h - 200, 0, (BED + 120) / 2), (400, 2600, 120 - BED)),
        ("WaterGate_WingR", M_CON, (h + 200, 0, (BED + 120) / 2), (400, 2600, 120 - BED)),
        ("WaterGate_PierL", M_CON, (-h / 3, 0, (BED + TOP) / 2), (520, 1700, TOP - BED)),
        ("WaterGate_PierR", M_CON, (h / 3, 0, (BED + TOP) / 2), (520, 1700, TOP - BED)),
        ("WaterGate_TowerL", M_CON, (-h - 250, 0, (BED + TOP) / 2), (500, 1700, TOP - BED)),
        ("WaterGate_TowerR", M_CON, (h + 250, 0, (BED + TOP) / 2), (500, 1700, TOP - BED)),
        ("WaterGate_Gate", M_STEEL, (0, 120, BED + 520), (SPAN / 3 - 520 + 60, 160, 1040)),
        ("WaterGate_GateL", M_STEEL, (-2 * h / 3 + (h / 3 - 260) / 2 - 130, 120, BED + 520), (h * 2 / 3 - 260 - 250 + 60, 160, 1040)),
        ("WaterGate_GateR", M_STEEL, (2 * h / 3 - (h / 3 - 260) / 2 + 130, 120, BED + 520), (h * 2 / 3 - 260 - 250 + 60, 160, 1040)),
        ("WaterGate_Beam", M_CON, (0, 0, TOP + 90), (SPAN + 700, 1300, 180)),
        ("WaterGate_RailU", M_STEEL, (0, -600, TOP + 290), (SPAN + 600, 40, 40)),
        ("WaterGate_RailD", M_STEEL, (0, 600, TOP + 290), (SPAN + 600, 40, 40)),
        ("WaterGate_House", M_CON, (0, 0, TOP + 180 + 380), (1500, 900, 760)),
        ("WaterGate_Roof", M_ROOF, (0, 0, TOP + 180 + 760 + 60), (1700, 1100, 120)),
        ("WaterGate_HoistL", M_STEEL, (-h / 3 - 500, 0, TOP + 180 + 250), (260, 260, 500)),
        ("WaterGate_HoistR", M_STEEL, (h / 3 + 500, 0, TOP + 180 + 250), (260, 260, 500)),
    ]
    # railing posts
    for side, v in (("U", -600), ("D", 600)):
        n = 9
        for k in range(n):
            uu = -(SPAN + 600) / 2 + (SPAN + 600) * k / (n - 1)
            out.append(("WaterGate_Post%s%d" % (side, k), M_STEEL, (uu, v, TOP + 180 + 60), (40, 40, 220)))
    return out


def build():
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    cube = al.load_asset(CUBE)
    mats = {p: al.load_asset(p) for p in (M_CON, M_STEEL, M_ROOF)}
    c, u, f = _frame()
    yaw = math.degrees(math.atan2(u[1], u[0]))
    made = []
    for lab, mat, (pu, pv, pz), (su, sv, sz) in pieces():
        x = c[0] + u[0] * pu + f[0] * pv
        y = c[1] + u[1] * pu + f[1] * pv
        a = A.get(lab)
        if a is None:
            a = eas.spawn_actor_from_object(cube, unreal.Vector(x, y, pz), unreal.Rotator())
            a.set_actor_label(lab)
        a.modify()
        a.set_folder_path("Facilities/WaterGate")
        a.set_editor_property("is_spatially_loaded", False)
        comp = a.static_mesh_component
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_static_mesh(cube)
        comp.set_material(0, mats[mat])
        a.set_actor_location(unreal.Vector(x, y, pz), False, False)
        a.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0), False)
        a.set_actor_scale3d(unreal.Vector(su / 100.0, sv / 100.0, sz / 100.0))
        made.append(a)
    bs = A["BuiltSwitch_WaterGate"]
    bs.modify()
    bs.set_actor_location(unreal.Vector(c[0], c[1], 0.0), False, False)
    bs.set_editor_property("show_when_built", made)
    bs.set_editor_property("rise_depth", 2600.0)
    # camera: downstream-left of the gate, looking up the river at it
    cam = (-f[0] * -9000 + u[0] * -4200, -f[1] * -9000 + u[1] * -4200)
    bs.set_editor_property("camera_offset", unreal.Vector(cam[0], cam[1], 5200.0))
    look = math.degrees(math.atan2(-cam[1], -cam[0]))
    bs.set_editor_property("camera_rotation", unreal.Rotator(pitch=-24.0, yaw=look, roll=0.0))
    made.append(bs)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    for a in made[:-1]:
        a.set_is_temporarily_hidden_in_editor(True)
    return len(made) - 1, c
