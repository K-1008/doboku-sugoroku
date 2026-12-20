"""All-CPU race check (2026-09-27, request 28 d). Run in the editor with Lvl_RaceTest open, PIE started on it.

    import race_cpu_check as R
    R.arm(("Asphalt", "Snow", "Mud"), "new_1")   # right after StartPIE: drives one 3-race series with that course order
    R.state()                                    # progress
    ... when state()["done"] is True: StopPIE, then the next series ...
Result -> Saved/race_course/cpu_check_<label>.json, one entry per race:
    surf, go (first CPU movement, s after the race timer started), limit, per vehicle: machine, finish (s after the timer
    started, None = timed out), stops (>= 3 s standing still while racing), hits (obstacle contact events).
All CPU: GS/GM NumHumanPlayers are set to 0 as soon as the first draft starts (vehicles spawn after the draft).
"""
import json
import math
import os
import time

import unreal

VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
R = globals().setdefault("R", {"h": None})
MARGIN = 5.0


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _obb(c):
    e = c.get_scaled_box_extent()
    l = c.get_world_location()
    y = math.radians(c.get_world_rotation().yaw)
    return (l.x, l.y, e.x, e.y, math.cos(y), math.sin(y))


def _overlap(a, b):
    # separating axis test for two 2D oriented boxes (x, y, ex, ey, cos, sin)
    axes = [(a[4], a[5]), (-a[5], a[4]), (b[4], b[5]), (-b[5], b[4])]
    dx, dy = b[0] - a[0], b[1] - a[1]
    for ax, ay in axes:
        ra = abs(a[2] * (a[4] * ax + a[5] * ay)) + abs(a[3] * (-a[5] * ax + a[4] * ay))
        rb = abs(b[2] * (b[4] * ax + b[5] * ay)) + abs(b[3] * (-b[5] * ax + b[4] * ay))
        if abs(dx * ax + dy * ay) > ra + rb + MARGIN:
            return False
    return True


def _obstacles(w):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        cn = a.get_class().get_name()
        if "Obstacle" in cn or "Snowman" in cn:
            for c in a.get_components_by_class(unreal.BoxComponent):
                if c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
                    out.append((a.get_actor_label(), c))
    return out


