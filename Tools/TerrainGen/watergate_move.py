"""Move the water gate downstream of the sewer manholes (2026-09-27, user request).

The gate protects against sewage backflow (rising water coming UP the branch river from the sea side), so it must
sit between the town drains (manholes at y 3050..6250) and the river mouth. The old spot (y 6392, 30% of the branch
from its source) had two of the three manholes on the sea side of the gate.

    import watergate_move as W
    W.scan()                 # candidate spots along Water_River_Branch, overlap count per scale
    W.apply(dist, scale)     # move gate + build-show actor + inspection stop, keeps a backup
    W.undo()                 # restore from watergate_move_backup.json
"""
import json
import math
import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "watergate_move_backup.json")
GATE_Z = -350.0          # model bottom = the image's ground: a little below the bank top, not the river bed
SKIP_PREFIX = ("Fill_", "Band_", "Seam", "Water", "Landscape", "Facility_WaterGate", "Flood_", "Rain_", "Dev_",
               "Sewer_Pool", "Landslide", "Town_Tree", "Resident_", "CellPad", "Patch_Gravel")


def _eas():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _by(label):
    for a in _eas().get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def _spline():
    a = _by("Water_River_Branch")
    return a.get_component_by_class(unreal.WaterSplineComponent)


def _rect(comp):
    """world XY corners of a static mesh component's local bounding box"""
    sm = comp.get_editor_property("static_mesh")
    if not sm:
        return None
    b = sm.get_bounding_box()
    t = comp.get_world_transform()
    xs = (b.min.x, b.max.x)
    ys = (b.min.y, b.max.y)
    pts = []
    for x, y in ((xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1])):
        p = t.transform_location(unreal.Vector(x, y, (b.min.z + b.max.z) * 0.5))
        pts.append((p.x, p.y))
    zt = t.transform_location(unreal.Vector(0, 0, b.max.z)).z
    return pts, zt


def _axes(poly):
    out = []
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        ex, ey = x2 - x1, y2 - y1
        n = math.hypot(ex, ey) or 1.0
        out.append((-ey / n, ex / n))
    return out


def _overlap(a, b, margin=0.0):
    for ax, ay in _axes(a) + _axes(b):
        pa = [x * ax + y * ay for x, y in a]
        pb = [x * ax + y * ay for x, y in b]
        if max(pa) + margin < min(pb) or max(pb) + margin < min(pa):
            return False
    return True


def obstacles():
    out = []
    for a in _eas().get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(SKIP_PREFIX):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible() and not lab.startswith("Paved_"):
                continue
            r = _rect(c)
            if not r:
                continue
            pts, zt = r
            span = max(math.hypot(pts[0][0] - p[0], pts[0][1] - p[1]) for p in pts)
            if span > 40000 or zt < -200:     # huge ground pieces / things below the water
                continue
            out.append((lab, pts))
    return out


def gate_rect(cx, cy, yaw, scale):
    g = _by("Facility_WaterGate")
    sm = g.get_component_by_class(unreal.StaticMeshComponent).get_editor_property("static_mesh")
    b = sm.get_bounding_box()
    r = math.radians(yaw)
    cs, sn = math.cos(r), math.sin(r)
    pts = []
    for x, y in ((b.min.x, b.min.y), (b.max.x, b.min.y), (b.max.x, b.max.y), (b.min.x, b.max.y)):
        x *= scale
        y *= scale
        pts.append((cx + x * cs - y * sn, cy + x * sn + y * cs))
    return pts


_VERTS = []


def model_points(step=7):
    """the model's vertices in mesh space (every `step`-th, cached): the bounding box includes the parts buried in
    the ground and overstates the footprint"""
    if _VERTS:
        return _VERTS
    g = _by("Facility_WaterGate")
    sm = g.get_component_by_class(unreal.StaticMeshComponent).get_editor_property("static_mesh")
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, opts, lod)
    pl = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    if isinstance(pl, tuple):
        pl = [x for x in pl if isinstance(x, unreal.GeometryScriptVectorList)][0]
    arr = unreal.GeometryScript_List.convert_vector_list_to_array(pl)
    for i, v in enumerate(arr):
        if i % step == 0:
            _VERTS.append((v.x, v.y, v.z))
    return _VERTS


def above_ground_points(cx, cy, yaw, scale, gz=GATE_Z, ground=-40.0):
    r = math.radians(yaw)
    cs, sn = math.cos(r), math.sin(r)
    out = []
    for x, y, z in model_points():
        if gz + z * scale < ground:
            continue
        x *= scale
        y *= scale
        out.append((cx + x * cs - y * sn, cy + x * sn + y * cs))
    return out


def _inside(pt, poly, margin):
    # convex poly, point within `margin` outside still counts
    x, y = pt
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        ex, ey = x2 - x1, y2 - y1
        n = math.hypot(ex, ey) or 1.0
        if ((x - x1) * ey - (y - y1) * ex) / n > margin:   # outside this edge (polys are wound consistently)
            return False
    return True


def hits_at(cx, cy, yaw, scale, obs, margin=100.0):
    pts = above_ground_points(cx, cy, yaw, scale)
    out = []
    for lab, poly in obs:
        # orient the polygon so "outside" has the same sign for every edge
        area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
        pp = poly if area < 0 else list(reversed(poly))
        xs = [p[0] for p in pp]; ys = [p[1] for p in pp]
        bx0, bx1, by0, by1 = min(xs) - margin, max(xs) + margin, min(ys) - margin, max(ys) + margin
        for p in pts:
            if bx0 <= p[0] <= bx1 and by0 <= p[1] <= by1 and _inside(p, pp, margin):
                out.append(lab)
                break
    return out


