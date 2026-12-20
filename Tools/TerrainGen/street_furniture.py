"""Street furniture from the 2026-09-24 Tripo models: stop signs, guardrails, a convenience store and a bakery.

Models (baked by bake_models.py; like every Tripo model the signs/shops face local +Y, the guardrail runs along local Y):
  SM_DT3D_StopSign (1300 tall), SM_DT3D_Guardrail (1500 long, 347 tall),
  SM_DT3D_ConvenienceStore (4200 x 2810), SM_DT3D_Bakery (3000 x 2060, plain white back -> front must face south)

  * Stop signs: the 7 US octagon signs (Prop_Sign_*) are swapped for the Japanese sign in place, and a sign is
    added on the left roadside of every side street that ends in a T-junction (Japan drives on the left).
  * Guardrails: along road / street edges where the ground beyond drops toward water or a slope.
  * Shops: the free, flat, paved spot facing a street that scores best (see _shop_candidates).

Everything spawned is SF_* in folder Town/StreetFurniture.  Rebuild: clear() then build().

    import street_furniture as F; F.plan()        # check only, prints a summary
    F.clear(); F.build()
"""
import math
import sys

import unreal

sys.path.insert(0, r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen")
import pave_bands as PB  # noqa: E402

M = "/Game/Doboroku/Map/Models/%s/SM_DT3D_%s"
STREET_PREFIX = ("Town_Street", "RM_Street", "Fix_StreetGap")
ROAD_PREFIX = ("Town_Road", "Town_TunnelRoad")
TILE = 1500.0
LOT = "/Game/Doboroku/Map/Materials/Lot/"
GROUND_COVER = ("Landscape", "Fill_", "Band_", "Seam", "Patch_", "Mark_", "Paved_", "Town_Road", "Town_Street",
                "RM_Street", "Fix_", "Town_Sidewalk", "RM_Walk", "Route_Walk", "River_Walk", "RM_River_Walk",
                "Town_TunnelRoad", "Center_Plaza", "Center_Parking", "RM_Path", "Lot_", "Town_Dirt")
SKIP = ("Water", "Flood", "Sewer_Pool", "Landslide", "Rain", "Dev_", "Disaster", "BuiltSwitch", "Town_Ambient",
        "SF_", "Bubble", "WorldPartition", "Levee", "Sky", "Directional", "Exponential", "PPV", "Post",
        "Player", "Title", "BP_Dice", "Tunnel_L_Dark")


def _g(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else -9999.0


def _mesh(lid):
    return unreal.EditorAssetLibrary.load_asset(M % (lid, lid))


def _scene():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    obst, streets, roads, cells, us_signs, route_walk = PB.Grid(4000.0), [], [], [], [], []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        cls = a.get_class().get_name()
        if cls == "BP_BoardCell_C":
            l = a.get_actor_location()
            cells.append((l.x, l.y, a.get_editor_property("CellIndex") if hasattr(a, "get_editor_property") else 0))
            obst.add(PB.Box(l.x, l.y, 0, 1500, 1500))
            continue
        if lb.startswith(SKIP) or a.is_hidden_ed():
            continue
        if lb.startswith("Prop_Sign"):
            us_signs.append(a)
            continue
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        mname = c.static_mesh.get_name() if c and c.static_mesh else ""
        if lb.startswith(STREET_PREFIX) and mname == "SM_Set_B_Tiles_01":
            l = a.get_actor_location()
            s = a.get_actor_scale3d()
            streets.append((l.x, l.y, l.z + 10, a.get_actor_rotation().yaw, TILE * s.x, TILE * s.y, lb))
            continue
        if lb.startswith(ROAD_PREFIX) and mname == "SM_road_009":
            b = PB._box_of(a)
            l = a.get_actor_location()
            if b:
                roads.append((b, l.z + 10, lb))    # local X = across, Y = along
            continue
        if lb.startswith("Route_Walk"):                     # the pieces' walkway (ordinary sidewalks may run
                                                            # over a shop forecourt: the tile draws on top)
            b = PB._box_of(a)
            if b:
                route_walk.append(b)
        if lb.startswith(GROUND_COVER):
            continue
        if cls == "DoborokuHouseLot":
            for ism in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                if not ism.static_mesh:
                    continue
                for i in range(ism.get_instance_count()):
                    t = ism.get_instance_transform(i, True)
                    e = ism.static_mesh.get_bounds().box_extent
                    s = t.scale3d
                    obst.add(PB.Box(t.translation.x, t.translation.y, t.rotation.rotator().yaw,
                                    abs(e.x * s.x), abs(e.y * s.y)))
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if len(comps) == 1 and comps[0].static_mesh:
            b = PB._box_of(a)
            if b and b.hx < 20000 and b.hy < 20000:
                obst.add(b)
            continue
        o, ex = a.get_actor_bounds(False)
        if 20 < ex.x < 15000 and 20 < ex.y < 15000:
            obst.add(PB.Box(o.x, o.y, 0, ex.x, ex.y))
    cells.sort(key=lambda c: c[2])
    return obst, streets, roads, cells, us_signs, route_walk


def _street_axes(streets):
    """for every street tile: list of unit directions (angle deg) toward neighbouring tiles"""
    out = []
    for i, (x, y, z, yaw, lx, ly, lb) in enumerate(streets):
        dirs = []
        for j, (x2, y2, *_r) in enumerate(streets):
            if j == i:
                continue
            d = math.hypot(x2 - x, y2 - y)
            if TILE * 0.8 < d < TILE * 1.2:
                ang = math.degrees(math.atan2(y2 - y, x2 - x))
                if all(abs((ang - p + 180) % 360 - 180) > 40 for p in dirs):
                    dirs.append(ang)
        out.append(dirs)
    return out


def _dist_route(x, y, cells):
    best = 1e18
    for (ax, ay, _), (bx, by, _) in zip(cells, cells[1:]):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1.0
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# ---------------------------------------------------------------- stop signs
# where the 7 US octagon STOP signs (Prop_Sign_*, beside the construction sites) stood before 2026-09-24
US_SIGN_SPOTS = [("Prop_Sign_26", -36870, -15965), ("Prop_Sign_06", 16122, -5404), ("Prop_Sign_22", -43657, 297),
                 ("Prop_Sign_18", -36216, 15251), ("Prop_Sign_10", -12010, 8955), ("Prop_Sign_14", -15094, 25999),
                 ("Prop_Sign_02", 38085, 3568)]


def _plan_signs(streets, axes, roads, cells, us_signs):
    out = []
    # 2026-09-25: the signs that replaced the US ones stood on the piece route (0.7-2.4 m from it) and were
    # removed at the user's request, so the old US spots get no sign any more (build() still removes Prop_Sign_*).
    for (x, y, z, yaw, lx, ly, lb), dirs in zip(streets, axes):
        if len(dirs) < 3:
            continue
        # a T junction (3 directions): the stem is the direction with no opposite partner
        for d in dirs:
            if any(abs((d - e + 180) % 360 - 180) > 150 for e in dirs if e != d):
                continue
            ux, uy = math.cos(math.radians(d)), math.sin(math.radians(d))
            # a car on the stem tile drives in direction (-ux,-uy) toward the junction; its left is (-uy, ux)
            tx, ty = -ux, -uy
            lx_, ly_ = ty, -tx
            px = x + ux * TILE * 0.62 + lx_ * (TILE / 2 + 220)
            py = y + uy * TILE * 0.62 + ly_ * (TILE / 2 + 220)
            if min(math.hypot(px - c[0], py - c[1]) for c in cells) < 1800:
                continue
            # face the approaching car: the front (local +Y = (-sin, cos)) = (-tx, -ty)
            face = math.degrees(math.atan2(tx, -ty))
            out.append(("junction:" + lb, px, py, max(_g(px, py), z - 10), face))
    return out


# ---------------------------------------------------------------- guardrails
def _edges(streets, axes, roads):
    """(label, cx, cy, along_deg, half_len, half_width, ztop) for every straight run piece"""
    out = []
    for (x, y, z, yaw, lx, ly, lb), dirs in zip(streets, axes):
        if len(dirs) > 2:
            continue
        if dirs:
            along = dirs[0]
        else:
            continue
        out.append((lb, x, y, along, TILE / 2, TILE / 2, z))
    for b, z, lb in roads:
        along = math.degrees(math.atan2(b.ux, -b.uy))       # local Y axis of the box = (-uy, ux)
        out.append((lb, b.cx, b.cy, along, b.hy, b.hx, z))
    return out


def _plan_rails(streets, axes, roads, cells, obst):
    rails = []
    for lb, cx, cy, along, hl, hw, z in _edges(streets, axes, roads):
        ax, ay = math.cos(math.radians(along)), math.sin(math.radians(along))
        for side in (1, -1):
            nx, ny = -ay * side, ax * side
            drops = []
            for t in (-0.6, 0.0, 0.6):
                px, py = cx + ax * hl * t, cy + ay * hl * t
                g1 = _g(px + nx * (hw + 500), py + ny * (hw + 500))
                g2 = _g(px + nx * (hw + 1200), py + ny * (hw + 1200))
                drops.append(z - min(g1, g2) > 320 or min(g1, g2) < -60)
            if sum(drops) < 2:
                continue
            n = max(1, int(round(hl * 2 / TILE)))
            seg = hl * 2 / n
            for k in range(n):
                t = -hl + seg * (k + 0.5)
                px = cx + ax * t + nx * (hw - 60)
                py = cy + ay * t + ny * (hw - 60)
                if min(math.hypot(px - c[0], py - c[1]) for c in cells) < 2200:
                    continue
                if obst.hits(PB.Box(px, py, along - 90, 160, seg / 2), eps=0.0):     # benches, lamps, trees...
                    continue
                rails.append((lb, px, py, z, along - 90, seg / TILE))
    # drop duplicates (two tiles sharing an edge region)
    keep = []
    for r in rails:
        if all(math.hypot(r[1] - q[1], r[2] - q[2]) > 500 for q in keep):
            keep.append(r)
    return keep


# ---------------------------------------------------------------- shops
SHOPS = {  # half width (along the street), half depth, gap range street-edge -> front, apron side extension
    "Bakery": dict(hx=1500, hy=1030, gaps=(600, 2800), ext=300, south=True, lot=False),
    "ConvenienceStore": dict(hx=2100, hy=1405, gaps=(500, 3700), ext=150, south=False, lot=False),
}


def _shop_candidates(streets, axes, roads, cells, obst, lid, paved=None):
    """obst blocks the whole apron; paved (roads, streets, the pieces' walkway) only blocks the shop body"""
    cfg = SHOPS[lid]
    hx, hy, ext = cfg["hx"], cfg["hy"], cfg["ext"]
    cands = []
    pieces = [(lb, x, y, dirs[0] if len(dirs) <= 2 and dirs else None, TILE / 2, z)
              for (x, y, z, yaw, lx, ly, lb), dirs in zip(streets, axes)]
    for b, z, lb in roads:
        pieces.append((lb, b.cx, b.cy, math.degrees(math.atan2(b.ux, -b.uy)), b.hx, z))
    for lb, x, y, along, hw, z in pieces:
        if along is None:
            continue
        ax, ay = math.cos(math.radians(along)), math.sin(math.radians(along))
        for side in (1, -1):
            nx, ny = -ay * side, ax * side          # from the street toward the shop; the front faces -n
            if cfg["south"] and -ny > -0.35:        # plain white back -> the front must face south (the camera)
                continue
            for d in range(cfg["gaps"][0], cfg["gaps"][1], 300):
                off = hw + d + hy
                sx, sy = x + nx * off, y + ny * off
                yaw = math.degrees(math.atan2(nx, -ny))      # the model's front is local +Y -> toward the street
                # apron: from just past the street edge to behind the shop
                a0, a1 = hw + 150, hw + d + 2 * hy + 250
                am = (a0 + a1) / 2
                apron = PB.Box(x + nx * am, y + ny * am, yaw, hx + ext, (a1 - a0) / 2)
                if obst.hits(apron, eps=0.0) or (paved and paved.hits(PB.Box(sx, sy, yaw, hx + 150, hy + 150), eps=0.0)):
                    continue
                gs = [_g(px, py) for px, py in apron.corners()] + [_g(sx, sy)]
                if min(gs) < -40 or max(gs) - min(gs) > 180:
                    break
                if _dist_route(sx, sy, cells) < 3500:
                    break
                score = d + (0 if -ny < -0.7 else 800)   # front facing south is preferred
                cands.append((score, lb, sx, sy, max(gs) + 3, yaw, d, (x + nx * am, y + ny * am, hx + ext, (a1 - a0) / 2)))
                break
    cands.sort(key=lambda c: c[0])
    return cands


def _pick(cands, key):
    """key: an index into the candidates, or the label of the road piece the shop should face"""
    if isinstance(key, str):
        for c in cands:
            if c[1] == key:
                return c
        raise ValueError("no shop candidate on " + key)
    return cands[min(key or 0, len(cands) - 1)]


# chosen 2026-09-24 after looking at the candidates: the bakery (white back) by the tunnel road, facing south-east;
# the convenience store inside the route's U-turn loop, facing the road (no room for a car park there)
DEFAULT_PICK = {"Bakery": "Town_TunnelRoad_03", "ConvenienceStore": "Town_Road_144"}


def plan(verbose=True, shop_pick=None):
    obst, streets, roads, cells, us, walk = _scene()
    axes = _street_axes(streets)
    signs = [sg for sg in _plan_signs(streets, axes, roads, cells, us)
             if sg[0].startswith("swap:") or not obst.hits(PB.Box(sg[1], sg[2], sg[4], 260, 90), eps=10.0)]
    rails = _plan_rails(streets, axes, roads, cells, obst)
    shops = {}
    pick = shop_pick or DEFAULT_PICK
    # shops (and their aprons) must not sit on any road, street or walkway either
    paved = PB.Grid(4000.0)
    for (x, y, z, yaw, lx, ly, lb) in streets:
        paved.add(PB.Box(x, y, yaw, lx / 2, ly / 2))
    for b, z, lb in roads:
        paved.add(b)
    for b in walk:
        paved.add(b)
    for lid in SHOPS:                     # in order: each chosen shop apron blocks the next shop
        shops[lid] = _shop_candidates(streets, axes, roads, cells, obst, lid, paved)
        if shops[lid]:
            c = _pick(shops[lid], pick.get(lid, 0))
            acx, acy, ahx, ahy = c[7]
            obst.add(PB.Box(acx, acy, c[5], ahx + 50, ahy + 50))
    if verbose:
        print("streets", len(streets), "roads", len(roads), "cells", len(cells))
        print("signs", len(signs), [s[0] for s in signs])
        print("rails", len(rails), sorted({r[0] for r in rails}))
        for k, v in shops.items():
            print(k, len(v), [(round(c[0]), c[1], round(c[2]), round(c[3]), round(c[5])) for c in v[:8]])
    return signs, rails, shops


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("SF_"):
            eas.destroy_actor(a)
            n += 1
    return n


def _spawn(eas, mesh, x, y, z, yaw, label, scale=(1, 1, 1), made=None):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path("Town/StreetFurniture")
    a.set_editor_property("is_spatially_loaded", False)
    made.append(a)
    return a


def build(shop_pick=None, remove_us_signs=True):
    """shop_pick = {"ConvenienceStore": index, "Bakery": index} into the plan() candidate lists"""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    signs, rails, shops = plan(verbose=False, shop_pick=shop_pick)
    made = []
    sm_sign, sm_rail = _mesh("StopSign"), _mesh("Guardrail")
    for i, (kind, x, y, z, face) in enumerate(signs):
        _spawn(eas, sm_sign, x, y, z, face, "SF_StopSign_%02d" % i, made=made)
    for i, (lb, x, y, z, yaw, sy) in enumerate(rails):
        _spawn(eas, sm_rail, x, y, z, yaw, "SF_Guardrail_%03d" % i, (1, sy, 1), made)
    pick = shop_pick or DEFAULT_PICK
    placed = {}
    al = unreal.EditorAssetLibrary
    plane = al.load_asset("/Engine/BasicShapes/Plane")
    asphalt = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Center_Parking"]
    asphalt = asphalt[0].static_mesh_component.get_material(0) if asphalt else al.load_asset(LOT + "MI_Lot_Concrete")
    paving = al.load_asset(LOT + "MI_Lot_Paving")
    paint = al.load_asset("/Game/Doboroku/Map/Materials/M_RoadMarking")
    for lid, cands in shops.items():
        if not cands:
            continue
        c = _pick(cands, pick.get(lid, 0))
        score, lb, sx, sy, z, yaw, d, (acx, acy, ahx, ahy) = c
        cfg = SHOPS[lid]
        ap = _spawn(eas, plane, acx, acy, z, yaw, "SF_%s_Apron" % lid, (ahx / 50.0, ahy / 50.0, 1), made)
        ap.static_mesh_component.set_material(0, asphalt if cfg["lot"] else paving)
        ap.static_mesh_component.set_cast_shadow(False)
        _spawn(eas, _mesh(lid), sx, sy, z + 1, yaw, "SF_" + lid, made=made)
        if cfg["lot"]:
            # parking bays between the shop front and the street, lines running toward the shop
            ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))     # along the street
            fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))    # the shop front direction
            stall_w, stall_d = 820.0, 1450.0
            mid = cfg["hy"] + 120 + stall_d / 2          # from the shop centre toward the street
            k = int((2 * cfg["hx"]) // stall_w)
            for i in range(k + 1):
                u = -k * stall_w / 2 + i * stall_w
                la = _spawn(eas, plane, sx + ux * u + fx * mid, sy + uy * u + fy * mid, z + 2,
                            math.degrees(math.atan2(fy, fx)), "SF_%s_Bay_%02d" % (lid, i), (stall_d / 100.0, 0.45, 1), made)
                la.static_mesh_component.set_material(0, paint)
                la.static_mesh_component.set_cast_shadow(False)
                la.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        placed[lid] = (round(sx), round(sy), round(yaw), lb, d)
    gone = 0
    if remove_us_signs:
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith("Prop_Sign"):
                eas.destroy_actor(a)
                gone += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    if gone:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return {"signs": len(signs), "rails": len(rails), "shops": placed, "us_signs_removed": gone}
