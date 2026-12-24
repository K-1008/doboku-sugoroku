"""Full playthroughs with injected pad input (2026-09-27, 作業9). Built on autoplay.py; nothing in the game changes.

    import playtest as T
    T.batch([dict(mode="seven", humans=1), dict(mode="seven", humans=2), ...])   # after the editor is idle
    T.summary()          # Saved/playtest_batch.json

Human board actions are done by injecting Gamepad_FaceButton_Bottom (A) / D-pad with InputService.inject_key, the
same key a player presses. If the state has not moved 3 s after a press, the driver calls the function the button
calls and counts that as a fallback (kind -> count in the results). Title / mode / player setup use the buttons'
own click handlers (call_method). In the minigames, human vehicles / robots are switched to the CPU driver (the
injected key only reaches player 1 and cannot steer). A game ends at the result level, after 40 min, or at the
first stall (no progress for 60 real seconds); the state and the end of the log are recorded.
"""
import json
import random
import time

import unreal
import autoplay as A
import mini_check as M

A.STALL_SEC = 60.0
KEY_A = "Gamepad_FaceButton_Bottom"
PT = globals().setdefault("PT", {})
OUT = r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Saved/playtest_batch.json"
MINI_LEVELS = ("Lvl_RaceTest", "Lvl_RaceSwap", "Lvl_PipeCleaner", "Lvl_PipeCleaner_Next")


def _gp(o, k, d=None):
    return A._gp(o, k, d)


def _count(kind, key):
    d = PT.setdefault(kind, {})
    d[key] = d.get(key, 0) + 1


def _press(key=KEY_A):
    try:
        unreal.InputService.inject_key(key)
    except Exception:
        pass


def _act(name, pending, direct):
    """press A once for this pending state; if still pending 3 s later, call direct() and count a fallback"""
    now = time.time()
    st = PT.setdefault("act", {})
    s = st.get(name)
    if not pending:
        st.pop(name, None)
        return
    if s is None:
        st[name] = dict(t=now, pressed=False, fell=False)
        return
    if not s["pressed"] and now - s["t"] > 0.9:
        _press()
        s["pressed"], s["pt"] = True, now
        _count("inject", name.split("#")[0])
    elif s["pressed"] and not s["fell"] and now - s["pt"] > 3.0:
        try:
            direct()
        except Exception as e:
            A._ev(f"fallback {name} failed {e}")
        s["fell"] = True
        _count("fallback", name.split("#")[0])
        A._ev(f"fallback {name}")