def _tick(dt):
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            if R.get("cur"):
                R["races"].append(R.pop("cur"))
            if R.get("started"):
                R["done"] = True
                _save()
            return
        R["started"] = True
        gs = unreal.GameplayStatics.get_game_state(w)
        gm = unreal.GameplayStatics.get_game_mode(w)
        if not gs or not gm:
            return
        now = time.time()
        if _gp(gs, "IntroActive") and now - R["t_open"] > 1.5 and not R.get("intro"):
            gs.call_method("CloseIntro")
            R["intro"] = True
        if _gp(gs, "DraftActive") and not R.get("cfg"):
            for o in (gs, gm):
                unreal.DoborokuDebugLibrary.set_property_by_name(o, "NumHumanPlayers", "0")
            first = str(_gp(gs, "FieldSurface"))
            order = list(R["order"])
            if not R.get("force0"):
                order[0] = first          # round 1 stays on the game's own draw (overriding it mid-draft broke one race)
            unreal.DoborokuDebugLibrary.set_property_by_name(gs, "FieldOrder", "(" + ",".join(order) + ")")
            if R.get("force0"):
                unreal.DoborokuDebugLibrary.set_property_by_name(gs, "FieldSurface", order[0])
            R["cfg"] = True
            R["first"] = first
        if _gp(gs, "ResultActive"):
            if R.get("cur"):
                R["races"].append(R.pop("cur"))
            if now - R.get("t_res", 0) > 3.0 and R.get("res_seen") is None:
                R["res_seen"] = now
            if R.get("res_seen") and now - R["res_seen"] > 2.0:
                unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
                R["res_seen"] = None
                R["t_res"] = now
            return
        surf = str(_gp(gs, "FieldSurface"))
        t = _gp(gs, "RaceTimeRemaining", 0.0)
        vs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in VEH]
        if not vs or _gp(gs, "DraftActive"):
            return
        c = R.get("cur")
        if not c or c["surf"] != surf or c["round"] != _gp(gs, "Round"):
            if c:
                R["races"].append(c)
            c = R["cur"] = {"surf": surf, "round": _gp(gs, "Round"), "limit": 0.0, "t0": None, "go": None, "v": {}, "hint": []}
            c["obs"] = _obstacles(w)
        c["limit"] = max(c["limit"], t)
        gnow = unreal.GameplayStatics.get_time_seconds(w)
        running = 0.0 < t < c["limit"] - 0.001
        if running and c["t0"] is None:
            c["t0"] = gnow - (c["limit"] - t)
        fo = list(_gp(gs, "FinishOrder") or [])
        for v in vs:
            i = _gp(v, "PlayerIndex")
            d = c["v"].setdefault(i, {"machine": v.get_class().get_name()[3:-2], "cpu": _gp(v, "bIsCPU"), "finish": None, "stops": [],
                                      "hits": [], "touch": set(), "still": 0.0, "last": None, "p0": None, "maxx": -1e9})
            l = v.get_actor_location()
            if d["p0"] is None:
                d["p0"] = (l.x, l.y)
            if c["go"] is None and c["t0"] is not None and math.hypot(l.x - d["p0"][0], l.y - d["p0"][1]) > 30:
                c["go"] = round(gnow - c["t0"], 2)
            d["maxx"] = max(d["maxx"], round(l.x))
            if i in fo:
                if d["finish"] is None and c["t0"] is not None:
                    d["finish"] = round(gnow - c["t0"], 2)
                continue
            if not running:
                continue
            if d["last"] and math.hypot(l.x - d["last"][0], l.y - d["last"][1]) < 1.0:
                d["still"] += dt
            else:
                if d["still"] >= 3.0:
                    d["stops"].append((round(d["last"][0]), round(d["last"][1]), round(d["still"], 1)))
                d["still"] = 0.0
            d["last"] = (l.x, l.y)
            vb = [cc for cc in v.get_components_by_class(unreal.BoxComponent)]
            if not vb:
                continue
            a = _obb(vb[0])
            now_touch = set()
            for lab, oc in c["obs"]:
                if _overlap(a, _obb(oc)):
                    now_touch.add(lab)
            for lab in now_touch - d["touch"]:
                d["hits"].append((lab, round(l.x), round(l.y)))
            d["touch"] = now_touch
    except Exception as e:
        R["err"] = repr(e)


def _clean(c):
    out = {k: v for k, v in c.items() if k not in ("obs", "v", "hint")}
    out["v"] = {}
    for i, d in c["v"].items():
        stops = list(d["stops"])
        if d["still"] >= 3.0 and d["last"]:
            stops.append((round(d["last"][0]), round(d["last"][1]), round(d["still"], 1)))
        out["v"][i] = {"machine": d["machine"], "cpu": d["cpu"], "finish": d["finish"], "stops": stops, "hits": d["hits"], "maxx": d["maxx"]}
    return out


def _save():
    if R.get("saved"):
        return
    races = [_clean(c) for c in R["races"]]
    p = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "cpu_check_%s.json" % R["label"])
    json.dump(races, open(p, "w"), indent=1, default=str)
    R["saved"] = p


def arm(order, label, force0=False):
    disarm()
    R.clear()
    R.update(h=None, order=list(order), label=label, races=[], t_open=time.time(), done=False, force0=force0)
    R["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if R.get("h"):
        unreal.unregister_slate_post_tick_callback(R["h"])
        R["h"] = None


def finish_now():
    """call before StopPIE if the series did not leave the race level by itself"""
    if R.get("cur"):
        R["races"].append(R.pop("cur"))
    _save()
    disarm()
    return R.get("saved")


def state():
    c = R.get("cur")
    return {"done": R.get("done"), "races": len(R.get("races", [])), "cur": c and c["surf"], "err": R.get("err"), "saved": R.get("saved"),
            "cfg": R.get("cfg")}
