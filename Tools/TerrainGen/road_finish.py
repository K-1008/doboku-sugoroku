"""Finish road joints so they read as real junctions (2026-09-25). Runs in the editor.

  mouths()   open the kerb where a street meets a road side (junction_mouths.json from junction_mouths.py)
  corners()  one flat asphalt piece over two street tiles that meet at an odd angle (their tile joints cross)
  circle(label, end_label, radius)   a turning circle at a road end that has nowhere to go
All patches are flat asphalt meshes (junction_fix.patch_mesh, SM_Patch_* / Patch_*, folder Town/Patches),
1 above the pieces they cover. undo(): delete the Patch_Mouth_* / Patch_Corner_* / Patch_Circle_* actors.

    import road_finish as F; F.mouths(); F.corners(); F.circle("Goal", "Town_Road_G22", +1)
"""
import json
import math
import os

import unreal

import junction_fix as J

HERE = os.path.dirname(os.path.abspath(__file__))
ASPHALT = J.ASPHALT
CORNERS = [("E_South", "Link_20_1", "Link_E_0"), ("E_North", "Link_17_1", "Link_E_6"),
           ("Isle18", "Link_18_0", "Town_Street_072")]


def _acts():
    return {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}


def footprint(a):
    """oriented box corners (world xy) and top of a single-mesh actor"""
    c = a.static_mesh_component
    b = c.static_mesh.get_bounds()
    t = c.get_world_transform()
    pts = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        p = t.transform_location(unreal.Vector(b.origin.x + sx * b.box_extent.x, b.origin.y + sy * b.box_extent.y, 0))
        pts.append((p.x, p.y))
    o, e = a.get_actor_bounds(False)
    return pts, o.z + e.z


def hull(pts):
    import junction_mouths as M
    return M.hull([(round(x, 1), round(y, 1)) for x, y in pts])


def mouths():
    made = []
    for m in json.load(open(os.path.join(HERE, "junction_mouths.json"))):
        if m["street"].startswith("Town_Road_G") and m["road"].startswith("Town_Road_G"):
            continue                                   # consecutive pieces of one road, not a junction
        J.patch_mesh("Mouth_" + m["name"], [tuple(p) for p in m["poly"]], m["z"], ASPHALT, made)
    _save(made)
    print("CREATED mouths", [a.get_actor_label() for a in made])


def corners():
    A = _acts()
    made = []
    for name, a, b in CORNERS:
        pa, ta = footprint(A[a])
        pb, tb = footprint(A[b])
        J.patch_mesh("Corner_" + name, hull(pa + pb), max(ta, tb) + 1.0, ASPHALT, made)
    _save(made)
    print("CREATED corners", [a.get_actor_label() for a in made])


