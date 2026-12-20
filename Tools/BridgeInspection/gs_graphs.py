"""BP_GS_BridgeInspection graphs (bridge inspection minigame, stage 1).

    import gs_graphs as GG
    GG.build_all()        # (re)creates every function below, wires CloseIntro / Tick, compiles

Design px space (1920x1080) for magnifiers and defects; world placement uses PxToCm / CamZ.
"""
import unreal

import bi_util as U
import gb

BS = unreal.BlueprintService
GS = U.BP + "BP_GS_BridgeInspection"
GSC = "BP_GS_BridgeInspection_C"
SND_OK = "/Game/Audio/SE/Quiz/SE_Quiz_Correct.SE_Quiz_Correct"
SND_NG = "/Game/Audio/SE/Quiz/SE_Quiz_Wrong.SE_Quiz_Wrong"

FUNCS = {
    "ClearDefs": ([], []),
    "AddDef": ([("Cand", "int"), ("Mat", "int"), ("K", "int")], []),
    "PickSet": ([("Mat", "int"), ("Need", "int")], [("R", "bool")]),
    "LayoutDefects": ([], []),
    "PlaceDefects": ([], []),
    "HitDefect": ([("P", "int"), ("J", "int")], []),
    "TryInspect": ([("P", "int")], []),
    "CPUChoose": ([("I", "int")], []),
    "CPUStep": ([("I", "int"), ("Dt", "float")], []),
    "UpdatePlayers": ([("Dt", "float")], []),
}


def fresh(name):
    if not BS.function_exists(GS, name):
        ins, outs = FUNCS[name]
        U.add_fn(GS, name, ins, outs)
    else:
        for n in BS.get_nodes_in_graph(GS, name) or []:
            if n.node_type not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
                BS.delete_node(GS, name, n.node_id)
    return gb.G(GS, name, GSC)


def clamp_mag(g, v):
    """Vector2D clamped to x 0..1920, y 150..MagMaxY (request 58: 850, was 950; lowest defect centre is y 810)"""
    b = g.m("BreakVector2D", InVec=v)
    return g.m("MakeVector2D", X=g.m("FClamp", Value=b["X"], Min=0, Max=1920),
               Y=g.m("FClamp", Value=b["Y"], Min=150, Max=g.get("MagMaxY").o()))


def f_cleardefs():
    g = fresh("ClearDefs")
    nodes = [g.arr("Array_Clear", TargetArray=g.get(v).o()) for v in ("DefCand", "DefPos", "DefType", "DefFoundBy", "DefFoundTime")]
    g.chain(g.entry, *nodes)
    return g.run()


def f_adddef():
    g = fresh("AddDef")
    e = g.entry
    k = e["K"]
    t = g.m("SelectInt", A=2,
            B=g.m("SelectInt", A=0, B=g.m("SelectInt", A=1, B=3, bPickA=g.m("Less_IntInt", A=k, B=10)),
                  bPickA=g.m("Less_IntInt", A=k, B=5)),
            bPickA=g.m("EqualEqual_IntInt", A=e["Mat"], B=1))
    a1 = g.arr("Array_Add", TargetArray=g.get("DefCand").o(), NewItem=e["Cand"])
    a2 = g.arr("Array_Add", TargetArray=g.get("DefPos").o(), NewItem=g.aget(g.get("CandPos").o(), e["Cand"]).o("Item"))
    a3 = g.arr("Array_Add", TargetArray=g.get("DefType").o(), NewItem=t)
    a4 = g.arr("Array_Add", TargetArray=g.get("DefFoundBy").o(), NewItem=-1)
    a5 = g.arr("Array_Add", TargetArray=g.get("DefFoundTime").o(), NewItem=0.0)
    g.chain(e, a1, a2, a3, a4, a5)
    return g.run()


