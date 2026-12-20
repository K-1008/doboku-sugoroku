"""Request 56 (2026-09-28): CPU strength of the 3 minigames follows the board's CPU strength.

Board side (read only): BP_DoborokuGameInstance.SavedCPUStrengthLevel (int 0 easy / 1 normal / 2 hard, copied from
BP_DoborokuGameState.CPUStrengthLevel by SaveStateForMinigame; WBP_PlayerSetup Btn_CPUEasy2/Normal2/Hard2 = 0/1/2).
It is only trusted while GameInstance.bHasSavedGame is true (= we came from the board); otherwise, or if the value is
outside 0..2 (clamped), the minigame uses 1 (normal). The GameInstance default is 0, so reading it without that
check would make a directly opened level "easy".

Per minigame GameState:  CPULevel (int, default 1) + one table per tuned value, Level<Name> = [easy, normal, hard]
(float arrays, the ONE place to change the values), and ApplyCPULevel() which reads the level once and copies
Level<Name>[CPULevel] into <Name>.

    import cpu_level as C
    C.bridge(); C.race(); C.pipe()     # build (idempotent-ish: skips existing variables / functions)
    C.report()                         # which value each level gives (Blueprint readback)
"""
import sys

import unreal

sys.path.append("C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/BridgeInspection")
import bi_util as U  # noqa: E402
import gb  # noqa: E402

BS = unreal.BlueprintService
EAL = unreal.EditorAssetLibrary
GI_C = "BP_DoborokuGameInstance_C"

BRIDGE_GS = "/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection"
RACE_GS = "/Game/Blueprints/BP_GS_Race"
PIPE_GS = "/Game/MiniGames/PipeCleaner/Blueprints/BP_GS_PipeCleaner"
ROBOT = "/Game/MiniGames/PipeCleaner/Blueprints/BP_CleanerRobot"

# [easy, normal, hard]; normal = the value the game had before request 56
TABLES = {
    BRIDGE_GS: {"CPUSpeed": [500.0, 700.0, 850.0], "CPUMissRate": [0.25, 0.10, 0.05],
                "CPUThinkMin": [4.0, 3.0, 2.0], "CPUThinkMax": [6.0, 5.0, 3.5]},
    RACE_GS: {"CPUBestPickChance": [0.0, 0.5, 1.0]},
    PIPE_GS: {"CPUFarGoalChance": [0.35, 0.15, 0.0], "CPUPauseChance": [0.35, 0.15, 0.0],
              "CPUPauseTime": [1.2, 0.8, 0.0]},
}
NORMAL = 1


def _vars(bp):
    return {v.variable_name: v.variable_type for v in BS.get_blueprint_info(bp).variables}


def _fns(bp):
    return [f.function_name for f in BS.get_blueprint_info(bp).functions]


def add_tables(bp):
    names = _vars(bp)
    out = []
    if "CPULevel" not in names:
        U.add_var(bp, "CPULevel", "int")
    out.append(BS.set_variable_default_value(bp, "CPULevel", str(NORMAL)))
    for name, vals in TABLES[bp].items():
        if name not in names:
            U.add_var(bp, name, "float")
        if "Level" + name not in names:
            U.add_var(bp, "Level" + name, "float", "ARRAY")
        out.append(BS.set_variable_default_value(bp, "Level" + name, "(%s)" % ",".join("%.3f" % v for v in vals)))
        out.append(BS.set_variable_default_value(bp, name, "%.3f" % vals[NORMAL]))
    out.append(U.compile_save(bp))
    return out


