"""Board sound effects (2026-09-26, SourceArt/Audio/BoardSE_UE spec).

Splices sound nodes into existing exec chains WITHOUT changing the order of the existing nodes:
    src.pin -> [new nodes] -> (old target of src.pin)
Every splice is appended to LOG so it can be reported / undone (reconnect src.pin -> old target, delete new nodes).
"""
import unreal

BS = unreal.BlueprintService
SND = "/Game/Audio/SE/Board/"
LOG = []


def snd(name):
    return SND + name + "." + name


def fid(bp, g, short):
    for n in BS.get_nodes_in_graph(bp, g):
        if n.node_id.startswith(short):
            return n.node_id
    raise KeyError(short)


def node_by_title(bp, g, title_start):
    return [n for n in BS.get_nodes_in_graph(bp, g) if n.node_title.replace("\n", " ").startswith(title_start)]


def targets(bp, g, nid, pin):
    d = BS.get_node_details(bp, g, nid)
    return [c for p in d.output_pins if p.pin_name == pin for c in p.connections]


def _pos(bp, g, nid):
    for n in BS.get_nodes_in_graph(bp, g):
        if n.node_id == nid:
            for a in ("pos_x", "position_x", "node_pos_x", "x"):
                if hasattr(n, a):
                    return getattr(n, a), getattr(n, a.replace("x", "y"))
    return None


def splice(bp, g, src, src_pin, nodes, conns, defaults, entry, exits, label):
    """Insert `nodes` between src.src_pin and its single current target.
    entry: 'ref.pin' that receives src.src_pin; exits: ['ref.pin', ...] that go to the old target."""
    tg = targets(bp, g, src, src_pin)
    if len(tg) > 1:
        raise RuntimeError("%s: %s.%s has %d targets" % (label, src[:8], src_pin, len(tg)))
    old = tg[0].replace(":", ".", 1) if tg else None
    if tg:
        BS.disconnect_pin(bp, g, src, src_pin)
    c = list(conns) + [{"from_": "%s.%s" % (src, src_pin), "to": entry}]
    if old:
        c += [{"from_": e, "to": old} for e in exits]
    r = BS.build_graph(bp, g, nodes, c, defaults, False, False)
    ids = {}
    try:
        ids = dict(r.ref_to_node_id)
    except Exception:
        pass
    p = _pos(bp, g, src)
    if p:
        for i, nid in enumerate(ids.values()):
            try:
                BS.set_node_position(bp, g, nid, p[0] + 60 + 260 * i, p[1] + 260)
            except Exception:
                pass
    LOG.append({"bp": bp, "graph": g, "src": src, "pin": src_pin, "old_target": old, "new": ids, "label": label,
                "ok": r.success, "errors": list(r.errors), "warnings": list(r.warnings)})
    if not r.success or list(r.errors) or list(r.warnings):
        print("PROBLEM", label, list(r.errors), list(r.warnings))
    print("SPLICED:", label, "|", bp.split("/")[-1], g, src[:8] + "." + src_pin, "->", list(ids.values()), "->", old)
    return ids, old


def set_sound(bp, g, nid, sound):
    """build_graph drops object pin defaults ('Schema dropped value'); set_node_pin_value works (verify with sounds_in)."""
    ok = BS.set_node_pin_value(bp, g, nid, "Sound", snd(sound))
    if not ok:
        print("PROBLEM set Sound", bp, nid, sound)
    return ok


def play2d(bp, g, src, src_pin, sound, label):
    """src.pin -> PlaySound2D(sound) -> old target"""
    ids, old = splice(bp, g, src, src_pin,
                      [{"ref": "ps", "type": "function_call", "params": {"class": "GameplayStatics", "function": "PlaySound2D"}}],
                      [], [], "ps.execute", ["ps.then"], label)
    set_sound(bp, g, ids["ps"], sound)
    return ids, old


