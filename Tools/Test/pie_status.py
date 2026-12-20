"""Write a one-line PIE status file once a second so a host shell can wait on it (2026-09-27).

    import pie_status as PS; PS.start()
    host:  until grep -q 'Lvl_RaceTest' Saved/race_course/pie_status.txt; do sleep 2; done
Line: <level> started=<board game started> surf=<race surface> active=<race active> result=<race result> races=<finished S-check races>
"""
import os
import time
import unreal

P = os.path.join(unreal.Paths.project_saved_dir(), "race_course", "pie_status.txt")
H = globals().setdefault("H", {"h": None, "t": 0.0})


def _gp(o, k):
    try:
        return o.get_editor_property(k)
    except Exception:
        return None


def _tick(dt):
    now = time.time()
    if now - H["t"] < 1.0:
        return
    H["t"] = now
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        parts = [w.get_name() if w else "none"]
        if w:
            gs = unreal.GameplayStatics.get_game_state(w)
            if gs and w.get_name().endswith("Doboroku_Main"):
                parts.append("round=%s players=%s" % (_gp(gs, "CurrentRound"), len(_gp(gs, "TurnOrderPlayers") or [])))
            elif gs and w.get_name().endswith("Lvl_RaceTest"):
                parts.append("surf=%s active=%s result=%s intro=%s" % (_gp(gs, "FieldSurface"), _gp(gs, "RaceActive"),
                                                                      _gp(gs, "ResultActive"), _gp(gs, "IntroActive")))
        try:
            import race_s_check as S
            parts.append("sraces=%d" % len(S.K.get("races", [])))
        except Exception:
            pass
        with open(P, "w") as f:
            f.write(" ".join(parts) + " t=%d\n" % int(now))
    except Exception as e:
        with open(P, "w") as f:
            f.write("err %s\n" % e)


def start():
    stop()
    H["h"] = unreal.register_slate_post_tick_callback(_tick)


def stop():
    if H.get("h"):
        unreal.unregister_slate_post_tick_callback(H["h"])
        H["h"] = None