def build_apply(bp):
    """ApplyCPULevel(): CPULevel = hasSaved ? clamp(GI.SavedCPUStrengthLevel, 0, 2) : 1; then every table value."""
    if "ApplyCPULevel" in _fns(bp):
        return "exists"
    U.add_fn(bp, "ApplyCPULevel")
    g = gb.G(bp, "ApplyCPULevel", bp.rsplit("/", 1)[1] + "_C")
    gi = g.call("GameplayStatics", "GetGameInstance")
    cast = g.cast(GI_C, gi.o())
    as_gi = cast["As" + "BP Doboroku Game Instance"]
    br = g.branch(g.mget(GI_C, "bHasSavedGame", as_gi).o())
    lvl = g.m("Clamp", Value=g.mget(GI_C, "SavedCPUStrengthLevel", as_gi).o(), Min=0, Max=2)
    s_saved = g.set("CPULevel", lvl.o())
    s_norm1 = g.set("CPULevel", NORMAL)
    s_norm2 = g.set("CPULevel", NORMAL)
    sets = [g.set(name, g.aget(g.get("Level" + name).o(), g.get("CPULevel").o()).o()) for name in TABLES[bp]]
    g.chain(g.entry, cast)
    g.chain(cast["then"], br)
    g.chain(cast["CastFailed"], s_norm1)
    g.chain(br["then"], s_saved)
    g.chain(br["else"], s_norm2)
    for s in (s_saved, s_norm1, s_norm2):
        g.ex(s, sets[0])
    g.chain(*sets)
    res = g.run(compile_after=True)
    fix = []
    # variable_set ignores literal values (CLAUDE.md): write the two "normal" literals explicitly
    for n in BS.get_nodes_in_graph(bp, "ApplyCPULevel") or []:
        if n.node_title.startswith("Set CPULevel"):
            d = BS.get_node_details(bp, "ApplyCPULevel", n.node_id)
            p = [x for x in d.input_pins if x.pin_name == "CPULevel"][0]
            if not p.connections:
                fix.append(BS.set_node_pin_value(bp, "ApplyCPULevel", n.node_id, "CPULevel", str(NORMAL)))
    return gb.report(res), fix, U.compile_save(bp)


def splice_after(bp, graph, src_id, src_pin, call_fn):
    """src.src_pin -> Call(call_fn) -> (whatever src.src_pin used to go to)"""
    d = BS.get_node_details(bp, graph, src_id)
    old = [p for p in d.output_pins if p.pin_name == src_pin][0].connections
    g = gb.G(bp, graph, bp.rsplit("/", 1)[1] + "_C")
    call = g.me(call_fn)
    BS.disconnect_pin(bp, graph, src_id, src_pin)
    g.ex(gb.Src(gb.N(g, src_id), src_pin), call)
    for c in old:
        g.conns.append({"from_": "%s.then" % call.ref, "to": "%s.%s" % tuple(c.split(":"))})
    return gb.report(g.run(compile_after=True, layout=False))


def _find(bp, graph, prefix):
    return [n.node_id for n in BS.get_nodes_in_graph(bp, graph) if n.node_id.startswith(prefix)][0]


def _in_conn(bp, graph, nid, pin):
    d = BS.get_node_details(bp, graph, nid)
    return [p for p in d.input_pins if p.pin_name == pin][0].connections


def _wire_var(bp, graph, nid, pin, var):
    """replace a literal input pin by Get <var>"""
    g = gb.G(bp, graph, bp.rsplit("/", 1)[1] + "_C")
    v = g.get(var)
    g.conns.append({"from_": v.o().s(), "to": "%s.%s" % (nid, pin)})
    return gb.report(g.run(compile_after=False, layout=False))


def _num(s):
    try:
        return round(float(s), 6)
    except ValueError:
        return None


