"""Town cars (2026-09-24): parked cars in the marked parking spaces, and the NPC traffic network.

  * parked(): every house-lot parking space and about 60% of the plaza car park stalls (Center_Parking, the stall
    grid of road_markings.py) get a parked car, nose-in or nose-out at random. Existing parked cars
    (Lot_Car_*, Center_Car_*) are reused and snapped into a space; new ones are Park_Car_* (folder Town/Cars).
  * traffic(): places / updates Town_AmbientTraffic (ADoborokuAmbientTraffic) and fills its StreetTiles with the
    side-street tiles (Town_Street / RM_Street / Fix_StreetGap) that are clear of every board cell, so the NPC cars
    never cross the pieces' route.

    import town_cars as T; T.parked(); T.traffic()
"""
import math
import random

import unreal

CAR_BPS = ["/Game/Cartoon_City_Free/Actors/SM_Car_06", "/Game/Cartoon_City_Free/Actors/SM_Car_13",
           "/Game/Cartoon_City_Free/Actors/SM_Car_16", "/Game/Cartoon_City_Free/Actors/SM_Car_19",
           "/Game/Cartoon_City_Free/Actors/SM_Van", "/Game/Cartoon_City_Free/Actors/SM_Futuristic_Car_1"]
SCALE = 2.5
YAW_OFF = -90.0            # nose is local +Y
STREET_PREFIX = ("Town_Street", "RM_Street", "Fix_StreetGap", "Link_")   # Link_: dead-end links (2026-09-25)
CELL_CLEAR = 2600.0


def _classes():
    return [unreal.EditorAssetLibrary.load_blueprint_class(p) for p in CAR_BPS]


def _spots(eas):
    """(x, y, z_surface, along_deg) for every parking space"""
    out = []
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "DoborokuHouseLot":
            continue
        for ism in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if ism.get_name() != "Parking" or not ism.static_mesh:
                continue
            e = ism.static_mesh.get_bounds().box_extent
            for i in range(ism.get_instance_count()):
                t = ism.get_instance_transform(i, True)
                p, r, s = t.translation, t.rotation.rotator(), t.scale3d
                hx, hy = e.x * s.x, e.y * s.y
                if hx < 250 or hy < 250:
                    continue
                ang = r.yaw if hx >= hy else r.yaw + 90
                out.append((p.x, p.y, p.z + e.z * s.z, ang, "lot"))
    cp = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Center_Parking"]
    if cp:
        a = cp[0]
        l, yaw, s = a.get_actor_location(), a.get_actor_rotation().yaw, a.get_actor_scale3d()
        hx, hy = 50 * s.x, 50 * s.y
        ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        vx, vy = -uy, ux
        stall_w, stall_d = 820.0, 1450.0
        k = int((2 * hx - 200) // stall_w)
        x0 = -k * stall_w / 2
        for side in (-1, 1):
            base = side * (hy - stall_d / 2 - 60)
            for i in range(k):
                u = x0 + (i + 0.5) * stall_w
                out.append((l.x + ux * u + vx * base, l.y + uy * u + vy * base, l.z, math.degrees(math.atan2(vy, vx)), "plaza"))
    return out


def parked(seed=7):
    rnd = random.Random(seed)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    classes = _classes()
    existing = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("Lot_Car_", "Center_Car_", "Park_Car_"))]
    for a in [a for a in existing if a.get_actor_label().startswith("Park_Car_")]:
        eas.destroy_actor(a)
    existing = [a for a in existing if not a.get_actor_label().startswith("Park_Car_")]
    spots = _spots(eas)
    used = set()
    made = []

    def put(a, sp):
        x, y, z, ang, kind = sp
        flip = 180.0 if rnd.random() < 0.5 else 0.0
        a.modify()
        a.set_actor_location(unreal.Vector(x, y, z + 2), False, False)
        a.set_actor_rotation(unreal.Rotator(pitch=0, yaw=ang + YAW_OFF + flip, roll=0), False)
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
        made.append(a)

    # existing parked cars: into the nearest free space
    for a in existing:
        l = a.get_actor_location()
        best = min((i for i in range(len(spots)) if i not in used),
                   key=lambda i: math.hypot(spots[i][0] - l.x, spots[i][1] - l.y), default=None)
        if best is not None and math.hypot(spots[best][0] - l.x, spots[best][1] - l.y) < 3000:
            used.add(best)
            put(a, spots[best])
    # new cars: every house space, ~60% of plaza stalls
    n = 0
    for i, sp in enumerate(spots):
        if i in used:
            continue
        if sp[4] == "plaza" and rnd.random() > 0.6:
            continue
        cls = classes[rnd.randrange(len(classes))]
        a = eas.spawn_actor_from_class(cls, unreal.Vector(sp[0], sp[1], sp[2]), unreal.Rotator())
        a.set_actor_label("Park_Car_%02d" % n)
        a.set_folder_path("Town/Cars")
        a.set_editor_property("is_spatially_loaded", False)
        put(a, sp)
        used.add(i)
        n += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(spots), len(existing), n


def traffic(num_cars=10):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = eas.get_all_level_actors()
    cells = [a.get_actor_location() for a in acts if a.get_class().get_name() == "BP_BoardCell_C"]
    tiles = []
    for a in acts:
        lb = a.get_actor_label()
        if not lb.startswith(STREET_PREFIX):
            continue
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if not c or not c.static_mesh or c.static_mesh.get_name() != "SM_Set_B_Tiles_01":
            continue
        l = a.get_actor_location()
        if any(math.hypot(l.x - p.x, l.y - p.y) < CELL_CLEAR for p in cells):
            continue
        tiles.append(a)
    t = [a for a in acts if a.get_actor_label() == "Town_AmbientTraffic"]
    if t:
        t = t[0]
    else:
        t = eas.spawn_actor_from_class(unreal.DoborokuAmbientTraffic, unreal.Vector(0, 0, 0), unreal.Rotator())
        t.set_actor_label("Town_AmbientTraffic")
        t.set_folder_path("Town/Cars")
        t.set_editor_property("is_spatially_loaded", False)
    t.modify()
    t.set_editor_property("street_tiles", tiles)
    t.set_editor_property("car_classes", _classes())
    t.set_editor_property("num_cars", num_cars)
    unreal.EditorLoadingAndSavingUtils.save_packages([t.get_package()], False)
    return len(tiles)
