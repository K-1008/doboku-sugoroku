"""Sewer-pipe minigame: sewer dressing (2026-09-29).

    import sys; sys.path.append(r".../Tools/Minigame"); import sewer_dress as D
    D.clear()                   # remove every SD_* actor
    D.tunnels(); D.rings()      # end tunnels continuing into the dark (copies of the end segments' wall panels)
    D.props()                   # utility pipes + brackets, wall drains, manhole ladders
    D.hide_caps()               # terminal caps invisible, collision kept (robots still stop there)
    D.save()

All actors: label SD_*, outliner folder "SewerDress", no collision, no navigation effect. The walls use the
normal MI_PipeWall; M_SewerWall darkens everything outside the lit play area (x 0..12614, |y| <= 4600), so the
copies fade to black. Floors of the tunnels use MI_SewerSludge.
"""
import math
import unreal

MAT = "/Game/MiniGames/PipeCleaner/Materials/"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
FOLDER = "SewerDress"
SEG = 2291.0          # main straight segment length (wall panels scale x 22.91)
BRANCH_LEN = 3000.0   # branch wall panels scale x 30

_eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _actors():
    return {a.get_actor_label(): a for a in _eas.get_all_level_actors()}


def _mat(name):
    return unreal.load_asset(MAT + name)


def _spawn(label, mesh, loc, rot, scale, mat):
    a = _eas.spawn_actor_from_object(unreal.load_asset(mesh), loc, rot)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    a.set_actor_scale3d(scale)
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_material(0, mat)
    c.set_collision_profile_name("NoCollision")
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("cast_shadow", False)
    return a


def _v(x, y, z):
    return unreal.Vector(x, y, z)


def _r(pitch=0.0, yaw=0.0, roll=0.0):
    return unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll)


def clear():
    n = 0
    for a in _eas.get_all_level_actors():
        if a.get_actor_label().startswith("SD_"):
            _eas.destroy_actor(a)
            n += 1
    print("DELETED SD_*:", n)


def _copy_comps(src, prefix, offset, floor_mat, filt):
    made = 0
    for c in src.get_components_by_class(unreal.StaticMeshComponent):
        nm = c.get_name()
        if not any(nm.startswith(f) for f in filt):
            continue
        l = c.get_world_location()
        r = c.get_world_rotation()
        mat = floor_mat if nm == "Floor" else c.get_material(0)
        _spawn("%s_%s" % (prefix, nm), CUBE, l + offset, _r(r.pitch, r.yaw, r.roll), c.get_world_scale(), mat)
        made += 1
    return made


def tunnels():
    A = _actors()
    sludge, black = _mat("MI_SewerSludge"), _mat("MI_SewerBlack")
    n = 0
    # main pipe: two extra segments beyond each end
    for lbl, sign in (("MainSeg_A", -1.0), ("MainSeg_D", 1.0)):
        for k in (1, 2):
            n += _copy_comps(A[lbl], "SD_Tun%s%d" % (lbl[-1], k), _v(sign * SEG * k, 0, 0), sludge, ("Wall_", "Floor"))
    # branches: one extra wall run beyond each end cap
    for lbl in ("Branch_1", "Branch_2", "Branch_3"):
        f = A[lbl].get_actor_forward_vector()
        n += _copy_comps(A[lbl], "SD_Tun%s" % lbl, f * BRANCH_LEN, sludge, ("Wall_", "Floor"))
    # far black caps (nothing is lit there anyway)
    _spawn("SD_FarCap_Start", CUBE, _v(-2 * SEG - 20, 0, 350), _r(), _v(0.3, 27, 27), black)
    _spawn("SD_FarCap_End", CUBE, _v(12614 + 2 * SEG + 20, 0, 350), _r(), _v(0.3, 27, 27), black)
    for lbl in ("Branch_1", "Branch_2", "Branch_3"):
        b = A[lbl]
        f = b.get_actor_forward_vector()
        p = b.get_actor_location() + f * (3000 + BRANCH_LEN + 20)
        _spawn("SD_FarCap_" + lbl, CUBE, _v(p.x, p.y, 600), _r(yaw=b.get_actor_rotation().yaw), _v(0.3, 22.5, 22.5), black)
        n += 1
    print("CREATED tunnel pieces:", n + 2)


def rings():
    """Joint rings every 1000 in the main-pipe tunnels (copies of PipeJoint_00)."""
    j = _actors()["PipeJoint_00"]
    n = 0
    for x in (-1000, -2000, -3000, -4000, 13000, 14000, 15000, 16000):
        n += _copy_comps(j, "SD_Ring%d" % x, _v(x - 1000, 0, 0), None, ("Seg_",))
    print("CREATED ring segments:", n)


