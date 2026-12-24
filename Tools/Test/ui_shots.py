"""Collect one picture of every screen while the auto player runs a game (2026-12-23).

    import ui_shots as U
    U.start(1600, 900, "a16x9", mode="seven", humans=1, speed=2.0)   # floating PIE window of that client size
    U.status()      # which screens were caught
    U.stop()        # stops PIE and moves the pictures to Saved/UIShots/<tag>/<screen>.png
A screen = the set of top level widgets of the viewport (HUD widgets left out). Each is shot 'delay' seconds after it
appears, at most 'per' times. Uses "Shot showui" (the picture contains the UMG).
"""
import glob
import os
import shutil
import time

import unreal

import autoplay as A

SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = SAVED + "Screenshots/WindowsEditor/"
S = globals().get("S", {})
SKIP = ("WBP_PlayerHUD", "WBP_DebugHUD", "WBP_DebugSettings", "DoborokuPauseHint", "WBP_FirstPersonToggle")


def _set_size(w, h):
    o = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    for k, v in (("NewWindowWidth", w), ("NewWindowHeight", h)):
        unreal.DoborokuDebugLibrary.set_property_by_name(o, k, str(v))


def _screens():
    out = []
    for x in unreal.ObjectIterator(unreal.UserWidget):
        try:
            if not x.is_in_viewport() or not x.is_visible():
                continue
            n = x.get_class().get_name().replace("_C", "")
            if not any(n.startswith(k) for k in SKIP):
                out.append(n)
        except Exception:
            pass
    return sorted(set(out))


def _tick(dt):
    if not S.get("on"):
        return
    now = time.time()
    if now - S.get("last", 0) < 0.15:
        return
    S["last"] = now
    w = A._world()
    if not w:
        return
    if S.get("pending"):
        name, before, t = S["pending"]
        files = [f for f in glob.glob(SHOTS + "*.png") if f not in before]
        if files and now - t > 0.3:
            S["got"].append((name, max(files, key=os.path.getmtime)))
            S["pending"] = None
        elif now - t > 4:
            S["pending"] = None
        return
    if S["menu"] < 4:   # title -> mode page -> player setup, one picture each, then the auto player starts the game
        if now < S["menu_t"]:
            return
        gm = A._find(w, "BP_DoborokuGameMode_C")
        t = A._gp(gm, "TitleScreenWidgetRef") if gm else None
        ev = "BndEvt__WBP_TitleScreen_Btn_%s_K2Node_ComponentBoundEvent_%d_OnButtonClickedEvent__DelegateSignature"
        if S["menu"] == 3:
            A.arm(*S["game"])
            A.AP["log0"] = A._log_size()
            _gp = A._gp(gm, "PlayerSetupWidgetRef")
            _gp.call_method("BndEvt__WBP_PlayerSetup_Btn_ConfirmStart_K2Node_ComponentBoundEvent_12_OnButtonClickedEvent__DelegateSignature")
            A.AP["started"] = True
            S["menu"] = 4
            return
        name = ("title", "mode", "setup")[S["menu"]]
        if S.get("menu_shot") != name:
            S["menu_shot"] = name
            S["pending"] = ("menu_" + name, set(glob.glob(SHOTS + "*.png")), now)
            unreal.SystemLibrary.execute_console_command(w, "Shot showui")
            return
        if S["menu"] == 0:
            t.call_method(ev % ("Start", 0))
        elif S["menu"] == 1:
            t.call_method(ev % (("ModeNormal", 6) if S["game"][0] == "normal" else ("ModeSevenTurn", 7)))
        S["menu"] += 1
        S["menu_t"] = now + 1.6
        return
    for n in _screens() + [w.get_name() + "_plain"]:
        if n not in S["seen"]:
            S["seen"][n] = [now, 0]
        t, c = S["seen"][n]
        if c >= S["per"] or now - t < S["delay"] + c * 1.2:
            continue
        S["seen"][n][1] += 1
        S["pending"] = ("%s_%d" % (n, c), set(glob.glob(SHOTS + "*.png")), now)
        unreal.SystemLibrary.execute_console_command(w, "Shot showui")
        return


def start(w=1600, h=900, tag="shots", mode="seven", humans=1, speed=2.0, skip_minigame=True, per=2, delay=1.0):
    import vibeue
    ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if ed.get_name() != "Doboroku_Main":
        unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Doboroku_Main")
    _set_size(w, h)
    unreal.PerformanceService.set_background_throttling(False)
    vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})
    A.disarm()
    S.clear()
    S.update(on=True, tag=tag, seen={}, got=[], pending=None, per=per, delay=delay, menu=0, menu_t=time.time() + 5,
             game=(mode, humans, skip_minigame, speed, 2.0))


def status():
    return dict(got=[g[0] for g in S.get("got", [])], ap=A.status(5))


def stop():
    import vibeue
    S["on"] = False
    A.disarm()
    vibeue.exec_tool("EditorToolset.EditorAppToolset", "StopPIE")
    d = SAVED + "UIShots/" + S.get("tag", "shots") + "/"
    os.makedirs(d, exist_ok=True)
    for n, f in S.get("got", []):
        if os.path.exists(f):
            shutil.move(f, d + n + ".png")
    _set_size(1920, 1080)
    unreal.PerformanceService.set_background_throttling(True)
    return sorted(os.listdir(d))


_H = unreal.register_slate_post_tick_callback(_tick)