def f_pickset():
    g = fresh("PickSet")
    e = g.entry
    clr = g.arr("Array_Clear", TargetArray=g.get("ScratchList").o())
    cm = g.get("CandMat")
    l1 = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=cm.o()), B=1))
    b1 = g.branch(g.m("EqualEqual_IntInt", A=g.aget(cm.o(), l1["Index"]).o("Item"), B=e["Mat"]))
    add = g.arr("Array_Add", TargetArray=g.get("ScratchList").o(), NewItem=l1["Index"])
    shuf = g.arr("Array_Shuffle", TargetArray=g.get("ScratchList").o())
    s0 = g.set("ScratchCount", 0)
    sl = g.get("ScratchList")
    l2 = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=sl.o()), B=1))
    b2 = g.branch(g.m("Less_IntInt", A=g.get("ScratchCount").o(), B=e["Need"]))
    cand = g.aget(sl.o(), l2["Index"]).o("Item")
    far = g.me("IsFar", out="R", P=g.aget(g.get("CandPos").o(), cand).o("Item"))
    b3 = g.branch(far.o("R"))
    ad = g.me("AddDef", Cand=cand, Mat=e["Mat"], K=g.get("ScratchCount").o())
    inc = g.set("ScratchCount", g.m("Add_IntInt", A=g.get("ScratchCount").o(), B=1))
    g.chain(e, clr, l1)
    g.chain(l1["LoopBody"], b1)
    g.chain(b1["then"], add)
    g.chain(l1["Completed"], shuf, s0, l2)
    g.chain(l2["LoopBody"], b2)
    g.chain(b2["then"], far, b3)
    g.chain(b3["then"], ad, inc)
    g.chain(l2["Completed"], g.result)
    g.ret(R=g.m("GreaterEqual_IntInt", A=g.get("ScratchCount").o(), B=e["Need"]))
    return g.run()


def _log(g, parts):
    """PrintString to the log only; parts: list of str literals or (Src, kind) where kind in int/bool"""
    cur = None
    for p in parts:
        if isinstance(p, tuple):
            src, kind = p
            fn = {"int": "Conv_IntToString", "bool": "Conv_BoolToString"}[kind]
            piece = g.call("KismetStringLibrary", fn, **({"InInt": src} if kind == "int" else {"InBool": src}))
            piece = piece.o()
        else:
            piece = p
        if cur is None:
            cur = g.call("KismetStringLibrary", "Concat_StrStr", A="", B=piece)
        else:
            cur = g.call("KismetStringLibrary", "Concat_StrStr", A=cur.o(), B=piece)
    return g.call("KismetSystemLibrary", "PrintString", out="then", InString=cur.o(), bPrintToScreen=False,
                  bPrintToLog=True, Duration=5.0)


def f_layout():
    g = fresh("LayoutDefects")
    e = g.entry
    s0 = g.set("LayoutAttempts", 0)
    s1 = g.set("bLayoutOK", False)
    cond = g.m("BooleanAND", A=g.m("Not_PreBool", A=g.get("bLayoutOK").o()),
               B=g.m("Less_IntInt", A=g.get("LayoutAttempts").o(), B=g.get("MaxLayoutAttempts").o()))
    wl = g.macro("WhileLoop", Condition=cond)
    inc = g.set("LayoutAttempts", g.m("Add_IntInt", A=g.get("LayoutAttempts").o(), B=1))
    clr = g.me("ClearDefs")
    p1 = g.me("PickSet", out="R", Mat=1, Need=5)
    b1 = g.branch(p1.o("R"))
    p2 = g.me("PickSet", out="R", Mat=0, Need=15)
    ok = g.set("bLayoutOK", p2.o("R"))
    log = _log(g, ["[BridgeInspection] layout attempts=", (g.get("LayoutAttempts").o(), "int"),
                   " ok=", (g.get("bLayoutOK").o(), "bool"),
                   " defects=", (g.arr("Array_Length", TargetArray=g.get("DefPos").o()).o(), "int"),
                   " candidates=", (g.arr("Array_Length", TargetArray=g.get("CandPos").o()).o(), "int")])
    b2 = g.branch(g.get("bLayoutOK").o())
    warn = g.call("KismetSystemLibrary", "PrintString", out="then",
                  InString="[BridgeInspection] WARNING: layout failed 100 times, starting with the defects placed so far",
                  bPrintToScreen=False, bPrintToLog=True)
    place = g.me("PlaceDefects")
    g.chain(e, s0, s1, wl)
    g.chain(wl["LoopBody"], inc, clr, p1, b1)
    g.chain(b1["then"], p2, ok)
    g.chain(wl["Completed"], log, b2)
    g.chain(b2["then"], place)
    g.chain(b2["else"], warn, place)
    return g.run()