def start_loop(bp, g, src, src_pin, var, sound, label):
    """src.pin -> if NOT (IsValid(var) and var.IsPlaying): var = SpawnSound2D(sound) -> old target.
    Nested branches, not a pure AND (Blueprint AND does not short-circuit: IsPlaying on None would warn)."""
    nodes = [{"ref": "g", "type": "variable_get", "params": {"variable": var}},
             {"ref": "isv", "type": "function_call", "params": {"class": "KismetSystemLibrary", "function": "IsValid"}},
             {"ref": "b1", "type": "branch", "params": {}},
             {"ref": "ip", "type": "function_call", "params": {"class": "AudioComponent", "function": "IsPlaying"}},
             {"ref": "b2", "type": "branch", "params": {}},
             {"ref": "sp", "type": "function_call", "params": {"class": "GameplayStatics", "function": "SpawnSound2D"}},
             {"ref": "set", "type": "variable_set", "params": {"variable": var}}]
    conns = [{"from_": "g." + var, "to": "isv.Object"}, {"from_": "isv.ReturnValue", "to": "b1.Condition"},
             {"from_": "g." + var, "to": "ip.self"}, {"from_": "ip.ReturnValue", "to": "b2.Condition"},
             {"from_": "b1.then", "to": "b2.execute"}, {"from_": "b1.else", "to": "sp.execute"},
             {"from_": "b2.else", "to": "sp.execute"}, {"from_": "sp.then", "to": "set.execute"},
             {"from_": "sp.ReturnValue", "to": "set." + var}]
    ids, old = splice(bp, g, src, src_pin, nodes, conns, [], "b1.execute", ["b2.then", "set.then"], label)
    set_sound(bp, g, ids["sp"], sound)
    return ids, old


def stop_loop(bp, g, src, src_pin, var, label, then_sound=None):
    """src.pin -> if IsValid(var): var.Stop -> [PlaySound2D(then_sound)] -> old target"""
    nodes = [{"ref": "g", "type": "variable_get", "params": {"variable": var}},
             {"ref": "isv", "type": "function_call", "params": {"class": "KismetSystemLibrary", "function": "IsValid"}},
             {"ref": "b", "type": "branch", "params": {}},
             {"ref": "st", "type": "function_call", "params": {"class": "AudioComponent", "function": "Stop"}}]
    conns = [{"from_": "g." + var, "to": "isv.Object"}, {"from_": "isv.ReturnValue", "to": "b.Condition"},
             {"from_": "g." + var, "to": "st.self"}, {"from_": "b.then", "to": "st.execute"}]
    exits = ["b.else", "st.then"]
    if then_sound:
        nodes.append({"ref": "ps", "type": "function_call", "params": {"class": "GameplayStatics", "function": "PlaySound2D"}})
        conns += [{"from_": "b.else", "to": "ps.execute"}, {"from_": "st.then", "to": "ps.execute"}]
        exits = ["ps.then"]
    ids, old = splice(bp, g, src, src_pin, nodes, conns, [], "b.execute", exits, label)
    if then_sound:
        set_sound(bp, g, ids["ps"], then_sound)
    return ids, old


def pins(bp, g, nid):
    d = BS.get_node_details(bp, g, nid)
    return ([(p.pin_name, len(p.connections)) for p in d.input_pins], [(p.pin_name, len(p.connections)) for p in d.output_pins])


def sounds_in(bp, g):
    """[(node refPath tail, Sound pin value, exec connected?)] for every node with a Sound pin (engine tool readback)."""
    import vibeue
    T = "editor_toolset.toolsets.blueprint.BlueprintTools"
    name = bp.split("/")[-1]
    refs = vibeue.exec_tool(T, "find_nodes", {"graph": {"refPath": "%s.%s:%s" % (bp, name, g)}, "title": "",
                                               "node_class": {"refPath": "/Script/BlueprintGraph.K2Node_CallFunction"}})
    out = []
    if not refs:
        return out
    for info in vibeue.exec_tool(T, "get_node_infos", {"nodes": refs}):
        pins = info.get("input_pins", [])
        s = [p for p in pins if p.get("name") == "Sound"]
        if s:
            ex = [p for p in pins if p.get("name") == "execute"]
            out.append((s[0]["pin_id"]["node"]["refPath"].split(".")[-1], s[0].get("value"),
                        bool(ex and ex[0].get("connected_pins"))))
    return out


def compile_check(bp):
    a = unreal.EditorAssetLibrary.load_asset(bp)
    unreal.BlueprintEditorLibrary.compile_blueprint(a)
    st = a.get_editor_property("status")
    ok = unreal.EditorAssetLibrary.save_asset(bp, only_if_is_dirty=False)
    print("COMPILED:", bp.split("/")[-1], st, "saved", ok)
    return st
