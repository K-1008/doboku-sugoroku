"""Dump every flat ground-cover piece of the town for pave_seams.py (2026-09-24).

Writes seam_dump.json: {"cover": [...], "block": [...], "parks": [...], "cells": [...]}
  cover = flat paving pieces (streets, sidewalks, Band_ paving, route roads, lot bases, parking, patches)
  block = things the fill must not run into (buildings, house lots, water-side props are ignored)
  toggle = flat pieces that appear or vanish when something is built (hidden now, or in a BuiltSwitch's
           HideWhenBuilt); town_fill paves all the way under them so neither state shows grass (2026-09-25)
Each piece: [label, cx, cy, yaw, hx, hy, ztop].

    import seam_dump; seam_dump.dump()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = ("Landscape", "Water", "Flood", "Sewer_Pool", "Landslide", "Rain", "Dev_", "Mark_", "Disaster",
        "BuiltSwitch", "Facility_", "WaterGate", "Levee", "Bubble", "Cell_", "Town_Ambient", "Seam", "Fill_", "FillR_")
BLOCK = ("Town_House", "Town_Bld", "RM_House", "RM_Bld", "WH_", "Town_Tree", "Town_Bush", "Park_",
         "Town_Mid", "SF_Bakery", "SF_ConvenienceStore")


def _mesh_box(comp, t):
    """oriented box of a StaticMeshComponent (or one ISM instance) from its world transform"""
    sm = comp.static_mesh
    b = sm.get_bounds()
    s = t.scale3d
    r = t.rotation.rotator()
    yaw = r.yaw
    if abs(r.pitch) > 3 or abs(r.roll) > 3:
        return None
    ox, oy = b.origin.x * s.x, b.origin.y * s.y
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    p = t.translation
    return [p.x + ox * c - oy * sn, p.y + ox * sn + oy * c, yaw,
            abs(b.box_extent.x * s.x), abs(b.box_extent.y * s.y),
            p.z + (b.origin.z + b.box_extent.z) * s.z, abs(b.box_extent.z * s.z)]


def dump(name="seam_dump.json"):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = {"cover": [], "block": [], "parks": [], "cells": [], "toggle": []}
    actors = eas.get_all_level_actors()
    hides = set()
    for a in actors:
        if a.get_class().get_name() == "DoborokuBuiltSwitch":
            hides |= {h.get_actor_label() for h in a.get_editor_property("hide_when_built") if h}
    for a in actors:
        lb = a.get_actor_label()
        cls = a.get_class().get_name()
        if cls == "BP_BoardCell_C":
            l = a.get_actor_location()
            out["cells"].append([l.x, l.y])
            continue
        if lb.startswith("Park_"):
            l = a.get_actor_location()
            out["parks"].append([l.x, l.y])
        if lb.startswith(SKIP):
            continue
        hidden = a.is_hidden_ed()
        if hidden and cls == "DoborokuHouseLot":
            continue
        if cls == "DoborokuHouseLot":
            for ism in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                if not ism.static_mesh or not ism.is_visible():
                    continue
                for i in range(ism.get_instance_count()):
                    bx = _mesh_box(ism, ism.get_instance_transform(i, True))
                    if bx and bx[3] > 150 and bx[4] > 150 and bx[6] < 40:
                        out["block"].append([lb + ":" + ism.get_name()] + bx[:6])
                    elif bx and bx[6] < 40 and min(bx[3], bx[4]) >= 30:
                        # narrow lot strips (entrance walk, access) reach out onto the town paving: the fill has to
                        # stay under them, or it z-fights with them at the same height (2026-09-26, screenshot 4)
                        out["cover"].append([lb + ":" + ism.get_name(), ism.static_mesh.get_name()] + bx[:6])
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if len(comps) != 1 or not comps[0].static_mesh or not comps[0].is_visible():
            continue
        bx = _mesh_box(comps[0], comps[0].get_world_transform())
        if not bx:
            continue
        flat = bx[6] < 40 and min(bx[3], bx[4]) >= 80 and max(bx[3], bx[4]) >= 250
        if hidden or lb in hides:
            if flat:
                out["toggle"].append([lb, comps[0].static_mesh.get_name()] + bx[:6])
            if hidden:
                continue
        if lb.startswith(BLOCK) and not lb.endswith("_Apron"):
            out["block"].append([lb] + bx[:6])
            continue
        if bx[6] < 40 and min(bx[3], bx[4]) >= 80 and max(bx[3], bx[4]) >= 250:   # flat, not tiny
            out["cover"].append([lb, comps[0].static_mesh.get_name()] + bx[:6])
    json.dump(out, open(os.path.join(HERE, name), "w"))
    return {k: len(v) for k, v in out.items()}
