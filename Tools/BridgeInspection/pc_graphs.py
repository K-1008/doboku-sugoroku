"""BP_BridgeInspectionPC: input -> GameState, fixed camera view target (bridge inspection, stage 1)."""
import unreal

import bi_util as U
import gb

BS = unreal.BlueprintService
PC = U.BP + "BP_BridgeInspectionPC"
PCC = "BP_BridgeInspectionPC_C"
GSC = "BP_GS_BridgeInspection_C"
GS_REF = U.BP + "BP_GS_BridgeInspection.BP_GS_BridgeInspection_C"
IA_MOVE = U.ROOT + "/Input/IA_BI_Move.IA_BI_Move"
IA_INSPECT = U.ROOT + "/Input/IA_BI_Inspect.IA_BI_Inspect"
IMC = U.ROOT + "/Input/IMC_BridgeInspect.IMC_BridgeInspect"


def prepare():
    names = [v.variable_name for v in BS.get_blueprint_info(PC).variables]
    if "HUDRef" in names:
        U.et("remove_variable", {"blueprint": U.ref(PC), "name": "HUDRef"})
    for n in BS.get_nodes_in_graph(PC, "EventGraph") or []:
        if n.node_type != "K2Node_Event":
            BS.delete_node(PC, "EventGraph", n.node_id)
    if "CamRef" not in names:
        U.add_obj_var(PC, "CamRef", "/Script/Engine.CameraActor")
    if "GSRef" not in names:
        U.add_obj_var(PC, "GSRef", GS_REF)
    if "bInputReady" not in names:
        U.add_var(PC, "bInputReady", "bool")
    return U.compile_save(PC)


def build():
    g = gb.G(PC, "EventGraph", PCC)
    ev = {n.node_title.split("\r")[0]: n.node_id for n in BS.get_nodes_in_graph(PC, "EventGraph") if n.node_type == "K2Node_Event"}
    begin = gb.N(g, [v for k, v in ev.items() if "BeginPlay" in k][0], "then")
    tick = gb.N(g, [v for k, v in ev.items() if "Tick" in k][0], "then")
    selfn = g.key("NODE K2Node_Self", out="self")
    sub_id = BS.create_node_by_key(PC, "EventGraph", "SPAWN K2Node_GetSubsystemFromPC|EnhancedInputLocalPlayerSubsystem を取得", 0, 0)
    sub = gb.N(g, sub_id, "ReturnValue")
    g.wire(sub, {"PlayerController": selfn.o("self")})
    # BeginPlay: GameState, camera.  Index + input mapping are set on the first Tick that has a local player
    # (request 43): a PC made by CreateLocalPlayer during play runs BeginPlay inside GameMode->Login, BEFORE
    # SetPlayer, so its controller id is -1 there and GetSubsystemFromPC returns None (engine LevelActor.cpp).
    # NOTE build_graph drops the MappingContext object default: set it afterwards with set_node_pin_value.
    lid = g.call("GameplayStatics", "GetPlayerControllerID", Player=selfn.o("self"))
    sidx = g.set("PlayerIndex", lid.o())
    amc = g.call("EnhancedInputSubsystemInterface", "AddMappingContext", out="then", self_=sub.o(), MappingContext=IMC, Priority=0)
    cst = g.cast(GSC, g.call("GameplayStatics", "GetGameState").o())
    sgs = g.set("GSRef", cst["AsBP GS Bridge Inspection"])
    gall = g.call("GameplayStatics", "GetAllActorsOfClass", out="OutActors", ActorClass="/Script/Engine.CameraActor")
    scam = g.set("CamRef", g.aget(gall.o("OutActors"), 0).o("Item"))
    svt = g.call("PlayerController", "SetViewTargetWithBlend", out="then", self_=selfn.o("self"), NewViewTarget=g.get("CamRef").o(), BlendTime=0)
    g.chain(begin, cst)
    g.chain(cst["then"], sgs, gall, scam, svt)
    # Tick: one-time input setup once the local player exists (request 35/43), then keep the fixed camera
    rdy = g.branch(g.m("BooleanAND", A=g.m("Not_PreBool", A=g.get("bInputReady").o()).o(),
                       B=g.m("GreaterEqual_IntInt", A=lid.o(), B=0).o()))
    srdy = g.set("bInputReady", True)
    gim = g.call("WidgetBlueprintLibrary", "SetInputMode_GameOnly", out="then", PlayerController=selfn.o("self"))
    cam = g.get("CamRef")
    ok = g.m("BooleanAND", A=g.call("KismetSystemLibrary", "IsValid", Object=cam.o()).o(),
             B=g.m("NotEqual_ObjectObject", A=g.call("Controller", "GetViewTarget", self_=selfn.o("self")).o(), B=cam.o()).o())
    bt = g.branch(ok)
    svt2 = g.call("PlayerController", "SetViewTargetWithBlend", out="then", self_=selfn.o("self"), NewViewTarget=cam.o(), BlendTime=0)
    g.chain(tick, rdy)
    g.chain(rdy["then"], sidx, amc, srdy, gim, bt)
    g.chain(rdy["else"], bt)
    g.chain(bt["then"], svt2)
    # input
    gsv = g.get("GSRef")
    mv = g._add("input_action", {"action": IA_MOVE}, {}, "Triggered")
    mi = g.mget(GSC, "MagInput", gsv.o())
    set1 = g.aset(mi.o(), g.get("PlayerIndex").o(), mv["ActionValue"])
    set0 = g.aset(g.mget(GSC, "MagInput", gsv.o()).o(), g.get("PlayerIndex").o(), g.m("MakeVector2D", X=0, Y=0).o())
    vg1 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gsv.o()).o())
    vg2 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gsv.o()).o())
    g.chain(mv["Triggered"], vg1)
    g.chain(vg1["then"], set1)
    g.chain(mv["Completed"], vg2)
    g.chain(vg2["then"], set0)
    ins = g._add("input_action", {"action": IA_INSPECT}, {}, "Started")
    vg3 = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=gsv.o()).o())
    bi = g.branch(g.mget(GSC, "bIntroActive", gsv.o()).o())
    close = g.call(GSC, "CloseIntro", out="then", self_=gsv.o())
    tryi = g.call(GSC, "TryInspect", out="then", self_=gsv.o(), P=g.get("PlayerIndex").o())
    g.chain(ins["Started"], vg3)
    g.chain(vg3["then"], bi)
    g.chain(bi["then"], close)
    g.chain(bi["else"], tryi)
    return g.run()
