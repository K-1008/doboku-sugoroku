"""Request 63 (2026-09-29): what the HUMAN vehicle touches on Mud / Gravel (hits, overlaps, sudden speed drops).
Test-only, PIE-only. Nothing is saved to any asset; nothing runs until arm() is called (disarm() stops it).

    import race_hit_rec as H
    H.arm(("Mud", "Gravel"), "before_1")   # right after StartPIE on Lvl_RaceTest
    H.state()                              # progress; done=True once every wanted surface has been raced
    ... StopPIE ...
Result -> Saved/race_course/hitrec_<label>.json

Per race (surface):
  * the human vehicle (PlayerIndex 0, bIsCPU False) is driven by injecting IA_Throttle=1 and IA_Steer (Enhanced Input) every frame
    (the same steering law as the CPU: target Y = course centre + the vehicle's TargetOffset, which the AvoidHint
    boxes set when the vehicle enters them; outside the hints TargetOffset stays 0 = the centre line).
  * OnActorHit of every vehicle -> (t, player, other actor, other component, component visible?, hit point, normal).
  * OnComponentBeginOverlap of every colliding vehicle component -> (t, player, own comp, other actor, other comp).
  * speed drop: 2D speed falls by >= 30 % within one frame (from >= 200) -> (t, player, pos, speed before/after,
    CurrentSurface, CurrentSpeedMul, movement MaxSpeed, overlapping actors/components, hits of this frame).
  * human trace every frame: t, x, y, yaw, speed, surface, maxspeed, target offset.
All four vehicles are recorded; only player 0 is driven.
"""
import json
import math
import os
import time

import unreal

VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
SURF = ("Asphalt", "Snow", "Mud", "Gravel")
H = globals().setdefault("H", {"h": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _lab(a):
    if a is None:
        return None
    try:
        return a.get_actor_label()
    except Exception:
        return a.get_name()


def _cinfo(c):
    if c is None:
        return None
    vis = None
    try:
        vis = bool(c.is_visible()) and not bool(_gp(c, "hidden_in_game", False))
    except Exception:
        pass
    mesh = None
    if isinstance(c, unreal.StaticMeshComponent):
        sm = c.static_mesh
        mesh = sm.get_name() if sm else "NONE"
    return {"comp": c.get_name(), "cls": c.get_class().get_name(), "vis": vis, "mesh": mesh}


def _now(w):
    return unreal.GameplayStatics.get_time_seconds(w)


def _race():
    return H.get("cur")


def _t():
    c = _race()
    w = _w()
    if not c or not w or c.get("t0") is None:
        return None
    return round(_now(w) - c["t0"], 3)


def _on_hit(self_actor, other_actor, normal_impulse, hit):
    try:
        c = _race()
        if not c:
            return
        b = hit.to_dict()
        comp = b.get("hit_component")
        loc = self_actor.get_actor_location()
        ip = b["impact_point"]
        n = b["impact_normal"]
        key = (_gp(self_actor, "PlayerIndex"), _lab(other_actor), comp.get_name() if comp else None)
        rec = {"t": _t(), "p": key[0], "other": key[1], "ocomp": _cinfo(comp), "pos": (round(loc.x), round(loc.y), round(loc.z)),
               "impact": (round(ip.x), round(ip.y), round(ip.z)), "n": (round(n.x, 2), round(n.y, 2), round(n.z, 2)),
               "init_ov": bool(b["initial_overlap"])}
        c["frame_hits"].append(rec)
        # the same contact repeats every frame while sliding: keep the first of each run, count the rest
        last = c["hit_last"].get(key)
        if last is not None and rec["t"] is not None and last["t"] is not None and rec["t"] - last["t_seen"] < 0.1:
            last["t_seen"] = rec["t"]
            last["frames"] += 1
            return
        rec["t_seen"] = rec["t"]
        rec["frames"] = 1
        c["hit_last"][key] = rec
        c["hits"].append(rec)
    except Exception as e:  # noqa
        H["err_hit"] = repr(e)


def _poll_overlap(v, i, c):
    # OnComponentBeginOverlap / OnActorBeginOverlap cannot be bound from Python here (add_callable -> SystemError),
    # so every frame the overlapping actors are compared with the previous frame; each new one is a "begin overlap"
    # and its touching components are looked up with IsOverlappingActor at that moment.
    now = {a for a in v.get_overlapping_actors() if a is not None}
    labs = {_lab(a) for a in now}
    prev = c["ovprev"].get(i, set())
    for a in now:
        if _lab(a) in prev:
            continue
        key = (i, _lab(a))
        l = v.get_actor_location()
        rec = {"t": _t(), "p": i, "other": _lab(a), "other_cls": a.get_class().get_name(), "pos": (round(l.x), round(l.y))}
        if key not in c["ov_seen"]:  # component detail only the first time per race
            rec["own"] = [x.get_name() for x in v.get_components_by_class(unreal.PrimitiveComponent) if x.is_overlapping_actor(a)]
            rec["ocomp"] = [_cinfo(x) for x in a.get_components_by_class(unreal.PrimitiveComponent) if x.is_overlapping_actor(v)]
        c["ov_seen"].add(key)
        c["overlaps"].append(rec)
    c["ovprev"][i] = labs


def _bind(v, c):
    i = _gp(v, "PlayerIndex")
    v.on_actor_hit.add_callable(_on_hit)
    c["bound"][i] = True
    H.setdefault("keep", []).append(v)


def unbind_all():
    for v in H.get("keep", []):
        try:
            v.on_actor_hit.remove_callable(_on_hit)
        except Exception:
            pass
    H["keep"] = []


def _drive(v, course):
    """Human vehicle: throttle 1, steering by the CPU law with the vehicle's own TargetOffset (0 = course centre).
    The values go in through Enhanced Input (IA_Throttle / IA_Steer injected for the first local player = player 0),
    i.e. the same path as a pad; writing SteerInput directly was overwritten by the input events (2026-09-29)."""
    l = v.get_actor_location()
    cy, ryaw = course.call_method("GetCenterAtX", (l.x,))
    tgt = cy + _gp(v, "TargetOffset", 0.0)
    yaw = v.get_actor_rotation().yaw
    dyaw = (yaw - ryaw + 180.0) % 360.0 - 180.0
    s = (tgt - l.y) * _gp(v, "SteerGain", 0.0015) - dyaw * _gp(v, "YawDamp", 0.045)
    s = max(-1.0, min(1.0, s))
    unreal.InputService.inject_action("/Game/Input/IA_Throttle", 1.0)
    unreal.InputService.inject_action("/Game/Input/IA_Steer", s)
    return cy, tgt, s


def _tick(dt):
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            if H.get("cur"):
                H["races"].append(H.pop("cur"))
            if H.get("started") and not H.get("done"):
                H["done"] = True
                _save()
            return
        H["started"] = True
        gs = unreal.GameplayStatics.get_game_state(w)
        gm = unreal.GameplayStatics.get_game_mode(w)
        if not gs or not gm:
            return
        now = time.time()
        if _gp(gs, "IntroActive") and now - H["t_open"] > 1.5 and not H.get("intro"):
            gs.call_method("CloseIntro")
            H["intro"] = True
        if _gp(gs, "DraftActive"):
            if not H.get("cfg"):
                if H.get("allcpu"):
                    # all CPU (same as race_cpu_check): vehicles spawn after the draft, so this makes all four CPUs
                    for o in (gs, gm):
                        unreal.DoborokuDebugLibrary.set_property_by_name(o, "NumHumanPlayers", "0")
                first = str(_gp(gs, "FieldSurface"))
                rest = [s for s in H["want"] if s != first] + [s for s in SURF if s not in H["want"] and s != first]
                order = [first] + rest
                unreal.DoborokuDebugLibrary.set_property_by_name(gs, "FieldOrder", "(" + ",".join(order) + ")")
                H["cfg"] = True
                H["order"] = order
            if H.get("machine") is not None:
                picks = list(_gp(gs, "PickOfPlayer") or [])
                if picks and picks[0] >= 0 and picks[0] != H["machine"]:
                    picks[0] = H["machine"]
                    unreal.DoborokuDebugLibrary.set_property_by_name(gs, "PickOfPlayer", "(" + ",".join(str(x) for x in picks) + ")")
            return
        if _gp(gs, "ResultActive"):
            if H.get("cur"):
                H["races"].append(H.pop("cur"))
                if all(any(r["surf"] == s for r in H["races"]) for s in H["want"]):
                    H["done"] = True
                    _save()
            if now - H.get("t_res", 0) > 3.0 and H.get("res_seen") is None:
                H["res_seen"] = now
            if H.get("res_seen") and now - H["res_seen"] > 2.0:
                unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
                H["res_seen"] = None
                H["t_res"] = now
            return
        if H.get("done"):
            return
        surf = str(_gp(gs, "FieldSurface"))
        rnd = _gp(gs, "Round")
        vs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in VEH]
        if not vs:
            return
        c = H.get("cur")
        if not c or c["surf"] != surf or c["round"] != rnd:
            if c:
                H["races"].append(c)
            c = H["cur"] = {"surf": surf, "round": rnd, "t0": None, "limit": 0.0, "bound": {}, "hits": [], "hit_last": {},
                            "frame_hits": [], "overlaps": [], "ov_seen": set(), "ovprev": {}, "drops": [], "trace": [], "last": {},
                            "machines": {}, "human": None, "finish": {}}
            c["spawn"] = {}
            if not H.get("parts_saved"):
                parts(os.path.join(unreal.Paths.project_saved_dir(), "race_course", "hitrec_parts_%s.json" % H["label"]))
                H["parts_saved"] = True
            for v in vs:
                _bind(v, c)
                l = v.get_actor_location()
                e = v.root_component.get_scaled_box_extent() if isinstance(v.root_component, unreal.BoxComponent) else None
                c["spawn"][_gp(v, "PlayerIndex")] = (round(l.x, 2), round(l.y, 2), round(l.z, 3), (round(e.x, 1), round(e.y, 1), round(e.z, 3)) if e else None)
                if H.get("center") and not _gp(v, "bIsCPU"):
                    # "middle route": no lane offset, so the gate hints give the middle of each gap (SafeOffset)
                    unreal.DoborokuDebugLibrary.set_property_by_name(v, "TargetOffset", "0.0")
        t = _gp(gs, "RaceTimeRemaining", 0.0)
        c["limit"] = max(c["limit"], t)
        running = 0.0 < t < c["limit"] - 0.001
        gnow = _now(w)
        if running and c["t0"] is None:
            c["t0"] = gnow - (c["limit"] - t)
        fo = list(_gp(gs, "FinishOrder") or [])
        for v in vs:
            i = _gp(v, "PlayerIndex")
            c["machines"][i] = v.get_class().get_name()[3:-2]
            cpu = _gp(v, "bIsCPU")
            if not cpu:
                c["human"] = i
            if i in fo and i not in c["finish"] and c["t0"] is not None:
                c["finish"][i] = round(gnow - c["t0"], 2)
            if not running or i in fo:
                continue
            _poll_overlap(v, i, c)
            l = v.get_actor_location()
            c.setdefault("lastpos", {})[i] = (round(l.x), round(l.y))
            vel = v.get_velocity()
            sp = math.hypot(vel.x, vel.y)
            info = None
            if not cpu and H.get("drive", True):
                info = _drive(v, H["course"][surf]) if surf in H["course"] else None
            prev = c["last"].get(i)
            if prev is not None and prev >= 200.0 and sp < 0.7 * prev:
                mv = _gp(v, "Movement")
                ov = sorted({_lab(a) for a in v.get_overlapping_actors()})
                ovc = sorted({"%s.%s" % (_lab(x.get_owner()), x.get_name()) for x in v.root_component.get_overlapping_components()})
                c["drops"].append({"t": _t(), "p": i, "cpu": cpu, "pos": (round(l.x), round(l.y)), "before": round(prev), "after": round(sp),
                                   "surface": str(_gp(v, "CurrentSurface")), "mul": _gp(v, "CurrentSpeedMul"),
                                   "maxspeed": round(_gp(mv, "max_speed", 0.0)) if mv else None, "overlap": ov, "overlap_comps": ovc,
                                   "hits_now": [(h["p"], h["other"], h["ocomp"]["comp"] if h["ocomp"] else None) for h in c["frame_hits"]]})
            c["last"][i] = sp
            if not cpu:
                mv = _gp(v, "Movement")
                row = [_t(), round(l.x), round(l.y), round(l.z, 2), round(v.get_actor_rotation().yaw, 1), round(sp), str(_gp(v, "CurrentSurface")),
                       round(_gp(mv, "max_speed", 0.0)) if mv else None, round(_gp(v, "TargetOffset", 0.0))]
                if info:
                    row += [round(info[0]), round(info[2], 2), round(_gp(v, "SteerInput", 0.0), 2), round(_gp(v, "ThrottleInput", 0.0), 2)]
                c["trace"].append(row)
        c["frame_hits"] = []
    except Exception as e:  # noqa
        H["err"] = repr(e)


def _clean(c):
    out = {k: v for k, v in c.items() if k not in ("hit_last", "frame_hits", "ov_seen", "last", "ovprev")}
    return out


def _save():
    d = os.path.join(unreal.Paths.project_saved_dir(), "race_course")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "hitrec_%s.json" % H["label"])
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"label": H["label"], "order": H.get("order"), "err": H.get("err"), "races": [_clean(r) for r in H["races"]]},
                  f, ensure_ascii=False, indent=0)
    H["saved"] = p
    return p


