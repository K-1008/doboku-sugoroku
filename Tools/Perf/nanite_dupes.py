"""Enable Nanite on static meshes that are placed many times (2026-09-29, load reduction step 2).

A Nanite mesh is drawn by the GPU-driven Nanite pass, so hundreds of copies stop costing one draw each on the render
thread. Only meshes whose look cannot change are taken:
  - placed at least MIN_COUNT times in Doboroku_Main, under /Game (engine content is left alone)
  - every material opaque and without World Position Offset (wind-swayed foliage is left alone)
  - not a target of a construction grade-up glow: ADoborokuBuiltSwitch draws its yellow rim with an overlay
    material, which Nanite does not render (Tiles_09 / Tiles_01, cell pads, Plane, Cube, facilities stay non-Nanite)

    import sys; sys.path.append(r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/Perf")
    import nanite_dupes as N
    N.plan()             # list of meshes that would change
    N.apply(6)           # enable on the next 6 of plan() and save (a rebuild takes seconds: do it in chunks)
    N.restore()          # turn Nanite back off on every mesh listed in nanite_dupes_backup.json
"""
import collections
import json
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "nanite_dupes_backup.json")
MIN_COUNT = 8
SKIP = {"RiverMesh"}   # Water plugin mesh


def _glow_meshes():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = set()
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "DoborokuBuiltSwitch" or not a.get_editor_property("upgrade_glow_material"):
            continue
        tg = list(a.get_editor_property("upgrade_targets")) or list(a.get_editor_property("show_when_built"))
        for t in tg:
            if not t:
                continue
            for c in t.get_components_by_class(unreal.StaticMeshComponent):
                sm = c.get_editor_property("static_mesh")
                if sm:
                    out.add(sm.get_path_name())
    return out


def _material_ok(m):
    base = m.get_base_material()
    if base.get_editor_property("blend_mode") != unreal.BlendMode.BLEND_OPAQUE:
        return False
    wpo = unreal.MaterialEditingLibrary.get_material_property_input_node(
        base, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    return wpo is None


def plan():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    glow = _glow_meshes()
    cnt = collections.Counter()
    meshes = {}
    ok = {}
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            sm = c.get_editor_property("static_mesh")
            if not sm or sm.get_editor_property("nanite_settings").enabled:
                continue
            p = sm.get_path_name()
            cnt[p] += 1
            meshes[p] = sm
            good = ok.get(p, True)
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m and not _material_ok(m):
                    good = False
            ok[p] = good
    out = []
    for p, n in cnt.most_common():
        if n < MIN_COUNT or not p.startswith("/Game/") or p in glow or not ok[p] or meshes[p].get_name() in SKIP:
            continue
        out.append(p)
    return out


def apply(count=100):
    # plan() shrinks as meshes become Nanite, so each call takes the next `count` from the front
    todo = plan()[:count]
    done = json.load(open(BACKUP, encoding="utf-8")) if os.path.exists(BACKUP) else []
    for p in todo:
        sm = unreal.load_asset(p)
        ns = sm.get_editor_property("nanite_settings")
        ns.enabled = True
        sm.set_editor_property("nanite_settings", ns)
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
        if p not in done:
            done.append(p)
    json.dump(done, open(BACKUP, "w", encoding="utf-8"), indent=0)
    return "nanite on: %s" % [p.split("/")[-1] for p in todo]


def restore():
    done = json.load(open(BACKUP, encoding="utf-8"))
    for p in done:
        sm = unreal.load_asset(p)
        ns = sm.get_editor_property("nanite_settings")
        ns.enabled = False
        sm.set_editor_property("nanite_settings", ns)
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
    return "nanite off again: %d meshes" % len(done)
