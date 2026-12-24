"""Compare looks of the board in one PIE session (nothing is saved). 2026-12-23
start([("name", fog_density, {pp property: value})...], views=("title","board"))  status()  stop()"""
import glob, time
import unreal
import result_shots as R
S = {"h": None}


def start(variants, views=("title", "board"), w=1280, h=720):
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    for k, v in (("NewWindowWidth", w), ("NewWindowHeight", h)):
        unreal.DoborokuDebugLibrary.set_property_by_name(d, k, str(v))
    unreal.PerformanceService.set_background_throttling(False)
    S.update(t=None, job=[(v, x) for v in views for x in variants], log=[], shot=None, before=set(glob.glob(R.SH + "*.png")))
    S["h"] = unreal.register_slate_post_tick_callback(_tick)
    return R._tool("StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def _act(w, cls):
    return next((a for a in R.GP.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name().startswith(cls)), None)


def _tick(dt):
    try:
        w = R._w()
        if not w:
            return
        now = time.time()
        if S["shot"] and now > S["shot"]:
            S["shot"] = None; unreal.SystemLibrary.execute_console_command(w, "Shot showui")
        if S["t"] is None:
            S["t"] = now + 6
        if now < S["t"]:
            return
        if not S["job"]:
            S["done"] = True; return
        view, (name, fog, pp) = S["job"].pop(0)
        for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.UserWidget, True):
            x.set_visibility(unreal.SlateVisibility.COLLAPSED)
        if view == "board" and S.get("view") != "board":
            cam = _act(w, "BP_BoardCamera"); R.GP.get_player_controller(w, 0).set_view_target_with_blend(cam, 0.0)
        S["view"] = view
        p = _act(w, "PostProcessVolume"); s = p.get_editor_property("settings")
        for k in ("color_contrast", "color_saturation", "color_gamma", "color_gain", "film_toe", "film_slope", "color_contrast_shadows", "bloom_intensity", "auto_exposure_bias", "white_temp"):
            v = pp.get(k)
            s.set_editor_property("override_" + k, v is not None or k == "auto_exposure_bias")
            if k == "auto_exposure_bias" and v is None:
                v = 0.0
            if v is not None:
                s.set_editor_property(k, unreal.Vector4(1, 1, 1, v) if isinstance(v, (int, float)) and k.startswith("color") else (unreal.Vector4(*v) if isinstance(v, tuple) else v))
        p.set_editor_property("settings", s)
        _act(w, "ExponentialHeightFog").component.set_fog_density(fog)
        S["log"].append(view + "/" + name); S["shot"] = now + 1.6; S["t"] = now + 2.4
    except Exception as e:  # noqa
        S["log"].append(repr(e)[:200]); S["job"] = []


def status():
    return S.get("done"), S["log"], [f[-8:-4] for f in sorted(set(glob.glob(R.SH + "*.png")) - S["before"])]


def stop():
    if S["h"] is not None:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
    r = R._tool("StopPIE"); unreal.PerformanceService.set_background_throttling(True)
    return r