# ---------------------------------------------------------------- bridge inspection
def bridge():
    bp = BRIDGE_GS
    out = [add_tables(bp), build_apply(bp)]
    # the literals the CPU used: miss 0.1 in CPUChoose, think time RandomFloatInRange(3, 5) in PlaceDefects / CPUStep
    for graph in ("CPUChoose", "PlaceDefects", "CPUStep"):
        for n in BS.get_nodes_in_graph(bp, graph) or []:
            d = BS.get_node_details(bp, graph, n.node_id)
            pins = {p.pin_name: p for p in d.input_pins}
            if n.node_title.startswith("Random Float in Range") and "Min" in pins and pins["Min"].default_value.startswith("3") \
                    and pins["Max"].default_value.startswith("5") and not pins["Min"].connections:
                out.append((graph, "think", _wire_var(bp, graph, n.node_id, "Min", "CPUThinkMin"),
                            _wire_var(bp, graph, n.node_id, "Max", "CPUThinkMax")))
            if graph == "CPUChoose" and "B" in pins and "A" in pins and not pins["B"].connections and _num(pins["B"].default_value) == 0.1:
                out.append((graph, "miss", _wire_var(bp, graph, n.node_id, "B", "CPUMissRate")))
    # ApplyCPULevel at the start of the game: CloseIntro, just before LayoutDefects (PlaceDefects uses the think time)
    ids = [n.node_id for n in BS.get_nodes_in_graph(bp, "CloseIntro") if n.node_title.startswith("Set CountdownRemaining")]
    if not any(n.node_title.startswith("Apply CPULevel") for n in BS.get_nodes_in_graph(bp, "CloseIntro")):
        out.append(splice_after(bp, "CloseIntro", ids[0], "then", "ApplyCPULevel"))
    out.append(U.compile_save(bp))
    return out


# ---------------------------------------------------------------- race
def race():
    bp = RACE_GS
    out = [add_tables(bp), build_apply(bp)]
    names = _vars(bp)
    if "ScratchFree" not in names:
        U.add_var(bp, "ScratchFree", "int", "ARRAY")
    if "ScratchPick" not in names:
        U.add_var(bp, "ScratchPick", "int")
    U.compile_save(bp)
    # CPUAutoPick: best = BestFreeMachine; with CPUBestPickChance keep it, else a random free machine
    if "CPUAutoPick" not in _fns(bp):
        U.add_fn(bp, "CPUAutoPick")
        g = gb.G(bp, "CPUAutoPick", "BP_GS_Race_C")
        best = g.me("BestFreeMachine", out="then")
        sp = g.set("ScratchPick", best["Machine"])
        br = g.branch(g.m("Less_DoubleDouble", A=g.m("RandomFloat").o(), B=g.get("CPUBestPickChance").o()).o())
        clr = g.arr("Array_Clear", TargetArray=g.get("ScratchFree").o())
        lp = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
        bf = g.branch(g.m("EqualEqual_IntInt", A=g.aget(g.get("TakenByPlayer").o(), lp["Index"]).o("Item"), B=-1).o())
        add = g.arr("Array_Add", TargetArray=g.get("ScratchFree").o(), NewItem=lp["Index"])
        bn = g.branch(g.m("Greater_IntInt", A=g.arr("Array_Length", TargetArray=g.get("ScratchFree").o()).o(), B=0).o())
        rnd = g.set("ScratchPick", g.aget(g.get("ScratchFree").o(),
                                          g.m("RandomInteger", Max=g.arr("Array_Length", TargetArray=g.get("ScratchFree").o()).o()).o()).o("Item"))
        who = g.aget(g.get("PickOrder").o(), g.get("CurrentTurn").o()).o("Item")
        ap = g.me("ApplyPick", out="then", PlayerIndex=who, Machine=g.get("ScratchPick").o())
        g.chain(g.entry, best, sp, br)
        g.chain(br["then"], ap)
        g.chain(br["else"], clr, lp)
        g.chain(lp["LoopBody"], bf)
        g.chain(bf["then"], add)
        g.chain(lp["Completed"], bn)
        g.chain(bn["then"], rnd, ap)
        g.ex(bn["else"], ap)
        out.append(gb.report(g.run(compile_after=True)))
    # StartTurn: the CPU branch calls CPUAutoPick instead of AutoPickForCurrent (human time-outs keep the old call)
    for n in BS.get_nodes_in_graph(bp, "StartTurn"):
        if n.node_title.startswith("Auto Pick for Current"):
            src = _in_conn(bp, "StartTurn", n.node_id, "execute")
            if src:
                sid, spin = src[0].split(":")
                BS.disconnect_pin(bp, "StartTurn", n.node_id, "execute")
                g = gb.G(bp, "StartTurn", "BP_GS_Race_C")
                call = g.me("CPUAutoPick")
                g.ex(gb.Src(gb.N(g, sid), spin), call)
                out.append(("StartTurn", gb.report(g.run(compile_after=True, layout=False))))
    # ApplyCPULevel once per series: at the start of StartGame
    if not any(n.node_title.startswith("Apply CPULevel") for n in BS.get_nodes_in_graph(bp, "StartGame")):
        entry = [n.node_id for n in BS.get_nodes_in_graph(bp, "StartGame") if n.node_type == "K2Node_FunctionEntry"][0]
        out.append(splice_after(bp, "StartGame", entry, "then", "ApplyCPULevel"))
    out.append(U.compile_save(bp))
    return out


