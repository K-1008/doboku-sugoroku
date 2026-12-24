"""Three bridge pictures (day / evening arch / night suspension) for the new bridge inspection (2026-12-23). Editor only.
    import next_art as A; A.textures(); A.collection(); A.materials(); A.level_tag(); A.gs_vars(); A.graphs(); print(A.check())
Only touches assets under /Game/MiniGames/BridgeInspection/Next/. Order of the pictures: C++ UDoborokuGameLibrary::NextBridgeArt.
Art index: 0 day (old picture, layouts from the table), 1 evening, 2 night (places drawn from next_cands.py).
"""
import json
import sys

import unreal

_R = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
for _p in ("Tools/BridgeInspection", "Saved/BridgeInspection/Next"):
    if _R + _p not in sys.path:
        sys.path.append(_R + _p)
import bi_util as U  # noqa: E402
import build_next as B  # noqa: E402
import gb  # noqa: E402
import next_cands as C  # noqa: E402

BS, EAL, ME, DBG, AT = B.BS, B.EAL, B.ME, B.DBG, B.AT
GS, N, OLD, GSC = B.GS, B.N, B.OLD, B.GSC
SRC = _R + "Saved/ChatRoles/bridge_art/"
TEX = {"T_BI_BG_Evening": "T_BI_Background_EveningArch.png", "T_BI_BG_Night": "T_BI_Background_NightSuspension.png",
       "T_BI_BG_Night2": "T_BI_Background_NightSuspension2.png",   # 1.2 x closer; this one is used
       "T_Defect_Corrosion_Green": "T_Defect_Corrosion_Green2.png", "T_Defect_Corrosion_Cream": "T_Defect_Corrosion_Cream.png"}
MPC = N + "MPC_BI_Lens"
NIGHT = 2
GAIN = 3.0      # night: light inside a magnifier, c * G / (1 + (G - 1) * c) never clips (1 = no light: day, evening)
BOOST = (1.0, 1.3, 1.7)   # lighter defects while they are faint (outside the magnifiers): as visible as by day (next_contrast.py)
LENS_R = 74.0   # px


