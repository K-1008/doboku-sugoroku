"""WBP_BridgeInspectHUD (bridge inspection, stage 1): widget tree + Tick graph.

Everything is placed in design px (1920x1080, anchors top-left) so the magnifier / defect positions from the
GameState (design px) can be used directly.
    import hud_build as H; H.tree(); H.graph()
Since request 49 (2026-09-28) the widgets live under Root -> FitBox (ScaleBox) -> DesignBox (SizeBox 1920x1080) ->
Design (CanvasPanel), built by hud_fit.apply(). tree() still adds to Root: run hud_fit.apply() again after it.
"""
import unreal

import bi_util as U
import gb

BS = unreal.BlueprintService
WS = unreal.WidgetService
EAL = unreal.EditorAssetLibrary
W = U.UI + "WBP_BridgeInspectHUD"
WC = "WBP_BridgeInspectHUD_C"
GSC = "BP_GS_BridgeInspection_C"
FONT = "/Game/UI/F_RaceJP.F_RaceJP"
COLORS = [(1.0, 0.16, 0.10), (0.15, 0.42, 1.0), (1.0, 0.82, 0.08), (0.18, 0.78, 0.25)]
NDEF = 20


def _w(name):
    return unreal.find_object(None, "%s.WBP_BridgeInspectHUD:WidgetTree.%s" % (W, name))


