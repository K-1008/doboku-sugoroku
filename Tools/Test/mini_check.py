"""Minigame round-trip monitor (2026-09-26, minigame error check, part 2).

Drive the board with autoplay (A.run / A.arm) and, from a running board game:
    import mini_check as M
    M.arm()                      # start recording
    M.land_minigame()            # fix the current player's dice so they land on the next minigame cell
    ...                          # wait until the game is back on the board
    M.report()                   # trips: board snapshot before / after, final order, reward check, sounds, progress
Records per trip: the board players' Coins / MinigameBonusPoints just before leaving and 2.5 s after coming back,
GameInstance.MinigameFinalOrder, race FinishOrder per round / pipe PlayerScores + ScoreTimes + FinalRanks,
AudioComponents still playing 4 s after the return, and whether the board state keeps changing.
"""
import time
import unreal

MINI_CELLS = (4, 9, 16, 23)
REWARD = {0: (3, 2), 1: (2, 1), 2: (1, 0), 3: (0, 0)}      # rank -> (MinigameBonusPoints, Coins), spec 7.6
M = globals().setdefault("M", {"h": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _find(w, cls):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == cls), None)


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _players(gs):
    out = {}
    for p in list(_gp(gs, "TurnOrderPlayers", []) or []):
        out[_gp(p, "PlayerNumber")] = dict(cpu=_gp(p, "IsCPUPlayer"), coins=_gp(p, "Coins"), mbp=_gp(p, "MinigameBonusPoints"),
                                           pos=_gp(p, "BoardPosition"))
    return out


def _gi(w):
    return unreal.GameplayStatics.get_game_instance(w)


def _sounds(w):
    rows = []
    for c in unreal.ObjectIterator(unreal.AudioComponent):
        try:
            if c.get_world() == w and c.is_playing():
                s = c.get_editor_property("sound")
                o = c.get_owner()
                rows.append("%s@%s" % (s.get_name() if s else None, o.get_name() if o else "-"))
        except Exception:
            pass
    return sorted(rows)


def _sig(gs):
    return (_gp(gs, "CurrentRound"), _gp(gs, "CurrentTurnIndex"), str(_gp(gs, "DisplayedTurnPlayer")), _gp(gs, "bDiceStopPending"),
            sum((v["pos"] or 0) for v in _players(gs).values()))


def _tick(dt):
    try:
        w = _w()
        if not w:
            return
        n = w.get_name()
        now = time.time()
        if n != M.get("level"):
            M["level"] = n
            M["events"].append((round(now - M["t0"], 1), "level " + n))
            if n.endswith("Doboroku_Main") and M.get("trip"):
                M["trip"]["back_t"] = now
            if not n.endswith("Doboroku_Main"):
                M["trip"] = dict(level=n, before=M.get("last_board"), races=[], pipe=None, back_t=None, after=None, sounds=None,
                                 progress=None, gi_order=None)
                M["trips"].append(M["trip"])
            return
        if n.endswith("Doboroku_Main"):
            gs = unreal.GameplayStatics.get_game_state(w)
            if not gs:
                return
            tr = M.get("trip")
            if tr and tr.get("back_t"):
                el = now - tr["back_t"]
                if el > 4.5 and tr["sounds"] is None:
                    tr["sounds"] = _sounds(w)
                if el > 2.5 and tr["after"] is None:
                    tr["after"] = _players(gs)
                    tr["gi_order"] = list(_gp(_gi(w), "MinigameFinalOrder", []) or [])
                    tr["sig0"] = _sig(gs)
                if el > 60 and tr["progress"] is None:
                    tr["progress"] = _sig(gs) != tr.get("sig0")
                if tr["after"] is None:
                    return
            M["last_board"] = _players(gs)
            if M.get("auto_land"):
                p = gs.call_method("GetCurrentPlayer")
                if p:
                    pos = _gp(p, "BoardPosition") or 1
                    ahead = [c - pos for c in MINI_CELLS if c > pos]
                    if ahead:
                        d = ahead[0]
                        r = d if d <= 6 else (d - 6 if d - 6 <= 6 else 6)
                    else:
                        r = 6
                    if _gp(gs, "DebugFixedDice") != r:
                        unreal.DoborokuDebugLibrary.set_property_by_name(gs, "DebugFixedDice", str(r))
        elif n.endswith(("Lvl_RaceTest", "Lvl_RaceSwap")):
            gs = unreal.GameplayStatics.get_game_state(w)
            if not gs:
                return
            surf = str(_gp(gs, "FieldSurface"))
            races = M["trip"]["races"]
            if not races or races[-1]["surf"] != surf:
                races.append({"surf": surf, "fo": []})
            races[-1]["fo"] = list(_gp(gs, "FinishOrder", []) or [])
            tr = M["trip"]
            tr["lots"] = [round(x, 4) for x in (_gp(gs, "LotNumbers", []) or [])]
            tr["by_lot"] = list(_gp(gs, "DecidedByLot", []) or [])
            tr["points"] = list(_gp(gs, "Points", []) or [])
            tr["round"] = _gp(gs, "Round")
            # tie test: at the final result, make every total equal so the last race's order must decide
            if M.get("tie_test") and _gp(gs, "ResultActive") and surf == "Snow" and not tr.get("tie_set"):
                unreal.DoborokuDebugLibrary.set_property_by_name(gs, "Points", "(10,10,10,10)")
                tr["tie_set"] = list(_gp(gs, "Points", []) or [])
                tr["last_fo_at_tie"] = list(_gp(gs, "FinishOrder", []) or [])
        elif n.endswith(("Lvl_PipeCleaner", "Lvl_PipeCleaner_Next")):
            gs = unreal.GameplayStatics.get_game_state(w)
            if gs:
                M["trip"]["lots"] = [round(x, 4) for x in (_gp(gs, "LotNumbers", []) or [])]
                M["trip"]["by_lot"] = list(_gp(gs, "DecidedByLot", []) or [])
            if gs and _gp(gs, "bResultsFinalized"):
                M["trip"]["pipe"] = dict(scores=list(_gp(gs, "PlayerScores", []) or []), times=[round(x, 2) for x in (_gp(gs, "ScoreTimes", []) or [])],
                                         ranks=list(_gp(gs, "FinalRanks", []) or []))
    except Exception as e:
        M["err"] = str(e)


