"""Board: 2nd..4th controllers must roll / stop / confirm on their own turn (2026-09-27 fix in UDoborokuDiceTurnWidget).
PIE: start_game() -> (2 s) -> setup() -> press(user) / state() between separate calls (key input is handled next frame).
press(u) sends the pad A button as Slate user u (0 = 1P's pad, 1 = 2P's pad ...) through the real Slate input path."""
import unreal
import pie_helpers as H

D = unreal.DoborokuDebugLibrary


def setup(all_human=True, dice=1):
    for p in H.players():
        if all_human:
            D.set_property_by_name(p, "IsCPUPlayer", "false")
    D.set_property_by_name(H.gs(), "DebugFixedDice", str(dice))
    H.confirm_explanation()


def press(user, key="Gamepad_FaceButton_Bottom"):
    return D.simulate_user_key(user, key)


def state():
    gs = H.gs()
    d = gs.get_editor_property("DisplayedTurnPlayer")
    pos = {p.get_editor_property("PlayerNumber"): p.get_editor_property("BoardPosition") for p in H.players()}
    return dict(turn=d.get_editor_property("PlayerNumber") if d else None,
                rolling=gs.get_editor_property("bDiceStopPending"),
                move_confirm=gs.get_editor_property("bMoveConfirmPending"),
                tile=gs.get_editor_property("bTileExplanationPending"),
                blocked=gs.call_method("IsTurnInputBlocked"), can_roll=gs.call_method("CanHumanRoll"), pos=pos)