def f_place():
    g = fresh("PlaceDefects")
    e = g.entry
    ga = g.call("GameplayStatics", "GetAllActorsOfClassWithTag", out="OutActors",
                ActorClass="/Script/Engine.StaticMeshActor", Tag="BIDefect")
    sa = g.set("DefActors", ga.o("OutActors"))
    acts = g.get("DefActors")
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=acts.o()), B=1))
    i = lp["Index"]
    a = g.aget(acts.o(), i).o("Item")
    br = g.branch(g.m("Less_IntInt", A=i, B=g.arr("Array_Length", TargetArray=g.get("DefPos").o())))
    c = g.aget(g.get("DefCand").o(), i).o("Item")
    p = g.m("BreakVector2D", InVec=g.aget(g.get("DefPos").o(), i).o("Item"))
    s = g.get("PxToCm").o()
    X = g.m("Multiply_DoubleDouble", A=g.m("Subtract_DoubleDouble", A=p["X"], B=960).o(), B=s)
    Y = g.m("Add_DoubleDouble", A=g.aget(g.get("CandY").o(), c).o("Item"), B=5)
    Z = g.m("Subtract_DoubleDouble", A=g.get("CamZ").o(), B=g.m("Multiply_DoubleDouble", A=g.m("Subtract_DoubleDouble", A=p["Y"], B=540).o(), B=s))
    loc = g.m("MakeVector", X=X, Y=Y, Z=Z)
    # request 36: picture square = CandSize px; efflorescence is drawn 1.1x (TypeSizeDiv = 100 / scale per type)
    tsd = g.aget(g.get("TypeSizeDiv").o(), g.aget(g.get("DefType").o(), i).o("Item")).o("Item")
    sc = g.m("Divide_DoubleDouble", A=g.m("Multiply_DoubleDouble", A=g.aget(g.get("CandSize").o(), c).o("Item"), B=s).o(), B=tsd)
    setloc = g.call("Actor", "K2_SetActorLocation", out="then", self_=a, NewLocation=loc, bSweep=False, bTeleport=True)
    setsc = g.call("Actor", "SetActorScale3D", out="then", self_=a, NewScale3D=g.m("MakeVector", X=sc, Y=sc, Z=1))
    comp = g.mget("StaticMeshActor", "StaticMeshComponent", a)
    mi = g.aget(g.get("DefectMIs").o(), g.aget(g.get("DefType").o(), i).o("Item")).o("Item")
    setm = g.call("PrimitiveComponent", "SetMaterial", out="then", self_=comp.o(), ElementIndex=0, Material=mi)
    show = g.call("Actor", "SetActorHiddenInGame", out="then", self_=a, bNewHidden=False)
    hide = g.call("Actor", "SetActorHiddenInGame", out="then", self_=a, bNewHidden=True)
    n = g.arr("Array_Length", TargetArray=g.get("DefPos").o())
    r1 = g.set("RemainingDefects", n.o())
    r2 = g.set("TotalDefects", n.o())
    r3 = g.set("bAllFound", False)
    lt = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    th = g.aset(g.get("CPUThink").o(), lt["Index"], g.m("RandomFloatInRange", Min=3.0, Max=5.0).o())
    g.chain(e, ga, sa, lp)
    g.chain(lp["LoopBody"], br)
    g.chain(br["then"], setloc, setsc, setm, show)
    g.chain(br["else"], hide)
    g.chain(lp["Completed"], r1, r2, r3, lt)
    g.chain(lt["LoopBody"], th)
    return g.run()


def f_hit():
    g = fresh("HitDefect")
    e = g.entry
    s1 = g.aset(g.get("DefFoundBy").o(), e["J"], e["P"])
    s2 = g.aset(g.get("DefFoundTime").o(), e["J"], g.call("GameplayStatics", "GetTimeSeconds").o())
    pts = g.aget(g.get("TypePoints").o(), g.aget(g.get("DefType").o(), e["J"]).o("Item")).o("Item")
    add = g.me("AddScore", PlayerIndex=e["P"], Points=pts)
    dec = g.set("RemainingDefects", g.m("Subtract_IntInt", A=g.get("RemainingDefects").o(), B=1))
    snd = g.call("GameplayStatics", "PlaySound2D", out="then", Sound=SND_OK, VolumeMultiplier=1.0)
    lf = g.aset(g.get("LastFind").o(), e["P"], e["J"])
    lt = g.aset(g.get("LastFindTime").o(), e["P"], g.call("GameplayStatics", "GetTimeSeconds").o())
    br = g.branch(g.m("LessEqual_IntInt", A=g.get("RemainingDefects").o(), B=0))
    done = g.set("bAllFound", True)
    g.chain(e, s1, s2, add, dec, snd, lf, lt, br)
    g.chain(br["then"], done)
    return g.run()


