"""Spec add-3 (2026-09-28, request 55): the bridge inspection intro becomes one full-screen picture.

    import intro_add3 as I; I.texture(); I.widget(); I.check()
- T_BridgeInspectBG (SourceArt/BridgeInspection/T_BridgeInspectBG.png, 1920x1080) -> /Game/UI/Minigame, import settings
  copied from T_PipeCleanerBG (which really lives in /Game/MiniGames/PipeCleaner/UI, not /Game/UI/Minigame as the
  spec says).
- WBP_BridgeInspectIntro, laid out like WBP_PipeCleanerIntro: Img_BGFill (full screen) + Img_BG (the picture,
  anchors 0..1 = stretched to the viewport, the pipe intro's way of handling non-16:9 screens); the placeholder
  texts / panel are collapsed, not deleted.
- Btn_Start stays (its OnClicked -> GS.CloseIntro when bIntroActive) but draws nothing and covers the picture's
  "ボタンをおしてスタート！" band, x 70..1850 / y 930..1055 of 1920x1080, as anchor fractions so it follows the stretched
  picture. A / Space keep closing the intro through BP_BridgeInspectionPC (IA_Confirm), unchanged.
"""
import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
SRC = "C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/SourceArt/BridgeInspection/T_BridgeInspectBG.png"
DST = "/Game/UI/Minigame"
TEX = DST + "/T_BridgeInspectBG"
REF = "/Game/MiniGames/PipeCleaner/UI/T_PipeCleanerBG"
W = "/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectIntro"
KEYS = ("compression_settings", "srgb", "lod_group", "mip_gen_settings", "never_stream", "filter", "power_of_two_mode",
        "address_x", "address_y")
BAND = (70, 930, 1850, 1055)
HIDE = ("Pnl_Dim", "Txt_Title", "Txt_Body", "Txt_Prompt", "Txt_Table", "Txt_Foot")


def _w(name):
    return unreal.find_object(None, "%s.WBP_BridgeInspectIntro:WidgetTree.%s" % (W, name))


def texture():
    t = unreal.AssetImportTask()
    for k, v in (("filename", SRC), ("destination_path", DST), ("destination_name", "T_BridgeInspectBG"),
                 ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    AT.import_asset_tasks([t])
    tex, ref = EAL.load_asset(TEX), EAL.load_asset(REF)
    for k in KEYS:
        tex.set_editor_property(k, ref.get_editor_property(k))
    EAL.save_asset(TEX, only_if_is_dirty=False)
    return {k: str(tex.get_editor_property(k)).split(".")[-1] for k in KEYS}


def _anchor(wd, a0, a1):
    s = wd.get_editor_property("slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(*a0), maximum=unreal.Vector2D(*a1)))
    ld.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
    ld.set_editor_property("alignment", unreal.Vector2D(0, 0))
    s.set_editor_property("layout_data", ld)


def widget():
    img = _w("Img_BG")
    b = img.get_editor_property("brush")
    b.set_editor_property("resource_object", EAL.load_asset(TEX))
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    b.set_editor_property("tiling", unreal.SlateBrushTileType.NO_TILE)
    img.set_editor_property("brush", b)
    img.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    _anchor(img, (0, 0), (1, 1))
    for n in HIDE:
        _w(n).set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
    btn = _w("Btn_Start")
    st = btn.get_editor_property("widget_style")
    for k in ("normal", "hovered", "pressed", "disabled"):
        br = st.get_editor_property(k)
        br.set_editor_property("draw_as", unreal.SlateBrushDrawType.NO_DRAW_TYPE)
        st.set_editor_property(k, br)
    btn.set_editor_property("widget_style", st)
    btn.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
    x0, y0, x1, y1 = BAND
    _anchor(btn, (x0 / 1920.0, y0 / 1080.0), (x1 / 1920.0, y1 / 1080.0))
    # keep the button above the picture in draw order (it already comes after Img_BG in Root)
    bp = EAL.load_asset(W)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    return str(bp.get_editor_property("status")), EAL.save_asset(W, only_if_is_dirty=False)


def check():
    out = {}
    root = _w("Root")
    for i in range(root.get_children_count()):
        c = root.get_child_at(i)
        ld = c.get_editor_property("slot").get_editor_property("layout_data")
        a = ld.get_editor_property("anchors")
        out["%d %s" % (i, c.get_name())] = (str(c.get_editor_property("visibility")).split(".")[-1],
                                           tuple(round(v, 4) for v in (a.minimum.x, a.minimum.y, a.maximum.x, a.maximum.y)))
    out["Img_BG"] = _w("Img_BG").get_editor_property("brush").get_editor_property("resource_object").get_name()
    out["Btn draw"] = [str(_w("Btn_Start").get_editor_property("widget_style").get_editor_property(k).get_editor_property("draw_as")).split(".")[-1]
                       for k in ("normal", "hovered", "pressed", "disabled")]
    out["focusable"] = _w("Btn_Start").get_editor_property("is_focusable")
    return out
