"""Turn off shadow casting where it cannot be seen (2026-09-29, load reduction step 2).

    import sys; sys.path.append(r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/Perf")
    import shadow_trim as S
    S.plan()        # dry run: counts per rule and per label prefix
    S.apply()       # writes Tools/Perf/shadow_trim_backup.json first, then saves the changed actor packages
    S.restore()     # puts every component back from the backup

Rules (StaticMeshActor components that currently cast shadows):
  ground  - lying flat on the ground: the mesh itself is thinner than 60 UU (local Z x scale) and its thin axis
            points up, or the label is a ground-draped piece (Fill_, CellPad, Strip_, Paved_Route, Seam).
            Its shadow would fall under itself, so nothing changes on screen.
  small   - small props: world bounds at most 330 high and 900 wide (benches, hydrants, mailboxes, bins, cones,
            pebbles). Their shadows are a few pixels from the board camera.
Vertical thin planes (waterfalls, walls) keep their shadows.
"""
import json
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "shadow_trim_backup.json")
GROUND_PREFIX = ("Fill_", "CellPad", "Strip_", "Paved_Route", "Seam")
THIN = 60.0
SMALL_H = 330.0
SMALL_XY = 900.0
# rocks / rubble that tumble in the disaster shows keep their shadows (a falling rock reads better with one)
SHOW_PREFIX = ("Landslide_", "Quake_Rubble")


def _candidates():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = []
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "StaticMeshActor":
            continue
        lab = a.get_actor_label()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm or not c.get_editor_property("cast_shadow"):
                continue
            bb = sm.get_bounding_box()
            thick = (bb.max.z - bb.min.z) * abs(c.get_world_scale().z)
            up = c.get_up_vector().z
            rule = None
            if lab.startswith(GROUND_PREFIX) or (thick < THIN and abs(up) > 0.7):
                rule = "ground"
            elif not lab.startswith(SHOW_PREFIX):
                _, e, _ = unreal.SystemLibrary.get_component_bounds(c)
                if 2 * e.z <= SMALL_H and 2 * max(e.x, e.y) <= SMALL_XY:
                    rule = "small"
            if rule:
                out.append((a, c, rule, lab))
    return out


def plan():
    import collections
    cnt = collections.Counter()
    pre = collections.Counter()
    for a, c, rule, lab in _candidates():
        cnt[rule] += 1
        pre[(rule, lab.split("_")[0] + "_" + (lab.split("_")[1] if "_" in lab else ""))] += 1
    return dict(cnt), pre.most_common(45)


def apply():
    cands = _candidates()
    rec = [{"actor": a.get_path_name(), "component": c.get_name(), "rule": rule} for a, c, rule, lab in cands]
    if os.path.exists(BACKUP):
        # keep the first backup: it is the state before any trim
        old = json.load(open(BACKUP, encoding="utf-8"))
        seen = {(r["actor"], r["component"]) for r in old}
        rec = old + [r for r in rec if (r["actor"], r["component"]) not in seen]
    json.dump(rec, open(BACKUP, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    pkgs = {}
    for a, c, rule, lab in cands:
        a.modify()
        c.modify()
        c.set_editor_property("cast_shadow", False)
        pkgs[a.get_package().get_name()] = a.get_package()
    unreal.EditorLoadingAndSavingUtils.save_packages(list(pkgs.values()), False)
    return "shadows off: %d components, %d packages saved" % (len(cands), len(pkgs))


def restore():
    rec = json.load(open(BACKUP, encoding="utf-8"))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    by_path = {a.get_path_name(): a for a in eas.get_all_level_actors()}
    pkgs = {}
    n = 0
    for r in rec:
        a = by_path.get(r["actor"])
        if not a:
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name() == r["component"]:
                a.modify()
                c.modify()
                c.set_editor_property("cast_shadow", True)
                pkgs[a.get_package().get_name()] = a.get_package()
                n += 1
    unreal.EditorLoadingAndSavingUtils.save_packages(list(pkgs.values()), False)
    return "restored %d components" % n
