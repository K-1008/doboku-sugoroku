"""PIE check for the quiz correct / wrong sounds (2026-09-26).

Start PIE and a game (pie_helpers.start_game(); do NOT confirm the start explanation, so no turn runs), then:
    import quiz_se_test as T
    T.regular({1: "correct"})                     # 1P right, others wrong
    T.regular({2: "correct"}, cpu=[2])             # only a CPU right
    T.regular({})                                  # everyone wrong
    T.regular(None)                                # nobody answers -> timeout
    T.post_goal({1: "correct"}); T.post_goal({})   # post-goal quiz
    T.report()
A per-frame callback records when the answer is revealed (bQuizResolved / bPostGoalQuizResolved turning true)
and the value of QuizSEAnyCorrect at that frame (it selects SE_Quiz_Correct / SE_Quiz_Wrong in the same exec chain).
"""
import time
import unreal

D = unreal.DoborokuDebugLibrary
T = globals().get("T", {"h": None, "log": []})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gs():
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(_w(), unreal.Actor)
                if a.get_class().get_name() == "BP_DoborokuGameState_C")


def _players(gs):
    return list(gs.get_editor_property("TurnOrderPlayers"))


def _tick(dt):
    try:
        gs = _gs()
        for flag in ("bQuizResolved", "bPostGoalQuizResolved"):
            v = gs.get_editor_property(flag)
            key = "prev_" + flag
            if T.get(key) is False and v is True:
                T["log"].append("%.2f %s -> True, QuizSEAnyCorrect=%s => %s" % (
                    time.time() - T["t0"], flag, gs.get_editor_property("QuizSEAnyCorrect"),
                    "SE_Quiz_Correct" if gs.get_editor_property("QuizSEAnyCorrect") else "SE_Quiz_Wrong"))
            T[key] = v
    except Exception:
        pass


def arm():
    if T.get("h"):
        unreal.unregister_slate_post_tick_callback(T["h"])
    T.update({"t0": time.time(), "log": [], "prev_bQuizResolved": None, "prev_bPostGoalQuizResolved": None})
    T["h"] = unreal.register_slate_post_tick_callback(_tick)


def _set_cpu(gs, cpu):
    for p in _players(gs):
        D.set_property_by_name(p, "IsCPUPlayer", "true" if p.get_editor_property("PlayerNumber") in cpu else "false")


def regular(answers, cpu=()):
    """answers: {player_number: 'correct'|'wrong'} for the players that answer (others answer wrong);
    None = nobody answers (the 20 s timeout resolves it)."""
    gs = _gs()
    _set_cpu(gs, cpu)
    gs.call_method("StartRegularQuiz")
    ci = gs.get_editor_property("CurrentQuizCorrectIndex")
    parts = list(gs.get_editor_property("QuizParticipants"))
    T["log"].append("%.2f regular start correct=%d participants=%s answers=%s cpu=%s" % (
        time.time() - T["t0"], ci, [p.get_editor_property("PlayerNumber") for p in parts], answers, list(cpu)))
    if answers is None:
        gs.call_method("BeginQuizAnswering")   # starts the timeout watcher (CPU answers only for CPU participants)
        return
    for p in parts:
        n = p.get_editor_property("PlayerNumber")
        idx = ci if answers.get(n) == "correct" else (ci + 1) % 4
        acc = gs.call_method("SubmitQuizAnswer", (p, idx))
    T["log"].append("%.2f all answered, bQuizResolved right after the last answer = %s" % (
        time.time() - T["t0"], gs.get_editor_property("bQuizResolved")))


def post_goal(answers, goaled=(1, 2)):
    gs = _gs()
    _set_cpu(gs, ())
    for p in _players(gs):
        n = p.get_editor_property("PlayerNumber")
        if n in goaled:
            D.set_property_by_name(p, "BoardPosition", "28")
            D.set_property_by_name(p, "HasGoaled", "true")
            D.set_property_by_name(p, "GoalOrder", str(list(goaled).index(n) + 1))
    gs.call_method("StartPostGoalQuiz")
    ci = gs.get_editor_property("PostGoalQuizCorrectIndex")
    parts = list(gs.get_editor_property("PostGoalQuizParticipants"))
    T["log"].append("%.2f post-goal start correct=%d participants=%s answers=%s" % (
        time.time() - T["t0"], ci, [p.get_editor_property("PlayerNumber") for p in parts], answers))
    for p in parts:
        n = p.get_editor_property("PlayerNumber")
        idx = ci if answers.get(n) == "correct" else (ci + 1) % 4
        gs.call_method("SubmitPostGoalQuizAnswer", (p, idx))
    T["log"].append("%.2f all answered, bPostGoalQuizResolved right after the last answer = %s" % (
        time.time() - T["t0"], gs.get_editor_property("bPostGoalQuizResolved")))


def report():
    return T["log"]
