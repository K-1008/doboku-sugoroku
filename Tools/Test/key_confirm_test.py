"""Play the board as 1P with ONLY the keyboard: Enter and Space by turns, one press every GAP s (2026-12-23).
Logs what each press changed, so a dead key or a double confirm shows.  PIE title:  K.start()  ->  K.st()  ->  K.stop()"""
import time
import unreal
import pie_helpers as H
import menu_test as M

D = unreal.DoborokuDebugLibrary
S = {"h": None}


def start(gap=1.6, secs=60, speed=1.0, keys=("Enter", "SpaceBar"), dice=0):
    S.update(n=0, t=time.time() + 5, gap=gap, end=time.time() + secs + 12, speed=speed, keys=keys, k=0, log=[], pend=None, seen=[], done=False, dice=dice)
    if S["h"] is None:
        S["h"] = unreal.register_slate_post_tick_callback(_tick)


def _phase():
    w = H.world()
    g = H.gs()
    vis = [x.get_class().get_name() for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.UserWidget, True) if x.is_visible()]
    for c, n in (("WBP_GameStartExplanation_C", "explain"), ("WBP_Quiz_C", "quiz"), ("WBP_PostGoalQuiz2_C", "postquiz"), ("WBP_ConstructionChoice_C", "build"), ("WBP_DisasterPreventionChoice_C", "prevent"), ("WBP_TileExplanation_C", "tile")):
        if c in vis:
            return n
    s = lambda k: g.get_editor_property(k)
    d = s("DisplayedTurnPlayer")
    who = d.get_editor_property("PlayerNumber") if d else 0
    if who != 1:
        return "cpu"
    if s("bDiceStopPending"):
        return "stop"
    if s("bMoveConfirmPending"):
        return "move"
    return "roll" if g.call_method("CanHumanRoll") else "wait"


def _tick(dt):
    if S.get("done"):
        return
    now = time.time()
    w = H.world()
    if not w or now < S["t"]:
        return
    try:
        if S["n"] == 0:
            H.start_game(); S["n"] = 1; S["t"] = now + 4; return
        if S["n"] == 1:
            M_ = H.players()
            for p in M_:
                D.set_property_by_name(p, "IsCPUPlayer", "false" if p.get_editor_property("PlayerNumber") == 1 else "true")
            if S["dice"]:
                M.dice(S["dice"])
            S["n"] = 2; S["press"] = now + 1
        ph = _phase()
        if not S["seen"] or S["seen"][-1] != ph:
            S["seen"].append(ph)
            if S["pend"]:
                S["pend"][2].append((round(now - S["pend"][3], 2), ph))
        unreal.GameplayStatics.set_global_time_dilation(w, S["speed"] if ph != "cpu" else 4.0)
        if now >= S["press"] and ph not in ("cpu", "wait"):
            if S["pend"]:
                S["log"].append(tuple(S["pend"][:3]) + (S["pend"][4], M.p1().get_editor_property("CurrentQuizAnswerIndex")))
            key = S["keys"][S["k"] % len(S["keys"])]; S["k"] += 1
            if ph in ("quiz", "postquiz"):      # nothing is pre-selected: an arrow first, then the decide key
                S["q"] = S.get("q", 0) + 1
                if S["q"] % 2:
                    key = "Down"
            S["pend"] = [key, ph, [], now, M.p1().get_editor_property("CurrentQuizAnswerIndex")]
            D.simulate_user_key(0, key)
            S["press"] = now + S["gap"]
        if now > S["end"]:
            S["done"] = True
    except Exception as e:  # noqa
        S["log"].append(repr(e)[:300]); S["done"] = True


def st():
    return S.get("done"), S.get("log")


def stop():
    if S["h"]:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
