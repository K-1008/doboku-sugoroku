"""Request 45 (2026-09-28): move gate A (the first 3 big rocks of the S courses) 300 downstream along the road.

    import gateA_shift as G
    G.apply(300)      # Mud + Gravel: Obstacle_*_00/01/02 and the gate-B lead-in hints AvoidHint_*_2/_5
    G.restore()       # back to Saved/race_course/gateA_shift_backup.json
Shortest paths (Tools/Race/s_shortest.py, lanes -900/-300/+300/+900): before 14640/14520/14640/14760 (1.65 %),
+300: 14640/14520/14520/14640 (0.83 %), +600: 14640/14520/14520/14520 (right side becomes the shortest).
The shift follows the road: dx = +300, dy = centre(x + 300) - centre(x) from the course's own GetCenterAtX.
"""
import json
import os

import unreal

OUT = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "gateA_shift_backup.json")
COURSES = ("Mud", "Gravel")
ITEMS = ("Obstacle_%s_00", "Obstacle_%s_01", "Obstacle_%s_02", "AvoidHint_%s_2", "AvoidHint_%s_5")


def _acts():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def _cy(course, x):
    return course.call_method("GetCenterAtX", args=(float(x),))[0]


def apply(shift=300.0):
    acts = _acts()
    back = {}
    for crs in COURSES:
        course = acts["RaceCourse_" + crs]
        for pat in ITEMS:
            a = acts[pat % crs]
            l = a.get_actor_location()
            back[a.get_actor_label()] = [l.x, l.y, l.z]
            # hints are long boxes; follow the road at their near (upstream) end, where they trigger
            ref_x = l.x if pat.startswith("Obstacle") else a.get_actor_bounds(False)[0].x - a.get_actor_bounds(False)[1].x + 1000
            dy = _cy(course, ref_x + shift) - _cy(course, ref_x)
            a.modify()
            a.set_actor_location(unreal.Vector(l.x + shift, l.y + dy, l.z), False, True)
            print("MODIFIED", a.get_actor_label(), (round(l.x), round(l.y)), "->", (round(l.x + shift), round(l.y + dy)))
    if not os.path.exists(OUT):
        json.dump(back, open(OUT, "w"), indent=1)
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def restore():
    acts = _acts()
    for k, (x, y, z) in json.load(open(OUT)).items():
        acts[k].modify()
        acts[k].set_actor_location(unreal.Vector(x, y, z), False, True)
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def export(path=None):
    """write the rocks + hints of the S courses in the s_shortest.py input format (default: s_obstacles_now.json)"""
    import math
    path = path or os.path.join(unreal.Paths.project_saved_dir(), "race_course", "s_obstacles_now.json")
    out = []
    for lab, a in sorted(_acts().items()):
        cn = a.get_class().get_name()
        if cn not in ("BP_RaceObstacle_Rock_C", "BP_AvoidHint_C") or not (lab.startswith("Obstacle_") or lab.startswith("AvoidHint_")):
            continue
        l = a.get_actor_location()
        if not (10000 < l.y < 40000):
            continue
        boxes = []
        for c in a.get_components_by_class(unreal.BoxComponent):
            e = c.get_scaled_box_extent()
            w = c.get_world_location()
            boxes.append([w.x, w.y, e.x, e.y, c.get_world_rotation().yaw])
        s = a.get_actor_scale3d()
        out.append(dict(label=lab, cls=cn, loc=[l.x, l.y, l.z], yaw=a.get_actor_rotation().yaw, scale=[s.x, s.y, s.z],
                        boxes=boxes, safe=(a.get_editor_property("SafeOffset") if cn == "BP_AvoidHint_C" else None)))
    json.dump(out, open(path, "w"), indent=0)
    return path, len(out)
