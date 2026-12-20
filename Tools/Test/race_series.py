"""Race series recorder (2026-09-26, race course phase 2 follow-up).

Run a board game with autoplay first (it drives intros / result screens), then:
    import race_series as RS
    RS.go(humans=1)          # SaveStateForMinigame + open Lvl_RaceTest with `humans` human players
    RS.report()              # per race: finish order, time left when each player finished, collision checks
The recorder also samples every vehicle's Pawn-channel response once per frame: a finished vehicle must
ignore Pawn on every colliding part, an unfinished one must still block.
"""
import unreal

VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
S = globals().setdefault("S", {"h": None})


def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _vehicles(w):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() in VEH]


def _pawn_resp(v):
    rs = set()
    for c in v.get_components_by_class(unreal.PrimitiveComponent):
        if c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION:
            rs.add(c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN).name)
    return rs


def _tick(dt):
    try:
        w = _w()
        if not w or not w.get_name().endswith("Lvl_RaceTest"):
            if S.get("cur"):
                S["races"].append(S["cur"])
                S["cur"] = None
            return
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs:
            return
        surf = str(gs.get_editor_property("FieldSurface"))
        fo = list(gs.get_editor_property("FinishOrder"))
        t = round(gs.get_editor_property("RaceTimeRemaining"), 1)
        c = S.get("cur")
        if not c or c["surf"] != surf:
            if c:
                S["races"].append(c)
            c = S["cur"] = {"surf": surf, "fin": {}, "fo": [], "bad": [], "cpu": {}, "limit": t}
        c["limit"] = max(c["limit"], t)
        for i in fo:
            c["fin"].setdefault(i, t)
        c["fo"] = fo
        for v in _vehicles(w):
            i = v.get_editor_property("PlayerIndex")
            c["cpu"][i] = v.get_editor_property("bIsCPU")
            rs = _pawn_resp(v)
            want = "ECR_IGNORE" if i in fo else "ECR_BLOCK"
            if rs != {want} and len(c["bad"]) < 10:
                c["bad"].append((i, i in fo, sorted(rs)))
    except Exception as e:
        S["err"] = str(e)


def arm():
    if S.get("h"):
        unreal.unregister_slate_post_tick_callback(S["h"])
    S.update(races=[], cur=None, err=None)
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def disarm():
    if S.get("h"):
        unreal.unregister_slate_post_tick_callback(S["h"])
        S["h"] = None


def go(humans=1):
    """from a running board game: make `humans` players human, save and open the race level"""
    w = _w()
    gs = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == "BP_DoborokuGameState_C")
    for p in list(gs.get_editor_property("TurnOrderPlayers")):
        n = p.get_editor_property("PlayerNumber")
        unreal.DoborokuDebugLibrary.set_property_by_name(p, "IsCPUPlayer", "false" if n <= humans else "true")
    arm()
    gs.call_method("SaveStateForMinigame")
    unreal.GameplayStatics.open_level(w, "Lvl_RaceTest")


def report():
    rows = []
    for r in S["races"] + ([S["cur"]] if S.get("cur") else []):
        cpu_fin = {i: round(r["limit"] - t, 1) for i, t in r["fin"].items() if r["cpu"].get(i) and t > 0}
        cpu_timeout = [i for i, t in r["fin"].items() if r["cpu"].get(i) and t <= 0]
        rows.append(dict(surf=r["surf"], order=r["fo"], cpu_goal_time=cpu_fin, cpu_timeout=cpu_timeout, bad=r["bad"]))
    return rows, S.get("err")
