"""Seaside warehouse yard (2026-09-24) on the free meadow south of the START district.

A driveway (street tiles, Town_Street_WH_*) runs from Town_Street_003 straight south to a concrete yard in front of
SM_Warehouse_Building (x4), with crates, barrels, a pallet stack and a log pile from Modular_Rural_Cabin.
Everything is WH_* / Town_Street_WH_* (folder Town/Warehouse). Rebuild: clear() then build().

    import warehouse_yard as W; W.clear(); W.build()
"""
import math
import sys

import unreal

sys.path.insert(0, r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen")
import pave_bands as PB  # noqa: E402

WAREHOUSE = "/Game/Warehouse_Building/StaticMeshes/SM_Warehouse_Building"
CONCRETE = "/Game/Doboroku/Map/Materials/Lot/MI_Lot_Concrete"
PLANE = "/Engine/BasicShapes/Plane"
R = "/Game/Modular_Rural_Cabin/Meshes/Props/"
DRIVE_LEN = 5800.0
WH_SCALE = 4.0


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(("WH_", "Town_Street_WH_")):
            eas.destroy_actor(a)
            n += 1
    return n


def build(check_only=False, street="Town_Street_003"):
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    st = A[street]
    s0 = st.get_actor_location()
    yaw_st = st.get_actor_rotation().yaw                    # tile local X = across the street
    n = (math.cos(math.radians(yaw_st)), math.sin(math.radians(yaw_st)))
    if n[1] > 0:
        n = (-n[0], -n[1])                                  # south
    along = (-n[1], n[0])
    start = (s0.x + n[0] * 750, s0.y + n[1] * 750)
    end = (start[0] + n[0] * DRIVE_LEN, start[1] + n[1] * DRIVE_LEN)
    wh = al.load_asset(WAREHOUSE)
    e = wh.get_bounds().box_extent
    hx, hy = e.x * WH_SCALE, e.y * WH_SCALE                 # long side along local X
    yard_d = 2600.0
    yard_c = (end[0] + n[0] * yard_d / 2, end[1] + n[1] * yard_d / 2)
    wc = (end[0] + n[0] * (yard_d + hy), end[1] + n[1] * (yard_d + hy))
    wyaw = math.degrees(math.atan2(along[1], along[0]))
    # obstacle check
    obst = PB.Grid(4000.0)
    for a in A.values():
        lb = a.get_actor_label()
        if lb.startswith(("Landscape", "Water", "Rain", "Flood", "Dev_", "Mark_", "WH_", "Town_Street_WH_", "Disaster", "BuiltSwitch", "Town_Ambient", "Band_")):
            continue
        if lb == street or lb.startswith("Town_Sidewalk"):
            continue
        o, ex = a.get_actor_bounds(False)
        if ex.x < 50 or ex.x > 15000 or ex.y > 15000:
            continue
        obst.add(PB.Box(o.x, o.y, 0, ex.x, ex.y))
    dmid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
    boxes = {"drive": PB.Box(dmid[0], dmid[1], wyaw + 90, 750, DRIVE_LEN / 2),
             "yard": PB.Box(yard_c[0], yard_c[1], wyaw, hx + 600, yard_d / 2),
             "warehouse": PB.Box(wc[0], wc[1], wyaw, hx, hy)}
    hits = {k: obst.hits(b, eps=0.0) for k, b in boxes.items()}
    zs = {k: [round(_ground(*p)) for p in b.corners()] for k, b in boxes.items()}
    if check_only or any(hits.values()):
        return hits, zs, wc
    made = []
    tile = st.static_mesh_component
    k = 0
    tiles_n = int(math.ceil(DRIVE_LEN / 1500.0))
    seg = DRIVE_LEN / tiles_n
    for i in range(tiles_n):
        c = (start[0] + n[0] * seg * (i + 0.5), start[1] + n[1] * seg * (i + 0.5))
        z = max(_ground(c[0] + dx, c[1] + dy) for dx in (-600, 600) for dy in (-600, 600)) + 12
        a = eas.spawn_actor_from_object(tile.static_mesh, unreal.Vector(c[0], c[1], z), unreal.Rotator(yaw=yaw_st))
        a.set_actor_scale3d(unreal.Vector(1, seg / 1500.0, 1))
        a.set_actor_label("Town_Street_WH_%02d" % i)
        for m in range(tile.get_num_materials()):
            a.static_mesh_component.set_material(m, tile.get_material(m))
        made.append(a)
    zy = max(zs["yard"]) + 10
    a = eas.spawn_actor_from_object(al.load_asset(PLANE), unreal.Vector(yard_c[0], yard_c[1], zy), unreal.Rotator(yaw=wyaw))
    a.set_actor_scale3d(unreal.Vector((hx + 600) / 50.0, yard_d / 100.0, 1))
    a.static_mesh_component.set_material(0, al.load_asset(CONCRETE))
    a.set_actor_label("WH_Yard")
    made.append(a)
    zw = max(zs["warehouse"])
    a = eas.spawn_actor_from_object(wh, unreal.Vector(wc[0], wc[1], zw), unreal.Rotator(yaw=wyaw))
    a.set_actor_scale3d(unreal.Vector(WH_SCALE, WH_SCALE, WH_SCALE))
    a.set_actor_label("WH_Warehouse")
    made.append(a)
    # yard props: crates / barrels by the wall, a pallet stack, a log pile
    props = [("Wooden_Crate", 5, -0.75, 0.75, 0), ("Wooden_Crate_1", 5, -0.62, 0.8, 20), ("Wooden_Crate_2", 5, -0.68, 0.55, -10),
             ("Metal_Barrel", 5, 0.55, 0.8, 0), ("Metal_Barrel", 5, 0.62, 0.78, 0), ("Metal_Barrel", 5, 0.58, 0.6, 0),
             ("Pallet", 5, 0.82, 0.7, 5), ("Log_Pile_1", 5, -0.9, 0.2, 90)]
    for i, (name, sc, u, v, dy) in enumerate(props):
        p = (yard_c[0] + along[0] * u * hx + n[0] * (v - 0.5) * yard_d, yard_c[1] + along[1] * u * hx + n[1] * (v - 0.5) * yard_d)
        m = al.load_asset(R + name)
        if not m:
            continue
        a = eas.spawn_actor_from_object(m, unreal.Vector(p[0], p[1], zy), unreal.Rotator(yaw=wyaw + dy))
        a.set_actor_scale3d(unreal.Vector(sc, sc, sc))
        a.set_actor_label("WH_Prop_%02d" % i)
        made.append(a)
    for a in made:
        a.set_folder_path("Town/Warehouse")
        a.set_editor_property("is_spatially_loaded", False)
    # paving strips under the driveway / yard go
    gone = 0
    for a in list(A.values()):
        if a.get_actor_label().startswith("Band_"):
            b = PB._box_of(a)
            if b and any(PB._overlap(b, x, eps=0.0) for x in boxes.values()):
                eas.destroy_actor(a)
                gone += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    if gone:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(made), wc, gone
