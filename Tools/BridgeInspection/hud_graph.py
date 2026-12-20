"""WBP_BridgeInspectHUD graph (Construct + Tick). Widgets are gathered into typed arrays in Construct,
so the Tick loops need no casts / name lookups.   import hud_graph as HG; HG.graph()"""
import unreal

import bi_util as U
import gb
from hud_build import BS, W, WC, GSC, COLORS, NDEF

PLATE_CLS = "/Game/UI/WBP_PlayerPlate.WBP_PlayerPlate_C"
ARRAYS = [  # (array var, element class, widget prefix, count)
    ("Plates", PLATE_CLS, "Plate_", 4), ("Rings", "/Script/UMG.Image", "MagRing_", 4),
    ("Handles", "/Script/UMG.Image", "MagHandle_", 4), ("Xs", "/Script/UMG.TextBlock", "MagX_", 4),
    ("Secs", "/Script/UMG.TextBlock", "MagSec_", 4), ("Pops", "/Script/UMG.TextBlock", "Pop_", 4),
    ("Marks", "/Script/UMG.Image", "Mark_", NDEF)]


def _vis(g, widget_src, visible):
    return g.call("Widget", "SetVisibility", out="then", self_=widget_src,
                  InVisibility="HitTestInvisible" if visible else "Collapsed")


def _pos(g, widget_src, vec_src):
    slot = g.call("WidgetLayoutLibrary", "SlotAsCanvasSlot", Widget=widget_src)
    return g.call("CanvasPanelSlot", "SetPosition", out="then", self_=slot.o(), InPosition=vec_src)


def prepare():
    names = [v.variable_name for v in BS.get_blueprint_info(W).variables]
    if "GSRef" not in names:
        U.add_obj_var(W, "GSRef", U.BP + "BP_GS_BridgeInspection.BP_GS_BridgeInspection_C")
    if "PlayerColors" not in names:
        U.add_var(W, "PlayerColors", "LinearColor", "ARRAY")
        BS.set_variable_default_value(W, "PlayerColors", "(%s)" % ",".join(
            "(R=%.3f,G=%.3f,B=%.3f,A=1.0)" % c for c in COLORS))
    for arr, cls, _, _ in ARRAYS:
        if arr not in names:
            U.add_obj_var(W, arr, cls, "ARRAY")
    for n in BS.get_nodes_in_graph(W, "EventGraph") or []:
        if n.node_type != "K2Node_Event":
            BS.delete_node(W, "EventGraph", n.node_id)
    return U.compile_save(W)


