"""Right map, cell 16: the side street RM_Street_C_* meets the route carriageway (Town_Road_176..180) (2026-09-29).

Before: the street ended with a pale 645-long link tile (Link_11_0) plus a differently shaped mouth patch
(Patch_Mouth_Link_11_0_2), and both sidewalks (RM_Walk_64 / 65) stopped short of the road's footway, leaving a
triangle of paving. Now: one asphalt patch from the street end to the road's lane edge (flared along the road's
diagonal footway line), and the two sidewalks run on up to the footway's outer line.

    import mouth_fix_c16 as C; C.apply()      # C.undo() restores the old pieces from mouth_fix_c16_backup.json
"""
import json
import math
import os

import unreal

import junction_fix as J

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "mouth_fix_c16_backup.json")
ROADS = ["Town_Road_%d" % i for i in range(176, 181)]
REMOVE = ["Link_11_0", "Patch_Mouth_Link_11_0_2"]
WALKS = ["RM_Walk_64", "RM_Walk_65"]
STREET_END_Y = 14500.0          # far edge of RM_Street_C_16 (13750 + 750)
STREET_X0, STREET_X1 = -27250.0, -25750.0
FOOTWAY_D = -1125.0             # SM_road_009 x 1.5: footway outer edge (south side of the road)
LANE_D = -520.0                 # just inside the lane edge (lanes |x| < 370 x 1.5)
FLARE = 300.0
PATCH_Z = 28.0


def _acts():
    return {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}


def _y_at(A, x, d):
    """y where the road's lateral coordinate (along its local X, the width axis) equals d, at world x"""
    best = None
    for n in ROADS:
        a = A[n]
        c = a.get_actor_location()
        yaw = math.radians(a.get_actor_rotation().yaw)
        wx, wy = math.cos(yaw), math.sin(yaw)
        y = c.y + (d - (x - c.x) * wx) / wy
        dist = math.hypot(x - c.x, y - c.y)
        if best is None or dist < best[0]:
            best = (dist, y)
    return best[1]


def apply():
    A = _acts()
    keep = {}
    for n in REMOVE + WALKS:
        a = A[n]
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        l, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
        keep[n] = {"mesh": c.static_mesh.get_path_name(), "mats": [m.get_path_name() if m else None for m in c.get_materials()],
                   "loc": [l.x, l.y, l.z], "yaw": r.yaw, "scale": [s.x, s.y, s.z], "folder": str(a.get_folder_path())}
    if not os.path.exists(BACKUP):
        json.dump(keep, open(BACKUP, "w"), indent=1)
    made = []
    # one mouth patch
    poly = [(STREET_X0, STREET_END_Y - 40.0), (STREET_X1, STREET_END_Y - 40.0),
            (STREET_X1, _y_at(A, STREET_X1, FOOTWAY_D)),
            (STREET_X1 + FLARE, _y_at(A, STREET_X1 + FLARE, LANE_D)),
            (STREET_X0 - FLARE, _y_at(A, STREET_X0 - FLARE, LANE_D)),
            (STREET_X0, _y_at(A, STREET_X0, FOOTWAY_D))]
    J.patch_mesh("Mouth_C16", poly, PATCH_Z, J.ASPHALT, made)
    # sidewalks up to the footway's outer line (the far end reaches it along its whole width)
    for n in WALKS:
        a = A[n]
        l, s = a.get_actor_location(), a.get_actor_scale3d()
        near = l.y - 750.0 * s.y
        hw = 750.0 * s.x
        far = max(_y_at(A, l.x - hw, FOOTWAY_D), _y_at(A, l.x + hw, FOOTWAY_D))
        a.modify()
        a.set_actor_location(unreal.Vector(l.x, (near + far) / 2.0, l.z), False, False)
        a.set_actor_scale3d(unreal.Vector(s.x, (far - near) / 1500.0, s.z))
        made.append(a)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for n in REMOVE:
        eas.destroy_actor(A[n])
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return [(round(p[0]), round(p[1])) for p in poly]


def undo():
    keep = json.load(open(BACKUP))
    A = _acts()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    made = []
    for n, k in keep.items():
        if n in WALKS:
            a = A[n]
            a.modify()
            a.set_actor_location(unreal.Vector(*k["loc"]), False, False)
            a.set_actor_scale3d(unreal.Vector(*k["scale"]))
        else:
            a = eas.spawn_actor_from_object(unreal.load_asset(k["mesh"]), unreal.Vector(*k["loc"]), unreal.Rotator(yaw=k["yaw"]))
            a.set_actor_label(n)
            a.set_actor_scale3d(unreal.Vector(*k["scale"]))
            a.set_folder_path(k["folder"])
            a.set_editor_property("is_spatially_loaded", False)
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            for i, m in enumerate(k["mats"]):
                if m:
                    c.set_material(i, unreal.load_asset(m))
        made.append(a)
    p = A.get("Patch_Mouth_C16")
    if p:
        eas.destroy_actor(p)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
