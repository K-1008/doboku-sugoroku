"""PIE test helpers (drive the real title -> mode -> player setup widgets, then poke game state).

    import pie_helpers as H
    H.start_game()                       # call 1 (after StartPIE)
    H.confirm_explanation()              # call 2, >= 2 s later (the explanation opens after a Delay)
    H.gs().call_method(...)              # then anything else, in separate calls
"""
import unreal


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def actor(cls_name):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if a.get_class().get_name() == cls_name:
            return a
    return None


def gm():
    return actor("BP_DoborokuGameMode_C")


def gs():
    return actor("BP_DoborokuGameState_C")


def by_label(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if a.get_actor_label() == label:
            return a
    return None


def start_game():
    g = gm()
    t = g.get_editor_property("TitleScreenWidgetRef")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_Start_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature")
    t.call_method("BndEvt__WBP_TitleScreen_Btn_ModeNormal_K2Node_ComponentBoundEvent_6_OnButtonClickedEvent__DelegateSignature")
    g.get_editor_property("PlayerSetupWidgetRef").call_method(
        "BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
    return "started"


def confirm_explanation():
    gm().call_method("OnGameStartExplanationConfirmed")
    return "confirmed"


def players():
    return list(gs().get_editor_property("ActiveTurnOrder"))


def arm_shots(times, trigger_label="Landslide_Debris"):
    """HighResShot at these delays (s) after the actor `trigger_label` becomes visible (shows run faster than an
    MCP round trip, so capture_image cannot hit a moment). Files: Saved/Screenshots/WindowsEditor/."""
    import builtins
    import time
    w = world()
    a = by_label(trigger_label)
    st = {"t": None, "left": sorted(times)}

    def tick(dt):
        try:
            if st["t"] is None:
                if a and not a.get_editor_property("hidden"):
                    st["t"] = time.time()
                return
            while st["left"] and time.time() - st["t"] >= st["left"][0]:
                st["left"].pop(0)
                unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
        except Exception:
            pass
    try:
        unreal.unregister_slate_post_tick_callback(builtins.SHOT_H)
    except Exception:
        pass
    builtins.SHOT_H = unreal.register_slate_post_tick_callback(tick)
    return "armed"


def trigger_landslide(quake):
    g = gs()
    if quake:
        unreal.DoborokuDebugLibrary.set_property_by_name(g, "LastDisasterType", "NewEnumerator1")
    g.call_method("ProcessDisasterCandidate", args=(3, False, 0, 3, 1 if quake else 0))
    return "triggered"


def shots_now(times):
    """HighResShot at these delays (s) from now."""
    import builtins
    import time
    w = world()
    st = {"t": time.time(), "left": sorted(times)}

    def tick(dt):
        while st["left"] and time.time() - st["t"] >= st["left"][0]:
            st["left"].pop(0)
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
    try:
        unreal.unregister_slate_post_tick_callback(builtins.SHOT_H)
    except Exception:
        pass
    builtins.SHOT_H = unreal.register_slate_post_tick_callback(tick)
    return "armed"


def rich_player():
    p = players()[0]
    p.set_editor_property("Coins", 60)
    return p


def view_from(loc, rot):
    """point the player's view at loc/rot, borrowing an idle show camera (the ADoborokuBuiltSwitch ones only move
    during their own show); HighResShot then captures it without the HUD"""
    w = world()
    cams = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)
            if a.get_class().get_name() == "CameraActor"]
    cam = cams[-1]
    cam.set_actor_location_and_rotation(loc, rot, False, False)
    cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
    unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(cam, 0.0)
    return cam


def shot_now():
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1")


def look(x, y, h=3500.0, yaw=90.0, pitch=-55.0):
    """view the point (x, y) from height h, looking along yaw (2026-09-25)"""
    import math
    r = math.radians(yaw)
    back = h / math.tan(math.radians(-pitch))
    return view_from(unreal.Vector(x - math.cos(r) * back, y - math.sin(r) * back, h), unreal.Rotator(pitch=pitch, yaw=yaw, roll=0))
