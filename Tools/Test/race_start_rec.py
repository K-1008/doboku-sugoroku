"""Per-frame record of the first seconds of each race (overnight request 33, 2026-09-28).

    import race_start_rec as S
    S.arm(seconds=8)       # alongside race_cpu_check; records every vehicle for the first `seconds` after it moves
    S.save("mud_diag")     # Saved/race_course/start_<label>.json
Per frame and vehicle: t (s since the first vehicle moved), x, y, yaw, speed, steer, throttle, target offset,
course centre, collision-blocked flag (movement's hit this frame not tracked; speed ~0 with throttle > 0 = blocked).
"""
import json
import math
import os

import unreal

VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
R = globals().setdefault("R", {"h": None})


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _tick(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs or _gp(gs, "DraftActive"):
            return
        surf = str(_gp(gs, "FieldSurface"))
        rnd = _gp(gs, "Round")
        key = "%s_%s" % (rnd, surf)
        vs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in VEH]
        if not vs:
            return
        race = R["races"].setdefault(key, {"surf": surf, "t0": None, "p0": {}, "rows": []})
        now = unreal.GameplayStatics.get_time_seconds(w)
        for v in vs:
            l = v.get_actor_location()
            i = _gp(v, "PlayerIndex")
            race["p0"].setdefault(str(i), (round(l.x), round(l.y), v.get_class().get_name()[3:-2]))
            p0 = race["p0"][str(i)]
            if race["t0"] is None and math.hypot(l.x - p0[0], l.y - p0[1]) > 5:
                race["t0"] = now
        if race["t0"] is None or now - race["t0"] > R["seconds"]:
            return
        row = [round(now - race["t0"], 3)]
        for v in sorted(vs, key=lambda a: _gp(a, "PlayerIndex")):
            l = v.get_actor_location()
            vel = v.get_velocity()
            row.append((_gp(v, "PlayerIndex"), round(l.x), round(l.y), round(v.get_actor_rotation().yaw, 1),
                        round(math.hypot(vel.x, vel.y)), round(_gp(v, "SteerInput", 0.0), 2), round(_gp(v, "ThrottleInput", 0.0), 2),
                        round(_gp(v, "TargetOffset", 0.0)), round(_gp(v, "CourseCenterY", 0.0))))
        race["rows"].append(row)
    except Exception as e:  # noqa
        R["err"] = repr(e)


def arm(seconds=8.0):
    disarm()
    R.clear()
    R.update(h=None, seconds=seconds, races={})
    R["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if R.get("h"):
        unreal.unregister_slate_post_tick_callback(R["h"])
        R["h"] = None


def save(label):
    p = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "start_%s.json" % label)
    json.dump(R.get("races", {}), open(p, "w"), indent=0)
    return p, R.get("err")


# ---- request 45 (d): put a given machine on a given start lane (swap two vehicles during the countdown)
def _swap_tick(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs or _gp(gs, "DraftActive"):
            return
        rnd = _gp(gs, "Round")
        if rnd in R["swapped"] or rnd >= len(R["plan"]):
            return
        vs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in VEH]
        if len(vs) < 4:
            return
        machine, lane = R["plan"][rnd]
        by_idx = {_gp(v, "PlayerIndex"): v for v in vs}
        a = [v for v in vs if v.get_class().get_name() == "BP_%s_C" % machine][0]
        b = by_idx[lane]
        R["swapped"][rnd] = (a.get_class().get_name(), _gp(a, "PlayerIndex"), b.get_class().get_name(), lane)
        if a is b:
            return
        la, lb = a.get_actor_location(), b.get_actor_location()
        oa, ob = _gp(a, "TargetOffset"), _gp(b, "TargetOffset")
        a.set_actor_location(lb, False, True)
        b.set_actor_location(la, False, True)
        for v, off, loc in ((a, ob, lb), (b, oa, la)):
            unreal.DoborokuDebugLibrary.set_property_by_name(v, "TargetOffset", str(off))
            unreal.DoborokuDebugLibrary.set_property_by_name(v, "TargetY", str(loc.y))
    except Exception as e:  # noqa
        R["swap_err"] = repr(e)


def arm_swap(plan):
    """plan[round] = (machine, lane index): that machine starts on that lane (swapped with the vehicle there)"""
    if R.get("hs"):
        unreal.unregister_slate_post_tick_callback(R["hs"])
    R["plan"], R["swapped"] = list(plan), {}
    R["hs"] = unreal.register_slate_post_tick_callback(_swap_tick)


def disarm_swap():
    if R.get("hs"):
        unreal.unregister_slate_post_tick_callback(R["hs"])
        R["hs"] = None
    return R.get("swapped"), R.get("swap_err")