def _seg_dist(px, py, x1, y1, x2, y2):
    ex, ey = x2 - x1, y2 - y1
    L2 = ex * ex + ey * ey or 1.0
    t = max(0.0, min(1.0, ((px - x1) * ex + (py - y1) * ey) / L2))
    return math.hypot(px - x1 - t * ex, py - y1 - t * ey)


def clearance(cx, cy, yaw, scale, obs, side_axis, sub=3):
    """closest obstacle to the gate's above-ground points, per side of the river.
    side_axis: world (x, y) of the model's local +X. Returns {+1: (dist, label), -1: (dist, label)}"""
    pts = above_ground_points(cx, cy, yaw, scale)[::sub]
    best = {1: (1e9, None), -1: (1e9, None)}
    for lab, poly in obs:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        for px, py in pts:
            side = 1 if (px - cx) * side_axis[0] + (py - cy) * side_axis[1] > 0 else -1
            if px < min(xs) - 3000 or px > max(xs) + 3000 or py < min(ys) - 3000 or py > max(ys) + 3000:
                continue
            d = min(_seg_dist(px, py, *poly[i], *poly[(i + 1) % 4]) for i in range(4))
            if d < best[side][0]:
                best[side] = (d, lab)
    return best


def scan2(obs, d0=14000, d1=20000, step=250, scales=(0.62, 0.58, 0.55, 0.5)):
    res = []
    for d in range(d0, d1 + 1, step):
        cx, cy, yaw = spot(d)
        row = [d, round(cx), round(cy), round(yaw, 1)]
        for s in scales:
            h = hits_at(cx, cy, yaw, s, obs)
            row.append((s, len(h), h[:3]))
        res.append(row)
    return res


def spot(dist):
    sp = _spline()
    p = sp.get_location_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
    t = sp.get_direction_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
    down = math.degrees(math.atan2(t.y, t.x))       # the spline runs source -> mouth
    return p.x, p.y, down - 90.0                      # model front = local +Y faces downstream (the camera side)


def scan(d0=14000, d1=20000, step=250, scales=(0.62, 0.58, 0.55, 0.5), margin=150.0):
    obs = obstacles()
    res = []
    for d in range(d0, d1 + 1, step):
        cx, cy, yaw = spot(d)
        row = [d, round(cx), round(cy), round(yaw, 1)]
        for s in scales:
            g = gate_rect(cx, cy, yaw, s)
            hits = [lab for lab, pts in obs if _overlap(g, pts, margin)]
            row.append((s, len(hits), hits[:3]))
        res.append(row)
        print(row)
    return res


def _save_backup(g, bs, ins_i, stop):
    if os.path.exists(BACKUP):
        return
    data = {
        "gate": [g.get_actor_location().x, g.get_actor_location().y, g.get_actor_location().z,
                 g.get_actor_rotation().yaw, g.get_actor_scale3d().x],
        "bs": [bs.get_actor_location().x, bs.get_actor_location().y, bs.get_actor_location().z],
        "ins_index": ins_i,
        "ins": [stop.get_editor_property("camera_location").x, stop.get_editor_property("camera_location").y,
                stop.get_editor_property("camera_location").z],
    }
    with open(BACKUP, "w") as f:
        json.dump(data, f, indent=1)


def _move_all(gx, gy, gz, yaw, scale, bsx, bsy, bsz, insv):
    g = _by("Facility_WaterGate")
    bs = _by("BuiltSwitch_WaterGate")
    ins = _by("Show_Inspection")
    for a in (g, bs, ins):
        a.modify()
    g.set_actor_location_and_rotation(unreal.Vector(gx, gy, gz), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, False)
    g.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    bs.set_actor_location(unreal.Vector(bsx, bsy, bsz), False, False)
    stops = list(ins.get_editor_property("stops"))
    for i, s in enumerate(stops):
        if s.get_editor_property("target") == g:
            s.set_editor_property("camera_location", insv)
            stops[i] = s                      # array elements come out as copies: put the edited one back
    ins.set_editor_property("stops", stops)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in (g, bs, ins)], False)


def apply(dist, scale, offset=0.0):
    """offset: sideways shift from the spline (+ = the spline's right) to centre the gate on the carved channel"""
    g = _by("Facility_WaterGate")
    bs = _by("BuiltSwitch_WaterGate")
    ins = _by("Show_Inspection")
    stops = ins.get_editor_property("stops")
    ins_i = [i for i, s in enumerate(stops) if s.get_editor_property("target") == g][0]
    _save_backup(g, bs, ins_i, stops[ins_i])
    old = g.get_actor_location()
    cx, cy, yaw = spot(dist)
    rv = _spline().get_right_vector_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
    cx, cy = cx + rv.x * offset, cy + rv.y * offset
    dx, dy = cx - old.x, cy - old.y
    # the build-show actor sits next to the gate and its camera is an offset from it; the inspection stop is a
    # world position: move both by the same delta so the framing stays the same
    b = bs.get_actor_location()
    c = stops[ins_i].get_editor_property("camera_location")
    _move_all(cx, cy, GATE_Z, yaw, scale, b.x + dx, b.y + dy, b.z, unreal.Vector(c.x + dx, c.y + dy, c.z))
    return {"gate": (round(cx), round(cy), GATE_Z, round(yaw, 1), scale), "delta": (round(dx), round(dy))}


def undo():
    with open(BACKUP) as f:
        d = json.load(f)
    gx, gy, gz, yaw, s = d["gate"]
    _move_all(gx, gy, gz, yaw, s, d["bs"][0], d["bs"][1], d["bs"][2], unreal.Vector(*d["ins"]))
    return "restored"
