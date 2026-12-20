"""WBP_Draft image UI (2026-09-27, spec 02 + morning request 1). Run in the editor, PIE stopped.

    import draft_ui as D; D.layout(); D.variables()
Design px are 1920x1080 with anchor (0.5, 0) so the layout follows the 16:9 showroom view (pillarboxed when the
window is wider). Machine index order = BP_GS_Race: 0 DumpTruck, 1 WheelLoader, 2 Bulldozer, 3 RoadRoller.
Per machine i: Img_DraftName<i> (350x80), Img_DraftAff<i> (badge 119x100, 8 px under the plate),
Txt_DraftTaken<i> ("1P".. in the player colour, under the badge; to be replaced by T_Result_Name_1P..4P later).
Singletons: Img_TurnBanner (690,40,540x180), Img_DraftCursor (64x64, left of plate 0; moved by render translation),
Img_DraftTime (1250,70,339x120), Txt_DraftTime (1413,100,76x55). MainBox (old text UI) is collapsed.
"""
import unreal
import mgui as G
import race_affinity as R

W = "/Game/UI/WBP_Draft"
ROOT = "RootCanvas"
MACH = ("DumpTruck", "WheelLoader", "Bulldozer", "RoadRoller")
CX = (258, 752, 1202, 1667)            # machine centre X on screen (HANDOFF 0.81)
PLATE_Y = 230
BADGE = (119, 100)
TXT_H = 44
TEX = "/Game/UI/Minigame/"
COLORS = ((0.90, 0.08, 0.06, 1), (0.10, 0.40, 1.0, 1), (1.0, 0.80, 0.0, 1), (0.10, 0.75, 0.20, 1))   # 1P..4P (sRGB)


def _c(name, x, y, w, h):
    G.canvas(W, name, x - 960, y, w, h, anchor=(0.5, 0.0))


def layout():
    G.vis(W, "MainBox", "collapsed")
    for i, m in enumerate(MACH):
        cx = CX[i]
        G.add(W, "Image", "Img_DraftName%d" % i, ROOT)
        _c("Img_DraftName%d" % i, cx - 175, PLATE_Y, 350, 80)
        G.image(W, "Img_DraftName%d" % i, TEX + "T_Draft_Name_" + m, 350, 80)
        G.add(W, "Image", "Img_DraftAff%d" % i, ROOT)
        _c("Img_DraftAff%d" % i, cx - BADGE[0] / 2, PLATE_Y + 80 + 8, BADGE[0], BADGE[1])
        G.image(W, "Img_DraftAff%d" % i, TEX + "T_Race_Affinity_Normal", BADGE[0], BADGE[1])
        t = G.add(W, "TextBlock", "Txt_DraftTaken%d" % i, ROOT)
        _c("Txt_DraftTaken%d" % i, cx - 80, PLATE_Y + 80 + 8 + BADGE[1] + 4, 160, TXT_H)
        G.text(W, "Txt_DraftTaken%d" % i, size=30, color=COLORS[0], content="")
        fi = t.get_editor_property("font")
        os_ = fi.get_editor_property("outline_settings")
        os_.set_editor_property("outline_size", 3)
        fi.set_editor_property("outline_settings", os_)
        t.set_editor_property("font", fi)
    G.add(W, "Image", "Img_TurnBanner", ROOT)
    _c("Img_TurnBanner", 690, 40, 540, 180)
    G.image(W, "Img_TurnBanner", TEX + "T_Draft_Turn_1P", 540, 180)
    G.add(W, "Image", "Img_DraftCursor", ROOT)
    _c("Img_DraftCursor", CX[0] - 175 - 8 - 64, PLATE_Y + 8, 64, 64)
    G.image(W, "Img_DraftCursor", TEX + "T_Draft_Cursor", 64, 64)
    G.add(W, "Image", "Img_DraftTime", ROOT)
    _c("Img_DraftTime", 1250, 70, 339, 120)
    G.image(W, "Img_DraftTime", TEX + "T_HUD_TimeRemain", 339, 120)
    G.add(W, "TextBlock", "Txt_DraftTime", ROOT)
    _c("Txt_DraftTime", 1413, 100, 76, 55)
    G.text(W, "Txt_DraftTime", size=30, content="10")
    for n in ["Img_DraftName%d" % i for i in range(4)] + ["Img_DraftAff%d" % i for i in range(4)] + \
             ["Txt_DraftTaken%d" % i for i in range(4)] + ["Img_TurnBanner", "Img_DraftCursor", "Img_DraftTime", "Txt_DraftTime"]:
        G.vis(W, n, "hit_test_invisible")
    return G.finish(W)