def _pipe(label, x0, x1, y, z, radius, mat):
    """Utility pipe along X from x0 to x1."""
    _spawn(label, CYL, _v((x0 + x1) * 0.5, y, z), _r(pitch=90), _v(radius / 50, radius / 50, (x1 - x0) / 100), mat)


def _bracket(label, loc, roll_deg, yaw_deg, mat):
    _spawn(label, CUBE, loc, _r(yaw=yaw_deg, roll=roll_deg), _v(0.45, 0.28, 1.3), mat)


def props():
    A = _actors()
    iron, black, sludge = _mat("MI_SewerIron"), _mat("MI_SewerBlack"), _mat("MI_SewerSludge")
    n = 0
    # --- utility pipes along the main pipe (both walls), gaps at the manhole chambers
    runs = ((-4580, 2150), (4150, 5300), (7300, 8450), (10450, 17200))
    lines = ((940, 1010, 55), (1060, 845, 30))
    for side in (1, -1):
        for li, (y, z, rad) in enumerate(lines):
            for ri, (x0, x1) in enumerate(runs):
                _pipe("SD_Pipe_%d_%d_%d" % (side, li, ri), x0, x1, side * y, z, rad, iron)
                n += 1
                # brackets from the wall to the pipe, every 1500
                ang = math.atan2(side * y, z - 350)
                x = x0 + 400
                while x < x1 - 200:
                    rr = 1185
                    _bracket("SD_Brk_%d_%d_%d_%d" % (side, li, ri, x), _v(x, math.sin(ang) * rr, 350 + math.cos(ang) * rr),
                             math.degrees(ang), 0, iron)
                    n += 1
                    x += 1500
    # --- one pipe along each branch
    for lbl in ("Branch_1", "Branch_2", "Branch_3"):
        b = A[lbl]
        bx = b.get_actor_location().x
        f = b.get_actor_forward_vector().y          # +1 / -1
        s = -1.0 if f > 0 else 1.0                  # roll sign convention of the branch wall panels
        dx, z, rad = 700.0, 1250.0, 40.0
        y0, y1 = f * 1700, f * 7600
        _spawn("SD_BPipe_" + lbl, CYL, _v(bx + dx, (y0 + y1) * 0.5, z), _r(roll=90), _v(rad / 50, rad / 50, abs(y1 - y0) / 100), iron)
        n += 1
        ang = math.atan2(s * dx, z - 600)
        for i in range(4):
            yy = f * (2200 + i * 1500)
            _bracket("SD_BBrk_%s_%d" % (lbl, i), _v(bx + dx / 955.0 * 1000, yy, 600 + (z - 600) / 955.0 * 1000),
                     math.degrees(ang), 90 if f > 0 else -90, iron)
            n += 1
    # --- wall drains: iron rim + black hole (a sludge trickle under it read as a support pole: removed)
    drains = ((550, 1), (1550, -1), (4600, 1), (4700, -1), (7600, 1), (7700, -1), (11500, 1), (11550, -1), (12350, 1))
    for x, side in drains:
        _spawn("SD_Drain_%d_%d" % (x, side), CYL, _v(x, side * 1245, 350), _r(roll=90), _v(2.4, 2.4, 0.8), iron)
        _spawn("SD_DrainHole_%d_%d" % (x, side), CYL, _v(x, side * 1203, 350), _r(roll=90), _v(1.9, 1.9, 0.1), black)
        n += 2
    # --- ladders on the shaft wall of each manhole (local -X inner face at x = -350)
    for lbl in ("Manhole_1", "Manhole_2", "Manhole_3"):
        m = A[lbl]
        t = m.get_actor_transform()
        yaw = m.get_actor_rotation().yaw
        for sy in (-160, 160):
            p = t.transform_location(_v(-322, sy, 2550))
            _spawn("SD_LadderStile_%s_%d" % (lbl, sy), CUBE, p, _r(yaw=yaw), _v(0.25, 0.14, 16.0), iron)
            n += 1
        for i in range(12):
            p = t.transform_location(_v(-300, 0, 1800 + i * 130))
            _spawn("SD_LadderRung_%s_%d" % (lbl, i), CYL, p, _r(yaw=yaw, roll=90), _v(0.16, 0.16, 3.3), iron)
            n += 1
    print("CREATED props:", n)


def hide_caps():
    A = _actors()
    for lbl, comp in (("MainSeg_A", "CapStart"), ("MainSeg_D", "CapEnd"),
                      ("Branch_1", "CapEnd"), ("Branch_2", "CapEnd"), ("Branch_3", "CapEnd")):
        a = A[lbl]
        a.modify()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name() == comp:
                c.modify()
                c.set_visibility(False)
                c.set_hidden_in_game(True)
                print("HIDDEN:", lbl, comp, "collision", c.get_collision_enabled())


def save():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("SAVED level")
