"""Request 57 (2026-09-28): the bridge inspection GameState uses 100 precomputed layouts (from cand_grid.py).

    import layout_table as T; T.write(); T.build(); T.wire(); T.check()
- CandPos / CandMat / CandSize / CandY <- Saved/BridgeInspection/grid_cands.json (748 candidates)
- LayoutCands (int array, 100 x 20: 5 steel then 15 concrete candidate indices), LayoutCount (100), LayoutIndex
- LayoutFromTable(): ClearDefs; L = RandomInteger(LayoutCount); AddDef for the 5 steel (corrosion); the 15 concrete are
  shuffled into ScratchList and added with K 0..14 (AddDef: K < 5 rebar exposure, < 10 spalling, else efflorescence,
  so 5 of each at random places); bLayoutOK = true; PlaceDefects.
- CloseIntro now calls LayoutFromTable instead of LayoutDefects (which stays in the Blueprint, unused).
"""
import json
import sys

import unreal

sys.path.append("C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/BridgeInspection")
import bi_util as U  # noqa: E402
import gb  # noqa: E402

BS = unreal.BlueprintService
EAL = unreal.EditorAssetLibrary
GS = "/Game/MiniGames/BridgeInspection/Blueprints/BP_GS_BridgeInspection"
GSC = "BP_GS_BridgeInspection_C"
DIR = unreal.Paths.project_saved_dir() + "BridgeInspection/"


def write():
    cands = json.load(open(DIR + "grid_cands.json"))
    lay = json.load(open(DIR + "grid_layouts.json"))["layouts"]
    names = [v.variable_name for v in BS.get_blueprint_info(GS).variables]
    for n in ("LayoutCount", "LayoutIndex"):
        if n not in names:
            U.add_var(GS, n, "int")
    if "LayoutCands" not in names:
        U.add_var(GS, "LayoutCands", "int", "ARRAY")
    flat = [i for L in lay for i in L]
    r = [BS.set_variable_default_value(GS, "CandPos", "(%s)" % ",".join("(X=%.1f,Y=%.1f)" % (c["x"], c["y"]) for c in cands)),
         BS.set_variable_default_value(GS, "CandMat", "(%s)" % ",".join(str(c["mat"]) for c in cands)),
         BS.set_variable_default_value(GS, "CandSize", "(%s)" % ",".join("%.1f" % c["size"] for c in cands)),
         BS.set_variable_default_value(GS, "CandY", "(%s)" % ",".join("%.1f" % c["yf"] for c in cands)),
         BS.set_variable_default_value(GS, "LayoutCands", "(%s)" % ",".join(str(i) for i in flat)),
         BS.set_variable_default_value(GS, "LayoutCount", str(len(lay))),
         BS.set_variable_default_value(GS, "LayoutIndex", "-1")]
    return r, U.compile_save(GS)


