"""Car road along the unpaved walk, cells 2 -> 6, and its links (2026-09-25). Runs in the editor.

  carroad()   dirt car road 2000 south of the walk from Link_P18 to the east end of Town_DirtShoulder_Paving
              (Route_CarDirt_A<k>, Plane + the shoulder's dirt material) plus its paved twin
              (Paved_Route_CarDirt_A<k>, SM_road_009, hidden until the road paving is built). Both are appended to
              BuiltSwitch_RoadPaving (hide / show lists), so the roller switches them as it passes.
  connector() Town_DirtConnector_A and Paved_Connector_A_0 reach 400 further north, under the car road.
  north()     Link_P18 goes on north across the walk and meets Town_Street_029 carried east (street tiles);
              the turning circle Patch_Circle_Town_Street_029 and Town_Tree_14 are removed.
  props()     cones / pebbles standing on the new roads are moved aside.
Backup of every moved / removed actor: car_route_backup.json.   undo() deletes the new actors (it does not
bring removed actors back; use the backup for that).
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "car_route_plan.json")
BACKUP = os.path.join(HERE, "car_route_backup.json")
HALF_W = 780.0
CORNER = (38523.0, -3652.0)          # Town_Street_012 centre, Link_P18 starts here
U = (-0.547, 0.837)                  # Link_P18 heading (perpendicular to the cell 2 -> 3 walk)
T_CROSS = 7860.0                     # along Link_P18: where it meets Town_Street_029 carried east
ST_DIR = (0.961, 0.276)              # Town_Street_029 heading


def _eas():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _acts():
    return {a.get_actor_label(): a for a in _eas().get_all_level_actors()}


def _backup(acts, labels):
    bk = json.load(open(BACKUP)) if os.path.exists(BACKUP) else {}
    for l in labels:
        if l in bk or l not in acts:
            continue
        a = acts[l]
        p, s = a.get_actor_location(), a.get_actor_scale3d()
        m = a.get_component_by_class(unreal.StaticMeshComponent)
        bk[l] = {"mesh": m.static_mesh.get_path_name() if m and m.static_mesh else None,
                 "loc": [p.x, p.y, p.z], "yaw": a.get_actor_rotation().yaw, "scale": [s.x, s.y, s.z]}
    json.dump(bk, open(BACKUP, "w"), indent=1)


def _ground_max(x0, y0, dx, dy, length, half_w):
    zs = []
    n = max(2, int(length // 300) + 1)
    for i in range(n + 1):
        s = length * i / n
        for w in (-half_w, 0.0, half_w):
            h = unreal.LandscapeService.get_height_at_location("Landscape", x0 + dx * s - dy * w, y0 + dy * s + dx * w)
            if h.valid:
                zs.append(h.height)
    return max(zs) if zs else 0.0


def _copy_materials(src, dst):
    for i in range(src.get_num_materials()):
        dst.set_material(i, src.get_material(i))


def _spawn(acts, label, mesh, loc, yaw, scale, src_comp, folder):
    a = acts.get(label) or _eas().spawn_actor_from_object(mesh, loc, unreal.Rotator(yaw=yaw))
    a.modify()
    a.set_actor_label(label)
    a.set_actor_location_and_rotation(loc, unreal.Rotator(yaw=yaw), False, False)
    a.set_actor_scale3d(scale)
    _copy_materials(src_comp, a.static_mesh_component)
    a.set_folder_path(folder)
    a.set_editor_property("is_spatially_loaded", False)
    return a


def carroad():
    acts = _acts()
    poly = json.load(open(PLAN))["poly"]
    dirt_src = acts["Town_DirtShoulder_Paving"]
    pav_src = acts["Paved_Town_DirtShoulder_Paving"]
    plane = dirt_src.static_mesh_component.static_mesh
    road = pav_src.static_mesh_component.static_mesh
    made, dirt, paved = [], [], []
    n = len(poly) - 1
    dirs = []
    for i in range(n):
        dx, dy = poly[i + 1][0] - poly[i][0], poly[i + 1][1] - poly[i][1]
        L = math.hypot(dx, dy)
        dirs.append((dx / L, dy / L, L))

    def miter(k):                     # extra length at vertex k so the outer corner is closed
        if k <= 0 or k >= n:
            return 20.0
        a, b = dirs[k - 1], dirs[k]
        th = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
        return HALF_W * math.tan(th / 2) + 20.0

    for i in range(n):
        dx, dy, L = dirs[i]
        e0, e1 = miter(i), miter(i + 1)
        x0, y0 = poly[i][0] - dx * e0, poly[i][1] - dy * e0
        total = L + e0 + e1
        cx, cy = x0 + dx * total / 2, y0 + dy * total / 2
        yaw = math.degrees(math.atan2(dy, dx))
        z = _ground_max(x0, y0, dx, dy, total, HALF_W) + 8.0 + 2.0 * i
        d = _spawn(acts, "Route_CarDirt_A%d" % i, plane, unreal.Vector(cx, cy, z), yaw,
                   unreal.Vector(total / 100.0, 15.6, 1.0), dirt_src.static_mesh_component, "Town/Road")
        p = _spawn(acts, "Paved_Route_CarDirt_A%d" % i, road, unreal.Vector(cx, cy, z + 11.0), yaw - 90.0,
                   unreal.Vector(1.0, total / 1500.0, 1.0), pav_src.static_mesh_component, "Town/Road")
        for c in p.get_components_by_class(unreal.SceneComponent):   # the paving show raises it: must be movable
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
        p.set_actor_hidden_in_game(True)
        p.set_is_temporarily_hidden_in_editor(True)
        dirt.append(d)
        paved.append(p)
        made += [d, p]
        print("CREATED", d.get_actor_label(), p.get_actor_label(), "len", round(total), "z", round(z))
    bs = acts["BuiltSwitch_RoadPaving"]
    bs.modify()
    show = [a for a in bs.get_editor_property("show_when_built") if a not in paved] + paved
    hide = [a for a in bs.get_editor_property("hide_when_built") if a not in dirt] + dirt
    bs.set_editor_property("show_when_built", show)
    bs.set_editor_property("hide_when_built", hide)
    made.append(bs)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    print("BuiltSwitch show", len(show), "hide", len(hide))


def _extend(a, along_local_y, extra, north_is_minus):
    """lengthen a flat piece by <extra> at one end (the end that is further north) keeping the other end fixed"""
    m = a.static_mesh_component.static_mesh
    b = m.get_bounds()
    s = a.get_actor_scale3d()
    yaw = a.get_actor_rotation().yaw
    ang = math.radians(yaw + (90.0 if along_local_y else 0.0))
    d = (math.cos(ang), math.sin(ang))
    if d[1] < 0:                       # point d at the north end
        d = (-d[0], -d[1])
    full = 2.0 * (b.box_extent.y if along_local_y else b.box_extent.x)
    p = a.get_actor_location()
    a.modify()
    if along_local_y:
        a.set_actor_scale3d(unreal.Vector(s.x, s.y + extra / full, s.z))
    else:
        a.set_actor_scale3d(unreal.Vector(s.x + extra / full, s.y, s.z))
    a.set_actor_location(unreal.Vector(p.x + d[0] * extra / 2, p.y + d[1] * extra / 2, p.z), False, False)


def connector(extra=400.0):
    acts = _acts()
    _backup(acts, ["Town_DirtConnector_A", "Paved_Connector_A_0"])
    _extend(acts["Town_DirtConnector_A"], False, extra, True)
    _extend(acts["Paved_Connector_A_0"], True, extra, True)
    unreal.EditorLoadingAndSavingUtils.save_packages(
        [acts[l].get_package() for l in ("Town_DirtConnector_A", "Paved_Connector_A_0")], False)
    print("EXTENDED connector by", extra)


def north():
    import road_link_build as L
    acts = _acts()
    X = (CORNER[0] + U[0] * T_CROSS, CORNER[1] + U[1] * T_CROSS)
    gone = ["Patch_Circle_Town_Street_029", "Town_Tree_14"]
    _backup(acts, gone)
    for l in gone:
        if l in acts:
            _eas().destroy_actor(acts[l])
            print("DELETED", l)
    s29 = acts["Town_Street_029"]
    o, e = s29.get_actor_bounds(False)
    top29 = o.z + e.z
    o, e = acts["Link_P18_2"].get_actor_bounds(False)
    top_link = o.z + e.z
    cross_top = 24.0                   # above the dirt walk (8) and its paved tiles (17)
    a0 = (CORNER[0] + U[0] * 3554 + U[0] * 750, CORNER[1] + U[1] * 3554 + U[1] * 750)
    L.segment("P18N", a0[0], a0[1], X[0], X[1], "Link_P18_2", max(top_link, cross_top), top29)
    p29 = s29.get_actor_location()
    b0 = (p29.x + ST_DIR[0] * 1500, p29.y + ST_DIR[1] * 1500)
    L.segment("S029E", b0[0], b0[1], X[0], X[1], "Town_Street_029", top29, top29, z_bias=-4.0)


def props():
    acts = _acts()
    moves = {"Prop_Work_03L": (0.0, -480.0), "Prop_Work_04L": (0.0, -480.0),      # (along, sideways) handled below
             "Prop_Work_01R": None, "Dirt_Deco_009": None, "Dirt_Deco_010": None}
    _backup(acts, list(moves))
    poly = json.load(open(PLAN))["poly"]
    # cones on the car road: push them north, into the 400 gap between the car road and the walk
    for l in ("Prop_Work_03L", "Prop_Work_04L"):
        a = acts[l]
        p = a.get_actor_location()
        best = None
        for i in range(len(poly) - 1):
            ax, ay = poly[i]
            dx, dy = poly[i + 1][0] - ax, poly[i + 1][1] - ay
            L = math.hypot(dx, dy)
            dx, dy = dx / L, dy / L
            s = (p.x - ax) * dx + (p.y - ay) * dy
            if -100 <= s <= L + 100:
                best = (ax, ay, dx, dy, s)
        ax, ay, dx, dy, s = best
        nx, ny = dy, -dx                  # north of a west-going road
        a.modify()
        a.set_actor_location(unreal.Vector(ax + dx * s + nx * 980, ay + dy * s + ny * 980, p.z), False, False)
    # things standing on the north link: push them 1300 sideways
    side = (U[1], -U[0])
    for l in ("Prop_Work_01R", "Dirt_Deco_009", "Dirt_Deco_010"):
        a = acts[l]
        p = a.get_actor_location()
        w = (p.x - CORNER[0]) * side[0] + (p.y - CORNER[1]) * side[1]
        k = 1300.0 if w >= 0 else -1300.0
        a.modify()
        a.set_actor_location(unreal.Vector(p.x + side[0] * k, p.y + side[1] * k, p.z), False, False)
    unreal.EditorLoadingAndSavingUtils.save_packages([acts[l].get_package() for l in moves], False)
    print("MOVED", list(moves))


def undo():
    acts = _acts()
    for l, a in acts.items():
        if l.startswith(("Route_CarDirt_A", "Paved_Route_CarDirt_A", "Link_P18N_", "Link_S029E_")):
            _eas().destroy_actor(a)
            print("DELETED", l)


# ---------------------------------------------------------------- v2 (2026-09-25, second pass)
# The corner Town_Street_012 becomes a 4-way junction: chain (south), Town_Street_013 (east), the link north across
# the walk, and the car road west. All new roads are single seamless strips (road_strip.py), paved from the start
# (no longer part of the paving show). A flat asphalt patch covers the junction box and the wedges where the
# skewed arms leave it.
OLD_PREFIX = ("Link_P18_", "Link_P18N_", "Link_S029E_", "Route_CarDirt_A", "Paved_Route_CarDirt_A")


def _gmax(x, y, dx, dy, half_w):
    zs = []
    for w in (-half_w, -half_w / 2, 0.0, half_w / 2, half_w):
        h = unreal.LandscapeService.get_height_at_location("Landscape", x - dy * w, y + dx * w)
        if h.valid:
            zs.append(h.height)
    return max(zs) if zs else 0.0


def _profile(pts, z0, z1, floor=0.0, lift=14.0, half_w=750.0):
    """densify every 300 and give each point max(lerp(z0, z1), ground + lift, floor)"""
    dense = []
    for i in range(len(pts) - 1):
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        L = math.hypot(dx, dy)
        n = max(1, int(math.ceil(L / 300.0)))
        for k in range(n):
            dense.append((pts[i][0] + dx * k / n, pts[i][1] + dy * k / n))
    dense.append(pts[-1])
    tot = [0.0]
    for i in range(1, len(dense)):
        tot.append(tot[-1] + math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1]))
    zs = []
    for i, (x, y) in enumerate(dense):
        j = min(i, len(dense) - 2)
        dx, dy = dense[j + 1][0] - dense[j][0], dense[j + 1][1] - dense[j][1]
        L = math.hypot(dx, dy) or 1.0
        g = _gmax(x, y, dx / L, dy / L, half_w)
        zs.append(max(z0 + (z1 - z0) * tot[i] / tot[-1], g + lift, floor))
    return dense, zs


def cleanup():
    acts = _acts()
    bs = acts["BuiltSwitch_RoadPaving"]
    bs.modify()
    for lst in ("show_when_built", "hide_when_built"):
        arr = [a for a in bs.get_editor_property(lst) if not (a and a.get_actor_label().startswith(OLD_PREFIX))]
        bs.set_editor_property(lst, arr)
    unreal.EditorLoadingAndSavingUtils.save_packages([bs.get_package()], False)
    n = 0
    for l, a in acts.items():
        if l.startswith(OLD_PREFIX):
            _eas().destroy_actor(a)
            n += 1
    print("DELETED", n, "old pieces; BuiltSwitch show", len(bs.get_editor_property("show_when_built")),
          "hide", len(bs.get_editor_property("hide_when_built")))


def v2():
    import road_strip as R
    import junction_fix as J
    import road_finish as F
    acts = _acts()
    corner = acts["Town_Street_012"]
    c = corner.get_actor_location()
    C = (c.x, c.y)
    yaw = math.radians(corner.get_actor_rotation().yaw)
    N = (math.cos(yaw), math.sin(yaw))                 # tile local X: north arm
    W = (math.cos(yaw + math.pi / 2), math.sin(yaw + math.pi / 2))
    if W[0] > 0:
        W = (-W[0], -W[1])                             # the west arm
    box, top012 = F.footprint(corner)
    zj = top012 + 1.0
    X = (C[0] + U[0] * T_CROSS, C[1] + U[1] * T_CROSS)
    # north arm leaves the box's north edge
    tn = 750.0 / (U[0] * N[0] + U[1] * N[1])
    PL = (C[0] + U[0] * (tn - 30), C[1] + U[1] * (tn - 30))
    # car road leaves the west edge, heading for the first mitred vertex of the old plan
    poly = json.load(open(PLAN))["poly"]
    V3 = poly[1]
    dx, dy = V3[0] - C[0], V3[1] - C[1]
    L = math.hypot(dx, dy)
    D = (dx / L, dy / L)
    tw = 750.0 / (D[0] * W[0] + D[1] * W[1])
    PW = (C[0] + D[0] * (tw - 30), C[1] + D[1] * (tw - 30))
    # junction patch: the box plus both skewed mouths
    mouth = []
    for P0, d in ((PL, U), (PW, D)):
        nx, ny = -d[1], d[0]
        for k in (750.0, -750.0):
            mouth.append((P0[0] + d[0] * 60 + nx * k, P0[1] + d[1] * 60 + ny * k))
    made = []
    J.patch_mesh("Junction_012", F.hull(box + mouth), zj, J.ASPHALT, made)
    # link north, across the walk, to the corner with Town_Street_029 carried east
    s29 = acts["Town_Street_029"]
    o, e = s29.get_actor_bounds(False)
    top29 = o.z + e.z
    pn = [PL, (X[0] + U[0] * 750, X[1] + U[1] * 750)]
    dense, zs = _profile(pn, zj - 0.5, top29 + 1.0, floor=24.0)
    R.strip("P18_North", dense, zs, made=made)
    p29 = s29.get_actor_location()
    b0 = (p29.x + ST_DIR[0] * 730, p29.y + ST_DIR[1] * 730)
    pe = [b0, (X[0] + ST_DIR[0] * 750, X[1] + ST_DIR[1] * 750)]
    dense, zs = _profile(pe, top29 + 0.5, top29 + 0.5)
    R.strip("S029_East", dense, zs, made=made)
    # car road west, then along the walk to the dirt shoulder
    pc = [PW] + poly[1:]
    E = poly[-1]
    zE = _gmax(E[0], E[1], 1.0, 0.0, 750.0) + 14.0
    dense, zs = _profile(pc, zj - 0.5, zE)
    R.strip("CarRoad_2_6", dense, zs, made=made)
    print("junction z", round(zj), "X", [round(v) for v in X], "PW", [round(v) for v in PW])
