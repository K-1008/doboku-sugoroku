# Full-game auto play for regression tests (2026-09-26, order ②: play normal / 7-turn mode start to finish).
#
# Runs inside the editor: a Slate post-tick callback drives one PIE game from the title screen to L_Result,
# answering everything a human would (roll / stop / confirm move / tile explanation / build & prevention menus /
# quiz), closing minigame intros, and records events, stalls (no progress for STALL_SEC real seconds) and the final
# result. CPU players play by themselves.
#
#   import sys; sys.path.append(r".../Tools/Test"); import autoplay as A   (importlib.reload(A) after edits)
#   arm(mode="normal"|"seven", humans=0..1, skip_minigame=False, speed=3.0)   # after StartPIE
#   status()          # poll from separate MCP calls
#   disarm()
import unreal, random, time

try:
    unreal.unregister_slate_post_tick_callback(_AP_HANDLE)   # noqa: F821 (re-exec)
except Exception:
    pass

AP = globals().get("AP", {})   # kept across importlib.reload
STALL_SEC = 90.0
STATUS_FILE = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "autoplay_status.json"


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _set(o, k, v):
    try:
        return unreal.DoborokuDebugLibrary.set_property_by_name(o, k, v)
    except Exception:
        return False


def _ev(msg):
    w = _world()
    t = round(time.time() - AP.get("t0", time.time()), 1)
    AP.setdefault("events", []).append(f"{t:7.1f}s {msg}")
    if len(AP["events"]) > 400:
        AP["events"] = AP["events"][-300:]


def _find(w, cls_name):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_class().get_name() == cls_name:
            return a
    return None


def _in_vp(cls_prefix):
    out = []
    for x in unreal.ObjectIterator(unreal.UserWidget):
        try:
            if x.get_class().get_name().startswith(cls_prefix) and x.is_in_viewport():
                out.append(x)
        except Exception:
            pass
    return out


def _once(key, delay):
    """True once `delay` real seconds after the first call with this key"""
    now = time.time()
    first = AP.setdefault("wait", {}).setdefault(key, now)
    if now - first >= delay and not AP.setdefault("done", set()).__contains__(key):
        AP["done"].add(key)
        return True
    return False


def _reset_key(prefix):
    for k in [k for k in AP.get("wait", {}) if k.startswith(prefix)]:
        AP["wait"].pop(k, None)
        AP.get("done", set()).discard(k)


def _is_human(p):
    return p is not None and not _gp(p, "IsCPUPlayer", True)


