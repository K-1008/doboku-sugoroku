"""Race course phase 2 (2026-09-26, Docs/ミニゲーム関連/重機レース/仕様書/RaceCourse_Spec.md + user additions).

Road width 2400 -> 4800 (inner faces at +-2400, walls 50 thick, 800 high) and course centres
    Asphalt 0 -> 0, Snow 6000 -> 7000, Mud 3000 -> 14000, Gravel 9000 -> 26000.
Obstacles / hints: lateral offset from the centre doubled; SafeY = newC + (SafeY - oldC) * 2. Snowman range 600 -> 1200.
The flat ceilings are replaced by SM_RaceArch_1000 (x15.1 along X) + SM_RaceArchEndCap at both ends; the open
start end (X -1600) also gets a wall 0..800 like EndWall.

Run with Lvl_RaceTest open in the editor:
    import course_widen as W
    W.plan()          # prints before -> after, changes nothing
    W.apply()         # writes Saved/race_course/widen_backup.json first, then edits and saves the level
"""
import json
import os
import unreal

OLD = {"Asphalt": 0.0, "Mud": 3000.0, "Snow": 6000.0, "Gravel": 9000.0}
NEW = {"Asphalt": 0.0, "Snow": 7000.0, "Mud": 14000.0, "Gravel": 26000.0}
HALF_IN = 2400.0
WALL_Y = 2425.0          # wall centre (inner face 2400, outer 2450)
POST_Y = 2480.0          # goal posts: 30 outside the outer wall face, as before (1280 vs 1250)
FLOOR_Y = (-3500.0, 35000.0)
BACKUP = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "widen_backup.json")
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ARCH = "/Game/Meshes/Course/SM_RaceArch_1000"
CAP = "/Game/Meshes/Course/SM_RaceArchEndCap"


def _actors():
    return EAS.get_all_level_actors()


def _course(y):
    for k, c in OLD.items():
        if abs(y - c) <= 1500:
            return k
    return None


def _v(v):
    return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]


def _changes():
    """[(actor, description, new_loc, new_scale, extra)]"""
    out = []
    for a in _actors():
        lab, cn = a.get_actor_label(), a.get_class().get_name()
        l, s = a.get_actor_location(), a.get_actor_scale3d()
        k = _course(l.y)
        nl, ns, ex = None, None, {}
        if lab == "Floor":
            nl = unreal.Vector(l.x, (FLOOR_Y[0] + FLOOR_Y[1]) / 2, l.z)
            ns = unreal.Vector(s.x, (FLOOR_Y[1] - FLOOR_Y[0]) / 1000.0, s.z)
        elif k is None or lab.startswith("Showroom") or cn in ("BP_RaceCamera_C", "CameraActor"):
            continue
        else:
            oc, nc = OLD[k], NEW[k]
            d = l.y - oc
            if lab.startswith("Road") or lab.startswith("GoalLine") or lab.startswith("StartLine"):
                nl, ns = unreal.Vector(l.x, nc, l.z), unreal.Vector(s.x, s.y * 2, s.z)
            elif lab.startswith("Wall_"):
                nl = unreal.Vector(l.x, nc + (WALL_Y if d > 0 else -WALL_Y), l.z)
            elif lab.startswith("EndWall"):
                nl, ns = unreal.Vector(l.x, nc, l.z), unreal.Vector(s.x, (2 * WALL_Y) / 100.0, s.z)
            elif lab.startswith("GoalPost"):
                nl = unreal.Vector(l.x, nc + (POST_Y if d > 0 else -POST_Y), l.z)
            elif lab.startswith("LaneLine") or cn.startswith("BP_RaceObstacle") or cn == "BP_AvoidHint_C":
                nl = unreal.Vector(l.x, nc + d * 2, l.z)
                if cn == "BP_AvoidHint_C":
                    ex["SafeY"] = (a.get_editor_property("SafeY"), nc + (a.get_editor_property("SafeY") - oc) * 2)
            elif cn == "BP_MovingObstacle_Snowman_C":
                nl = unreal.Vector(l.x, nc + d * 2, l.z)
                ex["OscillationRange"] = (a.get_editor_property("OscillationRange"), 1200.0)
            elif cn in ("PlayerStart", "BP_Field_C", "BP_GoalTrigger_C"):
                nl = unreal.Vector(l.x, nc + d, l.z)
                if cn == "BP_Field_C":
                    b = a.get_component_by_class(unreal.BoxComponent)
                    e = b.get_editor_property("box_extent")
                    ex["FieldBox"] = (_v(e), [e.x, HALF_IN, e.z])
                if cn == "BP_GoalTrigger_C":
                    b = a.get_component_by_class(unreal.BoxComponent)
                    e = b.get_editor_property("box_extent")
                    ex["GoalBox"] = (_v(e), [e.x, HALF_IN, e.z])
            elif lab.startswith("Ceiling"):
                ex["delete"] = True
            else:
                continue
        out.append((a, lab, cn, nl, ns, ex))
    return out


