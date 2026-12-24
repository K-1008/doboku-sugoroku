"""1P on the keyboard, controllers from 2P on (UDoborokuPadSeat, 2026-12-23). PIE, pads simulated as input devices.

    import pad_seat_test as T
    H.start_game(); (2 s) T.setup(humans=2, on=True)
    T.kb("SpaceBar") / T.pad(1) = the 1st controller's A / T.pad(2) = the 2nd's / T.state()
"pad n" is the n-th controller; without the setting it is nP, with it (n+1)P."""
import unreal
import pie_helpers as H

D = unreal.DoborokuDebugLibrary
A = "Gamepad_FaceButton_Bottom"


def shift(on):
    unreal.SystemLibrary.execute_console_command(H.world(), "doboroku.P1Keyboard %d" % (1 if on else 0))


def setup(humans=2, on=True, dice=1):
    unreal.WidgetLibrary.set_focus_to_game_viewport()
    shift(on)
    for n in range(4):
        D.simulate_user_key(n, "Gamepad_Special_Left_X")   # makes the n-th pad known to the engine; no game action
    for p in H.players():
        D.set_property_by_name(p, "IsCPUPlayer", "false" if p.get_editor_property("PlayerNumber") <= humans else "true")
    D.set_property_by_name(H.gs(), "DebugFixedDice", str(dice))
    H.confirm_explanation()


def kb(key="SpaceBar"):
    return D.simulate_user_key(0, key)


def pad(n, key=A):
    return D.simulate_user_key(n - 1, key)


def hold(n, key, down):
    """n = 0: keyboard, 1.. = pad"""
    return D.simulate_user_key_state(max(n - 1, 0), key, down)


def state():
    gs = H.gs()
    d = gs.get_editor_property("DisplayedTurnPlayer")
    return dict(turn=d.get_editor_property("PlayerNumber") if d else None,
                rolling=gs.get_editor_property("bDiceStopPending"), move=gs.get_editor_property("bMoveConfirmPending"),
                tile=gs.get_editor_property("bTileExplanationPending"), quiz=gs.get_editor_property("bQuizWidgetVisible"),
                blocked=gs.call_method("IsTurnInputBlocked"), can_roll=gs.call_method("CanHumanRoll"),
                pos={p.get_editor_property("PlayerNumber"): p.get_editor_property("BoardPosition") for p in H.players()})