def _board(w):
    if AP.get("gm_w") != w.get_name() or AP.get("gm") is None:
        AP["gm"] = _find(w, "BP_DoborokuGameMode_C")
        AP["gs"] = _find(w, "BP_DoborokuGameState_C")
        AP["gm_w"] = w.get_name()
    gm, gs = AP["gm"], AP["gs"]
    if not gm or not gs:
        return
    unreal.GameplayStatics.set_global_time_dilation(w, AP["speed"])
    # title -> mode -> setup (once per game)
    t = _gp(gm, "TitleScreenWidgetRef")
    if not AP.get("started") and t and t.is_in_viewport() and _once("title", 1.5):
        t.call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")
        mi = 6 if AP["mode"] == "normal" else 7
        name = "ModeNormal" if mi == 6 else "ModeSevenTurn"
        t.call_method(f"BndEvt__WBP_TitleScreen_Btn_{name}_K2Node_ComponentBoundEvent_{mi}_OnButtonClickedEvent__DelegateSignature")
        _gp(gm, "PlayerSetupWidgetRef").call_method(
            "BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
        AP["started"] = True
        _ev(f"game started mode={AP['mode']}")
        return
    if not AP.get("started"):
        return
    players = list(_gp(gs, "TurnOrderPlayers", []) or [])
    if players and not AP.get("configured"):
        for p in players:
            n = _gp(p, "PlayerNumber", 0)
            _set(p, "IsCPUPlayer", "false" if n <= AP["humans"] else "true")
        _set(gs, "bDebugSkipMinigame", "true" if AP["skip_minigame"] else "false")
        AP["configured"] = True
        _ev(f"configured humans={AP['humans']} skipMini={AP['skip_minigame']}")
    # game start explanation
    if _gp(gm, "GameStartExplanationWidgetRef") and _gp(gs, "bGameStartExplanationActive", False):
        if _once("expl", 2.0):
            gm.call_method("OnGameStartExplanationConfirmed")
            _ev("start explanation confirmed")
    cur = None
    try:
        cur = gs.call_method("GetCurrentPlayer")
    except Exception:
        pass
    disp = _gp(gs, "DisplayedTurnPlayer")
    # human turn actions
    if _is_human(cur):
        try:
            if gs.call_method("CanHumanRoll") and _once(f"roll{AP.get('turns',0)}", 0.8):
                gs.call_method("RequestHumanRoll")
                AP["turns"] = AP.get("turns", 0) + 1
        except Exception:
            pass
    if _gp(gs, "bDiceStopPending", False) and _is_human(disp) and _once(f"stop{AP.get('turns',0)}", 1.0):
        gs.call_method("RequestStopDice")
    if _gp(gs, "bMoveConfirmPending", False) and _is_human(disp) and _once(f"move{AP.get('turns',0)}", 1.2):
        gs.call_method("RequestConfirmMove")
    if _gp(gs, "bTileExplanationPending", False) and _in_vp("WBP_TileExplanation") and _is_human(disp):
        if _once(f"tile{AP.get('turns',0)}", 1.5):
            gm.call_method("OnTileExplanationConfirmed")
    # build / prevention menus (only humans get them)
    for m in unreal.ObjectIterator(unreal.DoborokuMasuMenu):
        try:
            if m.get_world() == w and m.is_visible() and m.get_parent() is not None:
                key = f"menu{id(m)}"
                if _once(key, 1.2):
                    _ev(f"menu {m.get_class().get_name()} auto-choose")
                    m.debug_auto_choose()
        except Exception:
            pass
    # quiz: the human answers randomly
    q = _gp(gm, "QuizWidgetRef")
    serial = _gp(gs, "QuizSerial", 0)
    if AP["humans"] and q and q.is_in_viewport() and not _gp(gs, "bQuizResolved", True):
        if _once(f"quiz{serial}", random.uniform(2.0, 6.0)):
            L = random.choice("ABCD")
            try:
                q.call_method(f"BndEvt__WBP_Quiz_Btn_{L}_K2Node_ComponentBoundEvent_{'ABCD'.index(L)}_OnButtonClickedEvent__DelegateSignature")
                _ev(f"human quiz answer {L}")
            except Exception as e:
                _ev(f"quiz answer failed {e}")


def _race(w):
    gs = unreal.GameplayStatics.get_game_state(w)
    unreal.GameplayStatics.set_global_time_dilation(w, AP.get("mini_speed", 1.0))
    if gs and _gp(gs, "IntroActive", False) and not AP.get("manual_intro") and _once("raceintro", 2.0):
        gs.call_method("CloseIntro")
        _ev("race intro closed")
    if gs and _gp(gs, "ResultActive", False) and _once("raceresult", 4.0):
        unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
        _ev("race result confirmed")


def _pipe(w):
    gs = unreal.GameplayStatics.get_game_state(w)
    unreal.GameplayStatics.set_global_time_dilation(w, AP.get("mini_speed", 1.0))
    if gs and _gp(gs, "bIntroActive", False) and not AP.get("manual_intro") and _once("pipeintro", 2.0):
        unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
        _ev("pipe intro closed")
    if gs and _gp(gs, "bResultsFinalized", False) and _once("piperesult", 8.0):
        unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
        _ev("pipe result confirmed")


def _signature(w):
    n = w.get_name()
    if n.endswith("Doboroku_Main") and AP.get("gs"):
        gs = AP["gs"]
        pts = 0
        for p in list(_gp(gs, "TurnOrderPlayers", []) or []):
            pts += _gp(p, "Coins", 0) * 1000 + _gp(p, "BoardPosition", 0) * 7 + _gp(p, "KnowledgePoints", 0)
        return (n, _gp(gs, "CurrentRound", 0), _gp(gs, "CurrentTurnIndex", 0), pts, _gp(gs, "bDiceStopPending"), _gp(gs, "QuizSerial", 0))
    gs = unreal.GameplayStatics.get_game_state(w)
    if n.endswith(("Lvl_RaceTest", "Lvl_RaceSwap")) and gs:
        return (n, _gp(gs, "IntroActive"), _gp(gs, "DraftActive"), round(_gp(gs, "RaceTimeRemaining", 0.0) or 0.0), _gp(gs, "ResultActive"))
    if (n.endswith("Lvl_PipeCleaner") or n.endswith("Lvl_PipeCleaner_Next") or n.endswith("Lvl_BridgeInspection") or n.endswith("Lvl_BridgeInspection_Next")) and gs:
        return (n, _gp(gs, "bIntroActive"), round(_gp(gs, "RemainingTime", 0.0) or 0.0), _gp(gs, "bResultsFinalized"))
    return (n,)


def _tick(dt):
    if not AP.get("armed"):
        return
    now = time.time()
    if now - AP.get("last", 0) < 0.2:
        return
    AP["last"] = now
    w = _world()
    if not w:
        return
    try:
        n = w.get_name()
        if AP.get("level") != n:
            AP["level"] = n
            _ev(f"level {n}")
            _reset_key("raceintro"); _reset_key("pipeintro"); _reset_key("raceresult"); _reset_key("piperesult")
            AP["gm"] = None
        if n.endswith("Doboroku_Main"):
            _board(w)
        elif n.endswith(("Lvl_RaceTest", "Lvl_RaceSwap")):
            _race(w)
        elif n.endswith("Lvl_PipeCleaner") or n.endswith("Lvl_PipeCleaner_Next") or n.endswith("Lvl_BridgeInspection") or n.endswith("Lvl_BridgeInspection_Next"):
            _pipe(w)   # the bridge inspection GameState has the pipe cleaner's flags
        elif n.endswith("L_Result") and not AP.get("finished"):
            AP["finished"] = now
            _ev("RESULT screen reached")
        if now - AP.get("dump_t", 0) > 5.0:
            AP["dump_t"] = now
            try:
                import json
                with open(STATUS_FILE, "w", encoding="utf-8") as f:
                    json.dump(status(8), f, ensure_ascii=False, default=str)
            except Exception:
                pass
        sig = _signature(w)
        if sig != AP.get("sig"):
            AP["sig"] = sig
            AP["sig_t"] = now
            AP["stall_reported"] = False
        elif now - AP.get("sig_t", now) > STALL_SEC and not AP.get("stall_reported") and not AP.get("finished"):
            AP["stall_reported"] = True
            AP.setdefault("stalls", []).append(f"{round(now - AP['t0'])}s {sig} {_flags()}")
            _ev(f"STALL {sig}")
    except Exception as e:
        AP["errors"] = AP.get("errors", 0) + 1
        if AP["errors"] < 20:
            _ev(f"driver error {e}")


def _flags():
    gs = AP.get("gs")
    if not gs:
        return ""
    ks = ["bDiceStopPending", "bMoveConfirmPending", "bTileExplanationPending", "bCellScreenConfirmPending", "bQuizWidgetVisible",
          "bQuizResolved", "bConstructionChoicePending", "bPreventionChoicePending", "bPostGoalQuizPending", "bPostGoalQuizQueued",
          "bPieceMoveStartPending", "bScorePopupBlocking", "bBridgeEventBlocking", "bRainEventBlocking", "bConstructionEventBlocking",
          "bInspectionEventBlocking", "bGameStartExplanationActive", "bMinigamePending"]
    s = {k: _gp(gs, k) for k in ks}
    try:
        s["blocked"] = gs.call_method("IsTurnInputBlocked")
    except Exception:
        pass
    vp = [x.get_class().get_name() for x in unreal.ObjectIterator(unreal.UserWidget) if x.is_in_viewport()]
    return str({k: v for k, v in s.items() if v}) + " vp=" + ",".join(vp)


def arm(mode="normal", humans=0, skip_minigame=False, speed=3.0, mini_speed=2.0):
    AP.clear()
    AP.update(dict(armed=True, mode=mode, humans=humans, skip_minigame=skip_minigame, speed=speed, mini_speed=mini_speed, t0=time.time()))
    _ev(f"armed {mode} humans={humans} skip={skip_minigame} speed={speed}")


def disarm():
    AP["armed"] = False
    w = _world()
    if w:
        unreal.GameplayStatics.set_global_time_dilation(w, 1.0)


def status(n=12):
    gs = AP.get("gs")
    info = {}
    try:
        if gs and AP.get("level", "").endswith("Doboroku_Main"):
            info = dict(round=_gp(gs, "CurrentRound"), goaled=_gp(gs, "GoaledCount"),
                        pos=[(_gp(p, "PlayerNumber"), _gp(p, "BoardPosition"), _gp(p, "Coins")) for p in list(_gp(gs, "TurnOrderPlayers", []) or [])])
    except Exception:
        pass
    return dict(level=AP.get("level"), elapsed=round(time.time() - AP.get("t0", time.time())), finished=bool(AP.get("finished")),
                stalls=AP.get("stalls", []), info=info, events=AP.get("events", [])[-n:])


_AP_HANDLE = unreal.register_slate_post_tick_callback(_tick)


LOG_FILE = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_log_dir()) + "doboroku_dev.log"


