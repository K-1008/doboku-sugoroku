"""Request 49 (2026-09-28): make WBP_BridgeInspectHUD letterbox exactly like the camera.

The camera is orthographic with a constrained 16:9 aspect, so on a screen that is not 16:9 the 3D picture is scaled to
fit and centred (black bars). The HUD used to be a CanvasPanel filling the whole viewport, placed in design px from
the top-left and scaled only by the DPI rule (shortest side / 1080), so on a 1914x994 window its x = 0 was 74 px left
of the picture's x = 0. Now:
    Root (CanvasPanel, full screen) -> FitBox (ScaleBox, ScaleToFit, anchors 0..1) -> DesignBox (SizeBox 1920x1080)
    -> Design (CanvasPanel) -> every HUD widget, with its old slot layout.
The HUD widgets keep design px coordinates, so the GameState (MagPos / DefPos / HitRadius) and the graph are unchanged.

    import hud_fit as F; F.apply(); F.check()
"""
import unreal

W = "/Game/MiniGames/BridgeInspection/UI/WBP_BridgeInspectHUD"
WS = unreal.WidgetService
EAL = unreal.EditorAssetLibrary


def _w(name):
    return unreal.find_object(None, "%s.WBP_BridgeInspectHUD:WidgetTree.%s" % (W, name))


def _children(panel_name):
    p = _w(panel_name)
    return [p.get_child_at(i) for i in range(p.get_children_count())]


def _slot_state(wd):
    s = wd.get_editor_property("slot")
    return dict(layout=s.get_editor_property("layout_data"), auto=s.get_editor_property("auto_size"),
                z=s.get_editor_property("z_order"))


def apply():
    log = []
    if _w("Design") is None:
        kids = [c for c in _children("Root")]
        saved = {c.get_name(): _slot_state(c) for c in kids}
        log.append(("children", len(kids)))
        for t, n, parent in (("ScaleBox", "FitBox", "Root"), ("SizeBox", "DesignBox", "FitBox"),
                             ("CanvasPanel", "Design", "DesignBox")):
            r = WS.add_component(W, t, n, parent, True)
            log.append(("ADDED", n, r.success if hasattr(r, "success") else r))
        fit = _w("FitBox")
        fit.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
        fs = fit.get_editor_property("slot")
        ld = fs.get_editor_property("layout_data")
        ld.set_editor_property("anchors", unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(1, 1)))
        ld.set_editor_property("offsets", unreal.Margin(0, 0, 0, 0))
        ld.set_editor_property("alignment", unreal.Vector2D(0, 0))
        fs.set_editor_property("layout_data", ld)
        db = _w("DesignBox")
        for k, v in (("width_override", 1920.0), ("height_override", 1080.0)):
            db.set_editor_property("override_" + k, True)
            db.set_editor_property(k, v)
        for c in kids:
            ok = WS.reparent_widget(W, c.get_name(), "Design")
            st = saved[c.get_name()]
            s = c.get_editor_property("slot")
            s.set_editor_property("layout_data", st["layout"])
            s.set_editor_property("auto_size", st["auto"])
            s.set_editor_property("z_order", st["z"])
            if not ok:
                log.append(("REPARENT FAILED", c.get_name()))
    unreal.BlueprintEditorLibrary.compile_blueprint(EAL.load_asset(W))
    log.append(("saved", EAL.save_asset(W, only_if_is_dirty=False)))
    return log


def check():
    """slot layouts of a few widgets + tree shape"""
    out = {"Root": [c.get_name() for c in _children("Root")], "Design_count": len(_children("Design"))}
    for n in ("Plate_0", "Txt_List", "MagRing_0", "Mark_0", "Txt_End"):
        s = _w(n).get_editor_property("slot")
        ld = s.get_editor_property("layout_data")
        o = ld.get_editor_property("offsets")
        out[n] = (s.get_outer().get_name() if s.get_outer() else None, _w(n).get_parent().get_name(),
                  (o.left, o.top, o.right, o.bottom), s.get_editor_property("z_order"))
    fit = _w("FitBox")
    out["FitBox"] = (str(fit.get_editor_property("stretch")), str(fit.get_editor_property("stretch_direction")))
    db = _w("DesignBox")
    out["DesignBox"] = (db.get_editor_property("width_override"), db.get_editor_property("height_override"))
    return out