def graph():
    prepare()
    g = gb.G(W, "EventGraph", WC)
    ev = {n.node_title.split("\r")[0]: n.node_id for n in BS.get_nodes_in_graph(W, "EventGraph") if n.node_type == "K2Node_Event"}
    construct = gb.N(g, [v for k, v in ev.items() if "Construct" in k and "Pre" not in k][0], "then")
    tick = gb.N(g, [v for k, v in ev.items() if "Tick" in k][0], "then")
    # Construct: GameState + widget arrays
    cst = g.cast(GSC, g.call("GameplayStatics", "GetGameState").o())
    sgs = g.set("GSRef", cst["AsBP GS Bridge Inspection"])
    seq = [sgs]
    for arr, cls, prefix, cnt in ARRAYS:
        seq.append(g.arr("Array_Clear", TargetArray=g.get(arr).o()))
        for k in range(cnt):
            seq.append(g.arr("Array_Add", TargetArray=g.get(arr).o(), NewItem=g.get("%s%d" % (prefix, k)).o()))
    g.chain(construct, cst)
    g.chain(cst["then"], *seq)

    gs = g.get("GSRef").o()
    b0 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gs).o())
    now = g.call("GameplayStatics", "GetTimeSeconds").o()
    # plates
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    setp = g.call(PLATE_CLS, "SetPlate", out="then", self_=g.aget(g.get("Plates").o(), lp["Index"]).o("Item"),
                  PlayerIndex=lp["Index"], Score=g.aget(g.mget(GSC, "PlayerScores", gs).o(), lp["Index"]).o("Item"))
    # time
    tt = g.call("TextBlock", "SetText", out="then", self_=g.get("Txt_Time").o(),
                InText=g.call("KismetTextLibrary", "Conv_IntToText",
                              Value=g.m("FCeil", A=g.mget(GSC, "RemainingTime", gs).o()).o()).o())
    # end text
    ended = g.m("BooleanOR", A=g.mget(GSC, "bTimeUp", gs).o(), B=g.mget(GSC, "bAllFound", gs).o())
    be = g.branch(ended)
    e1 = _vis(g, g.get("Txt_End").o(), True)
    e0 = _vis(g, g.get("Txt_End").o(), False)
    # magnifiers
    lm = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    i = lm["Index"]
    pos = g.aget(g.mget(GSC, "MagPos", gs).o(), i).o("Item")
    stun = g.aget(g.mget(GSC, "MagStun", gs).o(), i).o("Item")
    stunned = g.m("Greater_DoubleDouble", A=stun, B=0).o()
    col = g.m("SelectColor", A=g.m("MakeColor", R=0.55, G=0.55, B=0.55, A=1).o(),
              B=g.aget(g.get("PlayerColors").o(), i).o("Item"), bPickA=stunned).o()

    def add(v, x, y):
        return g.m("Add_Vector2DVector2D", A=v, B=g.m("MakeVector2D", X=x, Y=y).o()).o()

    ring = g.aget(g.get("Rings").o(), i).o("Item")
    handle = g.aget(g.get("Handles").o(), i).o("Item")
    xw = g.aget(g.get("Xs").o(), i).o("Item")
    sw = g.aget(g.get("Secs").o(), i).o("Item")
    p1 = _pos(g, ring, add(pos, -60, -60))
    c1 = g.call("Image", "SetColorAndOpacity", out="then", self_=ring, InColorAndOpacity=col)
    p2 = _pos(g, handle, add(pos, 32, 48))
    c2 = g.call("Image", "SetColorAndOpacity", out="then", self_=handle, InColorAndOpacity=col)
    p3 = _pos(g, xw, add(pos, 52, -95))
    p4 = _pos(g, sw, add(pos, 120, -80))
    st = g.call("TextBlock", "SetText", out="then", self_=sw,
                InText=g.call("KismetTextLibrary", "Conv_IntToText", Value=g.m("FCeil", A=stun).o()).o())
    bs = g.branch(stunned)
    x1, s1 = _vis(g, xw, True), _vis(g, sw, True)
    x0, s0 = _vis(g, xw, False), _vis(g, sw, False)
    # found marks
    dp = g.mget(GSC, "DefPos", gs).o()
    lk = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=dp).o(), B=1).o())
    j = lk["Index"]
    f = g.aget(g.mget(GSC, "DefFoundBy", gs).o(), j).o("Item")
    mark = g.aget(g.get("Marks").o(), j).o("Item")
    bf = g.branch(g.m("GreaterEqual_IntInt", A=f, B=0).o())
    size = g.aget(g.mget(GSC, "CandSize", gs).o(), g.aget(g.mget(GSC, "DefCand", gs).o(), j).o("Item")).o("Item")
    rad = g.m("Add_DoubleDouble", A=g.m("Multiply_DoubleDouble", A=size, B=0.5).o(), B=14).o()
    mpos = g.m("Subtract_Vector2DVector2D", A=g.aget(dp, j).o("Item"), B=g.m("MakeVector2D", X=rad, Y=rad).o()).o()
    mslot = g.call("WidgetLayoutLibrary", "SlotAsCanvasSlot", Widget=mark)
    mp = g.call("CanvasPanelSlot", "SetPosition", out="then", self_=mslot.o(), InPosition=mpos)
    dia = g.m("Multiply_DoubleDouble", A=rad, B=2).o()
    ms = g.call("CanvasPanelSlot", "SetSize", out="then", self_=mslot.o(), InSize=g.m("MakeVector2D", X=dia, Y=dia).o())
    mc = g.call("Image", "SetColorAndOpacity", out="then", self_=mark,
                InColorAndOpacity=g.aget(g.get("PlayerColors").o(), f).o("Item"))
    m1 = _vis(g, mark, True)
    m0 = _vis(g, mark, False)
    # popups (latest find of each player, 1 s, rising 60 px)
    lq = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    q = lq["Index"]
    last = g.aget(g.mget(GSC, "LastFind", gs).o(), q).o("Item")
    age = g.m("Subtract_DoubleDouble", A=now, B=g.aget(g.mget(GSC, "LastFindTime", gs).o(), q).o("Item")).o()
    pop = g.aget(g.get("Pops").o(), q).o("Item")
    bp = g.branch(g.m("BooleanAND", A=g.m("GreaterEqual_IntInt", A=last, B=0).o(), B=g.m("Less_DoubleDouble", A=age, B=1.0).o()).o())
    typ = g.aget(g.mget(GSC, "DefType", gs).o(), last).o("Item")
    txt = g.call("KismetStringLibrary", "Concat_StrStr",
                 A=g.call("KismetStringLibrary", "Concat_StrStr", A=g.aget(g.mget(GSC, "TypeNames", gs).o(), typ).o("Item"), B="！ +").o(),
                 B=g.call("KismetStringLibrary", "Conv_IntToString", InInt=g.aget(g.mget(GSC, "TypePoints", gs).o(), typ).o("Item")).o())
    pt = g.call("TextBlock", "SetText", out="then", self_=pop,
                InText=g.call("KismetTextLibrary", "Conv_StringToText", InString=txt.o()).o())
    ppos = g.m("Add_Vector2DVector2D", A=g.aget(dp, last).o("Item"),
               B=g.m("MakeVector2D", X=-210, Y=g.m("Subtract_DoubleDouble", A=-70, B=g.m("Multiply_DoubleDouble", A=age, B=60).o()).o()).o()).o()
    pp = _pos(g, pop, ppos)
    po = g.call("Widget", "SetRenderOpacity", out="then", self_=pop, InOpacity=g.m("Subtract_DoubleDouble", A=1, B=age).o())
    p1v = _vis(g, pop, True)
    p0v = _vis(g, pop, False)

    g.chain(tick, b0)
    g.chain(b0["then"], lp)
    g.chain(lp["LoopBody"], setp)
    g.chain(lp["Completed"], tt, be)
    g.chain(be["then"], e1, lm)
    g.chain(be["else"], e0, lm)
    g.chain(lm["LoopBody"], p1, c1, p2, c2, p3, p4, st, bs)
    g.chain(bs["then"], x1, s1)
    g.chain(bs["else"], x0, s0)
    g.chain(lm["Completed"], lk)
    g.chain(lk["LoopBody"], bf)
    g.chain(bf["then"], mp, ms, mc, m1)
    g.chain(bf["else"], m0)
    g.chain(lk["Completed"], lq)
    g.chain(lq["LoopBody"], bp)
    g.chain(bp["then"], pt, pp, po, p1v)
    g.chain(bp["else"], p0v)
    return g.run()
