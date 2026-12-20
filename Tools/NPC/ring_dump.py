"""Ground height on rings around every board cell (runs in the editor) -> ring_dump.json.

The surface height is the highest static hit near the landscape (pavement tiles sit a little above it); the landscape
height alone is kept too so the planner can reject water (the river bed is far below the water surface).

    import ring_dump as R; R.dump()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RADII = (1900, 2200, 2500, 2800, 3200, 3600)
STEP = 15


def dump(name="ring_dump.json"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cells = {}
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() == "BP_BoardCell_C":
            p = a.get_actor_location()
            cells[a.get_editor_property("CellIndex")] = (p.x, p.y, p.z)
    out = {"cells": cells, "pts": []}
    for ci, (cx, cy, cz) in sorted(cells.items()):
        for r in RADII:
            for ang in range(0, 360, STEP):
                x = cx + r * math.cos(math.radians(ang))
                y = cy + r * math.sin(math.radians(ang))
                h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
                land = h.height if h.valid else None
                top = land
                if land is not None:
                    hit = unreal.SystemLibrary.line_trace_single(
                        world, unreal.Vector(x, y, land + 300), unreal.Vector(x, y, land - 50),
                        unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
                    if hit is not None:
                        hp = hit.to_tuple()
                        if hp[0]:                       # blocking hit
                            top = max(land, hp[4].z)    # impact point
                out["pts"].append([ci, r, ang, x, y, land, top])
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        json.dump(out, f)
    print("points", len(out["pts"]))