def _log_size():
    import os
    try:
        return os.path.getsize(LOG_FILE)
    except Exception:
        return 0


def run(mode="normal", humans=0, skip_minigame=False, speed=5.0, mini_speed=2.0):
    """load Doboroku_Main, StartPIE and arm the driver (one call)"""
    import vibeue
    ew = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if ew.get_name() != "Doboroku_Main":
        unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Doboroku_Main")
    unreal.PerformanceService.set_background_throttling(False)
    vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE")
    arm(mode, humans, skip_minigame, speed, mini_speed)
    AP["log0"] = _log_size()


def errors():
    """PIE errors / script warnings / ensures written to the log since run()"""
    import re
    out = {}
    try:
        with open(LOG_FILE, "rb") as f:
            f.seek(AP.get("log0", 0))
            txt = f.read().decode("utf-8", "replace")
    except Exception as e:
        return str(e)
    for line in txt.splitlines():
        if "LogPython" in line:
            continue
        if re.search(r"PIE: Error|Attempted to|Ensure condition|LogScript: Error|Script Stack|Fatal", line):
            key = re.sub(r"^\[[^\]]*\]\[[^\]]*\]", "", line)[:220]
            out[key] = out.get(key, 0) + 1
    return out


def result():
    """final ranking read from the result level (L_Result) GameInstance data"""
    w = _world()
    gi = unreal.GameplayStatics.get_game_instance(w) if w else None
    res = {}
    for k in ("SavedPlayers", "FinalResults", "ResultData"):
        v = _gp(gi, k)
        if v is not None:
            res[k] = str(v)[:400]
    return res


