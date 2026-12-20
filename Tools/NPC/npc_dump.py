"""Scene data for placing the resident NPCs (runs in the editor). Output npc_dump.json next to this file.

    import npc_dump as D; D.dump()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
WALK_PREFIX = ("Town_Sidewalk", "RM_Walk", "River_Walk", "RM_River_Walk", "Band_")


def _top(a):
    o, e = a.get_actor_bounds(False)
    return o.z + e.z


def dump(name="npc_dump.json"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = {"walk": [], "bench": [], "cells": [], "misc": {}}
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        p = a.get_actor_location()
        yaw = a.get_actor_rotation().yaw
        if a.get_class().get_name() == "BP_BoardCell_C":
            out["cells"].append([a.get_editor_property("CellIndex"), p.x, p.y, p.z])
            continue
        if not isinstance(a, unreal.StaticMeshActor):
            if l.startswith(("Bubble_", "Facility_")):
                out["misc"][l] = [p.x, p.y, p.z, yaw]
            continue
        sm = a.static_mesh_component.static_mesh
        if sm is None or a.is_hidden_ed() or a.static_mesh_component.get_editor_property("hidden_in_game"):
            continue
        n = sm.get_name()
        s = a.get_actor_scale3d()
        if n == "SM_Set_B_Tiles_09" and l.startswith(WALK_PREFIX):
            out["walk"].append([l, p.x, p.y, _top(a), yaw, 1500 * abs(s.x), 1500 * abs(s.y)])
        elif n == "SM_StreetBank":
            b = sm.get_bounds()
            out["bench"].append([l, p.x, p.y, p.z, yaw, s.x, b.origin.x, b.origin.y, b.origin.z, b.box_extent.x, b.box_extent.y, b.box_extent.z])
        elif l.startswith(("Levee_", "SF_Conv", "SF_Bakery", "Town_Cityhall")):
            o, e = a.get_actor_bounds(False)
            out["misc"][l] = [o.x, o.y, o.z, yaw, e.x, e.y, e.z]
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        json.dump(out, f)
    print("walk", len(out["walk"]), "bench", len(out["bench"]), "cells", len(out["cells"]), "misc", len(out["misc"]))
