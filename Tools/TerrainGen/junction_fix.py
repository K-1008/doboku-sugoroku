"""Clean street joints around cell 6 (2026-09-24).

A) the east-west street (Town_Street_018..021, axis 15.9 deg) ends ~2300 short of the diagonal street
   (Town_Street_088..091, axis -36.7 deg) it should T into at 52.6 deg: a grass wedge in between.
B) the diagonal street's south end (Town_Street_Fill_091_dirt) meets the pieces' route (Route_Walk_05 / its dirt)
   at 32 deg: a triangular gap.
C) the unpaved route dirt is wider than the paved route (walk 2200 vs 1604, car 1700-2000 vs 1500), so walk dirt
   and car dirt overlap into wedges and steps; the dirt is narrowed to the paved widths.

Oblique gaps can't be filled with square tiles: patches are flat polygon meshes (GeometryScript) built to the exact
gap shape (Patch_* actors, SM_Patch_* in /Game/Doboroku/Map/Patches), laid 2 below the tiles they meet.
Sidewalks are extended / cut with the existing sidewalk tiles. Backup of every touched actor: junction_fix_backup.json.

    import junction_fix as J; J.apply()
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "junction_fix_backup.json")
PATCH_DIR = "/Game/Doboroku/Map/Patches"
ASPHALT = "/Game/Doboroku/Map/Materials/CC/M_Asphalt_Dark_Gray_Dark"
WALK_HW = 150.0
ROAD_HW = 750.0
SW_OFF = 870.0


def v(a, b):
    return (b[0] - a[0], b[1] - a[1])


def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def unit(deg):
    r = math.radians(deg)
    return (math.cos(r), math.sin(r))


def left(d):
    return (-d[1], d[0])


def hit(p, d, q, e):
    """t with p + d t on line q + e s"""
    return cross(v(p, q), e) / cross(d, e)


def acts():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def loc(a):
    l = a.get_actor_location()
    return (l.x, l.y)


def backup(A, labels):
    data = json.load(open(BACKUP)) if os.path.exists(BACKUP) else {}
    for lb in labels:
        if lb in A and lb not in data:
            a = A[lb]
            l, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
            data[lb] = dict(x=l.x, y=l.y, z=l.z, yaw=r.yaw, sx=s.x, sy=s.y, sz=s.z)
    json.dump(data, open(BACKUP, "w"), indent=1)


def patch_mesh(name, poly, z, material, made):
    """flat polygon (world xy list, CCW or CW) as its own static mesh asset + actor Patch_<name>"""
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    area = 0.0
    for i in range(len(poly)):
        area += cross(poly[i], poly[(i + 1) % len(poly)])
    pts = poly if area > 0 else list(reversed(poly))
    dm = unreal.DynamicMesh()
    verts = [unreal.Vector2D(p[0] - cx, p[1] - cy) for p in pts]
    unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
        dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(unreal.Vector(0, 0, -20.0), unreal.Rotator(), unreal.Vector(1, 1, 1)),
        verts, 20.0, 0, True)
    path = PATCH_DIR + "/SM_Patch_" + name
    if al.does_asset_exist(path):
        sm = al.load_asset(path)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    sm.set_material(0, al.load_asset(material))
    al.save_asset(path, False)
    A = acts()
    a = A.get("Patch_" + name)
    if a is None:
        a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, z), unreal.Rotator())
        a.set_actor_label("Patch_" + name)
    a.modify()
    a.set_actor_location(unreal.Vector(cx, cy, z), False, False)
    a.set_folder_path("Town/Patches")
    a.set_editor_property("is_spatially_loaded", False)
    a.static_mesh_component.set_static_mesh(sm)
    a.static_mesh_component.set_material(0, al.load_asset(material))
    a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    made.append(a)
    return a


def strip_to(a, p_from, p_to, made):
    """reshape a sidewalk tile (Tiles_09, 300 wide, length along local Y) to run from p_from to p_to"""
    c = ((p_from[0] + p_to[0]) / 2, (p_from[1] + p_to[1]) / 2)
    L = math.hypot(*v(p_from, p_to))
    yaw = math.degrees(math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])) - 90.0
    a.modify()
    z = a.get_actor_location().z
    a.set_actor_location(unreal.Vector(c[0], c[1], z), False, False)
    a.set_actor_rotation(unreal.Rotator(pitch=0, yaw=yaw, roll=0), False)
    s = a.get_actor_scale3d()
    a.set_actor_scale3d(unreal.Vector(s.x, L / 1500.0, s.z))
    made.append(a)


def clone_strip(src, name, p_from, p_to, z, made):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = acts()
    a = A.get(name)
    if a is None:
        c = src.static_mesh_component
        a = eas.spawn_actor_from_object(c.static_mesh, src.get_actor_location(), src.get_actor_rotation())
        a.set_actor_label(name)
        a.set_actor_scale3d(src.get_actor_scale3d())
        for k in range(c.get_num_materials()):
            a.static_mesh_component.set_material(k, c.get_material(k))
        a.set_folder_path("Town/Patches")
        a.set_editor_property("is_spatially_loaded", False)
    l = a.get_actor_location()
    a.set_actor_location(unreal.Vector(l.x, l.y, z), False, False)
    strip_to(a, p_from, p_to, made)
    return a


def plan_A(A):
    """E-W street into the diagonal street"""
    F = loc(A["Town_Street_Fill_018_091"])
    a = unit(15.9)                         # the E-W street runs +a away from the junction
    P0 = loc(A["Town_Street_091"])
    d = unit(-36.7)                        # diagonal street axis
    nD = left(d)                           # its north side (where the E-W street comes from)
    nA = left(a)
    back = (-a[0], -a[1])
    end = add(F, a, -ROAD_HW)
    road = []
    for sgn in (1, -1):
        e = add(end, nA, sgn * ROAD_HW)
        t = hit(e, back, add(P0, nD, ROAD_HW - 30), d)     # 30 under the diagonal street's edge
        road.append((e, add(e, back, t)))
    poly = [road[0][0], road[0][1], road[1][1], road[1][0]]
    # the E-W street's sidewalks run on to the diagonal street's north sidewalk centre line
    walks = []
    for sgn, lab in ((1, "Town_Sidewalk_226"), (-1, "Town_Sidewalk_227")):
        s0 = add(end, nA, sgn * SW_OFF)
        t = hit(s0, back, add(P0, nD, SW_OFF), d)
        walks.append((lab, s0, add(s0, back, t)))
    # the diagonal north sidewalk: t range covered by the mouth of the E-W road (between its sidewalks' inner sides)
    ts = []
    for sgn in (1, -1):
        e = add(end, nA, sgn * (SW_OFF - WALK_HW))
        t = hit(e, back, add(P0, nD, SW_OFF), d)
        ts.append(dot(v(P0, add(e, back, t)), d))
    return dict(poly=poly, z=A["Town_Street_Fill_018_091"].get_actor_location().z + 8.0, walks=walks,
                mouth=(min(ts), max(ts)), P0=P0, d=d, nD=nD)


def plan_B(A):
    """diagonal street's south end into the route: the end turns to meet the route edge square-on (a flared mouth)"""
    F2 = loc(A["Town_Street_Fill_091_dirt"])
    P0 = loc(A["Town_Street_091"])
    d = unit(-36.7)
    nD = left(d)
    W = A["Route_Walk_05"]
    R0 = loc(W)
    r = unit(W.get_actor_rotation().yaw + 90.0)
    nR = left(r)
    if nR[1] < 0:
        nR = (-nR[0], -nR[1])                              # north side of the route
    edge_q = add(R0, nR, 802.0 - 30.0)
    end = add(F2, d, ROAD_HW)
    E1, E2 = add(end, nD, ROAD_HW), add(end, nD, -ROAD_HW)  # E1: north-east corner
    down = (-nR[0], -nR[1])
    tc = hit(end, down, edge_q, r)
    Mc = add(end, down, tc)
    east = r if r[0] > 0 else (-r[0], -r[1])
    M1, M2 = add(Mc, east, ROAD_HW), add(Mc, east, -ROAD_HW)
    poly = [E1, E2, M2, M1]
    # north-east sidewalk: from the end of Town_Sidewalk_224 down along the mouth's east side to the route edge
    S1 = add(add(P0, d, 2250.0), nD, SW_OFF)
    u = v(E1, M1)
    L = math.hypot(*u)
    u = (u[0] / L, u[1] / L)
    t1 = hit(S1, u, add(R0, nR, 802.0), r)
    walk_new = (S1, add(S1, u, t1))
    # south-west sidewalk: trim Town_Sidewalk_225 to stop at the route edge
    c225 = loc(A["Town_Sidewalk_225"])
    s_from = add(c225, d, -750.0)
    t2 = hit(s_from, d, add(R0, nR, 802.0), r)
    return dict(poly=poly, z=A["Town_Street_Fill_091_dirt"].get_actor_location().z + 8.0,
                walk_new=walk_new, trim225=(s_from, add(s_from, d, t2)))


