"""S course checks (2026-09-27, RaceCourse phase 3B step 5). Run in PIE on Lvl_RaceTest.

    import race_s_check as S
    S.arm(("Mud",))       # per frame on those courses: every vehicle's distance from the centre line (perpendicular),
                          # the worst collision-box corner vs the inner wall face (2400), Z (fell through?), stops > 3 s
    ... race ...
    S.report()            # per race: finish times, worst wall margin per vehicle, stops (x, y, seconds), timeouts
    S.cam_probe()         # human vehicle teleported to poses along the S next to the walls (time frozen):
                          # camera -> wall distance by horizontal traces (Camera channel) + near-plane margin
    S.cam_report()
"""
import math
import unreal

WALL = 2400.0               # inner wall face from the centre line
VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
HALF = (350.0, 150.0)       # vehicle CollisionBox half extents (x, y)
X_GOAL = 11900.0
K = globals().setdefault("K", {"h": None, "ch": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _acts(w, names):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in names]


def _course(w, surf):
    for a in _acts(w, ("BP_RaceCourse_C",)):
        if a.actor_has_tag(surf):
            return a
    return None


def centre(course, x):
    r = course.call_method("GetCenterAtX", args=(x,))
    return r[0], r[1]          # CenterY, RoadYaw (deg)


CENTRES = {"Asphalt": 0.0, "Snow": 7000.0, "Mud": 14000.0, "Gravel": 26000.0}
S_COURSES = {"Mud", "Gravel"}          # courses that have the S (others are straight)


def _cy_local(x, s_on):
    if not s_on:
        return 0.0
    t = min(max((x - 2000.0) / 8500.0, 0.0), 1.0)
    return 2500.0 * (1 - math.cos(math.pi * t))


def exact_dist(surf, x, y):
    """exact distance from (x, y) to the centre line (sampled every 10 UU within +-3000 in x)"""
    C, on = CENTRES[surf], surf in S_COURSES
    best = 1e18
    for k in range(-300, 301):
        xx = x + k * 10.0
        dy = y - C - _cy_local(xx, on)
        best = min(best, (x - xx) ** 2 + dy * dy)
    return math.sqrt(best)


def car_margin(surf, v):
    """inner wall face (2400) minus the farthest collision-box corner"""
    return round(WALL - max(exact_dist(surf, x, y) for x, y in _corners(v)), 1)


def perp(course, x, y):
    """signed perpendicular distance from the centre line (+ = left, +Y side) and the road yaw at x"""
    cy, yaw = centre(course, x)
    return (y - cy) * math.cos(math.radians(yaw)), yaw


def _corners(v):
    l, r = v.get_actor_location(), v.get_actor_rotation().yaw
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    return [(l.x + c * dx - s * dy, l.y + s * dx + c * dy) for dx in (-HALF[0], HALF[0]) for dy in (-HALF[1], HALF[1])]


def _tick(dt):
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            if K.get("cur"):
                K["races"].append(K["cur"])
                K["cur"] = None
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs:
            return
        surf = str(gs.get_editor_property("FieldSurface"))
        c = K.get("cur")
        if not c or c["surf"] != surf:
            if c:
                K["races"].append(c)
            c = K["cur"] = {"surf": surf, "v": {}, "fin": {}, "limit": 0.0, "fo": []}
        t = gs.get_editor_property("RaceTimeRemaining")
        c["limit"] = max(c["limit"], t)
        now = unreal.GameplayStatics.get_time_seconds(w)
        running = 0.0 < t < c["limit"] - 0.001 and not gs.get_editor_property("ResultActive")
        if running and c.get("t0") is None:
            c["t0"] = now - (c["limit"] - t)
        fo = list(gs.get_editor_property("FinishOrder"))
        c["fo"] = fo
        for i in fo:
            c["fin"].setdefault(i, round(now - c["t0"], 2) if c.get("t0") is not None else None)
        if surf not in K["surfaces"]:
            return
        co = _course(w, surf)
        if not co:
            K["err"] = "no course " + surf
            return
        for v in _acts(w, VEH):
            i = v.get_editor_property("PlayerIndex")
            d = c["v"].setdefault(i, {"cpu": v.get_editor_property("bIsCPU"), "worst": 1e9, "worst_at": None, "minz": 1e9,
                                      "stop": 0.0, "stops": [], "last": None, "maxx": -1e9})
            l = v.get_actor_location()
            d.setdefault("p0", (l.x, l.y))
            if c.get("go") is None and d["cpu"] and math.hypot(l.x - d["p0"][0], l.y - d["p0"][1]) > 30 and c.get("t0") is not None:
                c["go"] = round(now - c["t0"], 2)          # first CPU movement, seconds after the timer started
            d["minz"] = min(d["minz"], round(l.z, 1))
            d["maxx"] = max(d["maxx"], round(l.x))
            if i in fo or not running:
                continue
            m = car_margin(surf, v)
            if m < d["worst"]:
                d["worst"], d["worst_at"] = round(m, 1), (round(l.x), round(l.y))
            if d["last"] and math.hypot(l.x - d["last"][0], l.y - d["last"][1]) < 1.0 and d["cpu"]:
                d["stop"] += dt
            else:
                if d["stop"] > 3.0:
                    d["stops"].append((d["last"][0], d["last"][1], round(d["stop"], 1)))
                d["stop"] = 0.0
            d["last"] = (round(l.x), round(l.y))
    except Exception as e:
        K["err"] = str(e)


def arm(surfaces=("Mud",)):
    disarm()
    K.update(races=[], cur=None, err=None, surfaces=set(surfaces))
    K["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if K.get("h"):
        unreal.unregister_slate_post_tick_callback(K["h"])
        K["h"] = None


def report():
    out = []
    for r in K.get("races", []) + ([K["cur"]] if K.get("cur") else []):
        row = {"surf": r["surf"], "order": r["fo"], "limit": round(r["limit"], 1)}
        row["timer_to_go"] = r.get("go")
        row["goal_time"] = r["fin"]           # seconds from the start (world time); a timed-out car is force-finished at ~limit
        row["veh"] = {i: dict(cpu=d["cpu"], wall_margin=d["worst"], at=d["worst_at"], minz=d["minz"], maxx=d["maxx"],
                              stops=d["stops"] + ([(d["last"][0], d["last"][1], round(d["stop"], 1))] if d["stop"] > 3.0 else []))
                      for i, d in r["v"].items()}
        out.append(row)
    return out, K.get("err")


# ---- wall / arch sweep --------------------------------------------------------------------------------------

def wall_sweep(surf="Mud", xs=(1500, 3000, 4500, 5500, 6250, 7000, 8000, 9500, 11000), reach=3200.0):
    """teleport the human vehicle to the centre line, then sweep it sideways past each wall and up into the arch.
    returns per x: stop perp distance left / right (must stay inside 2400) and stop height (must stay under the arch)"""
    w = _w()
    v = next(a for a in _acts(w, VEH) if not a.get_editor_property("bIsCPU"))
    co = _course(w, surf)
    l0, r0 = v.get_actor_location(), v.get_actor_rotation()
    out = []
    for x in xs:
        cy, yaw = centre(co, x)
        s_, c_ = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        row = {"x": x}
        for side, sg in (("left", 1), ("right", -1)):
            v.set_actor_location_and_rotation(unreal.Vector(x, cy, 160), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, True)
            v.set_actor_location(unreal.Vector(x - sg * reach * s_, cy + sg * reach * c_, 160), True, True)
            l = v.get_actor_location()
            row[side] = car_margin(surf, v)
        v.set_actor_location_and_rotation(unreal.Vector(x, cy, 160), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, True)
        v.set_actor_location(unreal.Vector(x, cy, 4000), True, True)
        row["up_z"] = round(v.get_actor_location().z, 1)
        out.append(row)
    v.set_actor_location_and_rotation(l0, r0, False, True)
    return out


# ---- camera probe -------------------------------------------------------------------------------------------

def _trace(w, a, b, ignore):
    h = unreal.SystemLibrary.line_trace_single(w, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY2, False, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    if h is None:
        return (None, None)
    t = h.to_tuple()
    who = next((o.get_name() for o in t[9:11] if o is not None and hasattr(o, "get_name")), None)
    return (round(t[3], 1), who) if t[0] else (None, None)


def _measure(v, pose, co):
    w = _w()
    cam = v.get_component_by_class(unreal.CameraComponent)
    sa = v.get_component_by_class(unreal.SpringArmComponent)
    c = cam.get_world_location()
    piv = sa.get_world_location()
    arm = math.dist((c.x, c.y, c.z), (piv.x, piv.y, piv.z))
    surf = K["csurf"]
    d = exact_dist(surf, c.x, c.y)
    # real geometry around the camera: 8 horizontal directions, nearest blocking hit
    near = (1e9, None)
    for k in range(8):
        a = math.radians(k * 45)
        hit = _trace(w, c, unreal.Vector(c.x + 3000 * math.cos(a), c.y + 3000 * math.sin(a), c.z), [v])
        if hit[0] is not None and hit[0] < near[0]:
            near = hit
    # near plane corners vs the S walls (analytic)
    r = cam.get_world_rotation()
    f, rt, up = r.get_forward_vector(), r.get_right_vector(), r.get_up_vector()
    worst = 1e9
    for asp in (16 / 9, 32 / 9, 8 / 9):
        for sx in (-1, 1):
            for sz in (-1, 1):
                p = [getattr(c, q) + getattr(f, q) * 10 + getattr(rt, q) * 10 * sx + getattr(up, q) * 10 / asp * sz for q in "xyz"]
                worst = min(worst, WALL - exact_dist(surf, p[0], p[1]))
    # does the pivot -> camera segment cross a wall? (the probe should have stopped it)
    seg = _trace(w, piv, c, [v])
    return {"pose": pose, "cam": (round(c.x), round(c.y), round(c.z)), "arm": round(arm, 1), "cam_perp": round(d, 1),
            "cam_to_wall_analytic": round(WALL - abs(d), 1), "nearest_hit": near, "near_plane_margin": round(worst, 1),
            "pivot_to_cam_blocked": seg}


def _ctick(dt):
    st = K["cstate"]
    if not st["queue"] and st["pending"] is None:
        cam_stop()
        return
    v, co = K["cv"], K["cco"]
    if st["pending"] is None:
        x, dd, rel = st["queue"].pop(0)
        cy, yaw = centre(co, x)
        px, py = x - dd * math.sin(math.radians(yaw)), cy + dd * math.cos(math.radians(yaw))
        v.set_actor_location_and_rotation(unreal.Vector(px, py, 160), unreal.Rotator(pitch=0, yaw=yaw + rel, roll=0), False, True)
        st["pending"] = ((x, dd, rel), 0)
        return
    pose, n = st["pending"]
    if n < 4:
        st["pending"] = (pose, n + 1)
        return
    K["cres"].append(_measure(v, pose, co))
    st["pending"] = None


def cam_poses(xs=(1000, 3000, 4500, 6250, 8000, 9500, 11000), dd=2000):
    out = []
    for x in xs:
        out += [(x, dd, -90), (x, -dd, 90), (x, dd, 180), (x, -dd, 0), (x, 0, 0)]
    return out


def cam_probe(poses=None, surf="Mud"):
    cam_stop()
    w = _w()
    K["cv"] = next(v for v in _acts(w, VEH) if not v.get_editor_property("bIsCPU"))
    K["cco"] = _course(w, surf)
    K["csurf"] = surf
    K["cres"] = []
    K["cstate"] = {"queue": list(poses or cam_poses()), "pending": None}
    K["ch"] = unreal.register_slate_post_tick_callback(_ctick)


def cam_stop():
    if K.get("ch"):
        unreal.unregister_slate_post_tick_callback(K["ch"])
        K["ch"] = None


def cam_report():
    return K.get("cres")


# ---- repeat race series -------------------------------------------------------------------------------------

def _stick(dt):
    import json, os, time
    w = _w()
    st = K["series"]
    if not w:
        return
    n = w.get_name()
    if n.endswith("Lvl_RaceTest"):
        st["in_race"] = True
        return
    if n.endswith(("Lvl_PipeCleaner", "Lvl_PipeCleaner_Next")):
        return
    if st["in_race"]:                       # just came back from a race series
        st["in_race"] = False
        st["done"] += 1
        r, e = report()
        json.dump(r, open(os.path.join(unreal.Paths.project_saved_dir(), "race_course", "s_check_%s_%d.json" % (st["label"], st["done"])), "w"), default=str)
        K["races"], K["cur"] = [], None
        st["t"] = time.time()
    if st["done"] >= st["n"]:
        unreal.unregister_slate_post_tick_callback(K["sh"])
        K["sh"] = None
        return
    if time.time() - st["t"] < 8.0 or not n.endswith("Doboroku_Main"):
        return
    gs = unreal.GameplayStatics.get_game_state(w)
    if not gs or not list(gs.get_editor_property("TurnOrderPlayers") or []):
        return
    for p in list(gs.get_editor_property("TurnOrderPlayers")):
        num = p.get_editor_property("PlayerNumber")
        unreal.DoborokuDebugLibrary.set_property_by_name(p, "IsCPUPlayer", "false" if num <= st["humans"] else "true")
    gs.call_method("SaveStateForMinigame")
    unreal.GameplayStatics.open_level(w, "Lvl_RaceTest")
    st["t"] = time.time() + 30


def auto_series(n, humans=1, label="s"):
    """run n race series back to back from the board; each series' report -> Saved/race_course/s_check_<label>_<i>.json"""
    import time
    if K.get("sh"):
        unreal.unregister_slate_post_tick_callback(K["sh"])
    arm(("Mud", "Gravel", "Asphalt", "Snow"))
    K["series"] = {"n": n, "humans": humans, "label": label, "done": 0, "in_race": False, "t": time.time() - 10}
    K["sh"] = unreal.register_slate_post_tick_callback(_stick)
