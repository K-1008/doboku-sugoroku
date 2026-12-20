"""Small UMG helpers for the minigame UI work (2026-09-27, SourceArt/UI/MinigameUI). Run inside the editor.

    import mgui as G
    G.add(wbp, "Image", "Img_X", "RootCanvas")
    G.canvas(wbp, "Img_X", 615, 24, 328, 120)                 # top-left anchored, position + size (1920x1080 design px)
    G.image(wbp, "Img_X", "/Game/UI/Minigame/T_HUD_TimeRemain", 339, 120)
    G.text(wbp, "Txt_X", size=40, color=(0.165, 0.122, 0.086, 1), just="center")
"""
import unreal

WS = unreal.WidgetService
FONT = "/Game/UI/F_RaceJP"
DARK = (42 / 255.0, 31 / 255.0, 22 / 255.0, 1.0)          # #2A1F16 (sRGB) - converted to linear in text()


def obj(wbp, name):
    n = wbp.split("/")[-1]
    return unreal.find_object(None, "%s.%s:WidgetTree.%s" % (wbp, n, name))


def add(wbp, typ, name, parent):
    if obj(wbp, name):
        return obj(wbp, name)
    r = WS.add_component(wbp, typ, name, parent)
    return obj(wbp, name)


def canvas(wbp, name, x, y, w, h, anchor=(0.0, 0.0), align=(0.0, 0.0)):
    s = obj(wbp, name).get_editor_property("Slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(*anchor), maximum=unreal.Vector2D(*anchor)))
    ld.set_editor_property("offsets", unreal.Margin(x, y, w, h))
    ld.set_editor_property("alignment", unreal.Vector2D(*align))
    s.set_editor_property("layout_data", ld)
    s.set_editor_property("auto_size", False)


def fill_canvas(wbp, name):
    s = obj(wbp, name).get_editor_property("Slot")
    ld = s.get_editor_property("layout_data")
    ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(1, 1)))
    ld.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
    ld.set_editor_property("alignment", unreal.Vector2D(0, 0))
    s.set_editor_property("layout_data", ld)


def image(wbp, name, tex, w, h):
    b = unreal.WidgetBrushInfo()
    b.set_editor_property("resource_path", tex)
    b.set_editor_property("draw_as", "Image")
    b.set_editor_property("image_size", "(X=%s,Y=%s)" % (float(w), float(h)))
    ok = WS.set_brush(wbp, name, "Brush", b)
    br = obj(wbp, name).get_editor_property("brush")
    br.set_editor_property("tiling", unreal.SlateBrushTileType.NO_TILE)
    br.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
    obj(wbp, name).set_editor_property("brush", br)
    return ok


def _lin(c):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(f(c[0]), f(c[1]), f(c[2]), c[3])


def text(wbp, name, size=32, color=DARK, just="center", font=FONT, content=None):
    t = obj(wbp, name)
    fi = t.get_editor_property("font")
    fi.set_editor_property("font_object", unreal.load_asset(font))
    fi.set_editor_property("size", size)
    t.set_editor_property("font", fi)
    t.set_editor_property("color_and_opacity", unreal.SlateColor(_lin(color)))
    t.set_editor_property("justification", {"center": unreal.TextJustify.CENTER, "left": unreal.TextJustify.LEFT, "right": unreal.TextJustify.RIGHT}[just])
    if content is not None:
        t.set_editor_property("text", content)


def vis(wbp, name, v):
    obj(wbp, name).set_editor_property("visibility", getattr(unreal.SlateVisibility, v.upper()))


def finish(wbp):
    bp = unreal.EditorAssetLibrary.load_asset(wbp)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    ok = unreal.EditorAssetLibrary.save_asset(wbp, False)
    return str(bp.get_editor_property("status")), ok
