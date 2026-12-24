"""Quiz screens with the longest question / choices in windows of many shapes. One PIE per size, nothing is saved. 2026-12-23
    import quiz_shots as Q; Q.start([(1280,720), ...]) ; Q.status() ; Q.stop()  -> Saved/UIShots/quiz/<w>x<h>_<widget>.png"""
import glob, json, os, shutil, time
import unreal
import result_shots as R
B = "/Game/Doboroku/Blueprints/UI/"
OUT = R.SH.replace("Screenshots/WindowsEditor/", "UIShots/quiz/")
S = {"h": None}


def start(sizes, q="Q24", a="Q16", conv=None, names=("WBP_Quiz", "WBP_PostGoalQuiz2")):
    t = unreal.load_asset("/Game/Doboroku/Data/Tables/DT_QuizQuestions")
    rows = {r["Name"]: r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(t))}
    S.update(sizes=list(sizes), st="open", t=0, log=[], rows=rows, q=q, a=a, conv=conv or (lambda s: s), names=names)
    os.makedirs(OUT, exist_ok=True)
    unreal.PerformanceService.set_background_throttling(False)
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def _tick(dt):
    now = time.time()
    if now < S["t"]:
        return
    try:
        w = R._w()
        if S["st"] == "open":
            if w:
                return
            if not S["sizes"]:
                S["st"] = "done"; unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
                unreal.PerformanceService.set_background_throttling(True); return
            S["wh"] = S["sizes"].pop(0); d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
            for k, v in zip(("NewWindowWidth", "NewWindowHeight"), S["wh"]):
                R.DBG.set_property_by_name(d, k, str(v))
            R._tool("StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})
            S.update(st="make", t=now + 7, k=0)
        elif S["st"] == "make" and w:
            for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.UserWidget, True):
                x.set_visibility(unreal.SlateVisibility.COLLAPSED)
            if S["k"] >= len(S["names"]):
                R._tool("StopPIE"); S.update(st="open", t=now + 2); return
            n = S["names"][S["k"]]; u = unreal.new_object(unreal.load_object(None, B + n + "." + n + "_C"), unreal.GameplayStatics.get_game_instance(w))
            u.add_to_viewport(500)
            for k in ("A", "B", "C", "D"):
                u.get_editor_property("TXT_Choice" + k).set_text(S["conv"](S["rows"][S["a"]]["Choice" + k]))
            u.get_editor_property("TXT_Question").set_text(S["conv"](S["rows"][S["q"]]["QuestionText"].replace("\\n", "\n")))
            S.update(st="shot", t=now + 1.2, u=u)
        elif S["st"] == "shot":
            S["u"].set_visibility(unreal.SlateVisibility.VISIBLE); S["before"] = set(glob.glob(R.SH + "*.png"))
            unreal.SystemLibrary.execute_console_command(w, "Shot showui"); S.update(st="file", t=now + 1.2)
        elif S["st"] == "file":
            f = sorted(set(glob.glob(R.SH + "*.png")) - S["before"])
            if f:
                shutil.move(f[0], OUT + "%dx%d_%s.png" % (*S["wh"], S["names"][S["k"]])); S["log"].append((S["wh"], S["names"][S["k"]]))
            S["u"].remove_from_parent(); S.update(st="make", t=now + 0.2, k=S["k"] + 1)
    except Exception as e:  # noqa
        S["log"].append(repr(e)[:250]); S["st"] = "error"; unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None


def status():
    return S["st"], S["log"]


def stop():
    if S["h"] is not None:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
    r = R._tool("StopPIE"); unreal.PerformanceService.set_background_throttling(True); return r
