"""BP_GM_BridgeInspection: flow intro -> countdown -> game -> end (1.5 s) -> result -> board.
Mirrors BP_GM_PipeCleaner (setup on the first Tick, MinigameFinalOrder, ReturnDelay, OpenLevel).
    import gm_graphs as GMG; GMG.prepare(); GMG.build()"""
import unreal

import bi_util as U
import gb

BS = unreal.BlueprintService
BEL = unreal.BlueprintEditorLibrary
GM = U.BP + "BP_GM_BridgeInspection"
GMC = "BP_GM_BridgeInspection_C"
GSC = "BP_GS_BridgeInspection_C"
GIC = "BP_DoborokuGameInstance_C"
UI = "/Game/MiniGames/BridgeInspection/UI/"
WIDGETS = {  # var -> widget class path
    "IntroWidget": UI + "WBP_BridgeInspectIntro.WBP_BridgeInspectIntro_C",
    "CountdownWidget": UI + "WBP_BridgeInspectCountdown.WBP_BridgeInspectCountdown_C",
    "ResultWidget": UI + "WBP_BridgeInspectResult.WBP_BridgeInspectResult_C",
    "HUDWidget": UI + "WBP_BridgeInspectHUD.WBP_BridgeInspectHUD_C",
}
GS_CLS = U.BP + "BP_GS_BridgeInspection.BP_GS_BridgeInspection_C"


def _cls(path):
    return unreal.load_object(None, path)


def prepare():
    bp = unreal.EditorAssetLibrary.load_asset(GM)
    info = BS.get_blueprint_info(GM)
    fns = [f.function_name if hasattr(f, "function_name") else f.name for f in info.functions]
    for f in ("SetupRobot", "SetupPlayers", "IsCPU"):
        if f in fns:
            BEL.remove_function_graph(bp, f)
    # Fallback 1 human when the level is opened directly (spec 1)
    for n in BS.get_nodes_in_graph(GM, "GetHumanPlayerCount") or []:
        if "Board Human" in n.node_title:
            BS.set_node_pin_value(GM, "GetHumanPlayerCount", n.node_id, "Fallback", "1")
    names = {v.variable_name: v.variable_type for v in BS.get_blueprint_info(GM).variables}
    BEL.change_member_variable_type(bp, "GSRef", BEL.get_object_reference_type(_cls(GS_CLS)))
    for var, path in WIDGETS.items():
        if var in names:
            BEL.change_member_variable_type(bp, var, BEL.get_object_reference_type(_cls(path)))
        else:
            U.add_obj_var(GM, var, path)
    if "EndTimer" not in names:
        U.add_var(GM, "EndTimer", "float")
    if "EndDelay" not in names:
        U.add_var(GM, "EndDelay", "float")
    BS.set_variable_default_value(GM, "EndDelay", "1.5")
    for n in BS.get_nodes_in_graph(GM, "EventGraph") or []:
        if n.node_type != "K2Node_Event":
            BS.delete_node(GM, "EventGraph", n.node_id)
    return U.compile_save(GM)


def _create_widget(g, var):
    nid = BS.create_node_by_key(GM, "EventGraph", "NODE K2Node_CreateWidget", 0, 0)
    BS.set_node_pin_value(GM, "EventGraph", nid, "Class", WIDGETS[var])
    BS.refresh_node(GM, "EventGraph", nid, False)
    n = gb.N(g, nid, "ReturnValue")
    g.wire(n, {"OwningPlayer": g.call("GameplayStatics", "GetPlayerController", PlayerIndex=0).o()})
    return n


def _show(g, var, z):
    """CreateWidget -> Set var -> AddToViewport(z). Returns (first, last)."""
    cw = _create_widget(g, var)
    s = g.set(var, cw.o("ReturnValue"))
    a = g.call("UserWidget", "AddToViewport", out="then", self_=g.get(var).o(), ZOrder=z)
    g.chain(cw, s, a)
    return cw, a