def plan():
    rows = []
    for a, lab, cn, nl, ns, ex in _changes():
        l, s = a.get_actor_location(), a.get_actor_scale3d()
        rows.append("%-34s %s -> %s%s %s" % (lab, _v(l), _v(nl) if nl else "-",
                                              ("  scale %s -> %s" % (_v(s), _v(ns))) if ns else "", ex if ex else ""))
    return "\n".join(sorted(rows))


def _mesh_actor(label, mesh_path, loc, scale, like):
    """StaticMeshActor copying material / collision / shadow / mobility from `like`"""
    m = unreal.EditorAssetLibrary.load_asset(mesh_path)
    a = EAS.spawn_actor_from_object(m, loc, unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_actor_scale3d(scale)
    c, lc = a.static_mesh_component, like.static_mesh_component
    c.set_mobility(lc.get_editor_property("mobility"))
    c.set_material(0, lc.get_materials()[0])
    c.set_collision_profile_name(lc.get_collision_profile_name())
    c.set_editor_property("cast_shadow", lc.get_editor_property("cast_shadow"))
    a.set_folder_path(like.get_folder_path())
    return a


def restore():
    """put every recorded actor back from the backup (location, scale, SafeY, box extents)"""
    rec = {r["label"]: r for r in json.load(open(BACKUP, encoding="utf-8"))}
    n = 0
    for a in _actors():
        r = rec.get(a.get_actor_label())
        if not r:
            continue
        a.modify()
        a.set_actor_location(unreal.Vector(*r["loc"]), False, True)
        a.set_actor_scale3d(unreal.Vector(*r["scale"]))
        ex = r["extra"]
        if "SafeY" in ex:
            a.set_editor_property("SafeY", ex["SafeY"])
        for comp in ("FieldBox", "GoalBox"):
            if comp in ex:
                a.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(*ex[comp]), True)
        n += 1
    return n


def set_snowman_range(v=1200.0):
    """OscillationRange is not instance-editable: it is the BP default"""
    bp = "/Game/Blueprints/BP_MovingObstacle_Snowman"
    ok = unreal.BlueprintService.set_variable_default_value(bp, "OscillationRange", str(v))
    b = unreal.EditorAssetLibrary.load_asset(bp)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    unreal.EditorAssetLibrary.save_asset(bp, only_if_is_dirty=False)
    return ok, str(b.get_editor_property("status"))


def apply():
    ch = _changes()
    rec = []
    for a, lab, cn, nl, ns, ex in ch:
        rec.append({"label": lab, "class": cn, "loc": _v(a.get_actor_location()), "scale": _v(a.get_actor_scale3d()),
                    "extra": {k: (v[0] if isinstance(v, tuple) else v) for k, v in ex.items()}})
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    json.dump(rec, open(BACKUP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    by_label = {a.get_actor_label(): a for a in _actors()}
    ceilings = []
    for a, lab, cn, nl, ns, ex in ch:
        a.modify()
        if ex.get("delete"):
            ceilings.append(a)
            continue
        if nl:
            a.set_actor_location(nl, False, True)
        if ns:
            a.set_actor_scale3d(ns)
        if "SafeY" in ex:
            a.set_editor_property("SafeY", ex["SafeY"][1])
        for comp in ("FieldBox", "GoalBox"):
            if comp in ex:
                b = a.get_component_by_class(unreal.BoxComponent)
                b.modify()
                b.set_box_extent(unreal.Vector(*ex[comp][1]), True)
    # arches, end caps, start walls
    made = []
    for k, nc in NEW.items():
        sfx = "" if k == "Asphalt" else "_" + k
        ceil = by_label["Ceiling_" + k]
        endwall = by_label["EndWall" + sfx]
        made.append(_mesh_actor("Arch_" + k, ARCH, unreal.Vector(-1600, nc, 0), unreal.Vector(15.1, 1, 1), ceil))
        made.append(_mesh_actor("ArchEndCap_" + k, CAP, unreal.Vector(13475, nc, 0), unreal.Vector(1, 1, 1), ceil))
        made.append(_mesh_actor("ArchStartCap_" + k, CAP, unreal.Vector(-1650, nc, 0), unreal.Vector(1, 1, 1), ceil))
        sw = _mesh_actor("StartWall" + sfx, "/Engine/BasicShapes/Cube", unreal.Vector(-1625, nc, 400),
                         unreal.Vector(0.5, (2 * WALL_Y) / 100.0, 8.0), endwall)
        made.append(sw)
    deleted = [c.get_actor_label() for c in ceilings]
    for c in ceilings:
        EAS.destroy_actor(c)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return {"moved": len(ch) - len(deleted), "created": [m.get_actor_label() for m in made], "deleted": deleted, "backup": BACKUP}
