"""Move / add the per-course items for an S course (2026-09-27, RaceCourse phase 3B). Design: Tools/Race/s_design.py.

    import course_s_items as I
    I.plan("Mud")      # print what would change (label, before -> after)
    I.apply("Mud")     # delete the straight road / walls / arch, move the goal side +5000, place 14 rocks + 3 hints, FieldBox
Writes Saved/race_course/s_items_<course>.json (before / after of every touched actor) first.
"""
import json
import os

import unreal

CENTRES = {"Mud": 14000.0, "Gravel": 26000.0}
SHIFT = 5000.0
# rocks: course-local (x, y) from s_design.py (gate A: x 4000, d -300..+2100; gate B: x 8500, d -2150..+250)
ROCKS = [(4159, 398), (3947, 737), (3736, 1077), (3524, 1417), (3313, 1756), (3102, 2096), (2890, 2435),
         (9636, 2522), (9425, 2862), (9213, 3201), (9002, 3541), (8791, 3881), (8579, 4220), (8368, 4560)]
# hints: box centre (x, local y), yaw (road direction), SafeOffset; box = full road width
HINTS = [((2050, 0), 1.0, -1400.0), ((6250, 2500), 42.74, 1400.0), ((7650, 3737), 38.8, 1600.0)]
# 2026-09-27 (c): hint 2 was (6650, 2868) 42.4 SafeOffset 0 and hint 3 SafeOffset 1400; a CPU jammed on the left-end rock of
# gate B, so hint 2 now fires earlier (vehicle centre X 5000) and moves straight to +1400, hint 3 pushes on to +1600.
HINT_BOX = unreal.Vector(900, 2400, 200)
FIELD = ((5950, 2500, 100), unreal.Vector(7550, 4950, 200))       # centre (x, local y, z), extent
GOAL_SIDE = ("GoalLine", "GoalTrigger", "GoalPost_L", "GoalPost_R", "EndWall", "ArchEndCap")
OLD_MESHES = ("Road", "Wall_L", "Wall_R", "Arch")
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
OUT = os.path.join(unreal.Paths.project_saved_dir(), "race_course")


def _by_label():
    return {a.get_actor_label(): a for a in EAS.get_all_level_actors()}


def _rec(a):
    l, r = a.get_actor_location(), a.get_actor_rotation()
    e = {"label": a.get_actor_label(), "class": a.get_class().get_name(), "loc": [round(l.x, 1), round(l.y, 1), round(l.z, 1)], "yaw": round(r.yaw, 2)}
    b = a.get_component_by_class(unreal.BoxComponent)
    if b:
        x = b.get_editor_property("box_extent")
        e["box"] = [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
    if a.get_class().get_name() == "BP_AvoidHint_C":
        e["SafeOffset"] = a.get_editor_property("SafeOffset")
    return e


def _names(course):
    goal = ["%s_%s" % (n, course) for n in GOAL_SIDE]
    goal = [g.replace("GoalTrigger_%s" % course, "GoalTrigger_%s" % course) for g in goal]
    return goal, ["%s_%s" % (n, course) for n in OLD_MESHES], "Obstacle_%s_" % course, "AvoidHint_%s_" % course, "Field_%s" % course


def plan(course):
    L = _by_label()
    goal, old, rp, hp, field = _names(course)
    rocks = sorted(k for k in L if k.startswith(rp))
    hints = sorted(k for k in L if k.startswith(hp))
    return {"goal": [g for g in goal if g in L], "delete": [o for o in old if o in L], "rocks": rocks, "hints": hints, "field": field in L}


def apply(course):
    C = CENTRES[course]
    L = _by_label()
    goal, old, rp, hp, field = _names(course)
    rocks = sorted(k for k in L if k.startswith(rp))
    hints = sorted(k for k in L if k.startswith(hp))
    log = {"before": [_rec(L[k]) for k in goal + old + rocks + hints + [field] if k in L], "after": [], "deleted": [], "created": []}
    os.makedirs(OUT, exist_ok=True)
    # goal side +5000
    for k in goal:
        a = L[k]
        a.modify()
        l = a.get_actor_location()
        a.set_actor_location(unreal.Vector(l.x, l.y + SHIFT, l.z), False, True)
    # rocks: reuse the existing ones, duplicate the first for the rest
    need = len(ROCKS)
    actors = [L[k] for k in rocks]
    while len(actors) < need:
        d = EAS.duplicate_actor(actors[0], None, unreal.Vector(0, 0, 0))
        d.set_actor_label("%s%02d" % (rp, len(actors)))
        actors.append(d)
        log["created"].append(d.get_actor_label())
    for a, (x, y) in zip(actors, ROCKS):
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x, C + y, 0), unreal.Rotator(pitch=0, yaw=0, roll=0), False, True)
    # hints: reuse three, delete the rest
    ha = [L[k] for k in hints]
    for a, ((x, y), yaw, off) in zip(ha, HINTS):
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x, C + y, 100), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, True)
        a.set_editor_property("SafeOffset", off)
        b = a.get_component_by_class(unreal.BoxComponent)
        b.modify()
        b.set_box_extent(HINT_BOX, True)
    for a in ha[len(HINTS):]:
        log["deleted"].append(a.get_actor_label())
        EAS.destroy_actor(a)
    # field box over the whole S
    f = L[field]
    f.modify()
    (fx, fy, fz), ext = FIELD
    f.set_actor_location(unreal.Vector(fx, C + fy, fz), False, True)
    fb = f.get_component_by_class(unreal.BoxComponent)
    fb.modify()
    fb.set_box_extent(ext, True)
    # old straight meshes
    for k in old:
        if k in L:
            log["deleted"].append(k)
            EAS.destroy_actor(L[k])
    L = _by_label()
    keys = goal + [a for a in sorted(L) if a.startswith(rp) or a.startswith(hp)] + [field]
    log["after"] = [_rec(L[k]) for k in keys if k in L]
    json.dump(log, open(os.path.join(OUT, "s_items_%s.json" % course), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return log