def textures(redo=()):
    out = []
    for n, f in TEX.items():
        if EAL.does_asset_exist(N + n) and n not in redo:
            continue
        t = unreal.AssetImportTask()
        for k, v in (("filename", SRC + f), ("destination_path", N[:-1]), ("destination_name", n), ("automated", True),
                     ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        AT.import_asset_tasks([t])
        x = unreal.load_asset(N + n)
        like = unreal.load_asset(OLD + "Textures/" + ("T_BI_Background" if "_BG_" in n else "T_Defect_Corrosion"))
        for k in ("lod_group", "compression_settings", "mip_gen_settings", "srgb", "never_stream", "filter", "address_x", "address_y"):
            x.set_editor_property(k, like.get_editor_property(k))
        out.append((n, EAL.save_asset(N + n, False)))
    return out


def collection():
    if not EAL.does_asset_exist(MPC):
        AT.create_asset("MPC_BI_Lens", N[:-1], unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    m = unreal.load_asset(MPC)
    ss = []
    for n in ("LensGain", "OutBoost"):
        s = unreal.CollectionScalarParameter()
        s.set_editor_property("parameter_name", n)
        s.set_editor_property("default_value", 1.0)
        ss.append(s)
    vs = []
    for i in range(4):
        v = unreal.CollectionVectorParameter()
        v.set_editor_property("parameter_name", "Lens%d" % i)
        v.set_editor_property("default_value", unreal.LinearColor(0, 0, 0, 0))
        vs.append(v)
    if len(m.get_editor_property("scalar_parameters")) != 2:
        m.set_editor_property("scalar_parameters", ss)
    if len(m.get_editor_property("vector_parameters")) != 4:
        m.set_editor_property("vector_parameters", vs)
    return EAL.save_asset(MPC, False), len(m.get_editor_property("vector_parameters"))


LIT = "return lerp(c, c * Gain / (1.0 + (Gain - 1.0) * c), m);"
LIGHT = ("float2 p = UV.xy * float2(1920.0, 1080.0);\nfloat4 L[4] = { L0, L1, L2, L3 };\nfloat m = 0.0;\n"
         "for (int i = 0; i < 4; i++)\n{\n  float d = length(p - L[i].xy);\n"
         "  m = max(m, 1.0 - smoothstep(L[i].z * 0.93, L[i].z + 0.01, d));\n}\n")


def _custom(m, code, extra, x, y):
    """custom node (float3) that knows how much magnifier light falls on the pixel"""
    c = ME.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", LIGHT + code)
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for nm in ["UV", "L0", "L1", "L2", "L3"] + extra:
        i = unreal.CustomInput()
        i.set_editor_property("input_name", nm)
        ins.append(i)
    c.set_editor_property("inputs", ins)
    uv = ME.create_material_expression(m, unreal.MaterialExpressionScreenPosition, x - 400, y)
    ok = [ME.connect_material_expressions(uv, "", c, "UV")]
    for i in range(4):
        ok.append(ME.connect_material_expressions(_mpc(m, "Lens%d" % i, x - 400, y + 120 + 80 * i), "", c, "L%d" % i))
    return c, ok


def _mpc(m, name, x, y):
    p = ME.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, x, y)
    p.set_editor_property("collection", unreal.load_asset(MPC))
    p.set_editor_property("parameter_name", name)
    return p


def materials():
    out = []
    # night picture: brighter inside the magnifiers
    p = N + "M_BI_Background_Night"
    if not EAL.does_asset_exist(p):
        AT.create_asset("M_BI_Background_Night", N[:-1], unreal.Material, unreal.MaterialFactoryNew())
    m = unreal.load_asset(p)
    ME.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", unreal.load_asset(OLD + "Materials/M_BI_Background").get_editor_property("two_sided"))
    t = ME.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, -200)
    t.set_editor_property("parameter_name", "BaseTex")
    t.set_editor_property("texture", unreal.load_asset(N + "T_BI_BG_Night2"))
    g = _mpc(m, "LensGain", -900, 600)
    c, ok = _custom(m, "float3 c = Tex.rgb;\n" + LIT, ["Tex", "Gain"], -400, 0)
    ok += [ME.connect_material_expressions(t, "RGB", c, "Tex"), ME.connect_material_expressions(g, "", c, "Gain"),
           ME.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)]
    ME.recompile_material(m)
    out.append((ok, EAL.save_asset(p, False)))
    # evening picture: same material as the day picture
    p = N + "MI_BI_BG_Evening"
    if not EAL.does_asset_exist(p):
        AT.create_asset("MI_BI_BG_Evening", N[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi = unreal.load_asset(p)
    ME.set_material_instance_parent(mi, unreal.load_asset(OLD + "Materials/M_BI_Background"))
    ME.set_material_instance_texture_parameter_value(mi, "BaseTex", unreal.load_asset(N + "T_BI_BG_Evening"))
    out.append(EAL.save_asset(p, False))
    # defects: Tint = the colour of the wall at their place (next_tint.py), and the same light as the picture
    m = unreal.load_asset(N + "M_BI_DefectTex_Lens")
    src = ME.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    if isinstance(src, unreal.MaterialExpressionCustom):
        ins = [i for i in ME.get_inputs_for_material_expression(m, src) if i]
        ME.delete_material_expression(m, src)
        src = [i for i in ins if isinstance(i, unreal.MaterialExpressionTextureSampleParameter2D)][0]
        for i in ins:
            if i != src:
                ME.delete_material_expression(m, i)
    t = ME.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -160)
    t.set_editor_property("parameter_name", "Tint")
    t.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    c, ok = _custom(m, "float3 c = Tex.rgb * Tint.rgb * lerp(Boost, 1.0, saturate((Fade - 0.2) / 0.8));\n" + LIT,
                    ["Tex", "Tint", "Gain", "Boost", "Fade"], -100, -500)
    f = ME.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 100)
    f.set_editor_property("parameter_name", "Fade")
    f.set_editor_property("default_value", ME.get_material_default_scalar_parameter_value(m, "Fade"))
    ok += [ME.connect_material_expressions(f, "", c, "Fade"), ME.connect_material_expressions(_mpc(m, "OutBoost", -500, 20), "", c, "Boost")]
    ok += [ME.connect_material_expressions(src, "RGB", c, "Tex"), ME.connect_material_expressions(t, "", c, "Tint"),
           ME.connect_material_expressions(_mpc(m, "LensGain", -500, -60), "", c, "Gain"),
           ME.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)]
    ME.recompile_material(m)
    out.append((ok, EAL.save_asset(N + "M_BI_DefectTex_Lens", False)))
    for col in ("Green", "Cream"):
        p = N + "MI_BI_Defect_2_Lens_" + col
        if not EAL.does_asset_exist(p):
            EAL.duplicate_asset(N + "MI_BI_Defect_2_Lens", p)
        mi = unreal.load_asset(p)
        ME.set_material_instance_texture_parameter_value(mi, "DefectTex", unreal.load_asset(N + "T_Defect_Corrosion_" + col))
        out.append((p.rsplit("/", 1)[1], mi.get_editor_property("parent").get_name(), EAL.save_asset(p, False)))
    return out