def f_try():
    g = fresh("TryInspect")
    e = g.entry
    P = e["P"]
    ok = g.m("BooleanAND", A=g.m("BooleanAND", A=g.get("bGameActive").o(), B=g.m("Not_PreBool", A=g.get("bTimeUp").o())).o(),
             B=g.m("Not_PreBool", A=g.get("bAllFound").o()))
    b0 = g.branch(ok)
    b1 = g.branch(g.m("LessEqual_DoubleDouble", A=g.aget(g.get("MagStun").o(), P).o("Item"), B=0))
    s1 = g.set("ScratchBest", -1)
    s2 = g.set("ScratchBestD", g.m("Add_DoubleDouble", A=g.get("HitRadius").o(), B=0.01))
    s3 = g.set("ScratchAny", False)
    dp = g.get("DefPos")
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=dp.o()), B=1))
    j = lp["Index"]
    d = g.m("Distance2D", V1=g.aget(g.get("MagPos").o(), P).o("Item"), V2=g.aget(dp.o(), j).o("Item"))
    bi = g.branch(g.m("LessEqual_DoubleDouble", A=d, B=g.get("HitRadius").o()))
    bu = g.branch(g.m("Less_IntInt", A=g.aget(g.get("DefFoundBy").o(), j).o("Item"), B=0))
    bc = g.branch(g.m("Less_DoubleDouble", A=d, B=g.get("ScratchBestD").o()))
    sb = g.set("ScratchBest", j)
    sd = g.set("ScratchBestD", d)
    sa = g.set("ScratchAny", True)
    bh = g.branch(g.m("GreaterEqual_IntInt", A=g.get("ScratchBest").o(), B=0))
    hit = g.me("HitDefect", P=P, J=g.get("ScratchBest").o())
    ba = g.branch(g.get("ScratchAny").o())
    stun = g.aset(g.get("MagStun").o(), P, g.get("StunTime").o())
    snd = g.call("GameplayStatics", "PlaySound2D", out="then", Sound=SND_NG, VolumeMultiplier=0.25)
    g.chain(e, b0)
    g.chain(b0["then"], b1)
    g.chain(b1["then"], s1, s2, s3, lp)
    g.chain(lp["LoopBody"], bi)
    g.chain(bi["then"], bu)
    g.chain(bu["then"], bc)
    g.chain(bc["then"], sb, sd)
    g.chain(bu["else"], sa)
    g.chain(lp["Completed"], bh)
    g.chain(bh["then"], hit)
    g.chain(bh["else"], ba)
    g.chain(ba["else"], stun, snd)
    return g.run()