def arm(want=("Mud", "Gravel"), label="run", machine=None, drive=True, center=True, allcpu=False):
    disarm()
    H.update(want=list(want), label=label, machine=machine, drive=drive, center=center, allcpu=allcpu, races=[], t_open=time.time(), done=False,
             started=False, intro=False, parts_saved=False, cfg=False, keep=[], err=None, err_hit=None, err_ov=None, saved=None)
    H.pop("cur", None)
    w = _w()
    H["course"] = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_class().get_name() == "BP_RaceCourse_C":
            H["course"][a.get_actor_label().split("_")[-1]] = a
    H["h"] = unreal.register_slate_post_tick_callback(_tick)
    return sorted(H["course"])


def disarm():
    unbind_all()
    if H.get("h"):
        unreal.unregister_slate_post_tick_callback(H["h"])
    H["h"] = None


def state():
    c = H.get("cur")
    return {"done": H.get("done"), "races": [(r["surf"], len(r["hits"]), len(r["drops"])) for r in H.get("races", [])],
            "cur": (c["surf"], c["round"], len(c["hits"]), len(c["drops"]), len(c["trace"])) if c else None,
            "err": H.get("err"), "err_hit": H.get("err_hit"), "err_ov": H.get("err_ov"), "saved": H.get("saved"), "order": H.get("order")}


