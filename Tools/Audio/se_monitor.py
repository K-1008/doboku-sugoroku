"""Per-frame check of the board loop sounds (2026-09-26). Run next to Tools/Test/autoplay.py in PIE.

    import se_monitor as M; M.start(); ... ; print(M.report())

Checks, with a small grace time for the frame the state flips:
  - BP_Dice.bRolling  <=> BP_Dice.DiceRollAudio is playing
  - BP_PlayerPiece.bIsMoving <=> that piece's FootstepAudio is playing
  - never more than one playing footstep / dice-roll AudioComponent in the world
and counts rolls / stops / walks for human and CPU players.
"""
import time
import unreal

GRACE = 0.25
M = globals().get("M", {"handle": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _g(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _playing(ac):
    try:
        return ac is not None and ac.is_playing()
    except Exception:
        return False


def _tick(dt):
    w = _w()
    if not w:
        return
    now = time.time()
    s = M["s"]
    s["frames"] += 1
    wn = w.get_name()
    acts = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
    gs = next((a for a in acts if a.get_class().get_name() == "BP_DoborokuGameState_C"), None)
    disp = _g(gs, "DisplayedTurnPlayer") if gs else None
    disp_cpu = bool(_g(disp, "IsCPUPlayer", False)) if disp else None
    for a in acts:
        cn = a.get_class().get_name()
        if cn == "BP_Dice_C":
            key = ("dice", wn, a.get_name())
            rolling = bool(_g(a, "bRolling", False))
            pl = _playing(_g(a, "DiceRollAudio"))
            _check(s, key, rolling, pl, now, "dice")
            prev = s["prev"].get(key)
            if prev is not None and prev != rolling:
                who = "cpu" if disp_cpu else "human"
                s["count"][("roll_start" if rolling else "roll_stop", who)] = s["count"].get(("roll_start" if rolling else "roll_stop", who), 0) + 1
            s["prev"][key] = rolling
        elif cn == "BP_PlayerPiece_C":
            key = ("piece", wn, a.get_name())
            moving = bool(_g(a, "bIsMoving", False))
            pl = _playing(_g(a, "FootstepAudio"))
            _check(s, key, moving, pl, now, "walk")
            prev = s["prev"].get(key)
            if prev is not None and prev != moving and moving:
                owner = _g(a, "OwningPlayer")
                who = "cpu" if _g(owner, "IsCPUPlayer", False) else "human"
                s["count"][("walk_start", who)] = s["count"].get(("walk_start", who), 0) + 1
            s["prev"][key] = moving
    # duplicates
    n = {"SE_Board_Footsteps": 0, "SE_Board_DiceRoll": 0}
    for ac in unreal.ObjectIterator(unreal.AudioComponent):
        try:
            if ac.get_world() != w or not ac.is_playing() or not ac.sound:
                continue
            nm = ac.sound.get_name()
            if nm in n:
                n[nm] += 1
        except Exception:
            pass
    for k, v in n.items():
        if v > 1:
            _bad(s, "%s playing x%d" % (k, v), now)
        s["maxplay"][k] = max(s["maxplay"].get(k, 0), v)


def _check(s, key, state, playing, now, what):
    if state == playing:
        s["since"].pop(key, None)
        s["ok"][what] = s["ok"].get(what, 0) + 1
        return
    t0 = s["since"].setdefault(key, now)
    if now - t0 > GRACE:
        _bad(s, "%s %s state=%s playing=%s for %.2fs" % (what, key[2], state, playing, now - t0), now)
        s["since"][key] = now + 5.0   # report the same mismatch at most every ~5 s


def _bad(s, msg, now):
    if len(s["bad"]) < 60:
        s["bad"].append("%.1f %s" % (now - s["t0"], msg))


def start():
    stop()
    M["s"] = {"t0": time.time(), "frames": 0, "prev": {}, "since": {}, "ok": {}, "bad": [], "count": {}, "maxplay": {}}
    M["handle"] = unreal.register_slate_post_tick_callback(_tick)


def stop():
    if M.get("handle"):
        unreal.unregister_slate_post_tick_callback(M["handle"])
        M["handle"] = None


def report():
    s = M.get("s", {})
    return {"frames": s.get("frames"), "ok_frames": s.get("ok"), "counts": s.get("count"),
            "max_simultaneous": s.get("maxplay"), "problems": s.get("bad")}
