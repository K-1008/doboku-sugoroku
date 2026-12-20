"""Scatter loose stones over the unpaved sections so they read as a gravel track, not a flat plane.

The planes themselves use MI_GravelRoad (procedural voronoi gravel); these meshes only add relief
along the edges. They take the SAME material, so the stones match the surface at any distance.

    import importlib, sys
    sys.path.append(r"<project>/Tools/TerrainGen")
    import scatter_gravel; importlib.reload(scatter_gravel)
    scatter_gravel.clear(); scatter_gravel.run()
"""

import math
import random

import unreal

PREFIX = "Gravel_"
FOLDER = "Town/Gravel"
MAT = "/Game/Doboroku/Map/Materials/MI_GravelRoad.MI_GravelRoad"
STONES = [
    "/Game/StyleHex_Studio/Free_Packs/FREE_Stylized_Rocks_and_Stones/Meshes/SM_Stone_Pebble_1.SM_Stone_Pebble_1",
    "/Game/StyleHex_Studio/Free_Packs/FREE_Stylized_Rocks_and_Stones/Meshes/SM_Stone_Pebble_2.SM_Stone_Pebble_2",
    "/Game/StyleHex_Studio/Free_Packs/FREE_Stylized_Rocks_and_Stones/Meshes/SM_Stone_Pebble_3.SM_Stone_Pebble_3",
]
ROADS = ("Town_DirtRoad", "Route_CarDirt", "Route_Dirt", "Town_DirtShoulder")
PER_1000 = 1.1        # stones per 1000 units of road length
EDGE_MIN, EDGE_MAX = 0.55, 0.95   # keep them off the middle of the track
SCALE_MIN, SCALE_MAX = 0.9, 2.2


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def run(seed=7):
    rng = random.Random(seed)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    al = unreal.EditorAssetLibrary
    mat = al.load_asset(MAT)
    meshes = [al.load_asset(p) for p in STONES]
    made = []
    for a in sorted(eas.get_all_level_actors(), key=lambda x: x.get_actor_label()):
        lb = a.get_actor_label()
        if not lb.startswith(ROADS):
            continue
        loc = a.get_actor_location()
        yaw = a.get_actor_rotation().yaw
        s = a.get_actor_scale3d()
        half_len, half_wid = s.x * 50.0, s.y * 50.0   # Plane is 100x100, local X = length
        c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        n = max(2, int(half_len * 2.0 / 1000.0 * PER_1000))
        for k in range(n):
            u = rng.uniform(-0.95, 0.95) * half_len
            v = rng.uniform(EDGE_MIN, EDGE_MAX) * half_wid * rng.choice((-1.0, 1.0))
            x = loc.x + u * c - v * sn
            y = loc.y + u * sn + v * c
            mesh = rng.choice(meshes)
            act = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, loc.z + 2.0),
                                              unreal.Rotator(pitch=0.0, yaw=rng.uniform(0, 360), roll=0.0))
            sc = rng.uniform(SCALE_MIN, SCALE_MAX)
            act.set_actor_scale3d(unreal.Vector(sc, sc, sc * rng.uniform(0.5, 0.8)))
            act.set_actor_label("%s%s_%02d" % (PREFIX, lb.split("_")[-1], k))
            act.set_folder_path(FOLDER)
            act.set_editor_property("is_spatially_loaded", False)
            comp = act.get_component_by_class(unreal.StaticMeshComponent)
            comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            for slot in range(comp.get_num_materials()):
                comp.set_material(slot, mat)
            made.append(act)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(made)
