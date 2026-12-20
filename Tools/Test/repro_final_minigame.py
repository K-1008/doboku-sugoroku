"""Repro for the 7-turn-mode stall (2026-09-26): the LAST player of the FINAL round lands on a minigame cell.

    import repro_final_minigame as R; R.go(minigame=True)     # or minigame=False for the control run
    R.report()

All four players are CPUs. Once autoplay has configured the game, this sets CurrentRound = MaxRounds (7),
fixes the dice (DebugFixedDice = 2) and puts 4P one step behind: 1P-3P go 1 -> 3 (funding cell), 4P goes
2 -> 4 (minigame) or, for the control run, 1 -> 3 like the others.
It also closes CPU tile explanations the way UDoborokuDiceTurnWidget does (widget ticks stop while the editor
window is minimized). A per-frame log records the turn state and the level.
"""
import time
import unreal
import autoplay as A

R = globals().get("R", {"h": None})
D = unreal.DoborokuDebugLibrary


def _g(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _tick(dt):
    try:
        w = A._world()
        if not w:
            return
        gs, gm = A.AP.get("gs"), A.AP.get("gm")
        now = time.time() - R["t0"]
        if A.AP.get("configured") and not R.get("staged") and gs:
            players = list(_g(gs, "TurnOrderPlayers", []) or [])
            D.set_property_by_name(gs, "CurrentRound", str(_g(gs, "MaxRounds", 7)))
            D.set_property_by_name(gs, "DebugFixedDice", "2")
            if R["minigame"]:
                for p in players:
                    if _g(p, "PlayerNumber") == 4:
                        D.set_property_by_name(p, "BoardPosition", "2")
            R["staged"] = True
            R["log"].append("%.1f staged round=%s minigame=%s" % (now, _g(gs, "CurrentRound"), R["minigame"]))
        # CPU tile explanation auto-close (same call as UDoborokuDiceTurnWidget::UpdateCPUTileExplanation)
        if gs and gm:
            disp = _g(gs, "DisplayedTurnPlayer")
            if disp and _g(disp, "IsCPUPlayer") and _g(gs, "bTileExplanationPending") and A._in_vp("WBP_TileExplanation"):
                if R.get("tile_t") is None:
                    R["tile_t"] = time.time()
                elif time.time() - R["tile_t"] > 1.2:
                    gm.call_method("OnTileExplanationConfirmed")
                    R["tile_t"] = None
            else:
                R["tile_t"] = None
        # state log
        cur = None
        try:
            cur = gs.call_method("GetCurrentPlayer") if gs else None
        except Exception:
            pass
        sig = (w.get_name(),
               _g(gs, "CurrentRound") if gs else None,
               _g(gs, "CurrentTurnIndex") if gs else None,
               len(list(_g(gs, "ActiveTurnOrder", []) or [])) if gs else None,
               _g(cur, "PlayerNumber") if cur else None,
               _g(gs, "TurnResultGameEnded") if gs else None,
               _g(gm, "bGameEndPending") if gm else None,
               _g(gm, "bMinigameLevelTransitionPending") if gm else None,
               [(_g(p, "PlayerNumber"), _g(p, "BoardPosition")) for p in list(_g(gs, "TurnOrderPlayers", []) or [])] if gs else None)
        if sig != R.get("sig"):
            R["sig"] = sig
            R["log"].append("%.1f level=%s round=%s idx=%s active=%s cur=%s gameEnded=%s gmGameEndPending=%s mgTransPending=%s pos=%s" % ((now,) + sig))
    except Exception as e:
        if len(R["log"]) < 400:
            R["log"].append("err %s" % e)


def go(minigame=True, speed=3.0):
    stop()
    R.update({"t0": time.time(), "log": [], "staged": False, "minigame": minigame, "sig": None, "tile_t": None})
    A.run(mode="seven", humans=0, skip_minigame=False, speed=speed, mini_speed=2.0)
    R["h"] = unreal.register_slate_post_tick_callback(_tick)


def stop():
    if R.get("h"):
        unreal.unregister_slate_post_tick_callback(R["h"])
        R["h"] = None


def report(n=60):
    return R.get("log", [])[-n:]