def build():
    g = gb.G(GM, "EventGraph", GMC)
    ev = {n.node_title.split("\r")[0]: n.node_id for n in BS.get_nodes_in_graph(GM, "EventGraph") if n.node_type == "K2Node_Event"}
    begin = gb.N(g, [v for k, v in ev.items() if "BeginPlay" in k][0], "then")
    tick = gb.N(g, [v for k, v in ev.items() if "Tick" in k][0], "then")
    dt = tick.o("DeltaSeconds")

    # ---- BeginPlay: shared view, GameState, humans, GameInstance, MinigameFinalOrder = [-1]*4
    nosplit = g.call("GameplayStatics", "SetForceDisableSplitscreen", out="then", bDisable=True)
    cst = g.cast(GSC, g.call("GameplayStatics", "GetGameState").o())
    sgs = g.set("GSRef", cst["AsBP GS Bridge Inspection"])
    hpc = g.me("GetHumanPlayerCount")
    shp = g.mset(GSC, "HumanPlayerCount", g.get("GSRef").o(), hpc.o("Count"))
    cgi = g.cast(GIC, g.call("GameplayStatics", "GetGameInstance").o())
    sgi = g.set("GIRef", cgi["AsBP Doboroku Game Instance"])
    mfo = lambda: g.mget(GIC, "MinigameFinalOrder", g.get("GIRef").o()).o()
    clr = g.arr("Array_Clear", TargetArray=mfo())
    l4 = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    add = g.arr("Array_Add", TargetArray=mfo(), NewItem=-1)
    srb = g.set("bReturnToBoard", True)
    g.chain(begin, nosplit, cst)
    g.chain(cst["then"], sgs, hpc, shp, cgi)
    g.chain(cgi["then"], sgi, clr, l4)
    g.chain(l4["LoopBody"], add)
    g.chain(l4["Completed"], srb)

    gs = lambda: g.get("GSRef").o()
    gsv = lambda m: g.mget(GSC, m, gs()).o()

    # ---- Tick 1: first-frame setup (local players for humans, scoring, intro)
    b0 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gs()).o())
    bsu = g.branch(gsv("bSetupComplete"))
    hum = gsv("HumanPlayerCount")
    bmh = g.branch(g.m("Greater_IntInt", A=hum, B=1).o())
    ens = g.me("EnsureLocalPlayer", out="then", PlayerIndex=g.m("Subtract_IntInt", A=gsv("HumanPlayerCount"), B=1).o())
    ssc = g.mset(GSC, "bSetupComplete", gs(), True)
    ini = g.call(GSC, "InitScoring", out="then", self_=gs())
    intro0, intro1 = _show(g, "IntroWidget", 100)
    g.chain(tick, b0)
    g.chain(b0["then"], bsu)
    g.chain(bsu["else"], bmh)
    g.chain(bmh["then"], ens, ssc)
    g.chain(bmh["else"], ssc)
    g.chain(ssc, ini, intro0)

    # ---- Tick 2: intro closed -> HUD + countdown
    bi = g.branch(g.m("BooleanAND", A=g.call("KismetSystemLibrary", "IsValid", Object=g.get("IntroWidget").o()).o(),
                      B=g.m("Not_PreBool", A=gsv("bIntroActive")).o()).o())
    rmi = g.call("Widget", "RemoveFromParent", out="then", self_=g.get("IntroWidget").o())
    nui = g.set("IntroWidget")
    hud0, hud1 = _show(g, "HUDWidget", 5)
    cd0, cd1 = _show(g, "CountdownWidget", 100)
    sft = g.set("StartFlashTimer", g.get("StartFlashTime").o())
    g.chain(bsu["then"], bi)
    g.chain(bi["then"], rmi, nui, hud0)
    g.chain(hud1, cd0)
    g.chain(cd1, sft)

    # ---- Tick 3: keep "スタート！" for StartFlashTime after the countdown, then remove it
    bf = g.branch(g.m("BooleanAND",
                      A=g.m("BooleanAND", A=g.call("KismetSystemLibrary", "IsValid", Object=g.get("CountdownWidget").o()).o(),
                            B=g.m("Not_PreBool", A=gsv("bCountdownActive")).o()).o(),
                      B=g.m("Not_PreBool", A=gsv("bIntroActive")).o()).o())
    dft = g.set("StartFlashTimer", g.m("Subtract_DoubleDouble", A=g.get("StartFlashTimer").o(), B=dt).o())
    bft = g.branch(g.m("LessEqual_DoubleDouble", A=g.get("StartFlashTimer").o(), B=0.0).o())
    rmc = g.call("Widget", "RemoveFromParent", out="then", self_=g.get("CountdownWidget").o())
    nuc = g.set("CountdownWidget")
    g.chain(bi["else"], bf)
    g.chain(sft, bf)
    g.chain(bf["then"], dft, bft)
    g.chain(bft["then"], rmc, nuc)

    # ---- Tick 4: end (time up / all found) -> wait EndDelay -> ranks -> result
    bnf = g.branch(g.m("Not_PreBool", A=gsv("bResultsFinalized")).o())
    bend = g.branch(g.m("BooleanOR", A=gsv("bTimeUp"), B=gsv("bAllFound")).o())
    set_ = g.set("EndTimer", g.m("Add_DoubleDouble", A=g.get("EndTimer").o(), B=dt).o())
    bwait = g.branch(g.m("GreaterEqual_DoubleDouble", A=g.get("EndTimer").o(), B=g.get("EndDelay").o()).o())
    fin = g.call(GSC, "FinalizeRanks", out="then", self_=gs())
    lr = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    rank = g.aget(gsv("FinalRanks"), lr["Index"]).o("Item")
    sr = g.aset(mfo(), g.m("Subtract_IntInt", A=rank, B=1).o(), g.m("Add_IntInt", A=lr["Index"], B=1).o())
    spend = g.mset(GIC, "bMinigameResultPending", g.get("GIRef").o(), True)
    res0, res1 = _show(g, "ResultWidget", 100)
    sshown = g.set("bResultShown", True)
    srt = g.set("ReturnTimer", g.get("ReturnDelay").o())
    for s in (bft["else"], nuc, bf["else"]):
        g.chain(s, bnf)
    g.chain(bnf["then"], bend)
    g.chain(bend["then"], set_, bwait)
    g.chain(bwait["then"], fin, lr)
    g.chain(lr["LoopBody"], sr)
    g.chain(lr["Completed"], spend, res0)
    g.chain(res1, sshown, srt)

    # ---- Tick 5: result shown -> ReturnDelay -> board
    brs = g.branch(g.get("bResultShown").o())
    drt = g.set("ReturnTimer", g.m("Subtract_DoubleDouble", A=g.get("ReturnTimer").o(), B=dt).o())
    brt = g.branch(g.m("LessEqual_DoubleDouble", A=g.get("ReturnTimer").o(), B=0.0).o())
    bret = g.branch(g.get("bReturnToBoard").o())
    sno = g.set("bResultShown", False)
    opn = g.call("GameplayStatics", "OpenLevel", out="then", LevelName="/Game/Maps/Doboroku_Main", bAbsolute=True)
    g.chain(bnf["else"], brs)
    g.chain(brs["then"], drt, brt)
    g.chain(brt["then"], bret)
    g.chain(bret["then"], sno, opn)
    return g.run()
