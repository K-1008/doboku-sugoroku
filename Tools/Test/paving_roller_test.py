"""Road paving roller check (2026-09-26). PIE: start_game() -> (2 s) -> confirm_explanation() -> build() -> after the
show report(). Logs the roller each frame and flags frames where it moves against its own heading (reversing)."""
import math

import unreal
import pie_helpers as H

LOG = []
_h = None
_roller = [None, 0]


def _tick(dt):
    w = H.world()
    if not w:
        return
    if _roller[0] is None:                   # the roller is spawned by the show: look for it now and then
        _roller[1] += 1
        if _roller[1] % 15:
            return
        rm = H.by_label("BuiltSwitch_RoadPaving").get_editor_property("roller_mesh")
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
            c = a.static_mesh_component
            if c and c.static_mesh == rm:
                _roller[0] = a
        return
    a = _roller[0]
    if not a.get_editor_property("hidden"):
        l, r = a.get_actor_location(), a.get_actor_rotation()
        LOG.append((unreal.SystemLibrary.get_game_time_in_seconds(w), l.x, l.y, r.yaw))


def build():
    global _h
    LOG.clear()
    _roller[0] = None
    if _h is None:
        _h = unreal.register_slate_post_tick_callback(_tick)
    p = H.players()[0]
    H.gs().call_method("BuildMajorConstruction", args=(p, 0, "RoadPaving"))


def report():
    global _h
    if _h is not None:
        unreal.unregister_slate_post_tick_callback(_h)
        _h = None
    rev, prev = [], None
    for t, x, y, yaw in LOG:
        if prev:
            dx, dy = x - prev[1], y - prev[2]
            d = math.hypot(dx, dy)
            if d > 2:
                hx, hy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                dot = (dx * hx + dy * hy) / d
                if dot < -0.3:
                    rev.append((round(t, 2), round(x), round(y), round(dot, 2)))
        prev = (t, x, y, yaw)
    return len(LOG), rev[:10], len(rev)