TAKEN_W, TAKEN_H, TAKEN_TOP, TAKEN_COL_GAP, TAKEN_ROW_GAP = 146, 56, 416, 8, 4


def taken_slots(w=TAKEN_W, h=TAKEN_H):
    """2026-09-27 request 20: every player who picked a machine gets a 'taken by' plate, up to 4 per machine,
    2 columns x 2 rows in pick order (top-left, top-right, bottom-left, bottom-right). Slot 0 is the old
    Img_DraftTaken<i>; slots 1..3 are Img_DraftTaken<i>_<k>. The 2 columns are centred on the machine."""
    names = []
    for i, cx in enumerate(CX):
        for k in range(4):
            n = "Img_DraftTaken%d" % i if k == 0 else "Img_DraftTaken%d_%d" % (i, k)
            if k:
                G.add(W, "Image", n, ROOT)
                G.image(W, n, TEX + "T_Result_Name_1P", w, h)
            x = cx - w - TAKEN_COL_GAP / 2 if k % 2 == 0 else cx + TAKEN_COL_GAP / 2
            y = TAKEN_TOP + (k // 2) * (h + TAKEN_ROW_GAP)
            _c(n, x, y, w, h)
            G.vis(W, n, "hit_test_invisible")
            o = unreal.find_object(None, W + ".WBP_Draft:WidgetTree." + n)
            o.set_editor_property("render_opacity", 0.0)
            names.append(n)
    return names, G.finish(W)


def codes():
    """affinity per (surface, machine) with the race HUD rule: 0 Good (fastest), 1 Normal, 2 Bad (slowest).
    Surface order = WBP_Draft.SurfIdx: 0 Asphalt, 1 Mud, 2 Snow, 3 Gravel."""
    t = R.table()
    bp = ("BP_DumpTruck", "BP_WheelLoader", "BP_Bulldozer", "BP_RoadRoller")
    out = []
    for s in ("Asphalt", "Mud", "Snow", "Gravel"):
        v = [t[m][s] for m in bp]
        for x in v:
            out.append(0 if abs(x - max(v)) < 1e-6 else (2 if abs(x - min(v)) < 1e-6 else 1))
    return out


def _lin(c):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), c[3])


def variables():
    import vibeue
    T = "editor_toolset.toolsets.blueprint.BlueprintTools"
    ref = {"refPath": W + ".WBP_Draft"}
    BS = unreal.BlueprintService
    have = {v.variable_name for v in BS.get_blueprint_info(W).variables}
    if "AffinityCodes" not in have:
        vibeue.exec_tool(T, "add_variable", {"blueprint": ref, "name": "AffinityCodes", "type_name": "int", "container_type": "ARRAY"})
    if "PlayerColors" not in have:
        vibeue.exec_tool(T, "add_variable", {"blueprint": ref, "name": "PlayerColors", "type_name": "LinearColor", "container_type": "ARRAY"})
    if "CursorOffsetX" not in have:
        vibeue.exec_tool(T, "add_variable", {"blueprint": ref, "name": "CursorOffsetX", "type_name": "float", "container_type": "ARRAY"})
    for n in ("AffinityTextures", "TurnTextures"):
        if n not in have:
            vibeue.exec_tool(T, "add_object_variable", {"blueprint": ref, "name": n, "object_class": {"refPath": "/Script/Engine.Texture2D"},
                                                         "container_type": "ARRAY"})
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.EditorAssetLibrary.load_asset(W))
    c = codes()
    BS.set_variable_default_value(W, "AffinityCodes", "(" + ",".join(str(x) for x in c) + ")")
    BS.set_variable_default_value(W, "PlayerColors", "(" + ",".join("(R=%.4f,G=%.4f,B=%.4f,A=1.0)" % _lin(k)[:3] for k in COLORS) + ")")
    BS.set_variable_default_value(W, "CursorOffsetX", "(" + ",".join("%.1f" % (x - CX[0]) for x in CX) + ")")
    tex = lambda n: "\"/Script/Engine.Texture2D'%s%s.%s'\"" % (TEX, n, n)
    BS.set_variable_default_value(W, "AffinityTextures", "(" + ",".join(tex("T_Race_Affinity_" + k) for k in ("Good", "Normal", "Bad")) + ")")
    BS.set_variable_default_value(W, "TurnTextures", "(" + ",".join(tex("T_Draft_Turn_%dP" % (i + 1)) for i in range(4)) + ")")
    return c, G.finish(W)
