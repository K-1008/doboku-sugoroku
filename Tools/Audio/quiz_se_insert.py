"""Quiz correct / wrong sounds (2026-09-26, SourceArt/Audio/QuizSE_UE spec).

In ResolveQuizResults / ResolvePostGoalQuizResults the existing For Each Loop's Completed pin goes straight to
`Call On Quiz Resolved` (the moment the answer is shown). This splices, between the two:
    Set QuizSEAnyCorrect=false -> ForEachLoop(participants): if IsCorrect(elem) -> Set QuizSEAnyCorrect=true
    -> Completed -> Branch(QuizSEAnyCorrect): PlaySound2D(SE_Quiz_Correct) / PlaySound2D(SE_Quiz_Wrong, x0.25)
    -> Call On ... Resolved (old target)
The existing loop, scoring and broadcast are not changed or reordered.
"""
import unreal
import board_se_insert as S

BS = unreal.BlueprintService
GS = "/Game/Doboroku/Blueprints/Core/BP_DoborokuGameState"
QSND = "/Game/Audio/SE/Quiz/"
WRONG_VOLUME = "0.25"


def insert(graph, loop_short, participants_var, check_func, label):
    loop = S.fid(GS, graph, loop_short)
    tg = S.targets(GS, graph, loop, "Completed")
    if len(tg) != 1:
        raise RuntimeError("%s: Completed has %d targets" % (label, len(tg)))
    old = tg[0].replace(":", ".", 1)
    BS.disconnect_pin(GS, graph, loop, "Completed")
    p = S._pos(GS, graph, loop) or (0, 0)
    l2 = BS.add_macro_instance_node(GS, graph, "ForEachLoop", p[0] + 300, p[1] + 500)
    if not l2:
        raise RuntimeError("%s: ForEachLoop not created (Completed of %s is DISCONNECTED - reconnect to %s)" % (label, loop, old))
    nodes = [
        {"ref": "setf", "type": "variable_set", "params": {"variable": "QuizSEAnyCorrect"}},
        {"ref": "getp", "type": "variable_get", "params": {"variable": participants_var}},
        {"ref": "chk", "type": "function_call", "params": {"class": "BP_DoborokuGameState_C", "function": check_func}},
        {"ref": "br", "type": "branch", "params": {}},
        {"ref": "sett", "type": "variable_set", "params": {"variable": "QuizSEAnyCorrect"}},
        {"ref": "getv", "type": "variable_get", "params": {"variable": "QuizSEAnyCorrect"}},
        {"ref": "br2", "type": "branch", "params": {}},
        {"ref": "psC", "type": "function_call", "params": {"class": "GameplayStatics", "function": "PlaySound2D"}},
        {"ref": "psW", "type": "function_call", "params": {"class": "GameplayStatics", "function": "PlaySound2D"}},
    ]
    conns = [
        {"from_": loop + ".Completed", "to": "setf.execute"},
        {"from_": "setf.then", "to": l2 + ".Exec"},
        {"from_": "getp." + participants_var, "to": l2 + ".Array"},
        {"from_": l2 + ".LoopBody", "to": "chk.execute"},
        {"from_": l2 + ".Array Element", "to": "chk.Player"},
        {"from_": "chk.then", "to": "br.execute"},
        {"from_": "chk.IsCorrect", "to": "br.Condition"},
        {"from_": "br.then", "to": "sett.execute"},
        {"from_": l2 + ".Completed", "to": "br2.execute"},
        {"from_": "getv.QuizSEAnyCorrect", "to": "br2.Condition"},
        {"from_": "br2.then", "to": "psC.execute"},
        {"from_": "br2.else", "to": "psW.execute"},
        {"from_": "psC.then", "to": old},
        {"from_": "psW.then", "to": old},
    ]
    r = BS.build_graph(GS, graph, nodes, conns, [], False, False)
    ids = dict(r.ref_to_node_id)
    ids["loop2"] = l2
    if not r.success or list(r.errors) or list(r.warnings):
        print("PROBLEM", label, list(r.errors), list(r.warnings))
    # literals (build_graph drops object defaults and ignores variable_set values)
    BS.set_node_pin_value(GS, graph, ids["setf"], "QuizSEAnyCorrect", "false")
    BS.set_node_pin_value(GS, graph, ids["sett"], "QuizSEAnyCorrect", "true")
    BS.set_node_pin_value(GS, graph, ids["psC"], "Sound", QSND + "SE_Quiz_Correct.SE_Quiz_Correct")
    BS.set_node_pin_value(GS, graph, ids["psW"], "Sound", QSND + "SE_Quiz_Wrong.SE_Quiz_Wrong")
    BS.set_node_pin_value(GS, graph, ids["psW"], "VolumeMultiplier", WRONG_VOLUME)
    for i, k in enumerate(["setf", "getp", "chk", "br", "sett", "getv", "br2", "psC", "psW"]):
        try:
            BS.set_node_position(GS, graph, ids[k], p[0] + 300 + 260 * (i % 5), p[1] + 750 + 220 * (i // 5))
        except Exception:
            pass
    print("SPLICED:", label, "|", graph, loop[:8] + ".Completed ->", ids, "->", old)
    return ids, old
