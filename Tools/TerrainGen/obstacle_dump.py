"""Every placed thing as an oriented box, for free-space searches (2026-09-25). Runs in the editor.

seam_dump.py only knows flat paving and a list of building prefixes, so a search built on it missed the city hall.
This takes EVERY StaticMeshActor / house-lot ISM instance that is visible, not paving fill and not the landscape
or water, from its mesh bounds and world transform. Output obstacle_dump.json: [label, cx, cy, yaw, hx, hy, ztop].

    import obstacle_dump as O; O.dump()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = ("Fill_", "Landscape", "Water", "Dev_", "SM_SkySphere", "Rain_", "Flood_", "Seam", "Band_")


def _box(sm, t):
    b = sm.get_bounds()
    s = t.scale3d
    yaw = t.rotation.rotator().yaw
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ox, oy = b.origin.x * s.x, b.origin.y * s.y
    p = t.translation
    return [p.x + ox * c - oy * sn, p.y + ox * sn + oy * c, yaw, abs(b.box_extent.x * s.x), abs(b.box_extent.y * s.y),
            p.z + (b.origin.z + b.box_extent.z) * s.z]


def dump(name="obstacle_dump.json"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        if lb.startswith(SKIP) or a.is_hidden_ed():
            continue
        for comp in a.get_components_by_class(unreal.StaticMeshComponent):
            if not comp.static_mesh or not comp.is_visible():
                continue
            if isinstance(comp, unreal.InstancedStaticMeshComponent):
                for i in range(comp.get_instance_count()):
                    bx = _box(comp.static_mesh, comp.get_instance_transform(i, True))
                    if max(bx[3], bx[4]) < 20000:
                        out.append([lb + ":" + comp.get_name()] + bx)
            else:
                bx = _box(comp.static_mesh, comp.get_world_transform())
                if max(bx[3], bx[4]) < 20000 and max(bx[3], bx[4]) > 40:
                    out.append([lb] + bx)
    json.dump(out, open(os.path.join(HERE, name), "w"))
    return len(out)