def arm():
    disarm()
    M.update(t0=time.time(), events=[], trips=[], trip=None, level=None, last_board=None, err=None)
    M["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if M.get("h"):
        unreal.unregister_slate_post_tick_callback(M["h"])
        M["h"] = None


def land_minigame():
    """fix DebugFixedDice so the current player's next roll ends on the next minigame cell"""
    w = _w()
    gs = unreal.GameplayStatics.get_game_state(w)
    p = gs.call_method("GetCurrentPlayer")
    pos = _gp(p, "BoardPosition")
    tgt = next((c for c in MINI_CELLS if 1 <= c - pos <= 6), None)
    if tgt is None:
        return "no minigame cell within 6 of %s" % pos
    unreal.DoborokuDebugLibrary.set_property_by_name(gs, "DebugFixedDice", str(tgt - pos))
    unreal.DoborokuDebugLibrary.set_property_by_name(gs, "bDebugSkipMinigame", "false")
    return "player %s at %s -> dice %s (cell %s)" % (_gp(p, "PlayerNumber"), pos, tgt - pos, tgt)


def set_humans(n):
    """make players 1..n human and the rest CPU on the running board (the minigames read this from the save)"""
    gs = unreal.GameplayStatics.get_game_state(_w())
    for p in list(_gp(gs, "TurnOrderPlayers", []) or []):
        unreal.DoborokuDebugLibrary.set_property_by_name(p, "IsCPUPlayer", "false" if _gp(p, "PlayerNumber") <= n else "true")
    return {_gp(p, "PlayerNumber"): _gp(p, "IsCPUPlayer") for p in _gp(gs, "TurnOrderPlayers", [])}


def clear_dice():
    gs = unreal.GameplayStatics.get_game_state(_w())
    unreal.DoborokuDebugLibrary.set_property_by_name(gs, "DebugFixedDice", "0")


def reward_check(tr):
    """compare the board deltas with MinigameFinalOrder (player numbers, 1st first)"""
    b, a, order = tr.get("before"), tr.get("after"), tr.get("gi_order")
    if not (b and a and order):
        return "incomplete"
    bad = []
    for rank, num in enumerate(order):
        want = REWARD.get(rank, (0, 0))
        got = (a[num]["mbp"] - b[num]["mbp"], a[num]["coins"] - b[num]["coins"])
        if got != want:
            bad.append("P%s rank%d got %s want %s" % (num, rank + 1, got, want))
    return "OK" if not bad else bad


def report():
    out = []
    for tr in M.get("trips", []):
        out.append(dict(level=tr["level"], races=tr["races"], pipe=tr["pipe"], gi_order=tr["gi_order"], reward=reward_check(tr),
                        sounds=tr["sounds"], progress=tr["progress"], lots=tr.get("lots"), by_lot=tr.get("by_lot"), points=tr.get("points"),
                        tie_set=tr.get("tie_set"), last_fo_at_tie=tr.get("last_fo_at_tie")))
    return out, M.get("err"), M.get("events")
