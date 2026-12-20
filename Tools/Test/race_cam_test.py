"""Race camera wall test (2026-09-26, RaceCourse_Spec phase 1). Run in PIE on Lvl_RaceTest with time frozen
(set_global_time_dilation(w, 0.0001)).

    import race_cam_test as C
    C.run([(3000,-900,90), ...])        # poses (x, y, yaw) relative to the current course centre Y
    C.report()
For every pose the human vehicle is teleported, three frames later the camera is read: arm length (pivot ->
camera), distance to the course walls / end wall / ceiling, and whether the four corners of the near plane
(near clip 10, horizontal FOV 90, aspect 16:9 and the split-screen aspects 32:9 and 8:9) are inside the walls.
"""
import math
import unreal

C = globals().get("C", {"h": None})
NEAR = 10.0
HALF_W = 2400.0          # inner wall face from the course centre (phase 2: 1200 -> 2400)
END_X = 13475.0          # inner face of the end wall
CEIL_Z = 800.0           # the arch springs from the wall tops at Z 800 (its lowest point); higher towards the centre
ASPECTS = (16 / 9, 32 / 9, 8 / 9)


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _acts(cls):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(_w(), unreal.Actor) if a.get_class().get_name() in cls]


def human():
    return next(v for v in _acts(("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C"))
                if not v.get_editor_property("bIsCPU"))


def course_y():
    gs = _acts(("BP_GS_Race_C",))[0]
    surf = str(gs.get_editor_property("FieldSurface"))
    return {"Asphalt": 0.0, "Mud": 14000.0, "Snow": 7000.0, "Gravel": 26000.0}[surf], surf


def _measure(v, pose, y0):
    cam = v.get_component_by_class(unreal.CameraComponent)
    sa = v.get_component_by_class(unreal.SpringArmComponent)
    c = cam.get_world_location()
    piv = sa.get_world_location()
    arm = math.dist((c.x, c.y, c.z), (piv.x, piv.y, piv.z))
    r = cam.get_world_rotation()
    f, rt, up = r.get_forward_vector(), r.get_right_vector(), r.get_up_vector()
    worst = 1e9
    for asp in ASPECTS:
        for sx in (-1, 1):
            for sz in (-1, 1):
                p = [getattr(c, k) + getattr(f, k) * NEAR + getattr(rt, k) * NEAR * sx + getattr(up, k) * NEAR / asp * sz for k in "xyz"]
                m = min(HALF_W - abs(p[1] - y0), END_X - p[0], CEIL_Z - p[2])
                worst = min(worst, m)
    up = unreal.SystemLibrary.line_trace_single(_w(), c, unreal.Vector(c.x, c.y, c.z + 5000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY2,
                                                False, [v], unreal.DrawDebugTrace.NONE, True)
    arch = round(up.to_tuple()[3], 1) if up and up.to_tuple()[0] else None     # distance straight up to whatever blocks Camera
    return {"pose": pose, "to_arch_up": arch, "cam": (round(c.x), round(c.y), round(c.z)), "arm": round(arm, 1),
            "to_side_wall": round(HALF_W - abs(c.y - y0), 1), "to_end_wall": round(END_X - c.x, 1),
            "to_ceiling": round(CEIL_Z - c.z, 1), "near_corner_min_margin": round(worst, 1)}


def _tick(dt):
    st = C["state"]
    if not st["queue"] and st["pending"] is None:
        return
    v = C["v"]
    if st["pending"] is None:
        x, y, yaw = st["queue"].pop(0)
        v.set_actor_location_and_rotation(unreal.Vector(x, C["y0"] + y, 160), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, True)
        extra = st.get("place_other")
        if extra:
            extra(v)
        st["pending"] = ((x, y, yaw), 0)
        return
    pose, n = st["pending"]
    if n < 3:
        st["pending"] = (pose, n + 1)
        return
    C["results"].append(_measure(v, pose, C["y0"]))
    st["pending"] = None


def run(poses, place_other=None):
    stop()
    C["v"] = human()
    C["y0"], C["surface"] = course_y()
    C["results"] = []
    C["state"] = {"queue": list(poses), "pending": None, "place_other": place_other}
    C["h"] = unreal.register_slate_post_tick_callback(_tick)


def stop():
    if C.get("h"):
        unreal.unregister_slate_post_tick_callback(C["h"])
        C["h"] = None


def report():
    return C.get("surface"), C.get("results")