# ---------------------------------------------------------------- pipe cleaner
PICK_START = "F69CAFFE"     # CPUPickGoal: Set CPUGoal (none) -> Get All Actors Of Class
PICK_CAND = "23F03216"      # branch "not claimed by another CPU" (then -> distance test)
PICK_DONE = "4E65D109"      # For Each Loop (Completed -> ClaimDirt)
PICK_CLAIM = "ECFCD41D"     # ClaimDirt
SPEED_MUL = ("12BAF5", "F86B8D")   # MoveForward / MoveRight x CPUSpeedScale (Tick)


def pipe():
    out = [add_tables(PIPE_GS), build_apply(PIPE_GS)]
    bp = ROBOT
    names = _vars(bp)
    if "ScratchGoals" not in names:
        U.add_obj_var(bp, "ScratchGoals", "/Game/MiniGames/PipeCleaner/Blueprints/BP_Dirt_Base.BP_Dirt_Base_C", "ARRAY")
    if "CPUPauseUntil" not in names:
        U.add_var(bp, "CPUPauseUntil", "float")
    U.compile_save(bp)
    G = "CPUPickGoal"
    start, cand, loop, claim = (_find(bp, G, p) for p in (PICK_START, PICK_CAND, PICK_DONE, PICK_CLAIM))
    gs_src = _in_conn(bp, G, claim, "self")[0]          # Get GSRef
    cand_dirt = _in_conn(bp, G, claim, "Dirt")           # Get CPUGoal (after the loop)
    # 1) collect the candidate goals: clear after "Set CPUGoal(none)", add in the loop at the "not claimed" branch
    after_start = [p for p in BS.get_node_details(bp, G, start).output_pins if p.pin_name == "then"][0].connections
    after_cand = [p for p in BS.get_node_details(bp, G, cand).output_pins if p.pin_name == "then"][0].connections
    dirt_src = [c for c in _in_conn(bp, G, _find(bp, G, "D0F12374"), "CPUGoal")][0]      # Cast.AsBP Dirt Base
    BS.disconnect_pin(bp, G, start, "then")
    BS.disconnect_pin(bp, G, cand, "then")
    BS.disconnect_pin(bp, G, loop, "Completed")
    g = gb.G(bp, G, "BP_CleanerRobot_C")
    gsr = gb.Src(gb.N(g, gs_src.split(":")[0]), gs_src.split(":")[1])
    clr = g.arr("Array_Clear", TargetArray=g.get("ScratchGoals").o())
    add = g.arr("Array_Add", TargetArray=g.get("ScratchGoals").o(), NewItem=gb.Src(gb.N(g, dirt_src.split(":")[0]), dirt_src.split(":")[1]))
    g.ex(gb.Src(gb.N(g, start), "then"), clr)
    for c in after_start:
        g.conns.append({"from_": "%s.then" % clr.ref, "to": "%s.%s" % tuple(c.split(":"))})
    g.ex(gb.Src(gb.N(g, cand), "then"), add)
    for c in after_cand:
        g.conns.append({"from_": "%s.then" % add.ref, "to": "%s.%s" % tuple(c.split(":"))})
    # 2) after the loop: sometimes a random candidate instead of the best one; sometimes a pause
    n = g.arr("Array_Length", TargetArray=g.get("ScratchGoals").o())
    far = g.branch(g.m("BooleanAND", A=g.m("Less_DoubleDouble", A=g.m("RandomFloat").o(),
                                                 B=g.mget("BP_GS_PipeCleaner_C", "CPUFarGoalChance", gsr).o()).o(),
                         B=g.m("Greater_IntInt", A=n.o(), B=0).o()).o())
    pick = g.set("CPUGoal", g.aget(g.get("ScratchGoals").o(), g.m("RandomInteger", Max=n.o()).o()).o("Item"))
    pz = g.branch(g.m("Less_DoubleDouble", A=g.m("RandomFloat").o(), B=g.mget("BP_GS_PipeCleaner_C", "CPUPauseChance", gsr).o()).o())
    until = g.set("CPUPauseUntil", g.m("Add_DoubleDouble", A=g.call("GameplayStatics", "GetTimeSeconds").o(),
                                        B=g.mget("BP_GS_PipeCleaner_C", "CPUPauseTime", gsr).o()).o())
    g.ex(gb.Src(gb.N(g, loop), "Completed"), far)
    g.ex(far["then"], pick)
    g.ex(pick, pz)
    g.ex(far["else"], pz)
    g.ex(pz["then"], until)
    g.ex(until, gb.N(g, claim))
    g.ex(pz["else"], gb.N(g, claim))
    out.append(("CPUPickGoal", gb.report(g.run(compile_after=True))))
    # 3) Tick: while paused the CPU speed scale is 0 (MoveForward and MoveRight)
    t = gb.G(bp, "EventGraph", "BP_CleanerRobot_C")
    sel = t.m("SelectFloat", A=0.0, B=t.get("CPUSpeedScale").o(),
              bPickA=t.m("Less_DoubleDouble", A=t.call("GameplayStatics", "GetTimeSeconds").o(), B=t.get("CPUPauseUntil").o()).o())
    for p in SPEED_MUL:
        nid = _find(bp, "EventGraph", p)
        BS.disconnect_pin(bp, "EventGraph", nid, "B")
        t.conns.append({"from_": sel.o().s(), "to": "%s.B" % nid})
    out.append(("Tick", gb.report(t.run(compile_after=True, layout=False))))
    out.append(U.compile_save(bp))
    # 4) ApplyCPULevel at the start of the game (pipe GS CloseIntro, first node)
    gs = PIPE_GS
    if not any(n.node_title.startswith("Apply CPULevel") for n in BS.get_nodes_in_graph(gs, "CloseIntro")):
        entry = [n.node_id for n in BS.get_nodes_in_graph(gs, "CloseIntro") if n.node_type == "K2Node_FunctionEntry"][0]
        out.append(splice_after(gs, "CloseIntro", entry, "then", "ApplyCPULevel"))
    out.append(U.compile_save(gs))
    return out


def report():
    """Blueprint readback: tables, defaults, and where ApplyCPULevel is called"""
    out = {}
    for bp, tab in TABLES.items():
        cdo = unreal.get_default_object(EAL.load_asset(bp).generated_class())
        row = {"CPULevel": cdo.get_editor_property("CPULevel")}
        for name in tab:
            row[name] = (list(cdo.get_editor_property("Level" + name)), cdo.get_editor_property(name))
        row["status"] = str(EAL.load_asset(bp).get_editor_property("status")).split(".")[-1]
        out[bp.rsplit("/", 1)[1]] = row
    return out