def build():
    if BS.function_exists(GS, "LayoutFromTable"):
        return "exists"
    U.add_fn(GS, "LayoutFromTable")
    g = gb.G(GS, "LayoutFromTable", GSC)
    clr = g.me("ClearDefs")
    sl = g.set("LayoutIndex", g.m("RandomInteger", Max=g.get("LayoutCount").o()).o())
    base = g.m("Multiply_IntInt", A=g.get("LayoutIndex").o(), B=20)
    # steel: layout slots 0..4
    ls = g.macro("ForLoop", FirstIndex=0, LastIndex=4)
    cs = g.aget(g.get("LayoutCands").o(), g.m("Add_IntInt", A=base.o(), B=ls["Index"]).o()).o("Item")
    ads = g.me("AddDef", Cand=cs, Mat=1, K=ls["Index"])
    # concrete: slots 5..19 -> ScratchList, shuffled
    c0 = g.arr("Array_Clear", TargetArray=g.get("ScratchList").o())
    lc = g.macro("ForLoop", FirstIndex=5, LastIndex=19)
    cc = g.aget(g.get("LayoutCands").o(), g.m("Add_IntInt", A=base.o(), B=lc["Index"]).o()).o("Item")
    add = g.arr("Array_Add", TargetArray=g.get("ScratchList").o(), NewItem=cc)
    shuf = g.arr("Array_Shuffle", TargetArray=g.get("ScratchList").o())
    lk = g.macro("ForLoop", FirstIndex=0, LastIndex=14)
    adc = g.me("AddDef", Cand=g.aget(g.get("ScratchList").o(), lk["Index"]).o("Item"), Mat=0, K=lk["Index"])
    ok = g.set("bLayoutOK", True)
    place = g.me("PlaceDefects")
    g.chain(g.entry, clr, sl, ls)
    g.chain(ls["LoopBody"], ads)
    g.chain(ls["Completed"], c0, lc)
    g.chain(lc["LoopBody"], add)
    g.chain(lc["Completed"], shuf, lk)
    g.chain(lk["LoopBody"], adc)
    g.chain(lk["Completed"], ok, place)
    res = gb.report(g.run(compile_after=True))
    # variable_set drops literal values (CLAUDE.md): set bLayoutOK = true explicitly
    for n in BS.get_nodes_in_graph(GS, "LayoutFromTable"):
        if n.node_title.startswith("Set bLayoutOK"):
            BS.set_node_pin_value(GS, "LayoutFromTable", n.node_id, "bLayoutOK", "true")
    return res, U.compile_save(GS)


def wire():
    """CloseIntro: Apply CPULevel -> LayoutFromTable (the LayoutDefects call node is left unconnected)"""
    nodes = BS.get_nodes_in_graph(GS, "CloseIntro")
    if any(n.node_title.startswith("Layout From Table") for n in nodes):
        return "already"
    ld = [n.node_id for n in nodes if n.node_title.startswith("Layout Defects")][0]
    d = BS.get_node_details(GS, "CloseIntro", ld)
    src = [p for p in d.input_pins if p.pin_name == "execute"][0].connections
    BS.disconnect_pin(GS, "CloseIntro", ld, "execute")
    g = gb.G(GS, "CloseIntro", GSC)
    call = g.me("LayoutFromTable")
    for s in src:
        sid, pin = s.split(":")
        g.ex(gb.Src(gb.N(g, sid), pin), call)
    return gb.report(g.run(compile_after=True, layout=False)), U.compile_save(GS)


def check():
    out = {}
    cdo = unreal.get_default_object(EAL.load_asset(GS).generated_class())
    out["cands"] = len(cdo.get_editor_property("CandPos"))
    out["layout ints"] = len(cdo.get_editor_property("LayoutCands"))
    out["LayoutCount"] = cdo.get_editor_property("LayoutCount")
    out["status"] = str(EAL.load_asset(GS).get_editor_property("status")).split(".")[-1]
    ns = {n.node_id: n for n in BS.get_nodes_in_graph(GS, "CloseIntro")}
    edges = []
    for i, n in ns.items():
        for p in BS.get_node_details(GS, "CloseIntro", i).output_pins:
            if p.pin_category == "exec":
                edges += ["%s -> %s" % (n.node_title.split("\r")[0], ns[c.split(":")[0]].node_title.split("\r")[0]) for c in p.connections]
    out["CloseIntro"] = edges
    callers = []
    info = BS.get_blueprint_info(GS)
    for gname in ["EventGraph"] + [f.function_name for f in info.functions]:
        for n in BS.get_nodes_in_graph(GS, gname) or []:
            if n.node_title.startswith("Layout Defects") or n.node_title.startswith("Layout From Table"):
                d = BS.get_node_details(GS, gname, n.node_id)
                ex = [p for p in d.input_pins if p.pin_name == "execute"]
                callers.append((gname, n.node_title.split("\r")[0], bool(ex and ex[0].connections)))
    out["callers (graph, node, has exec in)"] = callers
    return out
