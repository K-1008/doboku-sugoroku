"""Helpers for building the bridge inspection minigame from Python (editor only).

    import bi_util as U
    U.et("list_graphs", {...})          # engine BlueprintTools call, returns decoded value
    U.types(graph_ref, "Math|Vector2D") # find_node_types -> list of type ids
    U.dsl(graph_ref, code)              # write_graph_dsl, returns (ok, message)
"""
import json

import unreal

ROOT = "/Game/MiniGames/BridgeInspection"
BP = ROOT + "/Blueprints/"
UI = ROOT + "/UI/"


def et(tool, args, toolset="editor_toolset.toolsets.blueprint.BlueprintTools"):
    r = unreal.ToolsetRegistry.execute_tool(toolset, tool, json.dumps(args))
    v = r.value
    try:
        v = json.loads(v)
        if isinstance(v, dict) and "returnValue" in v:
            v = v["returnValue"]
    except Exception:
        pass
    err = r.error if hasattr(r, "error") else None
    return v if not err else ("ERROR", str(err)[:400])


def ref(asset_path):
    """/Game/X/BP_Y -> {'refPath': '/Game/X/BP_Y.BP_Y'}"""
    name = asset_path.rsplit("/", 1)[1]
    return {"refPath": asset_path + "." + name}


def gref(asset_path, graph):
    return {"refPath": ref(asset_path)["refPath"] + ":" + graph}


def types(asset_path, graph, flt, limit=40):
    v = et("find_node_types", {"graph": gref(asset_path, graph), "type_id_filter": flt, "context_pins": []})
    out = []
    if isinstance(v, list):
        for t in v:
            out.append(t.get("type_id", t) if isinstance(t, dict) else t)
    else:
        return v
    return out[:limit]


def pins(asset_path, graph, type_id):
    return et("get_node_type_pins", {"graph": gref(asset_path, graph), "type_id": type_id})


def dsl(asset_path, graph, code):
    return et("write_graph_dsl", {"graph": gref(asset_path, graph), "code": code})


def add_fn(asset_path, name, params=(), outputs=()):
    """params / outputs: (name, type) or (name, type, container)"""
    et("add_function_graph", {"blueprint": ref(asset_path), "graph_name": name})
    for io, lst in ((True, params), (False, outputs)):
        for p in lst:
            a = {"graph": gref(asset_path, name), "param_name": p[0], "param_type": p[1], "input_param": io}
            if len(p) > 2:
                a["container_type"] = p[2]
            et("add_function_param", a)


def add_var(asset_path, name, type_name, container=None):
    a = {"blueprint": ref(asset_path), "name": name, "type_name": type_name}
    if container:
        a["container_type"] = container
    return et("add_variable", a)


def add_obj_var(asset_path, name, class_ref, container=None):
    a = {"blueprint": ref(asset_path), "name": name, "object_class": {"refPath": class_ref}}
    if container:
        a["container_type"] = container
    return et("add_object_variable", a)


def compile_save(asset_path):
    bp = unreal.EditorAssetLibrary.load_asset(asset_path)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    st = bp.get_editor_property("status")
    ok = unreal.EditorAssetLibrary.save_asset(asset_path, only_if_is_dirty=False)
    return st, ok


def errors(n=12):
    import vibeue
    r = vibeue.exec_tool("EditorToolset.LogsToolset", "GetLogEntries",
                         {"category": "LogBlueprint", "pattern": "Error", "maxEntries": n})
    return r


def retarget(asset_path, old_cls, new_cls, var_names=()):
    """Point a duplicated Blueprint at another class: retype object variables, then retarget every node
    (casts, member get/set, function calls) whose baked class is old_cls. Classes are object paths (..._C)."""
    bp = unreal.EditorAssetLibrary.load_asset(asset_path)
    BEL = unreal.BlueprintEditorLibrary
    newc = unreal.load_object(None, new_cls)
    for v in var_names:
        BEL.change_member_variable_type(bp, v, BEL.get_object_reference_type(newc))
    n = 0
    for gi in unreal.BlueprintService.list_graphs(asset_path):
        nodes = et("find_nodes", {"graph": gref(asset_path, gi.graph_name), "title": ""})
        if not isinstance(nodes, list):
            continue
        for nd in nodes:
            r = nd.get("refPath") if isinstance(nd, dict) else None
            if not r:
                continue
            et("retarget_node_class", {"node": {"refPath": r}, "old_class": {"refPath": old_cls}, "new_class": {"refPath": new_cls}})
            n += 1
    return n