def parts(path=None):
    """Colliding components of every vehicle in the PIE world, in vehicle-local (fwd, right, up) AABBs."""
    w = _w()
    CH = [("Pawn", unreal.CollisionChannel.ECC_PAWN), ("WDyn", unreal.CollisionChannel.ECC_WORLD_DYNAMIC),
          ("WStat", unreal.CollisionChannel.ECC_WORLD_STATIC), ("Veh", unreal.CollisionChannel.ECC_VEHICLE)]
    out = {}
    for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if v.get_class().get_name() not in VEH:
            continue
        l = v.get_actor_location()
        yw = math.radians(v.get_actor_rotation().yaw)
        cy, sy = math.cos(yw), math.sin(yw)
        rows = []
        for pc in v.get_components_by_class(unreal.PrimitiveComponent):
            if pc.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION and pc.get_name() != "TripoMesh":
                continue
            o, e, _ = unreal.SystemLibrary.get_component_bounds(pc)
            lp = []
            for a in (-1, 1):
                for b in (-1, 1):
                    dx, dy = o.x + a * e.x - l.x, o.y + b * e.y - l.y
                    lp.append((dx * cy + dy * sy, -dx * sy + dy * cy))
            box = [round(min(p[0] for p in lp)), round(max(p[0] for p in lp)), round(min(p[1] for p in lp)), round(max(p[1] for p in lp)),
                   round(o.z - e.z - l.z), round(o.z + e.z - l.z)]
            resp = "".join(str(pc.get_collision_response_to_channel(c)).split(".")[-1].replace("ECR_", "")[0] for n, c in CH)
            rows.append([pc.get_name(), bool(pc.is_visible()), str(pc.get_collision_enabled()).split(".")[-1].split(":")[0],
                         str(pc.get_collision_object_type()).split(".")[-1].split(":")[0], resp, box])
        out["%s_p%s" % (v.get_class().get_name()[3:-2], _gp(v, "PlayerIndex"))] = {"yaw": round(v.get_actor_rotation().yaw, 1), "loc": (round(l.x), round(l.y), round(l.z)), "parts": rows}
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=0)
    return out
