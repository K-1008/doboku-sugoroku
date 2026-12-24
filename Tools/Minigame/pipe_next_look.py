"""BP_GS_PipeCleaner_Next.ApplyNextLook: puts the new dirt meshes, robot colours and lighting on when the game starts.

    import pipe_next_look as K
    K.build()      # variables + function + call after ApplyWaterLook (idempotent)

Why: BP_Dirt_* choose their mesh in the construction script and BP_CleanerRobot.ColorMaterials is not instance-editable, so
what pipe_next_level writes on the placed actors is lost whenever a level is loaded outside the editor (-game re-runs
construction scripts). Applying it at BeginPlay works for every way of starting the level.
"""
import os
import sys

import unreal

sys.path.append(os.path.join(unreal.SystemLibrary.get_project_directory(), "Tools", "BridgeInspection"))
import gb  # noqa

NEXT = "/Game/MiniGames/PipeCleaner/Next/"
GAME = "/Game/MiniGames/PipeCleaner/Blueprints/"
BP = NEXT + "BP_GS_PipeCleaner_Next"
FN = "ApplyNextLook"
B = unreal.BlueprintService
KINDS = ("Sediment", "Grease", "Debris", "Root")
VARS = (("LookDirtClasses", "TSubclassOf<Actor>", True), ("LookDirtMeshes", "StaticMesh", True), ("LookLightClasses", "TSubclassOf<Actor>", True),
        ("LookRobotMats", "MaterialInterface", True), ("LookDirtMat", "MaterialInterface", False), ("LookStainMat", "MaterialInterface", False), ("LookRobotClass", "TSubclassOf<Actor>", False),
        ("LookMeshComp", "TSubclassOf<ActorComponent>", False), ("LookLampComp", "TSubclassOf<ActorComponent>", False))


def _cls(n):
    return unreal.load_class(None, "%s%s.%s_C" % (GAME, n, n))


def variables():
    bp = unreal.load_asset(BP)
    for n, t, arr in VARS:
        if not B.variable_exists(BP, n):
            print("ADDED var", n, B.add_member_variable(BP, n, t, "", arr, "Array" if arr else ""))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(unreal.load_class(None, BP + ".BP_GS_PipeCleaner_Next_C"))
    vals = {"LookDirtClasses": [_cls("BP_Dirt_" + k) for k in KINDS],
            "LookDirtMeshes": [unreal.load_asset(NEXT + "SM_Dirt_%s_Next" % k) for k in KINDS],
            "LookLightClasses": [_cls(k) for k in ("BP_PipeStraight", "BP_PipeBranch", "BP_Manhole")],
            "LookRobotMats": [unreal.load_asset(NEXT + "MI_RobotBody_P%d_Next" % k) for k in (1, 2, 3, 4)],
            "LookDirtMat": unreal.load_asset(NEXT + "MI_SewerDirt_Next"), "LookStainMat": unreal.load_asset(NEXT + "M_SewerStain_Next"),
            "LookRobotClass": _cls("BP_CleanerRobot"), "LookMeshComp": unreal.StaticMeshComponent.static_class(),
            "LookLampComp": unreal.PointLightComponent.static_class()}
    for k, v in vals.items():
        cdo.set_editor_property(k, v)
    return {k: str(cdo.get_editor_property(k))[:90] for k in vals}