def level_tag():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name() != B.objref(B.LV):
        return "WRONG LEVEL " + w.get_path_name()
    out = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        t = {"BI_Background": "BIBackground", "BI_BridgeLook": "BIDayOnly"}.get(a.get_actor_label())
        if t:
            a.modify()
            a.set_editor_property("tags", [t])
            out.append((a.get_actor_label(), [str(x) for x in a.tags]))
    return out, unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()


def gs_vars():
    pc = unreal.get_default_object(B.cls(OLD + "Blueprints/BP_GS_BridgeInspection"))
    pos = [(p.x, p.y) for p in pc.get_editor_property("CandPos")]
    mat, size = list(pc.get_editor_property("CandMat")), list(pc.get_editor_property("CandSize"))
    y = list(pc.get_editor_property("CandY"))
    tint = [(1.0, 1.0, 1.0)] * len(pos)
    tj = json.load(open(_R + "Saved/BridgeInspection/Next/tints.json"))
    ss, sn, cs, cn = [0], [0], [0], [0]
    for art in (1, 2):
        for kind, st, nn, mt in (("steel", ss, sn, 1), ("conc", cs, cn, 0)):
            q = C.CANDS[art][kind]
            st.append(len(pos))
            nn.append(len(q))
            pos += [(a, b) for a, b, _ in q]
            size += [s for _, _, s in q]
            mat += [mt] * len(q)
            tint += tj[str(art)][kind]
            y += [390.0] * len(q)
    need = [(3, 4, 4, 4), C.NEED[1], C.NEED[2]]
    ia = lambda v: "(%s)" % ",".join(str(i) for i in v)  # noqa: E731
    r = B.add_vars([("ArtSteelStart", "int", "ARRAY", ia(ss)), ("ArtSteelCount", "int", "ARRAY", ia(sn)),
                    ("ArtConcStart", "int", "ARRAY", ia(cs)), ("ArtConcCount", "int", "ARRAY", ia(cn)),
                    ("NeedSteel", "int", "ARRAY", ia(n[0] for n in need)), ("NeedRebar", "int", "ARRAY", ia(n[1] for n in need)),
                    ("NeedSpall", "int", "ARRAY", ia(n[2] for n in need)), ("NeedEff", "int", "ARRAY", ia(n[3] for n in need)),
                    ("ArtGain", "float", "ARRAY", "(1.0,1.0,%s)" % GAIN), ("ArtBoost", "float", "ARRAY", str(BOOST)), ("LensLightR", "float", None, str(LENS_R)),
                    ("NightArt", "int", None, str(NIGHT)),
                    ("CandTint", "LinearColor", "ARRAY", "(%s)" % ",".join("(R=%s,G=%s,B=%s,A=1.0)" % tuple(t) for t in tint))])
    if "ArtRustMIs" not in [v.variable_name for v in BS.get_blueprint_info(GS).variables]:
        U.add_obj_var(GS, "ArtRustMIs", B.MIF, "ARRAY")
        U.compile_save(GS)
    if "LensMPC" not in [v.variable_name for v in BS.get_blueprint_info(GS).variables]:
        U.add_obj_var(GS, "LensMPC", "/Script/Engine.MaterialParameterCollection")
        U.compile_save(GS)
    c = B.cdo(GS)
    r["mpc"] = DBG.set_property_by_name(c, "LensMPC", "/Script/Engine.MaterialParameterCollection'%s'" % B.objref(MPC))
    mic = lambda p: "\"/Script/Engine.MaterialInstanceConstant'%s'\"" % B.objref(p)  # noqa: E731
    r["mats"] = DBG.set_property_by_name(c, "ArtMaterials", "(%s,%s,\"/Script/Engine.Material'%s'\")" % (
        mic(OLD + "Materials/MI_BI_Background"), mic(N + "MI_BI_BG_Evening"), B.objref(N + "M_BI_Background_Night")))
    r["rust"] = DBG.set_property_by_name(c, "ArtRustMIs", "(%s)" % ",".join(
        mic(N + "MI_BI_Defect_2_Lens" + s) for s in ("", "_Green", "_Cream")))
    r["cand"] = [DBG.set_property_by_name(c, "CandPos", "(%s)" % ",".join("(X=%.1f,Y=%.1f)" % p for p in pos)),
                 DBG.set_property_by_name(c, "CandMat", ia(mat)), DBG.set_property_by_name(c, "CandSize", ia(size)),
                 DBG.set_property_by_name(c, "CandY", ia(y))]
    r["save"] = U.compile_save(GS)
    return r


