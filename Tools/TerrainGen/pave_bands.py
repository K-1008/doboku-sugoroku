"""Street-aligned paving for the town blocks (replaces pave_blocks.py, 2026-09-23).

pave_blocks.py laid 1500 squares on a WORLD-aligned grid and picked kerb/corner/T pieces by neighbour
count. The streets here run at -74 / -127 deg, so every block edge stair-stepped and kerb pieces landed
in random spots: the user read it as scattered junk.

This lays the pavement FROM THE SIDEWALKS instead. Every sidewalk piece (300 x 1500 along its street)
gets pavement behind it, on the side away from the street, in ROWS rows of ROW_D depth, aligned with that
sidewalk. The streets are mostly parallel, 7500 apart, so two rows of 1365 (= half of the 5460 between
facing sidewalks) meet in the middle and a whole block reads as one paved surface with straight edges.
Only the plain pavement piece (Tiles_09) is used - no kerbs inside blocks.

A piece is kept only when it
  - touches no road / sidewalk / route / board cell / plaza / parking / lot path / earlier piece,
  - is within SEED_R of a house, building or lot (town, not open field or forest),
  - is dry and flat enough (corner spread <= MAX_SLOPE).
A piece that collides is retried at 3/4, 1/2 and 1/4 length (both ends), so cross streets leave a clean
straight cut instead of a whole missing square.

    import importlib, sys; sys.path.append(r"<project>/Tools/TerrainGen")
    import pave_bands as P; importlib.reload(P)
    P.clear_old()                 # removes pave_blocks.py output (Pave_*)
    plan = P.plan()               # -> list of pieces (also written to pave_bands_plan.json)
    P.spawn(plan, 0, 120)         # in batches of ~120 (30 s MCP timeout)
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
TILE = "/Game/Cartoon_City_Free/Meshes/Sidewalks/SM_Set_B_Tiles_09.SM_Set_B_Tiles_09"
MAT_BY_NAME = {"M_Tile_1": "/Game/Doboroku/Map/Materials/CC/MI_Tile_Block.MI_Tile_Block"}
LABEL = "Band_"
FOLDER = "Town/Pave"

SIDEWALK_PREFIX = ("Town_Sidewalk", "RM_Walk", "Fix_WalkGap")
STREET_PREFIX = ("Town_Street", "RM_Street", "Fix_StreetGap", "Paved_Connector_A", "Paved_Route")
OBSTACLE_PREFIX = ("Town_Street", "Town_Sidewalk", "Town_Road", "Town_DirtRoad", "Town_DirtConnector",
                   "Town_DirtShoulder", "RM_Walk", "RM_Street", "Route_", "River_Walk", "Fix_StreetGap",
                   "Fix_WalkGap", "Paved_", "Center_Plaza", "Center_Parking", "Lot_Access", "Lot_Parking",
                   "Lot_Path", "Lot_Concrete", "Facility_", "Site_Road")   # water: by ground height
SEED_PREFIX = ("Town_House", "Town_Bld", "RM_House", "RM_Bld", "HouseLot", "Lot_Base_Bld")
PARK_PREFIX = "Park_"

ROWS = 2
ROW_D = 1365.0
SEED_R = 3500.0
PARK_CLEAR = 2100.0
CELL_CLEAR = 1400.0
MIN_GROUND = -60.0
MAX_SLOPE = 220.0
Z_LIFT = 2.0
EPS = 30.0               # allowed overlap with obstacles (edge contact)


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else None


class Box:
    """oriented rectangle: centre, unit axes (ax = along local X), half sizes"""
    __slots__ = ("cx", "cy", "ux", "uy", "hx", "hy", "r")

    def __init__(s, cx, cy, yaw_deg, hx, hy):
        r = math.radians(yaw_deg)
        s.cx, s.cy = cx, cy
        s.ux, s.uy = math.cos(r), math.sin(r)
        s.hx, s.hy = hx, hy
        s.r = math.hypot(hx, hy)

    def corners(s):
        vx, vy = -s.uy, s.ux
        return [(s.cx + s.ux * a * s.hx + vx * b * s.hy, s.cy + s.uy * a * s.hx + vy * b * s.hy)
                for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def _overlap(a, b, eps=EPS):
    """separating-axis test for two oriented boxes; touching (within eps) does not count"""
    if math.hypot(a.cx - b.cx, a.cy - b.cy) > a.r + b.r:
        return False
    dx, dy = b.cx - a.cx, b.cy - a.cy
    for (ax, ay) in ((a.ux, a.uy), (-a.uy, a.ux), (b.ux, b.uy), (-b.uy, b.ux)):
        pa = a.hx * abs(ax * a.ux + ay * a.uy) + a.hy * abs(ax * -a.uy + ay * a.ux)
        pb = b.hx * abs(ax * b.ux + ay * b.uy) + b.hy * abs(ax * -b.uy + ay * b.ux)
        if abs(dx * ax + dy * ay) >= pa + pb - eps:
            return False
    return True


def _box_of(a):
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    if not comp or not comp.static_mesh:
        return None
    b = comp.static_mesh.get_bounds()
    s = a.get_actor_scale3d()
    l = a.get_actor_location()
    yaw = a.get_actor_rotation().yaw
    r = math.radians(yaw)
    ox, oy = b.origin.x * s.x, b.origin.y * s.y
    return Box(l.x + ox * math.cos(r) - oy * math.sin(r), l.y + ox * math.sin(r) + oy * math.cos(r),
               yaw, abs(b.box_extent.x * s.x), abs(b.box_extent.y * s.y))


class Grid:
    def __init__(s, cell=4000.0):
        s.c, s.d = cell, {}

    def add(s, b):
        for k in s._keys(b):
            s.d.setdefault(k, []).append(b)

    def _keys(s, b):
        i0, i1 = int(math.floor((b.cx - b.r) / s.c)), int(math.floor((b.cx + b.r) / s.c))
        j0, j1 = int(math.floor((b.cy - b.r) / s.c)), int(math.floor((b.cy + b.r) / s.c))
        return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]

    def hits(s, b, eps=EPS):
        seen = set()
        for k in s._keys(b):
            for o in s.d.get(k, ()):
                if id(o) in seen:
                    continue
                seen.add(id(o))
                if _overlap(b, o, eps):
                    return True
        return False


def plan(write=True):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = eas.get_all_level_actors()
    obst, streets, walks, seeds, parks, cells = Grid(), Grid(3000.0), [], [], [], []
    for a in acts:
        lb = a.get_actor_label()
        if lb.startswith(("Pave_", LABEL)):
            continue
        if a.get_class().get_name() == "BP_BoardCell_C":
            l = a.get_actor_location(); cells.append((l.x, l.y)); continue
        if lb.startswith(PARK_PREFIX):
            l = a.get_actor_location(); parks.append((l.x, l.y))
        if lb.startswith(SEED_PREFIX):
            l = a.get_actor_location(); seeds.append((l.x, l.y))
        if not lb.startswith(OBSTACLE_PREFIX + SIDEWALK_PREFIX + STREET_PREFIX):
            continue
        b = _box_of(a)
        if not b:
            continue
        if lb.startswith(OBSTACLE_PREFIX):
            obst.add(b)
        if lb.startswith(STREET_PREFIX):
            streets.add(b)
        if lb.startswith(SIDEWALK_PREFIX) and b.hx < b.hy:        # a strip along local Y
            walks.append((lb, b))
    seed_grid = {}
    for (x, y) in seeds:
        seed_grid.setdefault((int(x // SEED_R), int(y // SEED_R)), []).append((x, y))

    def near_seed(x, y):
        i, j = int(x // SEED_R), int(y // SEED_R)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for (sx, sy) in seed_grid.get((i + di, j + dj), ()):
                    if (sx - x) ** 2 + (sy - y) ** 2 <= SEED_R ** 2:
                        return True
        return False

    pieces = []
    placed = Grid()
    walks.sort(key=lambda t: t[0])
    for lb, w in walks:
        nx_, ny_ = w.ux, w.uy                     # the strip's short axis = across the street
        L = w.hy                                   # half length along the street
        tx, ty = -w.uy, w.ux                       # along the street
        # which side is the street on? probe 870 each way
        side = None
        for sgn in (1.0, -1.0):
            p = Box(w.cx + nx_ * sgn * 870.0, w.cy + ny_ * sgn * 870.0, 0.0, 60.0, 60.0)
            if streets.hits(p, eps=0.0):
                side = -sgn                        # pave on the other side
                break
        if side is None:
            continue
        yaw = math.degrees(math.atan2(w.uy, w.ux))
        for row in range(ROWS):
            off = w.hx + ROW_D * (row + 0.5)
            for frac, shift in ((1.0, 0.0), (0.75, 0.125), (0.75, -0.125), (0.5, 0.25), (0.5, -0.25),
                                (0.25, 0.375), (0.25, -0.375)):
                hl = L * frac
                cx = w.cx + nx_ * side * off + tx * shift * 2 * L
                cy = w.cy + ny_ * side * off + ty * shift * 2 * L
                b = Box(cx, cy, yaw, ROW_D * 0.5, hl)
                if not near_seed(cx, cy):
                    break
                if any((cx - px) ** 2 + (cy - py) ** 2 < PARK_CLEAR ** 2 for px, py in parks):
                    break
                if any((cx - px) ** 2 + (cy - py) ** 2 < (CELL_CLEAR + b.r) ** 2 for px, py in cells):
                    continue
                if obst.hits(b) or placed.hits(b):
                    continue
                zs = [_ground(*c) for c in b.corners()] + [_ground(cx, cy)]
                if any(z is None for z in zs) or min(zs) < MIN_GROUND or max(zs) - min(zs) > MAX_SLOPE:
                    continue
                placed.add(b)
                pieces.append(dict(x=cx, y=cy, z=max(zs) + Z_LIFT, yaw=yaw, sx=ROW_D / 1500.0, sy=hl / 750.0, walk=lb))
                break
    if write:
        json.dump(pieces, open(os.path.join(HERE, "pave_bands_plan.json"), "w"))
    return pieces


def clear_old():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Pave_")]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def spawn(pieces=None, start=0, count=10 ** 9):
    if pieces is None:
        pieces = json.load(open(os.path.join(HERE, "pave_bands_plan.json")))
    al = unreal.EditorAssetLibrary
    mesh = al.load_asset(TILE)
    mats = {k: al.load_asset(v) for k, v in MAT_BY_NAME.items()}
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    made = []
    for n, p in enumerate(pieces[start:start + count]):
        a = eas.spawn_actor_from_object(mesh, unreal.Vector(p["x"], p["y"], p["z"]),
                                        unreal.Rotator(pitch=0.0, yaw=p["yaw"], roll=0.0))
        a.set_actor_scale3d(unreal.Vector(p["sx"], p["sy"], 1.0))
        a.set_actor_label("%s%04d" % (LABEL, start + n))
        a.set_folder_path(FOLDER)
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        for slot in range(comp.get_num_materials()):
            src = mesh.get_material(slot)
            repl = mats.get(src.get_name()) if src else None
            if repl:
                comp.set_material(slot, repl)
        made.append(a)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(made)
