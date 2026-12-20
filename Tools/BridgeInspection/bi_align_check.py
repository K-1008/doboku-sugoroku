"""Request 49 (2026-09-28): are the magnifier ring / found mark (HUD), the hit test (GameState) and the defect (3D)
in the same place on screens that are not 16:9?

    import bi_align_check as A
    A.setup(1280, 720)   # floating PIE window size (then StartPIE in a separate call: bi_pie_check.start())
    A.info()             # viewport size, DPI scale, 3D view rect, HUD origin, ring 0 vs defects on screen
    A.aim_visual(k)      # put ring 0's centre ON SCREEN on defect k's centre -> design-px distance to DefPos[k]
    A.inspect()          # press SpaceBar (Slate user 0) -> A.found(k)
Coordinates: "design px" = the 1920x1080 space of GameState.MagPos / DefPos and of the HUD canvas;
"pixel" = game viewport pixels.
"""
import math

import unreal

import bi_pie_check as C

DBG = unreal.DoborokuDebugLibrary
SL = unreal.SlateLibrary
WLL = unreal.WidgetLayoutLibrary


def setup(w, h):
    d = unreal.find_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    r = [DBG.set_property_by_name(d, "NewWindowWidth", str(w)), DBG.set_property_by_name(d, "NewWindowHeight", str(h)),
         DBG.set_property_by_name(d, "CenterNewWindow", "true")]
    unreal.PerformanceService.set_background_throttling(False)
    return r


def hud():
    w = C.world()
    for x in unreal.ObjectIterator(unreal.UserWidget):
        if x.get_class().get_name() == "WBP_BridgeInspectHUD_C" and x.get_world() == w and x.is_in_viewport():
            return x
    return None


def pc():
    return unreal.GameplayStatics.get_player_controller(C.world(), 0)


def _center_px(widget):
    """viewport pixel of a widget's centre"""
    g = widget.get_cached_geometry()
    size = SL.get_local_size(g)
    px, vp = SL.local_to_viewport(C.world(), g, unreal.Vector2D(size.x * 0.5, size.y * 0.5))
    return px, size


def _proj(loc):
    r = pc().project_world_location_to_screen(loc, False)
    return r[1] if isinstance(r, tuple) else r


def info():
    w = C.world()
    g = C.gs()
    h = hud()
    vs = WLL.get_viewport_size(w)
    dpi = WLL.get_viewport_scale(w)
    out = {"viewport": (round(vs.x), round(vs.y)), "dpi_scale": round(dpi, 4)}
    # 3D: where the design corners (0,0) and (1920,1080) land (ortho camera, constrained 16:9)
    s = g.get_editor_property("PxToCm")
    cz = g.get_editor_property("CamZ")

    def d2w(x, y):
        return unreal.Vector((x - 960) * s, 0, cz - (y - 540) * s)
    a, b = _proj(d2w(0, 0)), _proj(d2w(1920, 1080))
    out["view3d_rect_px"] = (round(a.x, 1), round(a.y, 1), round(b.x, 1), round(b.y, 1))
    # HUD: root canvas origin and size on screen
    root = h.get_editor_property("Root")
    rg = root.get_cached_geometry()
    o_px, _ = SL.local_to_viewport(w, rg, unreal.Vector2D(0, 0))
    rs = SL.get_local_size(rg)
    out["hud_root_origin_px"] = (round(o_px.x, 1), round(o_px.y, 1))
    out["hud_root_local_size"] = (round(rs.x, 1), round(rs.y, 1))
    try:
        dc = h.get_editor_property("Design")
        dg = dc.get_cached_geometry()
        d0, _ = SL.local_to_viewport(w, dg, unreal.Vector2D(0, 0))
        d1, _ = SL.local_to_viewport(w, dg, unreal.Vector2D(1920, 1080))
        out["hud_design_rect_px"] = (round(d0.x, 1), round(d0.y, 1), round(d1.x, 1), round(d1.y, 1))
    except Exception:  # noqa  (before the fix there is no Design canvas)
        out["hud_design_rect_px"] = None
    # ring 0 vs MagPos 0
    mp = g.get_editor_property("MagPos")[0]
    rc, _ = _center_px(h.get_editor_property("MagRing_0"))
    out["mag0_design"] = (round(mp.x, 1), round(mp.y, 1))
    out["ring0_center_px"] = (round(rc.x, 1), round(rc.y, 1))
    out["mag0_as_3d_px"] = tuple(round(v, 1) for v in (lambda p: (p.x, p.y))(_proj(d2w(mp.x, mp.y))))
    out["HitRadius"] = g.get_editor_property("HitRadius")
    # defects: design pos -> 3D actor on screen
    acts = g.get_editor_property("DefActors")
    rows = []
    for i, p in enumerate(g.get_editor_property("DefPos")):
        sp = _proj(acts[i].get_actor_location())
        rows.append((i, round(p.x), round(p.y), round(sp.x, 1), round(sp.y, 1)))
    out["defects"] = rows[:5]
    return out


