"""Spec add-4 section 1 (2026-09-28): the defect list at the bottom of WBP_BridgeInspectHUD becomes a picture.

    import legend_add4 as G; G.texture(); G.hud(); G.check()
T_BI_DefectLegend (2800x200, real alpha) -> /Game/MiniGames/BridgeInspection/UI (UserInterface2D, UI group, no mips,
sRGB). Img_Legend (Image, Draw As Image, No Tile) at x 260 / y 960 / 1400 x 100 inside the 1920x1080 Design canvas
(request 49), at Txt_List's place in the draw order. Txt_List and ListBand (spec add-2) are collapsed, not deleted.
"""
import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
WS = unreal.WidgetService
SRC = "C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/SourceArt/BridgeInspection/T_BI_DefectLegend.png"
UI = "/Game/MiniGames/BridgeInspection/UI"
TEX = UI + "/T_BI_DefectLegend"
W = UI + "/WBP_BridgeInspectHUD"


def _w(name):
    return unreal.find_object(None, "%s.WBP_BridgeInspectHUD:WidgetTree.%s" % (W, name))


def texture():
    t = unreal.AssetImportTask()
    for k, v in (("filename", SRC), ("destination_path", UI), ("destination_name", "T_BI_DefectLegend"),
                 ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    AT.import_asset_tasks([t])
    tex = EAL.load_asset(TEX)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("srgb", True)
    EAL.save_asset(TEX, only_if_is_dirty=False)
    return tex.blueprint_get_size_x(), tex.blueprint_get_size_y()


def hud():
    out = []
    if _w("Img_Legend") is None:
        idx = _w("Design").get_child_index(_w("Txt_List"))
        r = WS.add_component(W, "Image", "Img_Legend", "Design", True, idx)
        out.append(("added", getattr(r, "success", r), idx))
    img = _w("Img_Legend")
    b = img.get_editor_property("brush")
    b.set_editor_property("resource_object", EAL.load_asset(TEX))
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    b.set_editor_property("tiling", unreal.SlateBrushTileType.NO_TILE)
    img.set_editor_property("brush", b)
    img.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    s = img.get_editor_property("slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(0, 0)))
    ld.set_editor_property("offsets", unreal.Margin(260, 960, 1400, 100))
    ld.set_editor_property("alignment", unreal.Vector2D(0, 0))
    s.set_editor_property("layout_data", ld)
    for n in ("Txt_List", "ListBand"):
        _w(n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    bp = EAL.load_asset(W)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    out.append((str(bp.get_editor_property("status")), EAL.save_asset(W, only_if_is_dirty=False)))
    return out


def check():
    img = _w("Img_Legend")
    ld = img.get_editor_property("slot").get_editor_property("layout_data")
    o = ld.get_editor_property("offsets")
    return dict(parent=img.get_parent().get_name(), index=_w("Design").get_child_index(img),
                offsets=(o.left, o.top, o.right, o.bottom), tex=img.get_editor_property("brush").get_editor_property("resource_object").get_name(),
                txt_list=str(_w("Txt_List").get_editor_property("visibility")).split(".")[-1],
                band=str(_w("ListBand").get_editor_property("visibility")).split(".")[-1])
