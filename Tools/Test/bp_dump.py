"""Read-only compact dump of a Blueprint graph (2026-09-26, race course survey).

    import bp_dump as B; print(B.dump("/Game/Blueprints/BP_VehicleBase", "EventGraph"))
One line per node: id | title | data inputs (source node title.pin, or literal) | exec outputs -> target ids.
"""
import unreal

BS = unreal.BlueprintService


def dump(bp, graph, only=None, maxlen=46):
    ns = BS.get_nodes_in_graph(bp, graph) or []
    title = {n.node_id: n.node_title.replace("\n", " ").replace("\r", "").replace("ターゲットは ", "")[:maxlen] for n in ns}
    out = []
    for n in ns:
        if only and not any(k in title[n.node_id] for k in only):
            continue
        d = BS.get_node_details(bp, graph, n.node_id)
        ins = []
        for p in d.input_pins:
            if p.pin_category == "exec" or p.pin_name in ("self",):
                if p.pin_name == "self" and p.connections:
                    ins.append("self<-" + title.get(p.connections[0].split(":")[0], "?")[:24])
                continue
            if p.connections:
                srcs = ",".join(title.get(c.split(":")[0], "?")[:30] + "." + c.split(":")[1][:18] for c in p.connections)
                ins.append("%s<-%s" % (p.pin_name[:20], srcs))
            elif p.default_value not in ("", None):
                ins.append("%s=%s" % (p.pin_name[:20], p.default_value[:24]))
        outs = []
        for p in d.output_pins:
            if p.pin_category == "exec" and p.connections:
                outs.append("%s->%s" % (p.pin_name, ",".join(c.split(":")[0][:6] for c in p.connections)))
        out.append("%s | %s | %s | %s" % (n.node_id[:6], title[n.node_id], "; ".join(ins), " ".join(outs)))
    return "\n".join(out)