def aim_visual(k):
    """move magnifier 0 so that ring 0's centre on screen sits on defect k's centre on screen"""
    g = C.gs()
    h = hud()
    mp = g.get_editor_property("MagPos")[0]
    rc, _ = _center_px(h.get_editor_property("MagRing_0"))
    # measured HUD mapping: pixel = origin + scale * design   (scale from the root/Design canvas)
    try:
        dg = h.get_editor_property("Design").get_cached_geometry()
        o, _ = SL.local_to_viewport(C.world(), dg, unreal.Vector2D(0, 0))
        e, _ = SL.local_to_viewport(C.world(), dg, unreal.Vector2D(1000, 0))
    except Exception:  # noqa
        rg = h.get_editor_property("Root").get_cached_geometry()
        o, _ = SL.local_to_viewport(C.world(), rg, unreal.Vector2D(0, 0))
        e, _ = SL.local_to_viewport(C.world(), rg, unreal.Vector2D(1000, 0))
    sc = (e.x - o.x) / 1000.0
    dp = g.get_editor_property("DefPos")[k]
    sp = _proj(g.get_editor_property("DefActors")[k].get_actor_location())
    tx, ty = (sp.x - o.x) / sc, (sp.y - o.y) / sc
    pos = list(g.get_editor_property("MagPos"))
    items = ["(X=%.2f,Y=%.2f)" % ((tx, ty) if i == 0 else (p.x, p.y)) for i, p in enumerate(pos)]
    DBG.set_property_by_name(g, "MagPos", "(%s)" % ",".join(items))
    return dict(defect=k, defect_design=(round(dp.x, 1), round(dp.y, 1)), defect_px=(round(sp.x, 1), round(sp.y, 1)),
                hud_scale=round(sc, 4), hud_origin_px=(round(o.x, 1), round(o.y, 1)),
                mag_set_design=(round(tx, 1), round(ty, 1)), design_dist=round(math.hypot(tx - dp.x, ty - dp.y), 1),
                hit_radius=g.get_editor_property("HitRadius"), old_ring_px=(round(rc.x, 1), round(rc.y, 1)))


def ring_vs_defect(k):
    """after the HUD ticked: ring 0 centre on screen vs defect k on screen, and the found mark if any"""
    g = C.gs()
    h = hud()
    rc, _ = _center_px(h.get_editor_property("MagRing_0"))
    sp = _proj(g.get_editor_property("DefActors")[k].get_actor_location())
    out = dict(ring_px=(round(rc.x, 1), round(rc.y, 1)), defect_px=(round(sp.x, 1), round(sp.y, 1)),
               gap_px=round(math.hypot(rc.x - sp.x, rc.y - sp.y), 1))
    if g.get_editor_property("DefFoundBy")[k] >= 0:
        mc, _ = _center_px(h.get_editor_property("Mark_%d" % k))
        out["mark_px"] = (round(mc.x, 1), round(mc.y, 1))
        out["mark_gap_px"] = round(math.hypot(mc.x - sp.x, mc.y - sp.y), 1)
    return out


def inspect():
    return unreal.InputService.inject_key("SpaceBar")


def found(k):
    g = C.gs()
    return dict(found_by=g.get_editor_property("DefFoundBy")[k], stun0=round(g.get_editor_property("MagStun")[0], 2),
                score0=g.get_editor_property("PlayerScores")[0])


def nearest_unfound():
    """unfound defect closest to the screen centre (so the ring fits on screen)"""
    g = C.gs()
    best = None
    for i, (p, f) in enumerate(zip(g.get_editor_property("DefPos"), g.get_editor_property("DefFoundBy"))):
        if f < 0:
            d = math.hypot(p.x - 960, p.y - 540)
            if best is None or d < best[1]:
                best = (i, d)
    return best