def rebuild_members(asset_path, old_cls_path, new_cls_name):
    """Recreate member get/set and function-call nodes whose 'self' pin is typed old_cls_path, with the same wiring,
    as nodes of new_cls_name (a class name like BP_GS_BridgeInspection_C)."""
    import gb
    BS = unreal.BlueprintService
    done = []
    for gi in BS.list_graphs(asset_path):
        gname = gi.graph_name
        recs = []
        for n in BS.get_nodes_in_graph(asset_path, gname) or []:
            if n.node_type not in ("K2Node_VariableGet", "K2Node_VariableSet", "K2Node_CallFunction"):
                continue
            d = BS.get_node_details(asset_path, gname, n.node_id)
            sp = [p for p in d.input_pins if p.pin_name == "self"]
            if not sp or sp[0].type_path != old_cls_path:
                continue
            pins = [(p.pin_name, True, list(p.connections), p.default_value) for p in d.input_pins] + \
                   [(p.pin_name, False, list(p.connections), None) for p in d.output_pins]
            recs.append((n.node_id, n.node_type, d.variable_name, d.function_name, pins))
        if not recs:
            continue
        g = gb.G(asset_path, gname)
        made = []
        for nid, typ, var, fn, pins in recs:
            if typ == "K2Node_VariableGet":
                nn = g._add("member_get", {"member": str(var), "class": new_cls_name}, {})
            elif typ == "K2Node_VariableSet":
                nn = g._add("member_set", {"member": str(var), "class": new_cls_name}, {})
            else:
                nn = g._add("function_call", {"class": new_cls_name, "function": str(fn)}, {})
            made.append((nn.ref, pins))
            BS.delete_node(asset_path, gname, nid)
        res = g.run(False, False)
        ids = res.ref_to_node_id
        for ref, pins in made:
            nid = ids[ref]
            for pname, is_in, conns, dflt in pins:
                for c in conns:
                    og, op = c.split(":", 1)
                    if is_in:
                        BS.connect_nodes(asset_path, gname, og, op, nid, pname)
                    else:
                        BS.connect_nodes(asset_path, gname, nid, pname, og, op)
                if is_in and not conns and dflt not in (None, "") and pname not in ("self", "execute"):
                    BS.set_node_pin_value(asset_path, gname, nid, pname, dflt)
        done.append((gname, len(recs)))
    return done


def port(asset_path, old_cls_path, new_cls_path, var_names):
    """Full retarget of a duplicated Blueprint from old_cls_path to new_cls_path (object paths ending in _C)."""
    BS = unreal.BlueprintService
    BEL = unreal.BlueprintEditorLibrary
    bp = unreal.EditorAssetLibrary.load_asset(asset_path)
    newc = unreal.load_object(None, new_cls_path)
    new_name = new_cls_path.rsplit(".", 1)[1]
    for v in var_names:
        BEL.change_member_variable_type(bp, v, BEL.get_object_reference_type(newc))
    log = []
    for gi in BS.list_graphs(asset_path):
        g = gi.graph_name
        for n in BS.get_nodes_in_graph(asset_path, g) or []:
            if n.node_type in ("K2Node_VariableGet", "K2Node_VariableSet"):
                d = BS.get_node_details(asset_path, g, n.node_id)
                if str(d.variable_name) in var_names:
                    BS.refresh_node(asset_path, g, n.node_id, False)
            if n.node_type == "K2Node_DynamicCast":
                d = BS.get_node_details(asset_path, g, n.node_id)
                outs = [(p.pin_name, list(p.connections)) for p in d.output_pins if p.pin_name.startswith("As")]
                nodes = et("find_nodes", {"graph": gref(asset_path, g), "title": ""})
                for nd in nodes if isinstance(nodes, list) else []:
                    et("retarget_node_class", {"node": {"refPath": nd["refPath"]}, "old_class": {"refPath": old_cls_path},
                                               "new_class": {"refPath": new_cls_path}})
                BS.refresh_node(asset_path, g, n.node_id, False)
                d2 = BS.get_node_details(asset_path, g, n.node_id)
                newpin = [p.pin_name for p in d2.output_pins if p.pin_name.startswith("As") and "Pipe" not in p.pin_name]
                for pn, conns in outs:
                    for c in conns:
                        og, op = c.split(":", 1)
                        BS.connect_nodes(asset_path, g, n.node_id, newpin[0], og, op)
                log.append((g, "cast", newpin))
    log.append(rebuild_members(asset_path, old_cls_path, new_name))
    return log