def _place(name, x, y, w, h):
    s = _w(name).get_editor_property("slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(0, 0)))
    ld.set_editor_property("offsets", unreal.Margin(x, y, w, h))
    s.set_editor_property("layout_data", ld)


def _font(name, size, color=(1, 1, 1), outline=0, just=unreal.TextJustify.CENTER):
    t = _w(name)
    f = t.get_editor_property("font")
    f.set_editor_property("font_object", unreal.load_object(None, FONT))
    f.set_editor_property("size", size)
    if outline:
        o = f.get_editor_property("outline_settings")
        o.set_editor_property("outline_size", outline)
        o.set_editor_property("outline_color", unreal.LinearColor(0.02, 0.02, 0.03, 1))
        f.set_editor_property("outline_settings", o)
    t.set_editor_property("font", f)
    sc = unreal.SlateColor()
    sc.set_editor_property("specified_color", unreal.LinearColor(color[0], color[1], color[2], 1))
    t.set_editor_property("color_and_opacity", sc)
    t.set_editor_property("justification", just)


def _image(name, tex_path, tint=(1, 1, 1, 1)):
    img = _w(name)
    b = img.get_editor_property("brush")
    b.set_editor_property("resource_object", unreal.load_object(None, tex_path))
    img.set_editor_property("brush", b)
    img.set_editor_property("color_and_opacity", unreal.LinearColor(*tint))


def _add(typ, name):
    r = WS.add_component(W, typ, name, "Root")
    if not r.success:
        raise RuntimeError("%s %s: %s" % (typ, name, r.error_message))


def tree():
    if not EAL.does_asset_exist(W):
        f = unreal.WidgetBlueprintFactory()
        f.set_editor_property("parent_class", unreal.UserWidget)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_BridgeInspectHUD", U.UI.rstrip("/"), unreal.WidgetBlueprint, f)
        WS.add_component(W, "CanvasPanel", "Root", "")
    vis = unreal.SlateVisibility
    plates = [(24, 24), (342, 24), (1284, 24), (1602, 24)]
    for i, (x, y) in enumerate(plates):
        _add("WBP_PlayerPlate", "Plate_%d" % i)
        _place("Plate_%d" % i, x, y, 294, 100)
    _add("Image", "Img_Time")
    _place("Img_Time", 790, 24, 339, 120)
    _image("Img_Time", "/Game/UI/Minigame/T_HUD_TimeRemain.T_HUD_TimeRemain")
    _add("TextBlock", "Txt_Time")
    _place("Txt_Time", 953, 54, 76, 55)
    _font("Txt_Time", 30, (0.023, 0.014, 0.008))
    _w("Txt_Time").set_editor_property("text", unreal.Text("60"))
    _add("TextBlock", "Txt_List")
    _place("Txt_List", 0, 978, 1920, 70)
    _font("Txt_List", 30, (1, 1, 1), outline=2)
    _w("Txt_List").set_editor_property("text", unreal.Text("てっきんろしゅつ 8てん　はくり 6てん　ふしょく 6てん　ゆうりせっかい 4てん"))
    ring = U.ROOT + "/UI/T_BI_Ring.T_BI_Ring"
    white = "/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture"
    for j in range(NDEF):
        _add("Image", "Mark_%d" % j)
        _place("Mark_%d" % j, 0, 0, 100, 100)
        _image("Mark_%d" % j, ring)
        _w("Mark_%d" % j).set_editor_property("visibility", vis.COLLAPSED)
    for i in range(4):
        c = COLORS[i]
        _add("Image", "MagHandle_%d" % i)
        _place("MagHandle_%d" % i, 0, 0, 64, 18)
        _image("MagHandle_%d" % i, white, (c[0], c[1], c[2], 1))
        h = _w("MagHandle_%d" % i)
        tr = h.get_editor_property("render_transform")
        tr.set_editor_property("angle", 45.0)
        h.set_editor_property("render_transform", tr)
        _add("Image", "MagRing_%d" % i)
        _place("MagRing_%d" % i, 0, 0, 120, 120)
        _image("MagRing_%d" % i, ring, (c[0], c[1], c[2], 1))
        _add("TextBlock", "MagX_%d" % i)
        _place("MagX_%d" % i, 0, 0, 90, 100)
        _font("MagX_%d" % i, 72, (0.45, 0.45, 0.45), outline=3)
        _w("MagX_%d" % i).set_editor_property("text", unreal.Text("×"))
        _w("MagX_%d" % i).set_editor_property("visibility", vis.COLLAPSED)
        _add("TextBlock", "MagSec_%d" % i)
        _place("MagSec_%d" % i, 0, 0, 60, 70)
        _font("MagSec_%d" % i, 44, (1, 1, 1), outline=3)
        _w("MagSec_%d" % i).set_editor_property("text", unreal.Text("3"))
        _w("MagSec_%d" % i).set_editor_property("visibility", vis.COLLAPSED)
    for i in range(4):
        _add("TextBlock", "Pop_%d" % i)
        _place("Pop_%d" % i, 0, 0, 420, 60)
        _font("Pop_%d" % i, 34, COLORS[i], outline=3)
        _w("Pop_%d" % i).set_editor_property("visibility", vis.COLLAPSED)
    _add("TextBlock", "Txt_End")
    _place("Txt_End", 560, 360, 800, 200)
    _font("Txt_End", 120, (1, 0.95, 0.3), outline=5)
    _w("Txt_End").set_editor_property("text", unreal.Text("おわり！"))
    _w("Txt_End").set_editor_property("visibility", vis.COLLAPSED)
    return U.compile_save(W)


def _name(g, prefix, idx_src):
    s = g.call("KismetStringLibrary", "Concat_StrStr", A=prefix, B=g.call("KismetStringLibrary", "Conv_IntToString", InInt=idx_src).o())
    return g.call("KismetStringLibrary", "Conv_StringToName", InString=s.o()).o()


def _wid(g, prefix, idx_src):
    return g.call("UserWidget", "GetWidgetFromName", Name=_name(g, prefix, idx_src)).o()


def _vis(g, widget_src, visible):
    return g.call("Widget", "SetVisibility", out="then", self_=widget_src,
                  InVisibility="HitTestInvisible" if visible else "Collapsed")


def _pos(g, widget_src, vec_src):
    slot = g.call("WidgetLayoutLibrary", "SlotAsCanvasSlot", Widget=widget_src)
    return g.call("CanvasPanelSlot", "SetPosition", out="then", self_=slot.o(), InPosition=vec_src)


def graph():
    names = [v.variable_name for v in BS.get_blueprint_info(W).variables]
    if "GSRef" not in names:
        U.add_obj_var(W, "GSRef", U.BP + "BP_GS_BridgeInspection.BP_GS_BridgeInspection_C")
    if "PlayerColors" not in names:
        U.add_var(W, "PlayerColors", "LinearColor", "ARRAY")
        BS.set_variable_default_value(W, "PlayerColors", "(%s)" % ",".join(
            "(R=%.3f,G=%.3f,B=%.3f,A=1.0)" % c for c in COLORS))
    U.compile_save(W)
    for n in BS.get_nodes_in_graph(W, "EventGraph") or []:
        if n.node_type != "K2Node_Event":
            BS.delete_node(W, "EventGraph", n.node_id)
    g = gb.G(W, "EventGraph", WC)
    ev = {n.node_title.split("\r")[0]: n.node_id for n in BS.get_nodes_in_graph(W, "EventGraph") if n.node_type == "K2Node_Event"}
    construct = gb.N(g, [v for k, v in ev.items() if "Construct" in k and "Pre" not in k][0], "then")
    tick = gb.N(g, [v for k, v in ev.items() if "Tick" in k][0], "then")
    cst = g.cast(GSC, g.call("GameplayStatics", "GetGameState").o())
    sgs = g.set("GSRef", cst["AsBP GS Bridge Inspection"])
    g.chain(construct, cst)
    g.chain(cst["then"], sgs)

    gs = g.get("GSRef").o()
    b0 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gs).o())
    now = g.call("GameplayStatics", "GetTimeSeconds").o()
    # plates
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    plate = g.cast("WBP_PlayerPlate_C", _wid(g, "Plate_", lp["Index"]))
    setp = g.call("WBP_PlayerPlate_C", "SetPlate", out="then", self_=plate["AsWBP Player Plate"], PlayerIndex=lp["Index"],
                  Score=g.aget(g.mget(GSC, "PlayerScores", gs).o(), lp["Index"]).o("Item"))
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

    ring = _wid(g, "MagRing_", i)
    handle = _wid(g, "MagHandle_", i)
    p1 = _pos(g, ring, add(pos, -60, -60))
    ring_cast = g.cast("Image", ring)
    c1 = g.call("Image", "SetColorAndOpacity", out="then", self_=ring_cast["AsImage"], InColorAndOpacity=col)
    p2 = _pos(g, handle, add(pos, 32, 48))
    hand_cast = g.cast("Image", handle)
    c2 = g.call("Image", "SetColorAndOpacity", out="then", self_=hand_cast["AsImage"], InColorAndOpacity=col)
    xw = _wid(g, "MagX_", i)
    sw = _wid(g, "MagSec_", i)
    p3 = _pos(g, xw, add(pos, 52, -95))
    p4 = _pos(g, sw, add(pos, 120, -80))
    sec_cast = g.cast("TextBlock", sw)
    st = g.call("TextBlock", "SetText", out="then", self_=sec_cast["AsText Block"],
                InText=g.call("KismetTextLibrary", "Conv_IntToText", Value=g.m("FCeil", A=stun).o()).o())
    bs = g.branch(stunned)
    x1, s1 = _vis(g, xw, True), _vis(g, sw, True)
    x0, s0 = _vis(g, xw, False), _vis(g, sw, False)
    # found marks
    dp = g.mget(GSC, "DefPos", gs).o()
    lk = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=dp).o(), B=1).o())
    j = lk["Index"]
    f = g.aget(g.mget(GSC, "DefFoundBy", gs).o(), j).o("Item")
    mark = _wid(g, "Mark_", j)
    bf = g.branch(g.m("GreaterEqual_IntInt", A=f, B=0).o())
    size = g.aget(g.mget(GSC, "CandSize", gs).o(), g.aget(g.mget(GSC, "DefCand", gs).o(), j).o("Item")).o("Item")
    rad = g.m("Add_DoubleDouble", A=g.m("Multiply_DoubleDouble", A=size, B=0.5).o(), B=14).o()
    mpos = g.m("Subtract_Vector2DVector2D", A=g.aget(dp, j).o("Item"), B=g.m("MakeVector2D", X=rad, Y=rad).o()).o()
    mslot = g.call("WidgetLayoutLibrary", "SlotAsCanvasSlot", Widget=mark)
    mp = g.call("CanvasPanelSlot", "SetPosition", out="then", self_=mslot.o(), InPosition=mpos)
    dia = g.m("Multiply_DoubleDouble", A=rad, B=2).o()
    ms = g.call("CanvasPanelSlot", "SetSize", out="then", self_=mslot.o(), InSize=g.m("MakeVector2D", X=dia, Y=dia).o())
    mark_cast = g.cast("Image", mark)
    mc = g.call("Image", "SetColorAndOpacity", out="then", self_=mark_cast["AsImage"],
                InColorAndOpacity=g.aget(g.get("PlayerColors").o(), f).o("Item"))
    m1 = _vis(g, mark, True)
    m0 = _vis(g, mark, False)
    # popups (latest find of each player, 1 s, rising 60 px)
    lq = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    q = lq["Index"]
    last = g.aget(g.mget(GSC, "LastFind", gs).o(), q).o("Item")
    age = g.m("Subtract_DoubleDouble", A=now, B=g.aget(g.mget(GSC, "LastFindTime", gs).o(), q).o("Item")).o()
    pop = _wid(g, "Pop_", q)
    bp = g.branch(g.m("BooleanAND", A=g.m("GreaterEqual_IntInt", A=last, B=0).o(), B=g.m("Less_DoubleDouble", A=age, B=1.0).o()).o())
    typ = g.aget(g.mget(GSC, "DefType", gs).o(), last).o("Item")
    txt = g.call("KismetStringLibrary", "Concat_StrStr",
                 A=g.call("KismetStringLibrary", "Concat_StrStr", A=g.aget(g.mget(GSC, "TypeNames", gs).o(), typ).o("Item"), B="！ +").o(),
                 B=g.call("KismetStringLibrary", "Conv_IntToString", InInt=g.aget(g.mget(GSC, "TypePoints", gs).o(), typ).o("Item")).o())
    pop_cast = g.cast("TextBlock", pop)
    pt = g.call("TextBlock", "SetText", out="then", self_=pop_cast["AsText Block"],
                InText=g.call("KismetTextLibrary", "Conv_StringToText", InString=txt.o()).o())
    ppos = g.m("Add_Vector2DVector2D", A=g.aget(dp, last).o("Item"),
               B=g.m("MakeVector2D", X=-210, Y=g.m("Subtract_DoubleDouble", A=-70, B=g.m("Multiply_DoubleDouble", A=age, B=60).o()).o()).o()).o()
    pp = _pos(g, pop, ppos)
    po = g.call("Widget", "SetRenderOpacity", out="then", self_=pop, InOpacity=g.m("Subtract_DoubleDouble", A=1, B=age).o())
    p1v = _vis(g, pop, True)
    p0v = _vis(g, pop, False)

    g.chain(tick, b0)
    g.chain(b0["then"], lp)
    g.chain(lp["LoopBody"], plate)
    g.chain(plate["then"], setp)
    g.chain(lp["Completed"], tt, be)
    g.chain(be["then"], e1, lm)
    g.chain(be["else"], e0, lm)
    g.chain(lm["LoopBody"], p1, ring_cast)
    g.chain(ring_cast["then"], c1, p2, hand_cast)
    g.chain(hand_cast["then"], c2, p3, p4, sec_cast)
    g.chain(sec_cast["then"], st, bs)
    g.chain(bs["then"], x1, s1)
    g.chain(bs["else"], x0, s0)
    g.chain(lm["Completed"], lk)
    g.chain(lk["LoopBody"], bf)
    g.chain(bf["then"], mp, ms, mark_cast)
    g.chain(mark_cast["then"], mc, m1)
    g.chain(bf["else"], m0)
    g.chain(lk["Completed"], lq)
    g.chain(lq["LoopBody"], bp)
    g.chain(bp["then"], pop_cast)
    g.chain(pop_cast["then"], pt, pp, po, p1v)
    g.chain(bp["else"], p0v)
    return g.run()
