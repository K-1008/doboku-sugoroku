"""PIE measurement for the sewer-pipe minigame, stock level and /Game/MiniGames/PipeCleaner/Next/ version. Editor only.

    import pipe_next_check as C
    C.start("next")            # editor opens the level, PIE starts on a later frame ("stock" = Lvl_PipeCleaner)
    C.humans(4)                # PIE only: reopens the level with 1..4 human seats
    C.go(cpu=True, level=1)    # all robots CPU, strength 0 easy / 1 normal / 2 hard; closes the intro; records
    C.report(); C.stop()
    C.frames(10)               # game / render / GPU ms medians over 10 s, read with C.frames_report()
    C.set_count(36)            # EDITOR, only when Lvl_PipeCleaner_Next is open: 30 / 36 / 48 dirt pieces
Every PIE value is written to the running game only; nothing is saved except by set_count on the Next level.
"""
import collections
import json
import statistics

import unreal

DBG = unreal.DoborokuDebugLibrary
GP = unreal.GameplayStatics
ROOT = "/Game/MiniGames/PipeCleaner/"
STOCK = ROOT + "Maps/Lvl_PipeCleaner"
NEXT = ROOT + "Next/Lvl_PipeCleaner_Next"
KEEP = {30: {"Sediment": 2, "Grease": 1, "Debris": 1, "Root": 1}, 36: {"Sediment": 2, "Grease": 2, "Debris": 1, "Root": 1},
        48: {"Sediment": 3, "Grease": 3, "Debris": 1, "Root": 1}}
_s = {"h": None, "r": {}, "f": None}


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _tool(name, args=None):
    import vibeue
    return vibeue.exec_tool("EditorToolset.EditorAppToolset", name, args or {})


def gs():
    return GP.get_game_state(world())


def gp(o, k, d=None):
    try:
        return o.get_editor_property(k)
    except Exception:  # noqa
        return d


def put(k, v):
    return DBG.set_property_by_name(gs(), k, str(v))


def kind(a):
    return a.get_class().get_name().replace("BP_Dirt_", "").replace("_C", "")


def dirts(w=None):
    return [a for a in GP.get_all_actors_of_class(w or world(), unreal.Actor) if a.get_class().get_name().startswith("BP_Dirt_")]


def robots():
    r = [a for a in GP.get_all_actors_of_class(world(), unreal.Actor) if a.get_class().get_name() == "BP_CleanerRobot_C"]
    return sorted(r, key=lambda a: a.get_editor_property("PlayerIndex"))


# ---------------------------------------------------------------- PIE
def start(which="next", w=1920, h=1080):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    path = {"next": NEXT, "stock": STOCK}[which]
    cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
    if cur != path:
        les.load_level(path)
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    for k, v in (("NewWindowWidth", w), ("NewWindowHeight", h), ("CenterNewWindow", "true")):
        DBG.set_property_by_name(d, k, str(v))
    unreal.PerformanceService.set_background_throttling(False)
    return path, _tool("StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating"}})


def stop():
    _unhook()
    r = _tool("StopPIE")
    unreal.PerformanceService.set_background_throttling(True)
    return r


def humans(n):
    """reopen the running level with n human seats (GameInstance.SavedPlayers, PIE only; bHasSavedGame stays false)"""
    gi = GP.get_game_instance(world())
    DBG.set_property_by_name(gi, "SavedPlayers", "((),(),(),())")
    txt = gi.get_editor_property("SavedPlayers")[0].export_text()
    import re
    key, num = (re.search(r"(%s\w*)=" % k, txt).group(1) for k in ("IsCPUPlayer", "PlayerNumber"))
    DBG.set_property_by_name(gi, "SavedPlayers", "(%s)" % ",".join("(%s=%d,%s=%s)" % (num, i + 1, key, "False" if i < n else "True") for i in range(4)))
    p = world().get_path_name()
    path = NEXT if "Next" in p else STOCK
    for i in (3, 2, 1):          # open_level keeps the split-screen players: drop them so that the view count is right
        pc = GP.get_player_controller(world(), i)
        if pc:
            GP.remove_player(pc, True)
    GP.open_level(world(), path)
    return path, n


def sig():
    a = dirts()[0]
    return [(n.node_title, [(p.pin_name, p.pin_category) for p in unreal.BlueprintService.get_node_details(BPD, "TryRemove", n.node_id).output_pins])
            for n in unreal.BlueprintService.get_nodes_in_graph(BPD, "TryRemove") if n.node_type == "K2Node_FunctionEntry"]


BPD = "/Game/MiniGames/PipeCleaner/Blueprints/BP_Dirt_Base"


def _unhook():
    if _s["h"] is not None:
        unreal.unregister_slate_post_tick_callback(_s["h"])
        _s["h"] = None


