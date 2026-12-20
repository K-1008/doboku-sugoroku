# Culvert outlet at the head of the branch river (2026-09-26, map sweep tile 76: the river began in the middle of the
# paving with a bare rounded end). A concrete headwall across the channel with a dark opening at the water line, two
# wing walls flaring downstream and a coping on top: the river now comes out of an underground channel (暗渠).
# Actors Culvert_* (folder Town/Culvert).  exec(open(...).read()); build()   undo: clear()
import unreal, math

HEAD = (-19860.0, 15468.0)         # Water_River_Branch spline point 0
NEXT = (-19299.0, 10327.0)         # point 1 (downstream)
WATER_Z = -150.0
CONCRETE = "/Game/Doboroku/Map/Levee/MI_Levee_Concrete"
DARK = "/Game/Doboroku/Map/Materials/M_TunnelDark"
CUBE = "/Engine/BasicShapes/Cube"


def _mat(p):
    m = unreal.load_asset(p)
    if m is None:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        name = p.split("/")[-1]
        for a in ar.get_assets_by_path("/Game/Doboroku", True):
            if str(a.asset_name) == name:
                return unreal.load_asset(str(a.package_name))
    return m


def _box(label, cx, cy, cz, lx, ly, lz, yaw, mat):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(cx, cy, cz), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(unreal.Vector(lx / 100.0, ly / 100.0, lz / 100.0))
    a.set_actor_label(label)
    a.set_folder_path("Town/Culvert")
    a.set_editor_property("is_spatially_loaded", False)
    a.static_mesh_component.set_material(0, mat)
    print("CREATED:", label)
    return a


def build():
    clear()
    conc, dark = _mat(CONCRETE), _mat(DARK)
    dx, dy = NEXT[0] - HEAD[0], NEXT[1] - HEAD[1]
    L = math.hypot(dx, dy); fx, fy = dx / L, dy / L          # downstream
    sx, sy = -fy, fx                                          # across
    flow_yaw = math.degrees(math.atan2(fy, fx))
    wall_yaw = flow_yaw + 90.0                                # cube X runs across the channel
    back = 250.0                                              # wall centre upstream of the head point
    wx, wy = HEAD[0] - fx * back, HEAD[1] - fy * back
    made = []
    made.append(_box("Culvert_Headwall", wx, wy, -230.0, 3400.0, 350.0, 640.0, wall_yaw, conc))       # -550 .. +90
    made.append(_box("Culvert_Coping", wx + fx * 20, wy + fy * 20, 105.0, 3600.0, 420.0, 40.0, wall_yaw, conc))
    # opening: a dark slab just proud of the downstream face, from below the water to 260 above it
    ox, oy = wx + fx * 185.0, wy + fy * 185.0
    made.append(_box("Culvert_Opening", ox, oy, WATER_Z + 70.0, 1500.0, 20.0, 460.0, wall_yaw, dark))
    # the underground channel's roof slab upstream of the wall (hides the river's rounded end cap)
    made.append(_box("Culvert_Deck", wx - fx * 1000.0, wy - fy * 1000.0, 0.0, 3400.0, 1900.0, 50.0, wall_yaw, conc))
    # wing walls flaring 25 degrees outward, going downstream from the wall ends
    for side in (-1, 1):
        ang = math.radians(25.0) * side
        # direction: downstream rotated outward
        c, s = math.cos(ang), math.sin(ang)
        vx, vy = fx * c - fy * s, fx * s + fy * c
        ex, ey = wx + sx * side * 1600.0, wy + sy * side * 1600.0
        cx, cy = ex + vx * 700.0, ey + vy * 700.0
        yaw = math.degrees(math.atan2(vy, vx))
        made.append(_box(f"Culvert_Wing_{'L' if side < 0 else 'R'}", cx, cy, -230.0, 1500.0, 300.0, 640.0, yaw, conc))
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Culvert_")]
    for a in gone:
        eas.destroy_actor(a)
    if gone:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
