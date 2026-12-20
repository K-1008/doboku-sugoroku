"""Swap UMG TextBlocks for RichTextBlocks that render <ruby text="よみ">漢字</> furigana.

Usage inside the editor (execute_python_code):
    import sys; sys.path.append(r"<project>/Tools/UI"); import ruby_text as R
    R.swap("/Game/.../WBP_X", "TXT_Name")            # keep the text as-is
    R.swap("/Game/.../WBP_X", "TXT_Name", markup)    # replace the text with ruby markup

The new RichTextBlock keeps the old one's name, parent, child index, slot layout, font,
colour, shadow, justification and wrapping. It gets the UDoborokuRubyTextDecorator and
override_default_style=True (without that flag every glyph renders as a magenta box).
Graph nodes that called TextBlock::SetText on the old widget must be rebuilt afterwards
(see fix_settext).
"""
import unreal

WS = unreal.WidgetService
BS = unreal.BlueprintService
RUBY_DECORATOR = unreal.load_class(None, "/Script/doboroku_dev.DoborokuRubyTextDecorator")

_SLOT_PROPS = ["layout_data", "auto_size", "z_order",                      # CanvasPanelSlot
               "padding", "horizontal_alignment", "vertical_alignment",    # box / overlay / border
               "size"]


def _obj(wbp, name):
    leaf = wbp.split("/")[-1]
    return unreal.find_object(None, f"{wbp}.{leaf}:WidgetTree.{name}")


def swap(wbp, name, text=None, ruby_scale=None):
    old = _obj(wbp, name)
    if old is None:
        raise RuntimeError(f"{name} not found in {wbp}")
    if isinstance(old, unreal.RichTextBlock):
        if text is not None:
            old.set_editor_property("text", unreal.Text(text))
        return old
    parent = old.get_parent()
    index = parent.get_child_index(old)
    slot = old.get_editor_property("slot")
    saved_slot = {}
    for p in _SLOT_PROPS:
        try:
            saved_slot[p] = slot.get_editor_property(p)
        except Exception:
            pass
    font = old.get_editor_property("font")
    color = old.get_editor_property("color_and_opacity")
    shadow_off = old.get_editor_property("shadow_offset")
    shadow_col = old.get_editor_property("shadow_color_and_opacity")
    common = {}
    for p in ["justification", "auto_wrap_text", "wrap_text_at", "margin", "line_height_percentage",
              "visibility", "render_opacity", "render_transform", "render_transform_pivot",
              "is_enabled", "clipping"]:
        try:
            common[p] = old.get_editor_property(p)
        except Exception:
            pass
    old_text = str(old.get_editor_property("text"))

    WS.remove_component(wbp, name, False)
    res = WS.add_component(wbp, "RichTextBlock", name, parent.get_name(), True, index)
    new = _obj(wbp, name)
    if new is None:
        raise RuntimeError(f"add_component failed: {res}")

    nslot = new.get_editor_property("slot")
    for p, v in saved_slot.items():
        try:
            nslot.set_editor_property(p, v)
        except Exception:
            pass
    for p, v in common.items():
        try:
            new.set_editor_property(p, v)
        except Exception:
            pass
    style = new.get_editor_property("default_text_style_override")
    style.set_editor_property("font", font)
    style.set_editor_property("color_and_opacity", color)
    try:
        if shadow_off.x or shadow_off.y:
            style.import_text(f"(ShadowOffset=(X={shadow_off.x},Y={shadow_off.y}))")
    except Exception:
        pass
    style.set_editor_property("shadow_color_and_opacity", shadow_col)
    new.set_editor_property("default_text_style_override", style)
    new.set_editor_property("override_default_style", True)
    new.set_editor_property("decorator_classes", [RUBY_DECORATOR])
    new.set_editor_property("text", unreal.Text(text if text is not None else old_text))
    return new


def capture_settext(wbp, name):
    """Record every Get <name> -> SetText pair in every graph, then delete those nodes.

    Call BEFORE swap(); pass the result to rebuild_settext() AFTER swap().
    """
    info = BS.get_blueprint_info(wbp)
    graphs = ["EventGraph"] + [f.function_name for f in info.functions] if info else ["EventGraph"]
    recs = []
    for graph in graphs:
        try:
            nodes = BS.get_nodes_in_graph(wbp, graph)
        except Exception:
            continue
        for g in [n for n in nodes if n.node_type == "K2Node_VariableGet" and n.node_title.strip() == f"Get {name}"]:
            gd = BS.get_node_details(wbp, graph, g.node_id)
            tids = {str(c).split(":")[0] for p in gd.output_pins for c in p.connections}
            for tid in tids:
                td = BS.get_node_details(wbp, graph, tid)
                pins = {p.pin_name: p for p in list(td.input_pins) + list(td.output_pins)}
                if "InText" not in pins:
                    raise RuntimeError(f"{graph}: Get {name} feeds non-SetText node {td.node_title}")
                recs.append({"graph": graph,
                             "exec_in": [str(c) for c in pins["execute"].connections],
                             "exec_out": [str(c) for c in pins["then"].connections],
                             "text_in": [str(c) for c in pins["InText"].connections],
                             "text_default": pins["InText"].default_value})
                BS.delete_node(wbp, graph, tid)
            BS.delete_node(wbp, graph, g.node_id)
    return recs


def rebuild_settext(wbp, name, recs):
    for r in recs:
        graph = r["graph"]
        nodes = [{"ref": "get", "type": "variable_get", "params": {"variable": name}},
                 {"ref": "set", "type": "function_call", "params": {"class": "RichTextBlock", "function": "SetText"}}]
        conns = [{"from_": "get." + name, "to": "set.self"}]
        conns += [{"from_": c.replace(":", "."), "to": "set.execute"} for c in r["exec_in"]]
        conns += [{"from_": "set.then", "to": c.replace(":", ".")} for c in r["exec_out"]]
        conns += [{"from_": c.replace(":", "."), "to": "set.InText"} for c in r["text_in"]]
        pd = []
        if not r["text_in"] and r["text_default"]:
            pd.append({"node_ref": "set", "pin_name": "InText", "value": r["text_default"]})
        res = BS.build_graph(wbp, graph, nodes, conns, pd, False, False)
        if res.errors or res.warnings:
            print("build_graph", graph, list(res.errors), list(res.warnings))
