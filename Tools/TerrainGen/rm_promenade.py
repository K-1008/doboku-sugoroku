"""Right map riverside promenade (2026-09-24): a paved walk along the west bank of Water_River_Branch, with lamps,
benches and a row of trees, like the left map's River_Walk along the main river.

The walk follows the branch spline at bank rim + OFFSET on the west side; pieces are skipped where they would hit
a street / building / lot / the water gate, or where the ground is under water or steep.

    import rm_promenade as P; P.build()
"""
import math
import sys

import unreal

sys.path.insert(0, r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen")
import pave_bands as PB  # noqa: E402

KEY0, KEY1 = 0.4, 3.3           # spline keys covered (north end .. south of S2)
OFFSET = 1500.0                 # walk centre outside the bank rim
WALK_W = 800.0
SEG = 1500.0
OBST = ("RM_Street", "RM_Walk", "Town_Road", "Town_Street", "Town_Sidewalk", "Town_House", "Town_Mid", "Town_Bld",
        "WaterGate_", "Facility_", "Route_")   # lots are NOT obstacles: a HouseLot's first mesh component has the bounds of all its ISMs


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else -999.0


REJ = []


def build():
    REJ.clear()
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    for lb, a in list(A.items()):
        if lb.startswith("RM_River"):
            eas.destroy_actor(a)
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    r = A["Water_River_Branch"]
    sp = r.get_component_by_class(unreal.SplineComponent)
    wb = r.get_component_by_class(unreal.WaterBodyComponent)
    ws = unreal.SplineCoordinateSpace.WORLD
    obst = PB.Grid(3000.0)
    for a in A.values():
        if a.get_actor_label().startswith(OBST):
            b = PB._box_of(a)
            if b and b.r < 20000:
                obst.add(b)
    walk_src = A["River_Walk_01"]
    lamp_src = A["River_Lamp_0"] if "River_Lamp_0" in A else A["Town_StreetLight_02"]
    bench_src = A["River_Bench_0"]
    tree_src = A["River_Tree_0"]

    def clone(src, loc, yaw, scale, label):
        c = src.static_mesh_component
        a = eas.spawn_actor_from_object(c.static_mesh, loc, unreal.Rotator(pitch=0, yaw=yaw, roll=0))
        a.set_actor_scale3d(scale)
        a.set_actor_label(label)
        a.set_folder_path("Town/RightMap/River")
        a.set_editor_property("is_spatially_loaded", False)
        for k in range(c.get_num_materials()):
            a.static_mesh_component.set_material(k, c.get_material(k))
        return a

    # path length along the spline: sample densely
    pts = []
    k = KEY0
    while k <= KEY1:
        p = sp.get_location_at_spline_input_key(k, ws)
        d = sp.get_direction_at_spline_input_key(k, ws)
        dl = math.hypot(d.x, d.y) or 1.0
        d = (d.x / dl, d.y / dl)
        across = (-d[1], d[0])
        if across[0] > 0:
            across = (-across[0], -across[1])          # west side
        k0 = int(math.floor(k))
        w = wb.get_river_width_at_spline_input_key(k0) + (wb.get_river_width_at_spline_input_key(k0 + 1) - wb.get_river_width_at_spline_input_key(k0)) * (k - k0)
        rim = 2.2 * w / 5.4
        q = (p.x + across[0] * (rim + OFFSET), p.y + across[1] * (rim + OFFSET))
        pts.append((q, d))
        k += 0.01
    # resample to SEG spacing
    path = [pts[0]]
    acc = 0.0
    for (a, _), (b, db) in zip(pts, pts[1:]):
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc >= SEG:
            path.append((b, db))
            acc = 0.0
    made = []
    n = 0
    for i, ((a, _), (b, _)) in enumerate(zip(path, path[1:])):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90.0
        box = PB.Box(c[0], c[1], yaw, WALK_W / 2, L / 2 + 40)
        zs = [_ground(*q) for q in box.corners()]
        if obst.hits(box, eps=30.0) or min(zs) < -40 or max(zs) - min(zs) > 450:
            REJ.append((i, [round(v) for v in c], obst.hits(box, eps=30.0), [round(z) for z in zs]))
            continue
        z = max(zs) + 8
        made.append(clone(walk_src, unreal.Vector(c[0], c[1], z), yaw, unreal.Vector(WALK_W / 1500.0, (L + 60) / 1500.0, 1.0), "RM_River_Walk_%02d" % i))
        # furniture on the land side (away from the water)
        side = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))     # local X = across
        if side[0] > 0:
            side = (-side[0], -side[1])
        edge = (c[0] + side[0] * (WALK_W / 2 + 250), c[1] + side[1] * (WALK_W / 2 + 250))
        if i % 3 == 0:
            made.append(clone(lamp_src, unreal.Vector(edge[0], edge[1], _ground(*edge)), yaw, lamp_src.get_actor_scale3d(), "RM_River_Lamp_%02d" % i))
        elif i % 3 == 1:
            made.append(clone(bench_src, unreal.Vector(edge[0], edge[1], z), yaw + 90, bench_src.get_actor_scale3d(), "RM_River_Bench_%02d" % i))
        tpos = (c[0] + side[0] * (WALK_W / 2 + 950), c[1] + side[1] * (WALK_W / 2 + 950))
        tb = PB.Box(tpos[0], tpos[1], 0, 350, 350)
        if not obst.hits(tb, eps=0.0) and _ground(*tpos) > -20:
            made.append(clone(tree_src, unreal.Vector(tpos[0], tpos[1], _ground(*tpos)), (i * 53) % 360, tree_src.get_actor_scale3d() * (0.85 + 0.1 * (i % 3)), "RM_River_Tree_%02d" % i))
        n += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return n, len(made)
