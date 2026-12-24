"""CPU only rounds of the sewer game: how much do 4 CPUs take while the sludge is around?  (PIE in the Next level)
   Y.go(rounds=4, level=0) -> Y.rep()   level 0 easy / 1 normal / 2 strong; every round reopens the level"""
import time
import unreal
import pipe_next_check as C
S = {"h": None}


def go(rounds=4, level=0, speed=4.0):
    S.update(left=rounds, level=level, speed=speed, st=0, t=time.time() + 1, out=[], done=False)
    if S["h"] is None:
        S["h"] = unreal.register_slate_post_tick_callback(_t)


def _t(dt):
    if S["done"] or time.time() < S["t"]:
        return
    try:
        w = C.world(); g = C.gs()
        if S["st"] == 0:
            unreal.GameplayStatics.open_level(w, C.NEXT); S["st"] = 1; S["t"] = time.time() + 5
        elif S["st"] == 1:
            if g and C.gp(g, "bIntroActive") and not unreal.GameplayStatics.is_game_paused(w):
                C.go(cpu=True, level=S["level"], speed=S["speed"]); S["st"] = 2; S["t"] = time.time() + 5
        elif C._s["r"]["final"]:
            f = C._s["r"]["final"]; S["out"].append((f["left"], f["total"], f["scores"], f["got"], f["flows"], C._s["r"]["maxdt"], C._s["r"]["err"]))
            S["left"] -= 1; S["st"] = 0; S["done"] = S["left"] <= 0
    except Exception as e:  # noqa
        S["out"].append(repr(e)[:200]); S["done"] = True


def rep():
    return S["done"], S["st"], S["out"]


def off():
    if S["h"]:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["h"] = None