def _fn(name, params=()):
    if not BS.function_exists(GS, name):
        U.add_fn(GS, name, params)
    for n in BS.get_nodes_in_graph(GS, name):
        if n.node_type != "K2Node_FunctionEntry":
            BS.delete_node(GS, name, n.node_id)
    return gb.G(GS, name, GSC)


def g_apply():
    """ApplyArt: background picture, the old 3D decoration only by day, rust picture, night darkness"""
    g = _fn("ApplyArt")
    ai = lambda: g.get("ArtIndex").o()  # noqa: E731
    at = lambda v: g.aget(g.get(v).o(), ai()).o("Item")  # noqa: E731
    al = g.call("GameplayStatics", "GetAllActorsWithTag", out="OutActors", Tag="BIBackground")
    cst = g.cast("StaticMeshActor", g.aget(al.o(), 0).o("Item"))
    sm = g.call("PrimitiveComponent", "SetMaterial", out="then", ElementIndex=0, Material=at("ArtMaterials"),
                self_=g.mget("StaticMeshActor", "StaticMeshComponent", cst["Asスタティックメッシュアクタ"]).o())
    act = g.call("GameplayStatics", "GetAllActorsWithTag", out="OutActors", Tag="BIDayOnly")
    look = g.aget(act.o(), 0).o("Item")
    val = g.branch(g.call("KismetSystemLibrary", "IsValid", Object=look).o())
    hid = g.call("Actor", "SetActorHiddenInGame", out="then", self_=look, bNewHidden=g.m("NotEqual_IntInt", A=ai(), B=0).o())
    ru = g.aset(g.get("DefectMIs").o(), 2, at("ArtRustMIs"))
    dim = g.call("KismetMaterialLibrary", "SetScalarParameterValue", out="then", Collection=g.get("LensMPC").o(), ParameterName="LensGain",
                 ParameterValue=at("ArtGain"))
    bst = g.call("KismetMaterialLibrary", "SetScalarParameterValue", out="then", Collection=g.get("LensMPC").o(), ParameterName="OutBoost",
                 ParameterValue=at("ArtBoost"))
    g.chain(g.entry, al, cst, sm, act, val, hid, ru, dim, bst)
    g.ex(cst["CastFailed"], act)
    g.ex(val["else"], ru)
    return gb.report(g.run())


def g_pick():
    g = _fn("PickArt", (("bNew", "bool"),))
    nx = g.call("DoborokuGameLibrary", "NextBridgeArt", Count=g.arr("Array_Length", TargetArray=g.get("ArtMaterials").o()).o(),
                bNewGame=g.entry["bNew"])
    g.chain(g.entry, nx, g.set("ArtIndex", nx.o()), g.me("ApplyArt"))
    return gb.report(g.run())