def f_choose():
    g = fresh("CPUChoose")
    e = g.entry
    I = e["I"]
    clr = g.arr("Array_Clear", TargetArray=g.get("ScratchList").o())
    fb = g.get("DefFoundBy")
    l1 = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=fb.o()), B=1))
    b1 = g.branch(g.m("Less_IntInt", A=g.aget(fb.o(), l1["Index"]).o("Item"), B=0))
    add = g.arr("Array_Add", TargetArray=g.get("ScratchList").o(), NewItem=l1["Index"])
    sl = g.get("ScratchList")
    n = g.arr("Array_Length", TargetArray=sl.o())
    b2 = g.branch(g.m("Greater_IntInt", A=n, B=0))
    none = g.aset(g.get("CPUTarget").o(), I, -1)
    shuf = g.arr("Array_Shuffle", TargetArray=g.get("ScratchList").o())
    b3 = g.branch(g.m("Less_DoubleDouble", A=g.m("RandomFloat").o(), B=0.6))
    # highest points (random among ties thanks to the shuffle)
    s0 = g.set("ScratchBest", g.aget(sl.o(), 0).o("Item"))
    l2 = g.macro("ForLoop", FirstIndex=0, LastIndex=g.m("Subtract_IntInt", A=g.arr("Array_Length", TargetArray=sl.o()), B=1))
    cand = g.aget(sl.o(), l2["Index"]).o("Item")

    def pts(idx):
        return g.aget(g.get("TypePoints").o(), g.aget(g.get("DefType").o(), idx).o("Item")).o("Item")

    b4 = g.branch(g.m("Greater_IntInt", A=pts(cand), B=pts(g.get("ScratchBest").o())))
    s1 = g.set("ScratchBest", cand)
    # random unfound
    sr = g.set("ScratchBest", g.aget(sl.o(), g.m("RandomInteger", Max=g.arr("Array_Length", TargetArray=sl.o())).o()).o("Item"))
    # aim
    st = g.aset(g.get("CPUTarget").o(), I, g.get("ScratchBest").o())
    sbend = g.aset(g.get("CPUBend").o(), I, g.m("RandomFloatInRange", Min=-35, Max=35).o())
    b5 = g.branch(g.m("Less_DoubleDouble", A=g.m("RandomFloat").o(), B=0.1))
    tgt = g.aget(g.get("DefPos").o(), g.get("ScratchBest").o()).o("Item")
    off = g.m("GetRotated2D", A=g.m("MakeVector2D", X=150, Y=0).o(), AngleDeg=g.m("RandomFloatInRange", Min=0, Max=360).o())
    aim_off = g.aset(g.get("CPUAim").o(), I, clamp_mag(g, g.m("Add_Vector2DVector2D", A=tgt, B=off.o()).o()).o())
    aim = g.aset(g.get("CPUAim").o(), I, tgt)
    g.chain(e, clr, l1)
    g.chain(l1["LoopBody"], b1)
    g.chain(b1["then"], add)
    g.chain(l1["Completed"], b2)
    g.chain(b2["else"], none)
    g.chain(b2["then"], shuf, b3)
    g.chain(b3["then"], s0, l2)
    g.chain(l2["LoopBody"], b4)
    g.chain(b4["then"], s1)
    g.chain(l2["Completed"], st)
    g.chain(b3["else"], sr, st)
    g.chain(st, sbend, b5)
    g.chain(b5["then"], aim_off)
    g.chain(b5["else"], aim)
    return g.run()


def f_step():
    g = fresh("CPUStep")
    e = g.entry
    I, Dt = e["I"], e["Dt"]
    th = g.aget(g.get("CPUThink").o(), I).o("Item")
    b0 = g.branch(g.m("Greater_DoubleDouble", A=th, B=0))
    dec = g.aset(g.get("CPUThink").o(), I, g.m("Subtract_DoubleDouble", A=th, B=Dt).o())
    t = g.aget(g.get("CPUTarget").o(), I).o("Item")
    b1 = g.branch(g.m("GreaterEqual_IntInt", A=t, B=0))
    b2 = g.branch(g.m("Less_IntInt", A=g.aget(g.get("DefFoundBy").o(), t).o("Item"), B=0))
    ch = g.me("CPUChoose", I=I)
    b3 = g.branch(g.m("GreaterEqual_IntInt", A=g.aget(g.get("CPUTarget").o(), I).o("Item"), B=0))
    aim = g.aget(g.get("CPUAim").o(), I).o("Item")
    pos = g.aget(g.get("MagPos").o(), I).o("Item")
    dv = g.m("Subtract_Vector2DVector2D", A=aim, B=pos)
    dist = g.m("VSize2D", A=dv.o())
    step = g.m("Multiply_DoubleDouble", A=g.get("CPUSpeed").o(), B=Dt)
    b4 = g.branch(g.m("LessEqual_DoubleDouble", A=dist.o(), B=step.o()))
    arrive = g.aset(g.get("MagPos").o(), I, aim)
    press = g.me("TryInspect", P=I)
    reset = g.aset(g.get("CPUTarget").o(), I, -1)
    think = g.aset(g.get("CPUThink").o(), I, g.m("RandomFloatInRange", Min=3.0, Max=5.0).o())
    ang = g.m("Multiply_DoubleDouble", A=g.aget(g.get("CPUBend").o(), I).o("Item"),
              B=g.m("FClamp", Value=g.m("Divide_DoubleDouble", A=dist.o(), B=350).o(), Min=0, Max=1).o())
    dirv = g.m("GetRotated2D", A=g.m("Normal2D", A=dv.o(), Tolerance=0.0001).o(), AngleDeg=ang.o())
    newp = clamp_mag(g, g.m("Add_Vector2DVector2D", A=pos, B=g.m("Multiply_Vector2DFloat", A=dirv.o(), B=step.o()).o()).o())
    move = g.aset(g.get("MagPos").o(), I, newp.o())
    g.chain(e, b0)
    g.chain(b0["then"], dec)
    g.chain(b0["else"], b1)
    g.chain(b1["then"], b2)
    g.chain(b2["then"], b3)
    g.chain(b2["else"], ch)
    g.chain(b1["else"], ch)
    g.chain(ch, b3)
    g.chain(b3["then"], b4)
    g.chain(b4["then"], arrive, press, reset, think)
    g.chain(b4["else"], move)
    return g.run()


