"""PIE-only helpers to look at /Game/MiniGames/PipeCleaner/Next/Lvl_PipeCleaner_Next (nothing is saved).

    import pipe_next_shots as S
    S.lineup()            # 4 kinds of dirt + one robot side by side in front of a fixed camera
    S.look(loc, target)   # move PN_IntroCam and make it player 0's view
    S.back()              # back to the robot camera
"""
import unreal

import pipe_next_check as C

GP = unreal.GameplayStatics


def _cam():
    return [a for a in GP.get_all_actors_of_class(C.world(), unreal.CameraActor) if a.get_actor_label() == "PN_IntroCam"][0]


def look(loc, target, fov=60.0):
    cam = _cam()
    loc, target = unreal.Vector(*loc), unreal.Vector(*target)
    cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.find_look_at_rotation(loc, target), False, False)
    cam.camera_component.set_editor_property("field_of_view", fov)
    pc = GP.get_player_controller(C.world(), 0)
    pc.set_view_target_with_blend(cam)


def back():
    pc = GP.get_player_controller(C.world(), 0)
    pc.set_view_target_with_blend(pc.get_controlled_pawn())


def lineup(x=4720, robot=0, yaw=150.0, n=1):
    ds = {}
    for a in C.dirts():
        if not a.get_editor_property("bRemoved"):
            ds.setdefault(C.kind(a), []).append(a)
    for i, k in enumerate(("Sediment", "Grease", "Debris", "Root")):
        if ds.get(k):
            ds[k][0].set_actor_location(unreal.Vector(x, -560 + i * 300, 0), False, False)
    for r in C.robots():
        if r.get_editor_property("PlayerIndex") == robot:
            r.set_actor_location_and_rotation(unreal.Vector(x - 20, 640, 70), unreal.Rotator(0, 0, yaw), False, False)
    GP.set_global_time_dilation(C.world(), 0.02)
    look((x - 820, 40, 430), (x, 40, 40), 70.0)
    return {k: len(v) for k, v in ds.items()}


def play(humans=4, cpu=False, level=None, t=6.0, speed=1.0):
    """after C.start("next") and a few seconds: opens the level with that many seats, starts the round t seconds of real time later"""
    print(C.humans(humans))
    st = {"t": 0.0, "h": None}

    def cb(dt):
        st["t"] += dt
        if st["t"] < 3.5:
            return
        try:
            g = C.gs()
            if g is None or not C.robots():
                return
            unreal.unregister_slate_post_tick_callback(st["h"])
            C.go(cpu=cpu, level=level, speed=speed)
        except Exception as e:  # noqa
            unreal.log_warning("play: %r" % e)
            unreal.unregister_slate_post_tick_callback(st["h"])
    st["h"] = unreal.register_slate_post_tick_callback(cb)
