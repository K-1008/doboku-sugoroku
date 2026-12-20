"""Measure the CPU quiz correct rate per CPU strength (2026-09-27).

PIE, game started with the strength to test and still on the game start explanation (no turns run):
    import quiz_rate_test as Q
    Q.start(n=40)        # all 4 seats become CPU, 40 regular quizzes are run back to back by a tick callback
    Q.status()           # progress + measured rate; call again later (separate MCP calls)
    Q.stop()
Each quiz: StartRegularQuiz -> BeginQuizAnswering -> wait until every seat has answered -> compare
CurrentQuizAnswerIndex with GameState.CurrentQuizCorrectIndex -> CloseRegularQuiz. Time dilation speeds up the
CPU answer delays (restored by stop()).
"""
import unreal
import pie_helpers as H

D = unreal.DoborokuDebugLibrary
S = {}


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _tick(dt):
    if not S.get("run"):
        return
    try:
        gs = H.gs()
        ps = H.players()
        if S["phase"] == "idle":
            if S["done"] >= S["n"]:
                stop()
                return
            gs.call_method("StartRegularQuiz")
            gs.call_method("BeginQuizAnswering")
            S["phase"], S["t"] = "wait", 0.0
        elif S["phase"] == "wait":
            S["t"] += dt
            ans = [p.get_editor_property("CurrentQuizAnswerIndex") for p in ps]
            if all(a >= 0 for a in ans) or S["t"] > 20.0:
                c = gs.get_editor_property("CurrentQuizCorrectIndex")
                S.setdefault("hist", []).append((c, ans, gs.get_editor_property("QuizAnswerCounter"), round(S["t"], 2)))
                for a in ans:
                    if a >= 0:
                        S["answers"] += 1
                        S["correct"] += 1 if a == c else 0
                    else:
                        S["timeouts"] += 1
                S["done"] += 1
                S["phase"] = "close"
                S["t"] = 0.0
        elif S["phase"] == "close":
            S["t"] += dt
            if S["t"] > 0.3:   # let ResolveQuizResults run, then close like the widget does
                try:
                    gs.call_method("CloseRegularQuiz")
                except Exception:
                    pass
                S["phase"] = "idle"
    except Exception as e:
        S["error"] = str(e)
        stop()


def new_game(strength):
    """Title -> normal mode -> player setup with CPU strength 0 (やさしい) / 1 (ふつう) / 2 (つよい) -> start."""
    t = H.gm().get_editor_property("TitleScreenWidgetRef")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_ModeNormal_K2Node_ComponentBoundEvent_6_OnButtonClickedEvent__DelegateSignature")
    s = H.gm().get_editor_property("PlayerSetupWidgetRef")
    btn = ["Btn_CPUEasy2", "Btn_CPUNormal2", "Btn_CPUHard2"][strength]
    s.call_method(f"BndEvt__WBP_PlayerSetup_{btn}_K2Node_ComponentBoundEvent_{9 + strength}_OnButtonClickedEvent__DelegateSignature")
    label = str(s.get_editor_property("TXT_CPUValue").get_text())
    s.call_method("BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
    return label


def start(n=40, dilation=8.0):
    for p in H.players():
        D.set_property_by_name(p, "IsCPUPlayer", "true")
    gs = H.gs()
    S.clear()
    S.update(run=True, phase="idle", n=n, done=0, answers=0, correct=0, timeouts=0, t=0.0,
             level=gs.get_editor_property("CPUStrengthLevel"), rate=gs.get_editor_property("CPUQuizCorrectRate"))
    unreal.GameplayStatics.set_global_time_dilation(_world(), dilation)
    S["handle"] = unreal.register_slate_post_tick_callback(_tick)
    return status()


def stop():
    S["run"] = False
    h = S.pop("handle", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)
    try:
        unreal.GameplayStatics.set_global_time_dilation(_world(), 1.0)
    except Exception:
        pass


def status():
    a = S.get("answers", 0)
    return dict(level=S.get("level"), rate_setting=S.get("rate"), quizzes=S.get("done"), answers=a,
                correct=S.get("correct"), measured=round(S.get("correct", 0) / a, 3) if a else None,
                timeouts=S.get("timeouts"), running=S.get("run"), error=S.get("error"))