def show():
    A = acts()
    pa, pb = plan_A(A), plan_B(A)
    print("A poly", [[round(c) for c in p] for p in pa["poly"]], "z", pa["z"], "mouth t", [round(t) for t in pa["mouth"]])
    for w in pa["walks"]:
        print("  A walk", w[0], [round(c) for c in w[1]], [round(c) for c in w[2]], round(math.hypot(*v(w[1], w[2]))))
    print("B poly", [[round(c) for c in p] for p in pb["poly"]], "z", pb["z"])
    print("  B new walk", [[round(c) for c in p] for p in pb["walk_new"]], round(math.hypot(*v(*pb["walk_new"]))))
    print("  B trim 225", round(math.hypot(*v(*pb["trim225"]))))
    # the diagonal's north sidewalk pieces and their t ranges
    for lb, a in A.items():
        if lb.startswith("Town_Sidewalk"):
            q = loc(a)
            off = cross(pa["d"], v(pa["P0"], q))
            t = dot(v(pa["P0"], q), pa["d"])
            if abs(off - 870) < 60 and abs(t) < 5000:
                print("  diag north walk", lb, round(t), round(a.get_actor_scale3d().y * 1500))
    return pa, pb


DIRT_WALK = ["Town_DirtRoad_%02d" % i for i in range(6)]
DIRT_CAR = ["Route_CarDirt_06", "Town_DirtRoad_Gap", "Town_DirtShoulder_Paving", "Town_DirtConnector_A"]
WALK_DIRT_W = 1640.0          # paved walk 1604
CAR_DIRT_W = 1560.0           # paved car road 1500


