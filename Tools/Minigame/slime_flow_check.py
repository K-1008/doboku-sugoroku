"""PIE in the sewer game: do the sludge monsters stop while the water runs?  X.go() -> X.rep()"""
import time
import unreal
import pipe_next_check as C
S = {"h": None}


def go(threshold=0.12, secs=50):
    C.gs().call_method("CloseIntro")
    print("threshold", C.gp(C.gs(), "FlowThreshold"), C.put("FlowThreshold", threshold))
    S.update(rows=[], last={}, end=time.time() + secs, next=0, done=False)
    if S["h"] is None:
        S["h"] = unreal.register_slate_post_tick_callback(_t)


def _t(dt):
    if S.get("done"):
        return
    w = C.world()
    if not w or time.time() < S["next"]:
        return
    S["next"] = time.time() + .5
    g = C.gs()
    tm = unreal.GameplayStatics.get_time_seconds(w)
    mv = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DoborokuSewerSlime):
        l = a.get_actor_location(); p = S["last"].get(a.get_name()); S["last"][a.get_name()] = (l, tm)
        piv = [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == "Pivot"]
        z = round(piv[0].get_editor_property("relative_scale3d").z, 2) if piv else None
        mv.append((round((l - p[0]).length() / max(tm - p[1], .01)) if p else None, z))
    S["rows"].append((round(tm, 1), C.gp(g, "bFlowing"), round(C.gp(g, "RemainingTime") or 0, 1), mv))
    if time.time() > S["end"]:
        S["done"] = True


def rep():
    return S["done"], S["rows"]


def off():
    if S["h"]:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
