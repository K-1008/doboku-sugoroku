"""Center the branch-river channel on Facility_WaterGate (2026-09-25 user request: the gate looked shifted right).

The gate cannot move to the channel centre: the east bank road (Town_Road_128..131, edge at +1425 from the
centre) hugs the river, so the gate stays put and the CHANNEL is moved 600 west under it instead. Within
|along| < FULL the channel profile P is centred on the gate; it blends back to the original channel by FADE.
The water body's width is raised around the gate so the shifted west bank still meets water.

run()      : backs up the heights to watergate_channel_backup.json, writes the new ones
restore()  : writes the backup back
"""
import json
import math
import os
import unreal

LAND = "Landscape"
ORIGIN = -100800.0          # world x/y of vertex 0
STEP = 100.0
GATE = "Facility_WaterGate"
RIVER = "Water_River_Branch"
SHIFT = -600.0              # channel centre moves this far along +n (n points east here)
FULL = 1800.0               # |along| below this: fully shifted
SHIFT_END = 3500.0          # shift fades to 0 here
FADE = 5000.0               # beyond this: original terrain
REACH = 2700.0              # |across| region edited
BACKUP = os.path.join(os.path.dirname(__file__), "watergate_channel_backup.json")
WIDTH_ADD = 900.0


def P(d):
    """Symmetric channel profile measured at the gate section (world Z)."""
    d = abs(d)
    if d <= 1250: return -743.0
    if d <= 1500: return -707.0 + (d - 1250) / 250.0 * (-313.0 + 707.0)
    if d <= 1750: return -313.0 + (d - 1500) / 250.0 * (-11.0 + 313.0)
    if d <= 2000: return -11.0 + (d - 1750) / 250.0 * 11.0
    return None                 # outside the channel: keep the ground


def _smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _frame():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    L = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    br = L[RIVER]
    sp = br.get_water_spline()
    g = L[GATE].get_actor_location()
    key = sp.find_input_key_closest_to_world_location(g)
    c = sp.get_location_at_spline_input_key(key, unreal.SplineCoordinateSpace.WORLD)
    t = sp.get_tangent_at_spline_input_key(key, unreal.SplineCoordinateSpace.WORLD)
    tl = math.hypot(t.x, t.y)
    tx, ty = t.x / tl, t.y / tl
    return br, key, (c.x, c.y), (tx, ty), (-ty, tx)


def _region(c):
    r = FADE + REACH
    x0 = int((c[0] - r - ORIGIN) // STEP); y0 = int((c[1] - r - ORIGIN) // STEP)
    n = int(2 * r // STEP) + 2
    return x0, y0, n, n


def run():
    br, key, c, t, n = _frame()
    x0, y0, sx, sy = _region(c)
    old = list(unreal.LandscapeService.get_height_in_region(LAND, x0, y0, sx, sy))
    if len(old) != sx * sy:
        raise RuntimeError("read failed")
    if not os.path.exists(BACKUP):
        json.dump({"x0": x0, "y0": y0, "sx": sx, "sy": sy, "h": old}, open(BACKUP, "w"))
    new = list(old)
    changed = 0
    for j in range(sy):
        for i in range(sx):
            wx = ORIGIN + (x0 + i) * STEP; wy = ORIGIN + (y0 + j) * STEP
            u = (wx - c[0]) * n[0] + (wy - c[1]) * n[1]
            v = (wx - c[0]) * t[0] + (wy - c[1]) * t[1]
            if abs(u) > REACH + abs(SHIFT):
                continue
            av = abs(v)
            b = 1.0 - _smooth(SHIFT_END, FADE, av)
            if b <= 0:
                continue
            s = SHIFT * (1.0 - _smooth(FULL, SHIFT_END, av))
            p = P(u - s)
            h0 = old[j * sx + i]
            if p is None:
                # outside the (shifted) channel: fill the old channel slope up to the ground, keep dry land as is
                if P(u) is None:
                    continue
                p = max(h0, 0.0)
            h = h0 + (p - h0) * b
            if abs(h - h0) > 0.5:
                new[j * sx + i] = h
                changed += 1
    ok = unreal.LandscapeService.set_height_in_region(LAND, x0, y0, sx, sy, new)
    # wider water ribbon around the gate so the shifted west bank meets water
    comp = br.get_water_body_component()
    for k in (1, 2):
        comp.set_river_width_at_spline_input_key(k, comp.get_river_width_at_spline_input_key(k) + WIDTH_ADD)
    return {"set": ok, "changed": changed, "region": (x0, y0, sx, sy)}


def restore():
    d = json.load(open(BACKUP))
    ok = unreal.LandscapeService.set_height_in_region(LAND, d["x0"], d["y0"], d["sx"], d["sy"], d["h"])
    br, key, c, t, n = _frame()
    comp = br.get_water_body_component()
    for k in (1, 2):
        comp.set_river_width_at_spline_input_key(k, comp.get_river_width_at_spline_input_key(k) - WIDTH_ADD)
    return ok
