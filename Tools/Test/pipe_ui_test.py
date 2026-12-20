"""Pipe-cleaner UI check (2026-09-27, 作業7). Run in the editor during PIE on the board (game already started).

    import pipe_ui_test as P
    P.go(2)          # players 1..2 human, save, open Lvl_PipeCleaner; closes the intro, plays at x3,
                     # freezes the world (dilation 0.0001) the moment WBP_PipeCleanerResult is in the viewport
    P.state()        # where it is: level, intro/game flags, remaining time, result widget shown
    P.release()      # time back to 1 (the game then returns to the board)
"""
import unreal

S = globals().setdefault("S", {"h": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _result():
    for x in unreal.ObjectIterator(unreal.UserWidget):
        if x.get_class().get_name() == "WBP_PipeCleanerResult_C" and x.is_in_viewport():
            return x
    return None


def _tick(dt):
    try:
        w = _w()
        if not w or w.get_name() != "Lvl_PipeCleaner":
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs:
            return
        if _gp(gs, "bIntroActive") and not S.get("closed"):
            gs.call_method("CloseIntro")
            S["closed"] = True
            unreal.GameplayStatics.set_global_time_dilation(w, S.get("speed", 3.0))
        if not S.get("held") and _result():
            unreal.GameplayStatics.set_global_time_dilation(w, 0.0001)
            S["held"] = True
    except Exception as e:
        S["err"] = str(e)


def arm(speed=3.0):
    disarm()
    S.update(closed=False, held=False, err=None, speed=speed)
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if S.get("h"):
        unreal.unregister_slate_post_tick_callback(S["h"])
        S["h"] = None


def go(n, speed=3.0):
    w = _w()
    gs = unreal.GameplayStatics.get_game_state(w)
    for p in list(_gp(gs, "TurnOrderPlayers", []) or []):
        unreal.DoborokuDebugLibrary.set_property_by_name(p, "IsCPUPlayer", "false" if _gp(p, "PlayerNumber") <= n else "true")
    gs.call_method("SaveStateForMinigame")
    arm(speed)
    unreal.GameplayStatics.open_level(w, "Lvl_PipeCleaner")
    return "opening pipe with %d human(s)" % n


def state():
    w = _w()
    out = {"level": w.get_name() if w else None, "held": S.get("held"), "err": S.get("err")}
    if w and w.get_name() == "Lvl_PipeCleaner":
        gs = unreal.GameplayStatics.get_game_state(w)
        for k in ("bIntroActive", "bCountdownActive", "bGameActive", "RemainingTime", "HumanPlayerCount", "PlayerScores", "FinalRanks", "DecidedByLot"):
            v = _gp(gs, k)
            out[k] = list(v) if hasattr(v, "__len__") and not isinstance(v, str) else v
        out["result_shown"] = _result() is not None
    return out


def release():
    disarm()
    w = _w()
    if w:
        unreal.GameplayStatics.set_global_time_dilation(w, 1.0)
