"""Pictures of the minigame result screens (editor, PIE window). 2026-12-23
    import result_shots as R
    R.start("pipe"|"bridge"|"race", 1920, 1080, [163, 11, 10, 10], at=[0.6, 1.5, 2.6, 4.0], tag="x")   # one PIE per call
    R.status()  ->  files under Saved/Screenshots/WindowsEditor ; R.stop()
The PIE copy only: scores are written, the timer is set to its last second, the way back to the board is switched off."""
import glob, os, time
import unreal
DBG = unreal.DoborokuDebugLibrary
GP = unreal.GameplayStatics
LV = {"pipe": "/Game/MiniGames/PipeCleaner/Next/Lvl_PipeCleaner_Next", "bridge": "/Game/MiniGames/BridgeInspection/Next/Lvl_BridgeInspection_Next",
      "race": "/Game/Prototype/RaceSwap/Lvl_RaceSwap"}
SH = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "Screenshots/WindowsEditor/"
S = {"h": None}


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:  # noqa
        return d


def _tool(n, a=None):
    import vibeue
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", n, a or {})


def start(which, w=1920, h=1080, scores=(163, 11, 10, 10), at=(0.6, 1.5, 2.6, 4.0), tag=""):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LV[which])
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    for k, v in (("NewWindowWidth", w), ("NewWindowHeight", h), ("CenterNewWindow", "true")):
        DBG.set_property_by_name(d, k, str(v))
    unreal.PerformanceService.set_background_throttling(False)
    S.update(which=which, scores=list(scores), at=list(at), tag=tag, st="intro", t=time.time(), log=[], shown=None, before=set(glob.glob(SH + "*.png")), files=[])
    if S["h"] is None:
        S["h"] = unreal.register_slate_post_tick_callback(_tick)
    return _tool("StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def _tick(dt):
    try:
        w = _w()
        if not w:
            return
        gs, gm = GP.get_game_state(w), GP.get_game_mode(w)
        if not gs or not gm:
            return
        now = time.time()
        race = S["which"] == "race"
        if S["st"] == "intro" and _gp(gs, "IntroActive" if race else "bIntroActive") and now - S["t"] > 3:
            DBG.set_property_by_name(gm, "bReturnToBoard", "false")
            gs.call_method("CloseIntro"); S["st"] = "play"; S["t"] = now; S["log"].append("intro closed")
        elif S["st"] == "play" and not race and _gp(gs, "bGameActive"):
            DBG.set_property_by_name(gs, "PlayerScores", "(%s)" % ",".join(map(str, S["scores"])))
            DBG.set_property_by_name(gs, "RemainingTime", "0.3"); S["st"] = "wait"; S["log"].append("timer cut")
        elif S["st"] == "play" and race and now - S["t"] > 1.5:
            DBG.set_property_by_name(gs, "Points", "(%s)" % ",".join(map(str, S["scores"])))
            DBG.set_property_by_name(gs, "Round", "4"); gs.call_method("NextRound"); S["st"] = "wait"; S["log"].append("race end round %s" % _gp(gs, "Round"))
        elif S["st"] == "wait" and _gp(gs, "ResultActive" if race else "bResultsFinalized"):
            if S["shown"] is None:
                if any(x.get_class().get_name().startswith("DoborokuMinigameResultShow") for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == w) or now - S.setdefault("rt", now) > 4:
                    S["shown"] = GP.get_real_time_seconds(w); S["log"].append("shown scores %s ranks %s" % (list(_gp(gs, "Points" if race else "PlayerScores")), list(_gp(gs, "FinalRanks") or [])))
            elif S["at"] and GP.get_real_time_seconds(w) - S["shown"] >= S["at"][0]:
                S["at"].pop(0); unreal.SystemLibrary.execute_console_command(w, "Shot showui")
                if not S["at"]:
                    S["st"] = "done"; S.pop("rt", None)
    except Exception as e:  # noqa
        if len(S["log"]) < 20:
            S["log"].append(repr(e)[:200])


def status():
    n = sorted(set(glob.glob(SH + "*.png")) - S.get("before", set()))
    return S["st"], S["log"], n


def stop():
    if S["h"] is not None:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
    r = _tool("StopPIE"); unreal.PerformanceService.set_background_throttling(True)
    return r


def press():
    """what a seat's confirm does right now: is the race result still open one second later? (inject via Slate)"""
    unreal.InputService.inject_key("Gamepad_FaceButton_Right")
    unreal.InputService.inject_key("Gamepad_FaceButton_Bottom")
    unreal.InputService.inject_key("Enter")
    return _gp(GP.get_game_state(_w()), "FinishRequested")
