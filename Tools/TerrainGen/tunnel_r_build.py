"""Carry the road into the RIGHT tunnel, like the left one (2026-09-25). Runs in the editor.

Facility_Tunnel_R is the same Tripo portal as Facility_Tunnel_L, and its approach road ends at the same local spot
(Town_TunnelRoad_04 at local x -3220, like the left one's Town_TunnelRoad_00 before it was extended). So everything
is copied from the left tunnel in the tunnel's own frame (portal faces local -X, the road runs along local +X):
  1. dig the terrain under the roof down to the road grade (local x -2430..-712, y -496..1249), only lowering
  2. add Town_TunnelRoad_04b (local -1659, 467), rising 5.3 % into the tunnel like Town_TunnelRoad_00b
  3. stand the dark plate Tunnel_R_Dark at local (-850, 380, 828) (the left's Tunnel_L_Dark)
Undo: write tunnel_r_dig_backup.json back with set_height_in_region, delete Town_TunnelRoad_04b / Tunnel_R_Dark.

    import tunnel_r_build as T; T.build()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
GRADE = math.tan(math.radians(3.0337))       # the left tunnel road's roll
ROAD_Y = 467.0
ROAD_START_X, ROAD_END_X = -2500.0, -849.0   # the existing road ends at -2470 (30 of overlap hides the joint); the dark plate is at -850
ROAD_BASE_Z = 22.4                           # local z of Town_TunnelRoad_04 (24) minus the 30-overlap rise, so 04b tucks under it
FLOOR_BELOW_ROAD = 14.0
DIG_X = (-2430.0, -712.0)
DIG_Y = (-496.0, 1249.0)


def _road_z(lx):
    return ROAD_BASE_Z + (lx - ROAD_START_X) * GRADE


def build():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    tr = A["Facility_Tunnel_R"]
    tf = tr.get_actor_transform()
    yaw = tr.get_actor_rotation().yaw

    # 1. terrain
    b = json.load(open(os.path.join(HERE, "tunnel_r_dig_backup.json")))
    h = list(b["h"])
    dug = 0
    for k in range(b["nx"] * b["ny"]):
        i, j = k % b["nx"], k // b["nx"]
        w = unreal.Vector(-100800 + (b["ix0"] + i) * 100.0, -100800 + (b["iy0"] + j) * 100.0, 0.0)
        q = tf.inverse_transform_location(w)
        if DIG_X[0] <= q.x <= DIG_X[1] and DIG_Y[0] <= q.y <= DIG_Y[1]:
            floor = tf.translation.z + _road_z(max(q.x, ROAD_START_X)) - FLOOR_BELOW_ROAD
            if floor < h[k]:
                h[k] = floor
                dug += 1
    unreal.LandscapeService.set_height_in_region("Landscape", b["ix0"], b["iy0"], b["nx"], b["ny"], h)
    print("MODIFIED terrain under the roof:", dug, "vertices")

    # 2. road
    src = A["Town_TunnelRoad_04"]
    mesh = src.static_mesh_component.static_mesh
    mat = src.static_mesh_component.get_material(0)
    length = ROAD_END_X - ROAD_START_X
    cx = 0.5 * (ROAD_START_X + ROAD_END_X)
    loc = tf.transform_location(unreal.Vector(cx, ROAD_Y, _road_z(cx)))
    road = A.get("Town_TunnelRoad_04b") or eas.spawn_actor_from_object(mesh, loc, unreal.Rotator())
    road.modify()
    road.set_actor_label("Town_TunnelRoad_04b")
    road.set_actor_location_and_rotation(loc, unreal.Rotator(pitch=0.0, yaw=yaw - 90.0, roll=-3.0337), False, False)
    road.set_actor_scale3d(unreal.Vector(1.0, length / 1500.0, 1.0))
    for i in range(src.static_mesh_component.get_num_materials()):
        road.static_mesh_component.set_material(i, src.static_mesh_component.get_material(i))
    road.set_folder_path(src.get_folder_path())
    road.set_editor_property("is_spatially_loaded", False)
    print("CREATED Town_TunnelRoad_04b", [round(v) for v in (loc.x, loc.y, loc.z)])

    # 3. dark plate
    dl = A["Tunnel_L_Dark"]
    ploc = tf.transform_location(unreal.Vector(-850.0, 380.0, 828.0))
    plate = A.get("Tunnel_R_Dark") or eas.spawn_actor_from_object(dl.static_mesh_component.static_mesh, ploc, unreal.Rotator())
    plate.modify()
    plate.set_actor_label("Tunnel_R_Dark")
    plate.set_actor_location_and_rotation(ploc, unreal.Rotator(pitch=90.0, yaw=yaw, roll=0.0), False, False)
    plate.set_actor_scale3d(dl.get_actor_scale3d())
    plate.static_mesh_component.set_material(0, dl.static_mesh_component.get_material(0))
    plate.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    plate.set_folder_path(dl.get_folder_path())
    plate.set_editor_property("is_spatially_loaded", False)
    print("CREATED Tunnel_R_Dark", [round(v) for v in (ploc.x, ploc.y, ploc.z)])
    unreal.EditorLoadingAndSavingUtils.save_packages([road.get_package(), plate.get_package()], False)
    return road, plate
