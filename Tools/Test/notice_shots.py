"""Pictures of the notice boxes on the board (editor, PIE). start() -> status() -> stop().  2026-12-23"""
import glob, time
import unreal
import result_shots as R
S = {"h": None}
B = "/Game/Doboroku/Blueprints/UI/"
SETS = [("WBP_BridgeMessage", {"Txt_Main": "<ruby text=\"ていぼう\">堤防</>が<ruby text=\"かんせい\">完成</>した！", "Txt_Sub": "<ruby text=\"かわ\">川</>の<ruby text=\"みず\">水</>が あふれにくくなった"}),
        ("WBP_CPUActionResult", {"Txt_Message": "2Pは<ruby text=\"なに\">何</>もしませんでした"})]


def start(w=1280, h=720):
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    for k, v in (("NewWindowWidth", w), ("NewWindowHeight", h)):
        unreal.DoborokuDebugLibrary.set_property_by_name(d, k, str(v))
    unreal.PerformanceService.set_background_throttling(False)
    S.update(t=None, i=0, w=[], log=[], before=set(glob.glob(R.SH + "*.png")))
    S["h"] = unreal.register_slate_post_tick_callback(_tick)
    return R._tool("StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def _tick(dt):
    try:
        w = R._w()
        if not w:
            return
        now = time.time()
        if S["t"] is None:
            S["t"] = now + 6
        if now < S["t"] or S["i"] > len(SETS):
            return
        for x in S["w"]:
            x.remove_from_parent()
        S["w"] = []
        if S["i"] < len(SETS):
            for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.UserWidget, True):
                x.set_visibility(unreal.SlateVisibility.COLLAPSED)
            n, texts = SETS[S["i"]]
            u = unreal.new_object(unreal.load_class(None, B + n + "." + n + "_C"), R.GP.get_game_instance(w)) if not hasattr(unreal, "create_widget") else unreal.create_widget(w, unreal.load_class(None, B + n + "." + n + "_C"))
            u.add_to_viewport(400); S["w"] = [u]
            for k, v in texts.items():
                t = next((o for o in unreal.ObjectIterator(unreal.RichTextBlock) if o.get_name() == k and o.get_outer().get_outer() == u), None)
                if t:
                    t.set_text(v); t.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
                else:
                    S["log"].append("no " + k)
            S["shot"] = now + 1.0
        S["i"] += 1
        S["t"] = now + 2.0
    except Exception as e:  # noqa
        S["log"].append(repr(e)[:200]); S["i"] = 99
    finally:
        if S.get("shot") and time.time() > S["shot"]:
            S["shot"] = None
            unreal.SystemLibrary.execute_console_command(R._w(), "Shot showui")


def status():
    return S["i"], S["log"], sorted(set(glob.glob(R.SH + "*.png")) - S["before"])


def stop():
    if S["h"] is not None:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
    r = R._tool("StopPIE"); unreal.PerformanceService.set_background_throttling(True)
    return r
