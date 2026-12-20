"""Request 53 (2026-09-28): every CPU drafts the SAME machine, so lane (start position) is the only difference.

Test-only, PIE-only: a per-frame Python callback rewrites BP_GS_Race.PickOfPlayer (what SpawnVehicleForPlayer reads)
to MACHINE for every player who has picked. The draft itself runs as usual. Nothing is saved to any asset.
Machine index (probed 2026-09-28): 0 DumpTruck, 1 WheelLoader, 2 Bulldozer, 3 RoadRoller.

    import race_same_machine as M
    M.probe()            # log draft variables per change
    M.arm(1)             # every vehicle is a WheelLoader in every draft of this PIE session
    M.disarm(); M.log()
"""
import unreal

S = globals().setdefault("S", {"h": None, "hp": None, "log": [], "machine": None, "free": -1, "busy": 99})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:
        return d


def _probe_tick(dt):
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs:
            return
        row = (_gp(gs, "DraftActive"), tuple(_gp(gs, "TakenByPlayer") or []), tuple(_gp(gs, "PickOfPlayer") or []),
               tuple(_gp(gs, "PickOrder") or []), str(_gp(gs, "FieldSurface")))
        if not S["log"] or S["log"][-1][1:6] != row:
            vs = sorted((_gp(a, "PlayerIndex"), a.get_class().get_name()) for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
                        if a.get_class().get_name() in ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C"))
            S["log"].append((round(unreal.GameplayStatics.get_time_seconds(w), 2),) + row + (tuple(vs),))
    except Exception as e:  # noqa
        S["err"] = repr(e)


def _force_tick(dt):
    """PickOfPlayer[player] is what SpawnVehicleForPlayer reads. The CPUs draft normally; every pick already made is
    rewritten to MACHINE, and once more after the draft ends (the vehicles spawn one frame after DraftActive clears)."""
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs:
            return
        picks = list(_gp(gs, "PickOfPlayer") or [])
        if not picks:
            return
        want = [S["machine"] if p >= 0 else p for p in picks]
        if picks != want:
            unreal.DoborokuDebugLibrary.set_property_by_name(gs, "PickOfPlayer", "(" + ",".join(str(x) for x in want) + ")")
            S["forced"] = S.get("forced", 0) + 1
    except Exception as e:  # noqa
        S["err"] = repr(e)


def probe():
    if S.get("hp"):
        unreal.unregister_slate_post_tick_callback(S["hp"])
    S["log"] = []
    S["hp"] = unreal.register_slate_post_tick_callback(_probe_tick)


def arm(machine, free=-1, busy=99):
    disarm(probe_too=False)
    S.update(machine=machine, free=free, busy=busy, forced=0)
    S["h"] = unreal.register_slate_post_tick_callback(_force_tick)


def disarm(probe_too=True):
    if S.get("h"):
        unreal.unregister_slate_post_tick_callback(S["h"])
        S["h"] = None
    if probe_too and S.get("hp"):
        unreal.unregister_slate_post_tick_callback(S["hp"])
        S["hp"] = None


def log():
    return {"rows": S["log"][-12:], "err": S.get("err"), "forced": S.get("forced")}