def g_pool():
    """LayoutFromPool: draws the defects of the evening / night bridge from its places (all >= 100 px apart)"""
    g = _fn("LayoutFromPool")
    at = lambda v: g.aget(g.get(v).o(), g.get("ArtIndex").o()).o("Item")  # noqa: E731
    add2 = lambda a, b: g.m("Add_IntInt", A=a, B=b).o()  # noqa: E731
    dec = lambda a: g.m("Subtract_IntInt", A=a, B=1).o()  # noqa: E731
    sl = lambda: g.get("ScratchList").o()  # noqa: E731

    def pool(start, count):
        c = g.arr("Array_Clear", TargetArray=sl())
        lp = g.macro("ForLoop", FirstIndex=0, LastIndex=dec(at(count)))
        a = g.arr("Array_Add", TargetArray=sl(), NewItem=add2(at(start), lp["Index"]))
        sh = g.arr("Array_Shuffle", TargetArray=sl())
        g.chain(c, lp)
        g.chain(lp["LoopBody"], a)
        g.chain(lp["Completed"], sh)
        return c, sh

    clr = g.me("ClearDefs")
    c1, s1 = pool("ArtSteelStart", "ArtSteelCount")
    l1 = g.macro("ForLoop", FirstIndex=0, LastIndex=dec(at("NeedSteel")))
    a1 = g.me("AddDef", Cand=g.aget(sl(), l1["Index"]).o("Item"), Mat=1, K=l1["Index"])
    c2, s2 = pool("ArtConcStart", "ArtConcCount")
    rs = add2(at("NeedRebar"), at("NeedSpall"))
    l2 = g.macro("ForLoop", FirstIndex=0, LastIndex=dec(add2(rs, at("NeedEff"))))
    # AddDef: K 0 = rebar, 5 = spalling, 10 = efflorescence
    k = g.m("SelectInt", A=0, B=g.m("SelectInt", A=5, B=10, bPickA=g.m("Less_IntInt", A=l2["Index"], B=rs).o()).o(),
            bPickA=g.m("Less_IntInt", A=l2["Index"], B=at("NeedRebar")).o()).o()
    a2 = g.me("AddDef", Cand=g.aget(sl(), l2["Index"]).o("Item"), Mat=0, K=k)
    ok = g.set("bLayoutOK", True)
    pl = g.me("PlaceDefects")
    g.chain(g.entry, clr, c1)
    g.chain(s1, l1)
    g.chain(l1["LoopBody"], a1)
    g.chain(l1["Completed"], c2)
    g.chain(s2, l2)
    g.chain(l2["LoopBody"], a2)
    g.chain(l2["Completed"], ok, pl)
    return gb.report(g.run()), B.lit(GS, "LayoutFromPool", "bLayoutOK", "true")


def _then(graph, nid, pin="then"):
    d = BS.get_node_details(GS, graph, nid)
    return [q for p in d.output_pins if p.pin_name == pin for q in p.connections]


def g_layout_switch():
    """LayoutFromTable: day = the table as before, else LayoutFromPool"""
    G = "LayoutFromTable"
    ns = BS.get_nodes_in_graph(GS, G)
    if any("Pool" in n.node_title for n in ns):
        return "already"
    ent = [n.node_id for n in ns if n.node_type == "K2Node_FunctionEntry"][0]
    nxt = _then(G, ent)[0].split(":")[0]
    BS.disconnect_pin(GS, G, ent, "then")
    g = gb.G(GS, G, GSC)
    b = g.branch(g.m("Greater_IntInt", A=g.get("ArtIndex").o(), B=0).o())
    g.chain(g.entry, b)
    g.chain(b["then"], g.me("LayoutFromPool"))
    g.ex(b["else"], gb.N(g, nxt))
    return gb.report(g.run())


def g_swap():
    g = _fn("SwapBridge")
    bc = g.set("BridgeCount", g.m("Add_IntInt", A=g.get("BridgeCount").o(), B=1).o())
    lp = g.macro("ForLoop", FirstIndex=0, LastIndex=3)
    g.chain(g.entry, bc, g.me("PickArt", bNew=False), g.me("LayoutFromTable"), lp)
    g.chain(lp["LoopBody"], g.aset(g.get("CPUTarget").o(), lp["Index"], -1), g.aset(g.get("LastFind").o(), lp["Index"], -1),
            g.aset(g.get("MagStun").o(), lp["Index"], 0.0))
    g.chain(lp["Completed"], g.set("bBridgeSwapped", True))
    return gb.report(g.run()), B.lit(GS, "SwapBridge", "bBridgeSwapped", "true")


def g_begin():
    ns = BS.get_nodes_in_graph(GS, "EventGraph")
    if any(n.node_title.startswith("Pick Art") for n in ns):
        return "already"
    par = [n.node_id for n in ns if n.node_type == "K2Node_CallParentFunction" and "BeginPlay" in n.node_title][0]
    g = gb.G(GS, "EventGraph", GSC)
    g.chain(gb.N(g, par, "then"), g.me("PickArt", bNew=True))
    return gb.report(g.run())


