"""Cars on the right-map route carriageway (2026-09-28 request): Town_Car_0 / _4 / _1 were parked on it.

    import route_traffic as R
    R.path()        # centre line from Town_Road_106 .. Town_Road_235
    R.check()       # tall things standing in either lane (would stop the cars for good)
    R.apply()       # spawn / update Town_RouteTraffic (ADoborokuRouteTraffic) with the three cars
    R.remove()      # delete it again (the cars stay where they were placed)
"""
import math
import unreal

import watergate_move as W

FIRST, LAST = 106, 235          # 101..105 is where the bridge cars turn round (their path ends at x -5868)
CARS = ["Town_Car_0", "Town_Car_4", "Town_Car_1"]
LABEL = "Town_RouteTraffic"
LANE = 360.0


def _by():
    return {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}


def path():
    L = _by()
    pts = []
    for i in range(FIRST, LAST + 1):
        a = L.get("Town_Road_%d" % i)
        if a:
            pts.append(a.get_actor_location())
    return pts


def check(step=150.0, top_above=120.0):
    """labels of tall objects standing in a lane (within 330 of a lane centre line)"""
    pts = path()
    obs = []
    for lab, poly in W.obstacles():
        if lab.startswith(("Town_Road", "Town_Street", "Town_Sidewalk", "Patch_", "Mark_", "Fix_", "Link_", "Strip_",
                           "Route_", "RM_Walk", "RM_Street", "Lot_Base", "Paved_", "Town_Tunnel", "SeamCorner")):
            continue
        obs.append((lab, poly))
    hits = {}
    L = _by()
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        dx, dy = b.x - a.x, b.y - a.y
        ln = math.hypot(dx, dy) or 1.0
        tx, ty = dx / ln, dy / ln
        lx, ly = ty, -tx
        n = max(1, int(ln / step))
        for s in range(n + 1):
            f = s / n
            cx, cy = a.x + dx * f, a.y + dy * f
            for side in (-1, 1):
                q = (cx + lx * LANE * side, cy + ly * LANE * side)
                for lab, poly in obs:
                    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
                    if not (min(xs) - 330 <= q[0] <= max(xs) + 330 and min(ys) - 330 <= q[1] <= max(ys) + 330):
                        continue
                    area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
                    pp = poly if area < 0 else list(reversed(poly))
                    if W._inside(q, pp, 330):
                        act = L.get(lab)
                        if act:
                            o, e = act.get_actor_bounds(False)
                            if o.z + e.z < a.z + top_above:
                                continue
                        hits.setdefault(lab, k + FIRST)
    return hits


def apply():
    L = _by()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    t = L.get(LABEL)
    if not t:
        t = eas.spawn_actor_from_class(unreal.DoborokuRouteTraffic, unreal.Vector(-20000, 5000, 0))
        t.set_actor_label(LABEL)
        t.set_folder_path("Town/Cars")
        t.set_editor_property("is_spatially_loaded", False)
    t.modify()
    t.set_editor_property("path", path())
    t.set_editor_property("cars", [L[c] for c in CARS])
    for c in CARS:
        L[c].set_editor_property("is_spatially_loaded", False)   # the cars drive far from where they were placed
    unreal.EditorLoadingAndSavingUtils.save_packages([t.get_package()] + [L[c].get_package() for c in CARS], False)
    return {"path_points": len(t.get_editor_property("path")), "cars": CARS}


def remove():
    t = _by().get(LABEL)
    if t:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(t)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return "removed"