def f_update():
    g = fresh("UpdatePlayers")
    e = g.entry
    Dt = e["Dt"]
    b0 = g.branch(g.m("Not_PreBool", A=g.get("bAllFound").o()))
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    i = lp["Index"]
    stun = g.aget(g.get("MagStun").o(), i).o("Item")
    b1 = g.branch(g.m("Greater_DoubleDouble", A=stun, B=0))
    dec = g.aset(g.get("MagStun").o(), i, g.m("FMax", A=g.m("Subtract_DoubleDouble", A=stun, B=Dt).o(), B=0).o())
    b2 = g.branch(g.m("Less_IntInt", A=i, B=g.get("HumanPlayerCount").o()))
    pos = g.aget(g.get("MagPos").o(), i).o("Item")
    inp = g.aget(g.get("MagInput").o(), i).o("Item")
    newp = clamp_mag(g, g.m("Add_Vector2DVector2D", A=pos, B=g.m("Multiply_Vector2DFloat", A=inp,
                          B=g.m("Multiply_DoubleDouble", A=g.get("MagSpeed").o(), B=Dt).o()).o()).o())
    move = g.aset(g.get("MagPos").o(), i, newp.o())
    cpu = g.me("CPUStep", I=i, Dt=Dt)
    g.chain(e, b0)
    g.chain(b0["then"], lp)
    g.chain(lp["LoopBody"], b1)
    g.chain(b1["then"], dec)
    g.chain(b1["else"], b2)
    g.chain(b2["then"], move)
    g.chain(b2["else"], cpu)
    return g.run()


def wire_existing():
    """CloseIntro -> LayoutDefects at the end; Tick's 'time left' branch else -> UpdatePlayers(DeltaSeconds)"""
    out = []
    # CloseIntro
    g = gb.G(GS, "CloseIntro", GSC)
    last = [n for n in BS.get_nodes_in_graph(GS, "CloseIntro") if n.node_title.startswith("Set CountdownRemaining")][0]
    call = g.me("LayoutDefects")
    g.conns.append({"from_": "%s.then" % last.node_id, "to": "%s.execute" % call.ref})
    out.append(g.run())
    # Tick: branch whose condition is RemainingTime <= 0 has an empty else
    g = gb.G(GS, "EventGraph", GSC)
    tick = [n for n in BS.get_nodes_in_graph(GS, "EventGraph") if n.node_type == "K2Node_Event" and "Tick" in n.node_title][0]
    target = None
    for n in BS.get_nodes_in_graph(GS, "EventGraph"):
        if n.node_type != "K2Node_IfThenElse":
            continue
        d = BS.get_node_details(GS, "EventGraph", n.node_id)
        els = [p for p in d.output_pins if p.pin_name == "else"][0]
        thn = [p for p in d.output_pins if p.pin_name == "then"][0]
        if not els.connections and thn.connections:
            nxt = thn.connections[0].split(":")[0]
            nd = BS.get_node_details(GS, "EventGraph", nxt)
            if nd and (nd.node_title or "").startswith("Set RemainingTime"):
                target = n.node_id
    call = g.me("UpdatePlayers")
    g.conns.append({"from_": "%s.else" % target, "to": "%s.execute" % call.ref})
    g.conns.append({"from_": "%s.DeltaSeconds" % tick.node_id, "to": "%s.Dt" % call.ref})
    out.append((target, g.run()))
    return out


ORDER = [f_cleardefs, f_adddef, f_pickset, f_place, f_layout, f_hit, f_try, f_choose, f_step, f_update]


def build_all():
    # create all graphs first so calls between them resolve
    for name in FUNCS:
        if not BS.function_exists(GS, name):
            ins, outs = FUNCS[name]
            U.add_fn(GS, name, ins, outs)
    U.compile_save(GS)
    res = {}
    for f in ORDER:
        res[f.__name__] = gb.report(f())
        U.compile_save(GS)
    return res
