"""Dump every carriageway piece as an oriented box, for road_ends.py (2026-09-25). Runs in the editor.

Pieces: route / tunnel roads (SM_road_009, long axis = local Y), street tiles (SM_Set_B_Tiles_01, square),
junction patches / seam corners, the dirt roads and their (hidden until built) paved replacements.
Each: [label, kind, cx, cy, yaw, hx, hy, ztop, hidden]  (hx, hy = half extents along the actor's local X / Y)

    import road_ends_dump as D; D.dump()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))


def _box(comp):
    t = comp.get_world_transform()
    b = comp.static_mesh.get_bounds()
    s = t.scale3d
    yaw = t.rotation.rotator().yaw
    ox, oy = b.origin.x * s.x, b.origin.y * s.y
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    p = t.translation
    return [p.x + ox * c - oy * sn, p.y + ox * sn + oy * c, yaw,
            abs(b.box_extent.x * s.x), abs(b.box_extent.y * s.y), p.z + (b.origin.z + b.box_extent.z) * s.z]


def dump(name="road_ends_dump.json"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if len(comps) != 1 or not comps[0].static_mesh:
            continue
        m = comps[0].static_mesh.get_name()
        if m == "SM_road_009":
            kind = "road"
        elif m == "SM_Set_B_Tiles_01":
            kind = "street"
        elif m.startswith(("SM_Patch_Junction", "SM_SeamCorner")):
            kind = "patch"
        elif m == "Plane" and lb.startswith(("Town_DirtRoad", "Route_CarDirt", "Town_DirtConnector", "Town_DirtShoulder")):
            kind = "dirt"
        else:
            continue
        out.append([lb, kind] + _box(comps[0]) + [bool(a.is_hidden_ed())])
    json.dump(out, open(os.path.join(HERE, name), "w"))
    return len(out)
