"""Post-goal quiz: each pad answers for its own seat (2026-09-29 report: 2P's answer only took 1P's pad).

PIE after pie_helpers.start_game() + >= 2 s:
    import postgoal_pad_test as T
    T.setup()          # 1P and 2P human, 3P/4P CPU, 2P staged as goaled
    T.start_quiz()     # StartNextRound(False) + RunPostGoalQuizPhase
    T.state()          # participants / answers / widget alive
    T.press(user, key) # D.simulate_user_key
"""
import unreal
import pie_helpers as H

D = unreal.DoborokuDebugLibrary


def seat(n):
    return [p for p in H.gs().get_editor_property("TurnOrderPlayers") if p.get_editor_property("PlayerNumber") == n][0]


def setup():
    for p in H.players():
        n = p.get_editor_property("PlayerNumber")
        D.set_property_by_name(p, "IsCPUPlayer", "false" if n in (1, 2) else "true")
    H.confirm_explanation()
    p2 = seat(2)
    D.set_property_by_name(p2, "BoardPosition", "28")
    D.set_property_by_name(p2, "HasGoaled", "true")
    D.set_property_by_name(p2, "GoalOrder", "1")
    return "ok"


def start_quiz():
    gs = H.gs()
    gs.call_method("StartNextRound", args=(False,))
    gs.call_method("RunPostGoalQuizPhase")
    return state()


def state():
    gs = H.gs()
    parts = [p.get_editor_property("PlayerNumber") for p in gs.get_editor_property("PostGoalQuizParticipants")]
    ans = {n: seat(n).get_editor_property("CurrentQuizAnswerIndex") for n in (1, 2, 3, 4)}
    alive = [w.get_class().get_name() for w in unreal.ObjectIterator(unreal.DoborokuQuizTurnWidget)
             if "PIE" in w.get_path_name() or "UEDPIE" in w.get_path_name() or "GameInstance" in w.get_path_name()]
    return dict(pending=gs.get_editor_property("bPostGoalQuizPending"), queued=gs.get_editor_property("bPostGoalQuizQueued"),
                resolved=gs.get_editor_property("bPostGoalQuizResolved"), parts=parts, answers=ans, widgets=alive)


def press(user, key):
    return D.simulate_user_key(user, key)
