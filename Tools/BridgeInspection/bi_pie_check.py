"""One-PIE check for the bridge inspection minigame (overnight requests 35/36/40, 2026-09-28).

    import bi_pie_check as C
    C.setup_window()   # 1920x1080 floating PIE window, background throttling off
    C.start()          # StartPIE (floating) - separate call from everything else
    C.state()          # intro / countdown / game flags, focus of Slate user 0
    C.press("SpaceBar") / C.press("Gamepad_FaceButton_Bottom")
    C.rearm_intro()    # bring the intro back once (GS bSetupComplete=false, bIntroActive=true)
    C.aim(k)           # put magnifier 0 on defect k (k=-1: an empty spot 150 px from every defect)
    C.watch()          # per-frame recorder of found times (Saved/BridgeInspection/pie_watch.json)
"""
import json
import math

import unreal

DBG = unreal.DoborokuDebugLibrary
OUT = unreal.Paths.project_saved_dir() + "BridgeInspection/"


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def actor(cls_name):
    w = world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_class().get_name() == cls_name:
            return a
    return None


def gs():
    return actor("BP_GS_BridgeInspection_C")


def gm():
    return actor("BP_GM_BridgeInspection_C")


def setup_window():
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    r = [DBG.set_property_by_name(d, "NewWindowWidth", "1920"), DBG.set_property_by_name(d, "NewWindowHeight", "1080"),
         DBG.set_property_by_name(d, "CenterNewWindow", "true")]
    unreal.PerformanceService.set_background_throttling(False)
    return r


def start():
    import vibeue
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def state():
    g = gs()
    m = gm()
    out = {"time": round(unreal.GameplayStatics.get_time_seconds(world()), 2)}
    for k in ("bIntroActive", "bCountdownActive", "bGameActive", "RemainingTime", "RemainingDefects", "bAllFound",
              "bTimeUp", "LayoutAttempts", "HumanPlayerCount", "bSetupComplete"):
        try:
            v = g.get_editor_property(k)
            out[k] = round(v, 2) if isinstance(v, float) else v
        except Exception as e:  # noqa
            out[k] = "ERR"
    out["IntroWidget"] = str(m.get_editor_property("IntroWidget")) if m else None
    out["scores"] = list(g.get_editor_property("PlayerScores"))
    out["stun"] = [round(x, 2) for x in g.get_editor_property("MagStun")]
    out["mag0"] = str(g.get_editor_property("MagPos")[0]) if len(g.get_editor_property("MagPos")) else None
    try:
        out["focus0"] = DBG.get_user_focus_info(0)
    except Exception as e:  # noqa
        out["focus0"] = "ERR %s" % e
    pcs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.PlayerController)]
    out["pcs"] = [(p.get_name(), p.get_editor_property("PlayerIndex"), p.get_editor_property("bInputReady")) for p in pcs
                  if p.get_class().get_name() == "BP_BridgeInspectionPC_C"]
    return out


def press(key):
    return unreal.InputService.inject_key(key)


def rearm_intro():
    g = gs()
    return [DBG.set_property_by_name(g, "bIntroActive", "true"), DBG.set_property_by_name(g, "bSetupComplete", "false")]


def defects():
    g = gs()
    return [(i, round(p.x), round(p.y), t, f) for i, (p, t, f) in
            enumerate(zip(g.get_editor_property("DefPos"), g.get_editor_property("DefType"), g.get_editor_property("DefFoundBy")))]


def aim(k):
    g = gs()
    pos = list(g.get_editor_property("MagPos"))
    ds = list(g.get_editor_property("DefPos"))
    if k >= 0:
        x, y = ds[k].x, ds[k].y
    else:
        best = None
        for yy in range(170, 940, 10):
            for xx in range(20, 1900, 10):
                d = min(math.hypot(xx - p.x, yy - p.y) for p in ds)
                if d >= 150 and (best is None or yy < best[1]):
                    best = (xx, yy)
        x, y = best
    items = ["(X=%.1f,Y=%.1f)" % ((x, y) if i == 0 else (p.x, p.y)) for i, p in enumerate(pos)]
    ok = DBG.set_property_by_name(g, "MagPos", "(%s)" % ",".join(items))
    return ok, (round(x), round(y))


_rec = {"h": None, "rows": [], "t0": None, "found": {}}


def watch():
    """record game time when each defect is found, until all are found or the time is up"""
    if _rec["h"] is not None:
        unreal.unregister_slate_post_tick_callback(_rec["h"])
    _rec.update(rows=[], t0=None, found={})

    def cb(dt):
        try:
            g = gs()
            if g is None:
                return
            t = unreal.GameplayStatics.get_time_seconds(world())
            if _rec["t0"] is None and g.get_editor_property("bGameActive"):
                _rec["t0"] = t
            fb = list(g.get_editor_property("DefFoundBy"))
            for i, f in enumerate(fb):
                if f >= 0 and i not in _rec["found"]:
                    _rec["found"][i] = (round(t - (_rec["t0"] or t), 2), f, g.get_editor_property("DefType")[i])
            if g.get_editor_property("bAllFound") or g.get_editor_property("bTimeUp"):
                _rec["rows"].append(dict(end=round(t - (_rec["t0"] or t), 2), all=g.get_editor_property("bAllFound"),
                                         remaining=g.get_editor_property("RemainingDefects"),
                                         time_left=round(g.get_editor_property("RemainingTime"), 2)))
                json.dump({"found": _rec["found"], "end": _rec["rows"][-1]}, open(OUT + "pie_watch.json", "w"), indent=1)
                unreal.unregister_slate_post_tick_callback(_rec["h"])
                _rec["h"] = None
        except Exception as e:  # noqa
            _rec["rows"].append(dict(err=str(e)))

    _rec["h"] = unreal.register_slate_post_tick_callback(cb)
    return True


def report():
    return {"found": _rec["found"], "rows": _rec["rows"][-3:], "t0": _rec["t0"]}


def ppv_tone(amount):
    """live toggle of the PIE post process (haze evidence): amount 1 = stock filmic curve, 0 = off"""
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.PostProcessVolume):
        s = a.get_editor_property("settings")
        s.set_editor_property("tone_curve_amount", float(amount))
        s.set_editor_property("blue_correction", 0.6 if amount else 0.0)
        s.set_editor_property("expand_gamut", 1.0 if amount else 0.0)
        a.set_editor_property("settings", s)
    return True
