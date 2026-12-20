"""Request 48 (2026-09-28): the pipe robot's turn rate and camera lag. Run with Lvl_PipeCleaner in PIE (1 human = P0).

    import pipe_turn_test as P
    P.close_intro()          # GS.CloseIntro
    P.arm(hold=2.0)          # when the game is running: IA_Move_Right = +1 for `hold` seconds (injected into P0's
                             # Enhanced Input subsystem), recording robot yaw / CameraWorldYaw / camera component yaw
    P.report()               # max |camera - robot| while turning, time to within 1 deg after release
"""
import json
import os

import unreal

R = globals().setdefault("R", {"h": None})
IA_RIGHT = "/Game/MiniGames/PipeCleaner/Input/IA_Move_Right.IA_Move_Right"


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gs():
    return unreal.GameplayStatics.get_game_state(_w())


def close_intro():
    return _gs().call_method("CloseIntro")


def _subs():
    """the Enhanced Input subsystems of this PIE's local players (skip stale ones from earlier sessions)"""
    imc = unreal.load_object(None, "/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner.IMC_Cleaner")
    return [x for x in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem)
            if "LocalPlayer_" in x.get_path_name() and x.has_mapping_context(imc) is not None]


def _wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def _tick(dt):
    try:
        w = _w()
        if not w:
            return
        gs = _gs()
        if not gs or not gs.get_editor_property("bGameActive") or gs.get_editor_property("bCountdownActive"):
            return
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        now = unreal.GameplayStatics.get_time_seconds(w)
        if R["t0"] is None:
            R["t0"] = now
            ia = unreal.load_object(None, IA_RIGHT)
            for sub in _subs():
                sub.start_continuous_input_injection_for_action(ia, R["value"], [], [])
            R["ia"] = ia
        t = now - R["t0"]
        if R["injecting"] and t >= R["hold"]:
            for sub in _subs():
                sub.stop_continuous_input_injection_for_action(R["ia"])
            R["injecting"] = False
            R["t_release"] = t
        if R["injecting"]:
            for sub in _subs():
                sub.update_value_of_continuous_input_injection_for_action(R["ia"], R["value"])
            if R.get("direct"):
                unreal.DoborokuDebugLibrary.set_property_by_name(pawn, "MoveRight", "1.0")
        elif R.get("direct") and not R.get("released_direct"):
            unreal.DoborokuDebugLibrary.set_property_by_name(pawn, "MoveRight", "0.0")
            R["released_direct"] = True
        ry = pawn.get_actor_rotation().yaw
        cw = pawn.get_editor_property("CameraWorldYaw")
        cam = pawn.get_components_by_class(unreal.CameraComponent)[0].get_world_rotation().yaw
        R["rows"].append((round(t, 4), round(ry, 3), round(cw, 3), round(cam, 3), R["injecting"]))
        if t > R["hold"] + 2.0:
            unreal.unregister_slate_post_tick_callback(R["h"])
            R["h"] = None
            json.dump(R["rows"], open(os.path.join(unreal.Paths.project_saved_dir(), "race_course", "pipe_turn_rows.json"), "w"))
    except Exception as e:  # noqa
        R["err"] = repr(e)


def arm(hold=2.0, direct=True):
    """direct=True: also write the robot's MoveRight = 1 every frame (the value the stick's IA_Move_Right sets)"""
    if R.get("h"):
        unreal.unregister_slate_post_tick_callback(R["h"])
    v = unreal.InputActionValue()
    v.import_text("(Value=(X=1.0,Y=0.0,Z=0.0),ValueType=Axis1D)")
    R.update(h=None, t0=None, rows=[], hold=hold, injecting=True, value=v, t_release=None, err=None, direct=direct,
             released_direct=False)
    R["h"] = unreal.register_slate_post_tick_callback(_tick)


def report():
    rows = R["rows"]
    if not rows:
        return {"err": R.get("err")}
    turning = [r for r in rows if r[4]]
    after = [r for r in rows if not r[4]]
    dmax = max(abs(_wrap(r[3] - r[1])) for r in turning) if turning else None
    dmax_var = max(abs(_wrap(r[2] - r[1])) for r in turning) if turning else None
    total = sum(_wrap(b[1] - a[1]) for a, b in zip(turning, turning[1:]))
    rate = total / (turning[-1][0] - turning[0][0]) if len(turning) > 1 else None
    settle = None
    for r in after:
        if abs(_wrap(r[3] - r[1])) <= 1.0:
            settle = round(r[0] - R["t_release"], 3)
            break
    return {"frames": len(rows), "turn_rate_deg_s": rate and round(rate, 1), "max_cam_minus_robot": dmax and round(dmax, 2),
            "max_CameraWorldYaw_minus_robot": dmax_var and round(dmax_var, 2), "settle_to_1deg_s": settle,
            "robot_yaw_turned": round(total, 1) if turning else None, "err": R.get("err")}