def _board(w):
    AP = A.AP
    if AP.get("gm_w") != w.get_name() or AP.get("gm") is None:
        AP["gm"] = A._find(w, "BP_DoborokuGameMode_C")
        AP["gs"] = A._find(w, "BP_DoborokuGameState_C")
        AP["gm_w"] = w.get_name()
    gm, gs = AP["gm"], AP["gs"]
    if not gm or not gs:
        return
    unreal.GameplayStatics.set_global_time_dilation(w, AP["speed"])
    t = _gp(gm, "TitleScreenWidgetRef")
    if not AP.get("started") and t and t.is_in_viewport() and A._once("title", 1.5):
        t.call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")
        mi = 6 if AP["mode"] == "normal" else 7
        nm = "ModeNormal" if mi == 6 else "ModeSevenTurn"
        t.call_method(f"BndEvt__WBP_TitleScreen_Btn_{nm}_K2Node_ComponentBoundEvent_{mi}_OnButtonClickedEvent__DelegateSignature")
        _gp(gm, "PlayerSetupWidgetRef").call_method(
            "BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
        AP["started"] = True
        A._ev(f"game started mode={AP['mode']}")
        return
    if not AP.get("started"):
        return
    players = list(_gp(gs, "TurnOrderPlayers", []) or [])
    if players and not AP.get("configured"):
        for p in players:
            A._set(p, "IsCPUPlayer", "false" if _gp(p, "PlayerNumber", 0) <= AP["humans"] else "true")
        A._set(gs, "bDebugSkipMinigame", "false")
        AP["configured"] = True
        A._ev(f"configured humans={AP['humans']}")
    turns = AP.get("turns", 0)
    _act("explanation", bool(_gp(gm, "GameStartExplanationWidgetRef")) and bool(_gp(gs, "bGameStartExplanationActive", False)),
         lambda: gm.call_method("OnGameStartExplanationConfirmed"))
    cur = None
    try:
        cur = gs.call_method("GetCurrentPlayer")
    except Exception:
        pass
    disp = _gp(gs, "DisplayedTurnPlayer")
    can = False
    if A._is_human(cur):
        try:
            can = bool(gs.call_method("CanHumanRoll"))
        except Exception:
            pass
    if can:
        _force_minigame(gs, cur)
    _act(f"roll#{turns}", can, lambda: gs.call_method("RequestHumanRoll"))
    if can and PT.get("act", {}).get(f"roll#{turns}", {}).get("pressed") and _gp(gs, "bDiceStopPending", False):
        AP["turns"] = turns + 1
    human_disp = A._is_human(disp)
    _act(f"stop#{turns}", bool(_gp(gs, "bDiceStopPending", False)) and human_disp, lambda: gs.call_method("RequestStopDice"))
    _act(f"move#{turns}", bool(_gp(gs, "bMoveConfirmPending", False)) and human_disp, lambda: gs.call_method("RequestConfirmMove"))
    _act(f"tile#{turns}", bool(_gp(gs, "bTileExplanationPending", False)) and bool(A._in_vp("WBP_TileExplanation")) and human_disp,
         lambda: gm.call_method("OnTileExplanationConfirmed"))
    menu = None
    for m in unreal.ObjectIterator(unreal.DoborokuMasuMenu):
        try:
            if m.get_world() == w and m.is_visible() and m.get_parent() is not None:
                menu = m
        except Exception:
            pass
    _act(f"menu#{id(menu)}", menu is not None, lambda: menu.debug_auto_choose())
    q = _gp(gm, "QuizWidgetRef")
    serial = _gp(gs, "QuizSerial", 0)
    open_q = bool(AP["humans"] and q and q.is_in_viewport() and not _gp(gs, "bQuizResolved", True))
    if open_q and not PT.get("act", {}).get(f"quiz#{serial}", {}).get("moved"):
        for _ in range(random.randint(0, 3)):
            _press(random.choice(("Gamepad_DPad_Right", "Gamepad_DPad_Down", "Gamepad_DPad_Left", "Gamepad_DPad_Up")))
        PT.setdefault("act", {}).setdefault(f"quiz#{serial}", dict(t=time.time(), pressed=False, fell=False))["moved"] = True

    def _quiz_direct():
        L = random.choice("ABCD")
        q.call_method(f"BndEvt__WBP_Quiz_Btn_{L}_K2Node_ComponentBoundEvent_{'ABCD'.index(L)}_OnButtonClickedEvent__DelegateSignature")
    _act(f"quiz#{serial}", open_q, _quiz_direct)


def _force_minigame(gs, cur):
    """7-turn: guarantee one visit to each minigame. From round 4, if one is still missing, fix the dice of the player
    about to roll onto the next minigame cell (never in the last two rounds, to stay clear of the known final-round stall)"""
    AP = A.AP
    rnd = _gp(gs, "CurrentRound", 0) or 0
    seen = set(PT.get("minis", []))
    if len(seen) >= 2 or rnd < 4 or PT.get("forcing"):
        return
    if AP["mode"] == "seven" and rnd >= 6:
        return
    r = M.land_minigame()
    if r.startswith("player"):
        PT["forcing"] = True
        PT.setdefault("forced", []).append(f"round {rnd}: {r}")
        A._ev(f"forced minigame: {r}")


def _race(w):
    AP = A.AP
    gs = unreal.GameplayStatics.get_game_state(w)
    unreal.GameplayStatics.set_global_time_dilation(w, AP.get("mini_speed", 1.0))
    if not gs:
        return
    if _gp(gs, "IntroActive", False):
        _act("raceintro", True, lambda: gs.call_method("CloseIntro"))
    else:
        _act("raceintro", False, None)
    nh = _gp(gs, "NumHumanPlayers", 0) or 0
    human_pick = False
    if _gp(gs, "DraftActive", False):
        order = list(_gp(gs, "PickOrder", []) or [])
        ct = _gp(gs, "CurrentTurn", 0) or 0
        human_pick = ct < len(order) and order[ct] < nh
    key = f"draft#{_gp(gs, 'Round', 0)}#{_gp(gs, 'CurrentTurn', 0)}"
    if human_pick and not PT.get("act", {}).get(key):
        for _ in range(random.randint(0, 3)):
            _press("Gamepad_DPad_Right")
    _act(key, human_pick, lambda: None)
    for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if _gp(v, "SteerGain") is None or _gp(v, "bIsCPU") is not False:
            continue
        PT.setdefault("race_seen", {})[v.get_name()] = dict(inp=_gp(v, "bInputEnabled"), idx=_gp(v, "PlayerIndex"))
        if not _gp(v, "bInputEnabled", False):
            continue
        try:
            v.call_method("SetCPU", args=(True,))
            _count("cpu_driver", "race")
        except Exception as e:
            try:
                unreal.DoborokuDebugLibrary.set_property_by_name(v, "bIsCPU", "true")
                _count("cpu_driver", "race_prop")
            except Exception as e2:
                PT.setdefault("race_err", []).append(f"{e} / {e2}"[:200])
    _act("raceresult", bool(_gp(gs, "ResultActive", False)), lambda: None)


def _pipe(w):
    AP = A.AP
    gs = unreal.GameplayStatics.get_game_state(w)
    unreal.GameplayStatics.set_global_time_dilation(w, AP.get("mini_speed", 1.0))
    if not gs:
        return
    _act("pipeintro", bool(_gp(gs, "bIntroActive", False)), lambda: gs.call_method("CloseIntro"))
    if _gp(gs, "bGameActive", False):
        for r in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if r.get_class().get_name() == "BP_CleanerRobot_C" and _gp(r, "bIsCPU") is False:
                unreal.DoborokuDebugLibrary.set_property_by_name(r, "bIsCPU", "true")
                _count("cpu_driver", "pipe")
    _act("piperesult", bool(_gp(gs, "bResultsFinalized", False)), lambda: None)


A._board, A._race, A._pipe = _board, _race, _pipe


def _level_watch(dt):
    w = A._world()
    if not w:
        return
    n = w.get_name()
    for L in MINI_LEVELS:
        if n.endswith(L) and PT.get("last_level") != n:
            PT.setdefault("minis", []).append(L)
            PT["forcing"] = False
            try:
                M.clear_dice()
            except Exception:
                pass
    if n.endswith("Doboroku_Main") and PT.get("last_level", "").endswith(MINI_LEVELS) is False:
        pass
    PT["last_level"] = n


def _sound_watch(w):
    """board: footstep loop playing while the piece is not moving for more than 2 s -> record once per episode"""
    now = time.time()
    st = PT.setdefault("foot", {})
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_class().get_name() != "BP_PlayerPiece_C":
            continue
        c = _gp(a, "FootstepAudio")
        playing = bool(c) and c.is_playing()
        moving = bool(_gp(a, "bIsMoving", False))
        k = a.get_name()
        if playing and not moving:
            t0 = st.setdefault(k, now)
            if now - t0 > 2.0 and not PT.get("foot_rep", {}).get(k):
                PT.setdefault("foot_rep", {})[k] = True
                PT.setdefault("stuck_sounds", []).append(
                    f"{round(now - A.AP.get('t0', now))}s {k} footsteps playing, not moving, owner P{_gp(_gp(a, 'OwningPlayer'), 'PlayerNumber')}")
        else:
            st.pop(k, None)
            if not playing:
                PT.setdefault("foot_rep", {}).pop(k, None)


def _log_tail(n=40):
    try:
        with open(A.LOG_FILE, "rb") as f:
            f.seek(max(0, A._log_size() - 40000))
            lines = f.read().decode("utf-8", "replace").splitlines()
        return [l[:240] for l in lines if "LogPython" not in l][-n:]
    except Exception as e:
        return [str(e)]


def _result_panels():
    """visible texts of every result panel, including the C++ extras widget inside it"""
    panels = [x for x in unreal.ObjectIterator(unreal.UserWidget)
              if x.get_class().get_name().startswith("WBP_PlayerResultPanel") and x.get_world() == A._world()]
    out = {id(p): [] for p in panels}
    for t in unreal.ObjectIterator(unreal.TextBlock):
        try:
            o = t.get_typed_outer(unreal.UserWidget)
            hops = 0
            while o is not None and id(o) not in out and hops < 4:
                o = o.get_outer().get_typed_outer(unreal.UserWidget) if o.get_outer() else None
                hops += 1
            if o is not None and id(o) in out and t.is_visible() and str(t.get_text()).strip():
                out[id(o)].append(f"{t.get_name()}={t.get_text()}")
        except Exception:
            pass
    return [out[id(p)] for p in panels]


def _shot(name):
    w = A._world()
    if w:
        unreal.SystemLibrary.execute_console_command(w, "Shot showui")
        PT["shot_name"] = name


B = globals().setdefault("B", {"queue": [], "results": [], "phase": None})


def _batch_tick(dt):
    if B["phase"] is None:
        return
    now = time.time()
    if now - B.get("tick", 0) < 1.0:
        return
    B["tick"] = now
    try:
        import vibeue
        _level_watch(dt)
        w = A._world()
        AP = A.AP
        if B["phase"] == "running":
            if w and w.get_name().endswith("Doboroku_Main"):
                try:
                    _sound_watch(w)
                except Exception as e:
                    PT["sw_err"] = str(e)[:200]
            if AP.get("finished") and now - AP["finished"] > 5.0 and not PT.get("shot"):
                PT["shot"] = True
                _shot("playtest_%d_result" % (len(B["results"]) + 1))
            done = AP.get("finished") and now - AP["finished"] > 8.0
            if done or now > AP.get("t0", now) + 40 * 60 or AP.get("stalls"):
                res = dict(cfg=B["cfg"], finished=bool(AP.get("finished")), secs=round(now - AP.get("t0", now)),
                           stalls=AP.get("stalls", []), errors=A.errors(), inject=PT.get("inject", {}),
                           fallback=PT.get("fallback", {}), cpu_driver=PT.get("cpu_driver", {}), minis=PT.get("minis", []),
                           race_err=PT.get("race_err", [])[:5], stuck_sounds=PT.get("stuck_sounds", []), sw_err=PT.get("sw_err"),
                           forced=PT.get("forced", []), panels=_result_panels(), events=AP.get("events", [])[-15:])
                try:
                    res["mini"] = M.report()
                except Exception as e:
                    res["mini"] = str(e)
                if AP.get("stalls"):
                    res["log_tail"] = _log_tail()
                    res["flags"] = A._flags()
                B["results"].append(res)
                AP["armed"] = False
                M.disarm()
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
                PT.clear()
                A.run(**B["cfg"])
                M.arm()
                B["phase"], B["t"] = "running", now
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(dict(phase=B["phase"], cfg=B["cfg"], left=len(B["queue"]), done=len(B["results"]), results=B["results"],
                           now=A.status(5), minis=PT.get("minis"), inject=PT.get("inject"), fallback=PT.get("fallback")),
                      f, ensure_ascii=False, default=str, indent=1)
    except Exception as e:
        B.setdefault("err", []).append(str(e)[:200])


def batch(configs, speed=5.0, mini_speed=2.0):
    import vibeue
    B["queue"] = [dict(c, speed=c.get("speed", speed), mini_speed=c.get("mini_speed", mini_speed)) for c in configs]
    B["results"], B["cfg"] = [], None
    A.BATCH["phase"] = None
    if A._world() is not None:
        A.AP["armed"] = False
        vibeue.exec_tool("EditorToolset.EditorAppToolset", "StopPIE")
        B["phase"], B["t"] = "stopping", time.time()
    else:
        B["phase"] = "next"


def stop():
    B["phase"] = None
    A.AP["armed"] = False


try:
    unreal.unregister_slate_post_tick_callback(_PT_HANDLE)   # noqa: F821
except Exception:
    pass
_PT_HANDLE = unreal.register_slate_post_tick_callback(_batch_tick)
