"""Spec add-2 section 2 / 7: magnifier pictures in WBP_BridgeInspectHUD.

    import hud_add2 as H; H.vars(); H.tree(); H.graph(); H.check()
- MagRing_0..3 (Image) now show T_BI_Magnifier_1P..4P at 256x256, centred on MagPos (graph offset -60 -> -128).
  Tint is white; while stunned the picture is swapped to T_BI_Magnifier_Miss (was: grey tint). The big X and the
  seconds stay as before. MagHandle_0..3 (the old handle bars) are collapsed, not deleted.
- ListBand: black 0.4 band behind Txt_List (y 960..1060), under the list text.
Node ids below are the ones hud_graph.graph() created (read 2026-09-28); re-run hud_graph.graph() => re-read them.
"""
import unreal

import bi_util as U
import gb
from hud_build import W, WC

BS = unreal.BlueprintService
WS = unreal.WidgetService
EAL = unreal.EditorAssetLibrary
UI = "/Game/MiniGames/BridgeInspection/UI/"
MAGS = [UI + "T_BI_Magnifier_%dP.T_BI_Magnifier_%dP" % (i, i) for i in range(1, 5)]
MISS = UI + "T_BI_Magnifier_Miss.T_BI_Magnifier_Miss"
RING_GET = "D5DC1E2A48DFE7EE109610996450BDB8"      # Array_Get(Rings, loop index)
RING_OFFSET = "3B5BB186"                             # MakeVector2D(-60, -60) prefix
RING_COLOR = "57E23C344F91C1EB1015CCBE17C144A1"    # Image.SetColorAndOpacity(ring, SelectColor(grey, player, stunned))
STUN_THEN_END = "29A641804FE2C3A0D565F886540491E6"  # stunned: ... MagSec visible (last node)
STUN_ELSE_END = "8BF3ADAD464D38A32993ABB15F40D483"  # not stunned: ... MagSec collapsed (last node)


def _w(name):
    return unreal.find_object(None, "%s.WBP_BridgeInspectHUD:WidgetTree.%s" % (W, name))


def _full(prefix):
    return [n.node_id for n in BS.get_nodes_in_graph(W, "EventGraph") if n.node_id.startswith(prefix)][0]


def vars():
    names = [v.variable_name for v in BS.get_blueprint_info(W).variables]
    if "MagTextures" not in names:
        U.add_obj_var(W, "MagTextures", "/Script/Engine.Texture2D", "ARRAY")
    if "MagMissTexture" not in names:
        U.add_obj_var(W, "MagMissTexture", "/Script/Engine.Texture2D")
    r = [BS.set_variable_default_value(W, "MagTextures", "(%s)" % ",".join('"%s"' % p for p in MAGS)),
         BS.set_variable_default_value(W, "MagMissTexture", '"%s"' % MISS)]
    return r, U.compile_save(W)


def tree():
    out = []
    for i in range(4):
        img = _w("MagRing_%d" % i)
        b = img.get_editor_property("brush")
        b.set_editor_property("resource_object", EAL.load_asset(MAGS[i].split(".")[0]))
        b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
        b.set_editor_property("tiling", unreal.SlateBrushTileType.NO_TILE)
        b.set_editor_property("tint_color", unreal.SlateColor(specified_color=unreal.LinearColor(1, 1, 1, 1)))
        img.set_editor_property("brush", b)
        img.set_editor_property("color_and_opacity", unreal.LinearColor(1, 1, 1, 1))
        s = img.get_editor_property("slot")
        ld = s.get_editor_property("layout_data")
        o = ld.get_editor_property("offsets")
        ld.set_editor_property("offsets", unreal.Margin(o.left, o.top, 256, 256))
        s.set_editor_property("layout_data", ld)
        _w("MagHandle_%d" % i).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        out.append(("MagRing_%d" % i, MAGS[i].split(".")[-1]))
    # list band (black, 40 %) just under Txt_List
    if _w("ListBand") is None:
        design = _w("Design")
        idx = design.get_child_index(_w("Txt_List"))
        r = WS.add_component(W, "Image", "ListBand", "Design", True, idx)
        out.append(("ListBand added", getattr(r, "success", r), idx))
    band = _w("ListBand")
    b = band.get_editor_property("brush")
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    band.set_editor_property("brush", b)
    band.set_editor_property("color_and_opacity", unreal.LinearColor(0, 0, 0, 0.4))
    band.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    s = band.get_editor_property("slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(0, 0)))
    ld.set_editor_property("offsets", unreal.Margin(0, 960, 1920, 100))
    s.set_editor_property("layout_data", ld)
    out.append(U.compile_save(W))
    return out


def graph():
    out = []
    off = _full(RING_OFFSET)
    out.append(("offset", BS.set_node_pin_value(W, "EventGraph", off, "X", "-128"),
                BS.set_node_pin_value(W, "EventGraph", off, "Y", "-128")))
    out.append(("white", BS.disconnect_pin(W, "EventGraph", RING_COLOR, "InColorAndOpacity"),
                BS.set_node_pin_value(W, "EventGraph", RING_COLOR, "InColorAndOpacity", "(R=1.000000,G=1.000000,B=1.000000,A=1.000000)")))
    d = BS.get_node_details(W, "EventGraph", RING_GET)
    idx_src = [p for p in d.input_pins if p.pin_name == "Index"][0].connections[0]      # "GUID:Pin"
    g = gb.G(W, "EventGraph", WC)
    ring = gb.N(g, RING_GET, "Item")
    idx = gb.Src(gb.N(g, idx_src.split(":")[0]), idx_src.split(":")[1])
    tex = g.aget(g.get("MagTextures").o(), idx)
    miss = g.call("Image", "SetBrushFromTexture", out="then", self_=ring.o(), Texture=g.get("MagMissTexture").o(), bMatchSize=False)
    norm = g.call("Image", "SetBrushFromTexture", out="then", self_=ring.o(), Texture=tex.o(), bMatchSize=False)
    g.ex(gb.N(g, STUN_THEN_END), miss)
    g.ex(gb.N(g, STUN_ELSE_END), norm)
    res = g.run(compile_after=True, layout=False)
    out.append(gb.report(res))
    out.append(U.compile_save(W))
    return out


def check():
    out = {}
    for i in range(4):
        img = _w("MagRing_%d" % i)
        o = img.get_editor_property("slot").get_editor_property("layout_data").get_editor_property("offsets")
        out["MagRing_%d" % i] = (img.get_editor_property("brush").get_editor_property("resource_object").get_name(), o.right, o.bottom,
                                 str(_w("MagHandle_%d" % i).get_editor_property("visibility")).split(".")[-1])
    for nid in (STUN_THEN_END, STUN_ELSE_END):
        d = BS.get_node_details(W, "EventGraph", nid)
        out[nid[:8] + ".then"] = [c for p in d.output_pins if p.pin_name == "then" for c in p.connections]
    d = BS.get_node_details(W, "EventGraph", RING_COLOR)
    out["ring colour"] = [(p.default_value, list(p.connections)) for p in d.input_pins if p.pin_name == "InColorAndOpacity"]
    d = BS.get_node_details(W, "EventGraph", _full(RING_OFFSET))
    out["offset"] = [(p.pin_name, p.default_value) for p in d.input_pins]
    out["status"] = str(EAL.load_asset(W).get_editor_property("status"))
    return out