def function():
    bp = unreal.load_asset(BP)
    L = unreal.BlueprintEditorLibrary
    if not (L.find_graph(bp, FN) and len(B.get_nodes_in_graph(BP, FN)) == 1):
        if L.find_graph(bp, FN):
            L.remove_function_graph(bp, FN)
            unreal.SystemLibrary.collect_garbage()
            print("DELETED function graph (rebuilt below):", FN)
        gr = L.add_function_graph(bp, FN)
        if not L.find_graph(bp, FN):                      # the removed graph can still hold the name
            L.rename_graph(gr, FN)
    L.compile_blueprint(bp)
    g = gb.G(BP, FN)

    def each(arr, **kw):
        n = g.macro("ForEachLoop", Array=arr)
        return n

    def comps(actor, cls):
        return g.call("Actor", "K2_GetComponentsByClass", self_=actor, ComponentClass=g.get(cls).o())

    def named(comp, name):
        return g.branch(g.call("KismetStringLibrary", "EqualEqual_StrStr", A=g.call("KismetSystemLibrary", "GetObjectName", Object=comp), B=name))

    SMC, PLC, ROB = "LookMeshComp", "LookLampComp", "LookRobotClass"
    # 1) dirt
    L1 = each(g.get("LookDirtClasses").o())
    A1 = g.call("GameplayStatics", "GetAllActorsOfClass", ActorClass=L1["Array Element"])
    L2 = each(A1["OutActors"])
    L3 = each(comps(L2["Array Element"], SMC).o())
    b1 = named(L3["Array Element"], "DirtModel")
    c1 = g.cast("StaticMeshComponent", L3["Array Element"])
    sm = c1["Asスタティックメッシュコンポーネント"]
    s1 = g.call("StaticMeshComponent", "SetStaticMesh", self_=sm, NewMesh=g.aget(g.get("LookDirtMeshes").o(), L1["Array Index"]).o())
    s2 = g.call("PrimitiveComponent", "SetMaterial", self_=sm, ElementIndex=0, Material=g.get("LookDirtMat").o())
    s3 = g.call("PrimitiveComponent", "SetMaterial", self_=sm, ElementIndex=1, Material=g.get("LookStainMat").o())
    s4 = g.call("PrimitiveComponent", "SetCastShadow", self_=sm, NewCastShadow=False)
    g.chain(g.entry, L1)
    g.ex(L1["LoopBody"], A1)
    g.ex(A1, L2)
    g.ex(L2["LoopBody"], L3)
    g.ex(L3["LoopBody"], b1)
    g.chain(b1, c1, s1, s2, s3, s4)
    # 2) robots: the list they colour themselves from, and the mesh in case they already did
    A2 = g.call("GameplayStatics", "GetAllActorsOfClass", ActorClass=g.get(ROB).o())
    L4 = each(A2["OutActors"])
    c2 = g.cast("BP_CleanerRobot_C", L4["Array Element"])
    rb = c2["AsBP Cleaner Robot"]
    ms = g.mset("BP_CleanerRobot_C", "ColorMaterials", rb, g.get("LookRobotMats").o())
    L5 = each(comps(L4["Array Element"], SMC).o())
    b2 = named(L5["Array Element"], "RobotMesh")
    c3 = g.cast("StaticMeshComponent", L5["Array Element"])
    s5 = g.call("PrimitiveComponent", "SetMaterial", self_=c3["Asスタティックメッシュコンポーネント"], ElementIndex=0,
                Material=g.aget(g.get("LookRobotMats").o(), g.mget("BP_CleanerRobot_C", "PlayerIndex", rb).o()).o())
    g.ex(L1["Completed"], A2)
    g.ex(A2, L4)
    g.ex(L4["LoopBody"], c2)
    g.chain(c2, ms, L5)
    g.ex(L5["LoopBody"], b2)
    g.chain(b2, c3, s5)
    # 3) the pipes' own lamps (81, many with shadows) stay off: the level has its own lights
    L6 = each(g.get("LookLightClasses").o())
    A3 = g.call("GameplayStatics", "GetAllActorsOfClass", ActorClass=L6["Array Element"])
    L7 = each(A3["OutActors"])
    L8 = each(comps(L7["Array Element"], PLC).o())
    c4 = g.cast("SceneComponent", L8["Array Element"])
    s6 = g.call("SceneComponent", "SetVisibility", self_=c4["Asシーンコンポーネント"], bNewVisibility=False, bPropagateToChildren=False)
    g.ex(L4["Completed"], L6)
    g.ex(L6["LoopBody"], A3)
    g.ex(A3, L7)
    g.ex(L7["LoopBody"], L8)
    g.ex(L8["LoopBody"], c4)
    g.chain(c4, s6)
    return gb.report(g.run(compile_after=True))


def hook():
    """BeginPlay: ... ApplySigns -> ApplyNextLook"""
    ns = B.get_nodes_in_graph(BP, "EventGraph")
    if any(n.node_title.replace(" ", "").startswith(FN) for n in ns):
        print("already hooked")
        return None
    g = gb.G(BP, "EventGraph")
    last = [n for n in ns if n.node_title.startswith("Apply Signs")][0]
    g.ex(gb.N(g, last.node_id), g.me(FN))
    return gb.report(g.run(compile_after=True, layout=False))


def build():
    print(variables())
    print(function())
    print(hook())
    print("saved", unreal.EditorAssetLibrary.save_asset(BP, False))