def go(cpu=False, level=None, speed=1.0, close=True, flow=None):
    """level: strength table index copied into the live GameState right after CloseIntro (a directly opened level is
    always normal). cpu=True turns the human robots into CPUs too."""
    g = gs()
    _unhook()
    DBG.set_property_by_name(GP.get_game_mode(world()), "bReturnToBoard", "false")   # stay on the result screen
    if cpu:
        for r in robots():
            DBG.set_property_by_name(r, "bIsCPU", "true")
    if flow is not None:
        DBG.set_property_by_name(g, "bRewardFlow", "true" if flow else "false")
    if close:
        g.call_method("CloseIntro")
    if level is not None:
        for k in ("CPUFarGoalChance", "CPUPauseChance", "CPUPauseTime"):
            put(k, list(gp(g, "Level" + k))[level])
    GP.set_global_time_dilation(world(), speed)
    _s["r"] = dict(cls=g.get_class().get_name(), rows=[], ev=[], taken=collections.Counter(), main=[0.0] * 4, branch=[0.0] * 4, err=[],
                   maxdt=0.0, final=None)
    st = {"next": 40.0, "scores": None, "ph": gp(g, "WavePhase"), "removed": set(), "last": None, "fl": False, "got": [0] * 4}
    rs, ds = robots(), dirts()
    R = _s["r"]

    def cb(dt):
        try:
            if world() is None or gs() is None:
                return
            g = gs()
            now = GP.get_time_seconds(world())
            rt, sc, ph = gp(g, "RemainingTime"), list(gp(g, "PlayerScores")), gp(g, "WavePhase")
            if gp(g, "bGameActive"):
                d = now - (st["last"] if st["last"] is not None else now)
                R["maxdt"] = max(R["maxdt"], round(d, 3))
                for r in rs:
                    i = gp(r, "PlayerIndex")
                    R["branch" if abs(r.get_actor_location().y) > 1250 else "main"][i] += d
                if st["scores"] is not None:
                    for i in range(4):
                        x = sc[i] - st["scores"][i]
                        if x and not (gp(g, "bFlowing") and x == gp(g, "FlowBonus")):
                            st["got"][i] += 1
                if rt <= st["next"]:
                    R["rows"].append((round(rt, 1), gp(g, "RemainingDirtCount"), sc, list(st["got"]), round(gp(g, "CleanRate", -1), 3)))
                    st["next"] -= 5.0
            st["last"] = now
            if ph != st["ph"]:
                R["ev"].append(("phase", st["ph"], ph, round(rt, 2), round(now, 2), sc, gp(g, "RemainingDirtCount")))
                st["ph"] = ph
            fl = gp(g, "bFlowing", False)
            if fl != st["fl"]:
                R["ev"].append(("flow", fl, "rt", round(rt, 2), "t", round(now, 2), sc, "left", gp(g, "RemainingDirtCount"),
                                "rate", round(gp(g, "CleanRate"), 3), "count", gp(g, "FlowCount")))
                st["fl"] = fl
            if gp(g, "CleanRate", 0) >= 0.8 and not R.get("t80"):
                R["t80"] = round(rt, 2)
            st["scores"] = sc
            if gp(g, "bResultsFinalized"):
                R["final"] = dict(rt=round(rt, 2), left=gp(g, "RemainingDirtCount"), total=gp(g, "TotalDirtCount"), scores=sc,
                                  ranks=list(gp(g, "FinalRanks")), got=st["got"], flows=gp(g, "FlowCount"),
                                  hidden=sum(1 for a in ds if gp(a, "bRemoved")))
                _unhook()
        except Exception as e:  # noqa
            if len(R["err"]) < 3:
                R["err"].append(repr(e)[:200])

    _s["h"] = unreal.register_slate_post_tick_callback(cb)
    return [gp(r, "bIsCPU") for r in rs], gp(g, "RemainingDirtCount")


def report():
    r = dict(_s["r"])
    r["taken"] = None
    for k in ("main", "branch"):
        r[k] = [round(x, 1) for x in r.get(k, [])]
    return json.dumps(r, ensure_ascii=False)


def state():
    g = gs()
    ks = ("bIntroActive", "bCountdownActive", "bGameActive", "RemainingTime", "RemainingDirtCount", "TotalDirtCount", "RoundTotal", "CleanRate",
          "WavePhase", "bFlowing", "FlowCount", "bResultsFinalized", "HumanPlayerCount", "WaveStartRemaining")
    return dict({k: gp(g, k) for k in ks}, cls=g.get_class().get_name(), dirt=len(dirts()),
                visible=sum(1 for a in dirts() if not gp(a, "bRemoved")), scores=list(gp(g, "PlayerScores")))


def layout():
    """per section: count of live dirt, duplicate cells, points"""
    out = collections.defaultdict(list)
    for a in dirts():
        if not gp(a, "bRemoved"):
            out[gp(a, "SectionIndex")].append(a)
    return {s: (len(v), len({gp(a, "CellIndex") for a in v}), sum(gp(a, "DirtValue") for a in v),
                sorted(collections.Counter(kind(a) for a in v).items())) for s, v in sorted(out.items())}