def g_lens():
    """UpdateLens (after the fades): tells the night materials where the magnifiers are"""
    G = "UpdateLens"
    ns = BS.get_nodes_in_graph(GS, G)
    if any("NightArt" in n.node_title for n in ns):
        return "already"   # to rebuild: B.g_lens() first (stage 2 graph), then this
    lp = [n.node_id for n in ns if n.node_type == "K2Node_MacroInstance"]
    if len(lp) != 1 or _then(G, lp[0], "Completed"):
        return "unexpected", lp
    g = gb.G(GS, G, GSC)
    b = g.branch(g.m("EqualEqual_IntInt", A=g.get("ArtIndex").o(), B=g.get("NightArt").o()).o())
    sv = []
    for i in range(4):
        v = g.m("BreakVector2D", InVec=g.aget(g.get("MagPos").o(), i).o("Item"))
        sv.append(g.call("KismetMaterialLibrary", "SetVectorParameterValue", out="then", Collection=g.get("LensMPC").o(), ParameterName="Lens%d" % i,
                         ParameterValue=g.m("MakeColor", R=v["X"], G=v["Y"], B=g.get("LensLightR").o(), A=1.0).o()))
    g.chain(gb.N(g, lp[0])["Completed"], b)
    g.chain(b["then"], *sv)
    return gb.report(g.run())


def g_place():
    """PlaceDefects (stage 2 graph): each board gets the colour of its place"""
    G = "PlaceDefects"
    ns = BS.get_nodes_in_graph(GS, G)
    if any("CandTint" in n.node_title for n in ns):
        return "already"
    mid = [n.node_id for n in ns if "CreateDynamicMaterialInstance" == str(BS.get_node_details(GS, G, n.node_id).function_name)][0]
    lp = [n.node_id for n in ns if n.node_type == "K2Node_MacroInstance"][0]
    nxt = _then(G, mid)[0].split(":")[0]
    BS.disconnect_pin(GS, G, mid, "then")
    g = gb.G(GS, G, GSC)
    m, i = gb.N(g, mid), gb.N(g, lp)["Index"]
    s = g.call("MaterialInstanceDynamic", "SetVectorParameterValue", out="then", self_=m["ReturnValue"], ParameterName="Tint",
               Value=g.aget(g.get("CandTint").o(), g.aget(g.get("DefCand").o(), i).o("Item")).o("Item"))
    g.chain(m, s, gb.N(g, nxt))
    return gb.report(g.run())


def graphs():
    import traceback
    for f in (g_apply, g_pick, g_pool, g_layout_switch, g_swap, g_begin, g_lens, g_place):
        try:
            print(f.__name__, f(), U.compile_save(GS)[0])
        except Exception:  # noqa
            print(f.__name__, traceback.format_exc()[-900:])


def check():
    c = B.cdo(GS)
    o = {k: len(c.get_editor_property(k)) for k in ("CandPos", "CandMat", "CandSize", "CandY", "LayoutCands")}
    for k in ("ArtSteelStart", "ArtSteelCount", "ArtConcStart", "ArtConcCount", "NeedSteel", "NeedRebar", "NeedSpall", "NeedEff", "ArtGain"):
        o[k] = list(c.get_editor_property(k))
    for k in ("ArtMaterials", "ArtRustMIs"):
        o[k] = [m.get_name() if m else None for m in c.get_editor_property(k)]
    o["status"] = B.status()
    return o


def hud_pops(w=540):
    """WBP_BridgeInspectHUD: the point texts get w px (the longest one needs about 526) and stop 4 px from the screen edges"""
    H = OLD + "UI/WBP_BridgeInspectHUD"
    for i in range(4):
        sl = unreal.find_object(None, "%s:WidgetTree.Pop_%d" % (B.objref(H), i)).get_editor_property("slot")
        ld = sl.get_editor_property("layout_data")
        o = ld.get_editor_property("offsets")
        o.set_editor_property("right", float(w))
        ld.set_editor_property("offsets", o)
        sl.set_editor_property("layout_data", ld)
    out = []
    for n in BS.get_nodes_in_graph(H, "EventGraph"):
        if n.node_type != "K2Node_CallFunction":
            continue
        d = BS.get_node_details(H, "EventGraph", n.node_id)
        v = {p.pin_name: p.default_value for p in d.input_pins}
        if str(d.function_name) == "MakeVector2D" and float(v.get("X") or 0) == -230:
            BS.set_node_pin_value(H, "EventGraph", n.node_id, "X", str(-w / 2))
            out.append("X")
        if "MaxAxisVal" in v and float(v["MaxAxisVal"]) == 1456:
            BS.set_node_pin_value(H, "EventGraph", n.node_id, "MaxAxisVal", str(float(1920 - w - 4)))
            out.append("Max")
    return out, U.compile_save(H)