# ---- batch: several games back to back -------------------------------------------------------------------------
BATCH = globals().get("BATCH", {"queue": [], "results": [], "phase": None, "t": 0.0, "cfg": None})
SUMMARY_FILE = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "autoplay_batch.json"


def _final_scores():
    """per-player totals read from the result level's panels (text), best effort"""
    out = []
    for x in unreal.ObjectIterator(unreal.UserWidget):
        try:
            if x.get_class().get_name().startswith("WBP_PlayerResultPanel") and x.get_world() == _world():
                t = x.get_editor_property("TXT_Total")
                out.append(str(t.get_text()) if t else "?")
        except Exception:
            pass
    return out


def _batch_tick(dt):
    B = BATCH
    if B["phase"] is None:
        return
    now = time.time()
    if now - B.get("tick", 0) < 1.0:
        return
    B["tick"] = now
    try:
        import vibeue, json
        w = _world()
        if B["phase"] == "running":
            timeout = AP.get("t0", now) + 40 * 60
            if AP.get("finished") and now - AP["finished"] > 6.0 or now > timeout or len(AP.get("stalls", [])) >= 2:
                B["results"].append(dict(cfg=B["cfg"], finished=bool(AP.get("finished")), secs=round(now - AP.get("t0", now)),
                                         stalls=AP.get("stalls", []), errors=errors(), totals=_final_scores(),
                                         events=AP.get("events", [])[-6:]))
                AP["armed"] = False
                vibeue.exec_tool("EditorToolset.EditorAppToolset", "StopPIE")
                B["phase"], B["t"] = "stopping", now
        elif B["phase"] == "stopping":
            if w is None and now - B["t"] > 3.0:
                B["phase"] = "next"
        elif B["phase"] == "next":
            if not B["queue"]:
                B["phase"] = None
            else:
                B["cfg"] = B["queue"].pop(0)
                run(**B["cfg"])
                B["phase"], B["t"] = "running", now
        with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
            json.dump(dict(phase=B["phase"], cfg=B["cfg"], left=len(B["queue"]), done=len(B["results"]), results=B["results"],
                           now=status(4)), f, ensure_ascii=False, default=str)
    except Exception as e:
        B.setdefault("err", []).append(str(e))


def batch(configs):
    """configs: list of dicts for run(); starts the first one now"""
    import vibeue
    BATCH["queue"] = list(configs)
    BATCH["results"] = []
    BATCH["cfg"] = None
    if _world() is not None:
        AP["armed"] = False
        vibeue.exec_tool("EditorToolset.EditorAppToolset", "StopPIE")
        BATCH["phase"], BATCH["t"] = "stopping", time.time()
    else:
        BATCH["phase"] = "next"


try:
    unreal.unregister_slate_post_tick_callback(_BATCH_HANDLE)   # noqa: F821
except Exception:
    pass
_BATCH_HANDLE = unreal.register_slate_post_tick_callback(_batch_tick)