# ---------------------------------------------------------------- frame time
def frames(seconds=10.0):
    if _s["f"] and _s["f"]["h"] is not None:
        unreal.unregister_slate_post_tick_callback(_s["f"]["h"])
    f = _s["f"] = dict(dt=[], g=[], r=[], gpu=[], t=0.0, h=None)

    def cb(dt):
        f["t"] += dt
        f["dt"].append(dt * 1000.0)
        if f["t"] >= seconds and f["h"] is not None:
            unreal.unregister_slate_post_tick_callback(f["h"])
            f["h"] = None
            return
        if len(f["dt"]) % 10:
            return
        try:
            x = json.loads(unreal.PerformanceService.frame_timing())
            for k, n in (("g", "game_thread_ms"), ("r", "render_thread_ms"), ("gpu", "gpu_ms")):
                f[k].append(float(x.get(n, 0) or 0))
        except Exception:  # noqa
            pass

    f["h"] = unreal.register_slate_post_tick_callback(cb)


def frames_report():
    f = _s["f"]
    md = lambda v: round(statistics.median(v), 2) if v else None  # noqa: E731
    return dict(done=f["h"] is None, n=len(f["dt"]), frame=md(f["dt"]), game=md(f["g"]), draw=md(f["r"]), gpu=md(f["gpu"]),
                worst=round(max(f["dt"]), 1) if f["dt"] else None)


# ---------------------------------------------------------------- editor: dirt count of the Next level
def set_count(n=36, save=True):
    """48 = stock main-pipe dirt; missing pieces are copied from the stock layout rule (free CellIndex of the section)"""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split(".")[0] != NEXT:
        return "STOP: open level is " + w.get_path_name()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    log = collections.Counter()
    for a in dirts(w):
        if gp(a, "SectionIndex") > 5:
            eas.destroy_actor(a)
            log["deleted branch"] += 1
    for s in range(6):
        have = collections.defaultdict(list)
        for a in dirts(w):
            if gp(a, "SectionIndex") == s:
                have[kind(a)].append(a)
        for k, want in KEEP[n].items():
            while len(have[k]) > want:
                eas.destroy_actor(have[k].pop())
                log["deleted main"] += 1
        for k, want in KEEP[n].items():
            while len(have[k]) < want:
                used = {gp(a, "CellIndex") for v in have.values() for a in v}
                cell = min(set(range(8)) - used)
                src = have[k][0]
                b = eas.duplicate_actor(src, w, unreal.Vector(0, 0, 0))
                b.set_editor_property("SectionIndex", s)
                b.set_editor_property("CellIndex", cell)
                have[k].append(b)
                log["added"] += 1
    if save:
        log["saved"] = int(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    return dict(log), len(dirts(w))


# ---------------------------------------------------------------- forced removal (flow test, PIE only)
def take(n, who=0):
    """removes n live dirt through the game's own TryRemove, as if robot `who` had cleaned them"""
    k = 0
    for a in dirts():
        if k >= n:
            break
        if not gp(a, "bRemoved"):
            a.call_method("TryRemove", (who,))
            k += 1
    return snap()


def snap():
    g = gs()
    ds = dirts()
    return dict(rt=round(gp(g, "RemainingTime"), 2), left=gp(g, "RemainingDirtCount"), rate=round(gp(g, "CleanRate", -1), 3),
                flowing=gp(g, "bFlowing"), timer=round(gp(g, "FlowTimer", 0), 2), count=gp(g, "FlowCount"), phase=gp(g, "WavePhase"),
                scores=list(gp(g, "PlayerScores")), st=[round(x, 2) for x in gp(g, "ScoreTimes")],
                live=sum(1 for a in ds if not gp(a, "bRemoved")), reloc=sum(1 for a in ds if gp(a, "bRelocating")),
                shown=sum(1 for a in ds if not a.get_editor_property("hidden")),
                scale=sorted({round(a.get_actor_scale3d().x, 2) for a in ds}),
                coll=sum(1 for a in ds if a.get_actor_enable_collision()),
                banner=bool(gp(g, "BannerWidget") and gp(g, "BannerWidget").is_in_viewport()), final=gp(g, "bResultsFinalized"))


def defaults(**kw):
    """temporary defaults on the Next GameState class (editor, PIE stopped, not saved). Call again with the real values afterwards."""
    c = unreal.get_default_object(unreal.load_asset("/Game/MiniGames/PipeCleaner/Next/BP_GS_PipeCleaner_Next").generated_class())
    return {k: (DBG.set_property_by_name(c, k, str(v).lower()), DBG.get_property_by_name(c, k)) for k, v in kw.items()}


def views():
    out = []
    for i in range(4):
        p = GP.get_player_controller(world(), i)
        if p:
            t, q = p.get_view_target(), p.get_controlled_pawn()
            out.append(bool(t and q and t == q))
    return out
