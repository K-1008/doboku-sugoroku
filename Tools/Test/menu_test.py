"""Drive 1P (human, pad 1) through a turn to a construction / disaster-prevention menu (2026-09-27).

PIE after H.start_game() + >= 2 s:
    import menu_test as M
    M.setup(coins=30)       # 1P human, 2P-4P CPU, 1P coins, explanation confirmed
    M.dice(5)               # fixed dice for everybody
    M.step()                # call repeatedly (separate MCP calls): presses 1P's A when 1P has something to confirm
    M.menu()                # the open build / disaster menu widget (or None)
    M.last_decisions(3)     # the newest imitation log lines
"""
import glob
import json
import os
import unreal
import pie_helpers as H

D = unreal.DoborokuDebugLibrary
LOGS = os.path.join(unreal.Paths.project_saved_dir(), "ImitationLearning", "Logs")


def setup(coins=30):
    for p in H.players():
        n = p.get_editor_property("PlayerNumber")
        D.set_property_by_name(p, "IsCPUPlayer", "false" if n == 1 else "true")
        if n == 1:
            D.set_property_by_name(p, "Coins", str(coins))
    H.confirm_explanation()
    return "ok"


def dice(v):
    D.set_property_by_name(H.gs(), "DebugFixedDice", str(v))


def p1():
    return [p for p in H.players() if p.get_editor_property("PlayerNumber") == 1][0]


def state():
    gs = H.gs()
    d = gs.get_editor_property("DisplayedTurnPlayer")
    return dict(turn=d.get_editor_property("PlayerNumber") if d else None,
                pos1=p1().get_editor_property("BoardPosition"), coins1=p1().get_editor_property("Coins"),
                rolling=gs.get_editor_property("bDiceStopPending"), move=gs.get_editor_property("bMoveConfirmPending"),
                tile=gs.get_editor_property("bTileExplanationPending"),
                build=gs.get_editor_property("bConstructionChoicePending"),
                prev=gs.get_editor_property("bPreventionChoicePending"),
                blocked=gs.call_method("IsTurnInputBlocked"), can_roll=gs.call_method("CanHumanRoll"),
                menu=type(menu()).__name__ if menu() else None)


def menu():
    # the menu sits inside WBP_ConstructionChoice / WBP_DisasterPreventionChoice: alive = its owner is in the viewport
    for cls in (unreal.DoborokuBuildMenu, unreal.DoborokuDisasterMenu):
        for w in unreal.ObjectIterator(cls):
            try:
                o = w.get_outer()
                while o and not isinstance(o, unreal.UserWidget):
                    o = o.get_outer()
                owner = o
                if owner and owner.is_in_viewport() and "PIE" in owner.get_world().get_name():
                    return w
            except Exception:
                pass
    return None


def press(key="Gamepad_FaceButton_Bottom", user=0):
    return D.simulate_user_key(user, key)


def step():
    """Press 1P's A if 1P can act (roll / stop / confirm move / tile explanation). Menus are left alone."""
    s = state()
    if s["menu"]:
        return dict(s, action="menu open")
    if s["turn"] == 1 and (s["can_roll"] or s["rolling"] or s["move"] or s["tile"]):
        press()
        return dict(s, action="pressed A")
    return dict(s, action="waiting")


def last_decisions(n=3):
    files = sorted(glob.glob(os.path.join(LOGS, "*.jsonl")), key=os.path.getmtime)
    if not files:
        return []
    lines = [json.loads(l) for l in open(files[-1], encoding="utf-8") if l.strip()]
    out = []
    for j in [l for l in lines if l.get("type") == "decision"][-n:]:
        out.append({k: j.get(k) for k in ("decision_type", "decision_index", "player_id", "legal_actions", "chosen_action",
                                          "applied", "coins", "coins_after", "demo_source")})
    return dict(file=os.path.basename(files[-1]), decisions=out)


_A = {}


def _auto_tick(dt):
    if not _A.get("run"):
        return
    try:
        _A["cool"] -= dt
        if menu():
            _A["run"] = False
            unreal.unregister_slate_post_tick_callback(_A.pop("h"))
            _A["result"] = "menu open"
            return
        if _A["cool"] > 0:
            return
        s = state()
        if s["turn"] == 1 and s["can_roll"] and _A.get("dice"):
            dice(_A.pop("dice"))
        if s["turn"] == 1 and (s["can_roll"] or s["rolling"] or s["move"] or s["tile"]):
            press()
            _A["cool"] = 1.0
        elif H.gs().get_editor_property("bQuizWidgetVisible") and p1().get_editor_property("CurrentQuizAnswerIndex") < 0:
            press()   # answer the quiz as 1P so it does not wait 20 s for the human
            _A["cool"] = 1.0
    except Exception as e:
        _A["result"] = "error " + str(e)
        _A["run"] = False


def auto_until_menu(dice_on_turn=0):
    """Presses 1P's A whenever 1P can act, until a build / disaster menu opens (tick callback). dice_on_turn: fixes
    the dice to this value right before 1P rolls (the CPUs keep the current value until then)."""
    stop_auto()
    _A.update(run=True, cool=0.0, result=None, dice=dice_on_turn)
    _A["h"] = unreal.register_slate_post_tick_callback(_auto_tick)
    return "running"


def stop_auto():
    _A["run"] = False
    h = _A.pop("h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)


def auto_result():
    return _A.get("result"), state()