def circle(name, end_label, sign=1, radius=1250.0, reach=300.0, back=0.0, side=0.0):
    """turning circle at the open end of road piece <end_label> (sign: +1 / -1 = which end along local Y).
    Centre = end + heading * (radius - reach - back) + left normal * side: back / side pull it off something
    that lies straight ahead (the goal cell)."""
    A = _acts()
    a = A[end_label]
    c = a.static_mesh_component
    b = c.static_mesh.get_bounds()
    t = c.get_world_transform()
    end = t.transform_location(unreal.Vector(0, sign * b.box_extent.y, 0))
    mid = t.transform_location(unreal.Vector(0, 0, 0))
    dx, dy = end.x - mid.x, end.y - mid.y
    L = math.hypot(dx, dy)
    dx, dy = dx / L, dy / L
    cx = end.x + dx * (radius - reach - back) - dy * side
    cy = end.y + dy * (radius - reach - back) + dx * side
    poly = [(cx + radius * math.cos(2 * math.pi * k / 48), cy + radius * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    _, top = footprint(a)
    made = []
    J.patch_mesh("Circle_" + name, poly, top + 1.0, ASPHALT, made)
    _save(made)
    print("CREATED Patch_Circle_%s at (%d, %d) r %d" % (name, cx, cy, radius))
    return cx, cy


def circle_end(label, radius=1250.0, reach=300.0, back=0.0, move=()):
    """turning circle at an open end from road_ends.json (street tiles or roads), terrain graded under it.
    move: labels of small props inside the circle, pushed out to just past its rim (backup in road_link_backup)."""
    import road_link_build as L
    e = {x["label"]: x for x in json.load(open(os.path.join(HERE, "road_ends.json")))}[label]
    A = _acts()
    dx, dy = e["dir"]
    k = radius - reach - back
    cx, cy = e["x"] + dx * k, e["y"] + dy * k
    _, top = footprint(A[label])
    for m in move:
        a = A[m]
        l = a.get_actor_location()
        vx, vy = l.x - cx, l.y - cy
        d = math.hypot(vx, vy) or 1.0
        a.modify()
        a.set_actor_location(unreal.Vector(cx + vx / d * (radius + 350), cy + vy / d * (radius + 350), l.z), False, False)
        print("MODIFIED moved", m)
    poly = [(cx + radius * math.cos(2 * math.pi * i / 48), cy + radius * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    made = []
    J.patch_mesh("Circle_" + label, poly, top + 1.0, ASPHALT, made)
    low = L.grade("circle_" + label, cx - dx * radius, cy - dy * radius, dx, dy, 2 * radius, radius, top, top)
    _save(made + [A[m] for m in move])
    print("CREATED Patch_Circle_%s at (%d, %d), terrain lowered %d" % (label, cx, cy, low))


def clip(poly, p0, n, limit):
    """keep the part of a convex polygon with n . (p - p0) <= limit (Sutherland-Hodgman, one plane)"""
    def f(p):
        return n[0] * (p[0] - p0[0]) + n[1] * (p[1] - p0[1]) - limit
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        fa, fb = f(a), f(b)
        if fa <= 0:
            out.append(a)
        if (fa <= 0) != (fb <= 0):
            t = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def edge_line(label, towards):
    """(point, outward normal, half width) of the long side of street / road piece <label> that faces the point
    <towards>: the line a joining piece must not cross"""
    A = _acts()
    a = A[label]
    c = a.static_mesh_component
    b = c.static_mesh.get_bounds()
    t = c.get_world_transform()
    o = t.transform_location(unreal.Vector(0, 0, 0))
    ax = t.transform_location(unreal.Vector(1, 0, 0))
    ay = t.transform_location(unreal.Vector(0, 1, 0))
    ux, uy = ax.x - o.x, ax.y - o.y
    vx, vy = ay.x - o.x, ay.y - o.y
    lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
    hx, hy = b.box_extent.x * lu, b.box_extent.y * lv
    ux, uy, vx, vy = ux / lu, uy / lu, vx / lv, vy / lv
    # the long axis is the length; the side normal is the other one
    if c.static_mesh.get_name() == "SM_road_009" or hy > hx:
        n, h = (ux, uy), hx
    else:
        n, h = (vx, vy), hy
    if n[0] * (towards[0] - o.x) + n[1] * (towards[1] - o.y) < 0:
        n = (-n[0], -n[1])
    return (o.x, o.y), n, h


def trim_to_line(label, p0, n, limit):
    """shorten tile <label> along its length (the far end moves back, the near end stays) until none of its
    corners is past the line n . (p - p0) = limit"""
    A = _acts()
    a = A[label]
    pts, _ = footprint(a)
    worst = max(n[0] * (x - p0[0]) + n[1] * (y - p0[1]) for x, y in pts) - limit
    if worst <= 0:
        return 0.0
    c = a.static_mesh_component
    b = c.static_mesh.get_bounds()
    t = c.get_world_transform()
    o = t.transform_location(unreal.Vector(0, 0, 0))
    best = None
    for axis in ((1, 0), (0, 1)):
        e = t.transform_location(unreal.Vector(axis[0] * b.box_extent.x, axis[1] * b.box_extent.y, 0))
        d = (e.x - o.x, e.y - o.y)
        L = math.hypot(*d)
        dn = (d[0] * n[0] + d[1] * n[1]) / L
        if best is None or abs(dn) > abs(best[2]):
            best = (axis, L, dn, d)
    axis, half, dn, d = best
    cut = worst / abs(dn)                       # shorten the far end by this much
    sign = 1.0 if dn > 0 else -1.0
    a.modify()
    sc = a.get_actor_scale3d()
    k = (2 * half - cut) / (2 * half)
    if axis == (1, 0):
        a.set_actor_scale3d(unreal.Vector(sc.x * k, sc.y, sc.z))
    else:
        a.set_actor_scale3d(unreal.Vector(sc.x, sc.y * k, sc.z))
    l = a.get_actor_location()
    a.set_actor_location(unreal.Vector(l.x - sign * d[0] / half * cut / 2, l.y - sign * d[1] / half * cut / 2, l.z), False, False)
    return cut


def _axes(a):
    c = a.static_mesh_component
    b = c.static_mesh.get_bounds()
    t = c.get_world_transform()
    o = t.transform_location(unreal.Vector(b.origin.x, b.origin.y, 0))
    ex = t.transform_location(unreal.Vector(b.origin.x + b.box_extent.x, b.origin.y, 0))
    ey = t.transform_location(unreal.Vector(b.origin.x, b.origin.y + b.box_extent.y, 0))
    hx, hy = math.hypot(ex.x - o.x, ex.y - o.y), math.hypot(ey.x - o.x, ey.y - o.y)
    return (o.x, o.y), ((ex.x - o.x) / hx, (ex.y - o.y) / hx, hx), ((ey.x - o.x) / hy, (ey.y - o.y) / hy, hy)


def cut_crossings(prefixes=("Link_", "Town_Road_G", "Town_TunnelRoad_04b"), walks=("Town_Sidewalk", "RM_Walk"), gap=20.0):
    """a footway strip that runs across a new road and sits higher than it shows as a pale band over the road:
    split the strip at the road's edges (the part on the road is removed). Backup: cut_crossings_backup.json"""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = _acts()
    roads = [a for n, a in A.items() if n.startswith(prefixes)]
    bk_path = os.path.join(HERE, "cut_crossings_backup.json")
    bk = json.load(open(bk_path)) if os.path.exists(bk_path) else {}
    done = []
    for wn, w in list(A.items()):
        if not wn.startswith(walks) or w.is_hidden_ed():
            continue
        wpts, wtop = footprint(w)
        (ox, oy), ax, ay = _axes(w)
        L_ax, W_ax = (ax, ay) if ax[2] >= ay[2] else (ay, ax)       # length axis, width axis
        cuts = []
        for r in roads:
            rpts, rtop = footprint(r)
            if wtop <= rtop - 0.5:
                continue
            poly = hull(rpts)
            poly = clip(poly, (ox, oy), (W_ax[0], W_ax[1]), W_ax[2])
            poly = clip(poly, (ox, oy), (-W_ax[0], -W_ax[1]), W_ax[2])
            if len(poly) < 3:
                continue
            us = [(x - ox) * L_ax[0] + (y - oy) * L_ax[1] for x, y in poly]
            lo, hi = max(min(us) - gap, -L_ax[2]), min(max(us) + gap, L_ax[2])
            if hi > lo:
                cuts.append((lo, hi))
        if not cuts:
            continue
        lo, hi = min(c[0] for c in cuts), max(c[1] for c in cuts)
        if wn not in bk:
            l = w.get_actor_location()
            s = w.get_actor_scale3d()
            bk[wn] = {"loc": [l.x, l.y, l.z], "scale": [s.x, s.y, s.z]}
        pieces = [(-L_ax[2], lo), (hi, L_ax[2])]
        pieces = [p for p in pieces if p[1] - p[0] > 60.0]
        base_loc = w.get_actor_location()
        base_sc = w.get_actor_scale3d()
        long_is_x = ax[2] >= ay[2]
        targets = [w] + [None] * (len(pieces) - 1)
        if not pieces:
            eas.destroy_actor(w)
            print("DELETED", wn, "(all on the road)")
            continue
        for k, (a0, a1) in enumerate(pieces):
            obj = targets[k]
            if obj is None:
                obj = eas.duplicate_actor(w)
                obj.set_actor_label(wn + "_cut%d" % k)
            obj.modify()
            mid = 0.5 * (a0 + a1)
            f = (a1 - a0) / (2 * L_ax[2])
            obj.set_actor_location(unreal.Vector(ox + L_ax[0] * mid + (base_loc.x - ox), oy + L_ax[1] * mid + (base_loc.y - oy), base_loc.z), False, False)
            obj.set_actor_scale3d(unreal.Vector(base_sc.x * f, base_sc.y, base_sc.z) if long_is_x else unreal.Vector(base_sc.x, base_sc.y * f, base_sc.z))
            done.append(obj)
        print("MODIFIED", wn, "cut", round(lo), "..", round(hi), "->", len(pieces), "pieces")
    json.dump(bk, open(bk_path, "w"))
    if done:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in done], False)
    return len(done)


def undo():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(("Patch_Mouth_", "Patch_Corner_", "Patch_Circle_")):
            eas.destroy_actor(a)


def _save(made):
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