def apply():
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = acts()
    backup(A, ["Town_Sidewalk_%s" % k for k in ("226", "227", "208", "224", "225")] + DIRT_WALK + DIRT_CAR + ["Town_DirtConnector_Ext"])
    made = []
    pa, pb = plan_A(A), plan_B(A)
    for name, pl in (("JunctionA", pa), ("JunctionB", pb)):
        g = max(unreal.LandscapeService.get_height_at_location("Landscape", p[0], p[1]).height for p in pl["poly"])
        patch_mesh(name, pl["poly"], max(pl["z"], g + 6.0), ASPHALT, made)
    # A: E-W sidewalks run on; the diagonal's north sidewalk opens for the mouth and closes the gap beyond it
    for lab, p0, p1 in pa["walks"]:
        a = A[lab]
        c = loc(a)
        axis = unit(a.get_actor_rotation().yaw + 90.0)
        far = add(c, axis, 750.0) if dot(v(p0, add(c, axis, 750.0)), v(p1, p0)) > 0 else add(c, axis, -750.0)
        strip_to(a, far, p1, made)
    P0, d, nD = pa["P0"], pa["d"], pa["nD"]
    lo, hi = pa["mouth"]
    base = add(P0, nD, SW_OFF)
    strip_to(A["Town_Sidewalk_208"], add(base, d, -2250.0), add(base, d, lo), made)
    z208 = A["Town_Sidewalk_208"].get_actor_location().z
    clone_strip(A["Town_Sidewalk_208"], "Patch_Walk_A", add(base, d, hi), add(base, d, 760.0), z208 - 1.0, made)
    # B
    z224 = A["Town_Sidewalk_224"].get_actor_location().z
    clone_strip(A["Town_Sidewalk_224"], "Patch_Walk_B", pb["walk_new"][0], pb["walk_new"][1], z224 - 1.0, made)
    strip_to(A["Town_Sidewalk_225"], pb["trim225"][0], pb["trim225"][1], made)
    # C: dirt to the paved widths
    for lab in DIRT_WALK:
        if lab in A:
            a = A[lab]; s = a.get_actor_scale3d(); a.modify(); a.set_actor_scale3d(unreal.Vector(s.x, WALK_DIRT_W / 100.0, s.z)); made.append(a)
    for lab in DIRT_CAR:
        if lab in A:
            a = A[lab]; s = a.get_actor_scale3d(); a.modify(); a.set_actor_scale3d(unreal.Vector(s.x, CAR_DIRT_W / 100.0, s.z)); made.append(a)
    if "Town_DirtConnector_Ext" in A:
        a = A["Town_DirtConnector_Ext"]; a.modify(); a.set_actor_scale3d(unreal.Vector(CAR_DIRT_W / 100.0, CAR_DIRT_W / 100.0, 1.0)); made.append(a)
    # litter / pebbles that now sit off the narrower dirt: pull them in
    dirt = [(A[l], ) for l in DIRT_WALK + DIRT_CAR if l in A]
    moved = 0
    for lb, a in A.items():
        if not lb.startswith(("Dirt_Deco", "Gravel_")):
            continue
        q = loc(a)
        best = None
        for (p,) in dirt:
            c = loc(p)
            ax = unit(p.get_actor_rotation().yaw)
            half_l = 50.0 * p.get_actor_scale3d().x
            half_w = 50.0 * p.get_actor_scale3d().y
            along = dot(v(c, q), ax)
            lat = cross(ax, v(c, q))
            if abs(along) > half_l + 300:
                continue
            if best is None or abs(lat) - half_w < best[0]:
                best = (abs(lat) - half_w, c, ax, along, lat, half_w)
        if best and best[0] > -150:
            _, c, ax, along, lat, half_w = best
            nl = math.copysign(half_w - 200.0, lat)
            nx = add(add(c, ax, along), left(ax), nl)
            l = a.get_actor_location()
            a.modify(); a.set_actor_location(unreal.Vector(nx[0], nx[1], l.z), False, False); made.append(a); moved += 1
    # paving strips now under the patches go
    import pave_bands as PB
    boxes = []
    for pl in (pa, pb):
        xs = [p[0] for p in pl["poly"]]; ys = [p[1] for p in pl["poly"]]
        boxes.append(PB.Box((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0.0, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2))
    gone = 0
    for lb, a in A.items():
        if lb.startswith("Band_"):
            b = PB._box_of(a)
            if b and any(PB._overlap(b, x, eps=0.0) for x in boxes):
                eas.destroy_actor(a); gone += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(made), moved, gone


def _y_interval(a, x):
    """y range where the vertical line at x crosses a Plane actor's rectangle (None if it misses)"""
    c = loc(a)
    ax = unit(a.get_actor_rotation().yaw)
    hl = 50.0 * a.get_actor_scale3d().x
    hw = 50.0 * a.get_actor_scale3d().y
    ys = []
    ny = left(ax)
    corners = [add(add(c, ax, sl * hl), ny, sw * hw) for sl, sw in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for i in range(4):
        p, q = corners[i], corners[(i + 1) % 4]
        if (p[0] - x) * (q[0] - x) <= 0 and p[0] != q[0]:
            t = (x - p[0]) / (q[0] - p[0])
            ys.append(p[1] + (q[1] - p[1]) * t)
    return (min(ys), max(ys)) if len(ys) >= 2 else None


def gravel_fill(step=200.0):
    """one gravel polygon filling the grass between the walk dirt and the car-road dirt (hidden once paved)"""
    A = acts()
    walk = [A[l] for l in ("Town_DirtRoad_04", "Town_DirtRoad_05")]
    car = [A[l] for l in ("Route_CarDirt_06", "Town_DirtRoad_Gap", "Town_DirtShoulder_Paving")]
    top, bot = [], []
    x = 8000.0
    while x < 23000.0:
        w = [i for i in (_y_interval(a, x) for a in walk) if i]
        c = [i for i in (_y_interval(a, x) for a in car) if i]
        if w and c:
            yw = min(i[0] for i in w) + 40.0          # a little under the walk dirt
            yc = max(i[1] for i in c) - 40.0          # and under the car dirt
            if yw > yc:
                top.append((x, yw))
                bot.append((x, yc))
        x += step
    poly = top + list(reversed(bot))
    g = max(unreal.LandscapeService.get_height_at_location("Landscape", p[0], p[1]).height for p in poly)
    made = []
    mat = A["Town_DirtRoad_05"].static_mesh_component.get_material(0).get_path_name()
    a = patch_mesh("GravelFill", poly, min(g + 4.0, 26.0), mat, made)
    bs = A["BuiltSwitch_RoadPaving"]
    hw = list(bs.get_editor_property("hide_when_built"))
    if a not in hw:
        hw.append(a)
        bs.modify()
        bs.set_editor_property("hide_when_built", hw)
        made.append(bs)
    unreal.EditorLoadingAndSavingUtils.save_packages([m.get_package() for m in made], False)
    return len(poly), round(g), mat
