"""SUPERSEDED 2026-09-23 by pave_bands.py (its Pave_* output was removed: world-aligned tiles stair-stepped
against the rotated streets). Kept for reference only.

Lay paved city blocks (Cartoon City sidewalk set) over the built-up areas.

The map reads as "mostly grass" because only the roads themselves are paved: everything between
them is landscape. This fills the gaps around roads and buildings with the 1500x1500 pavement set.

v3 (2026-09-23): the set is not a bag of interchangeable squares - each piece is one part of a city
block, so they are now chosen by where a cell sits in its block instead of at random:

    Tiles_09  pavement, no edge          -> inside of a block
    Tiles_04  one edge is kerb + road    -> a cell with exactly one open side
    Tiles_06  two edges meeting (corner) -> a cell whose two open sides are adjacent
    Tiles_05  three edges (a T)          -> a cell open on three sides

A piece's open side is its local -Y, so yaw follows the open direction: S 0, E 90, N 180, W 270
(for corners, E+S is yaw 0 and so on). One shade for everything: the earlier three-shade mix made
the surface look like a chequerboard.

    import importlib, sys
    sys.path.append(r"<project>/Tools/TerrainGen")
    import pave_blocks; importlib.reload(pave_blocks)
    pave_blocks.clear()
    pave_blocks.run(area="west", start=0, count=120)
"""

import math

import unreal

TILES = {
    "flat": "/Game/Cartoon_City_Free/Meshes/Sidewalks/SM_Set_B_Tiles_09.SM_Set_B_Tiles_09",
    "edge": "/Game/Cartoon_City_Free/Meshes/Sidewalks/SM_Set_B_Tiles_04.SM_Set_B_Tiles_04",
    "corner": "/Game/Cartoon_City_Free/Meshes/Sidewalks/SM_Set_B_Tiles_06.SM_Set_B_Tiles_06",
    "tee": "/Game/Cartoon_City_Free/Meshes/Sidewalks/SM_Set_B_Tiles_05.SM_Set_B_Tiles_05",
}
# The block pieces carry four slots (kerb / asphalt / pavement / grass); the plain one carries the
# pavement only. Darkened copies, or this level's exposure blows them out to white.
MAT_BY_NAME = {
    "M_Color": "/Game/Doboroku/Map/Materials/CC/M_Color_Dark.M_Color_Dark",
    "M_Asphalt_Dark_Gray": "/Game/Doboroku/Map/Materials/CC/M_Asphalt_Dark_Gray_Dark.M_Asphalt_Dark_Gray_Dark",
    "M_Tile_1": "/Game/Doboroku/Map/Materials/CC/MI_Tile_Block.MI_Tile_Block",
    "M_Grass": "/Game/Doboroku/Map/Materials/CC/M_Grass_Dark.M_Grass_Dark",
}

STEP = 1500.0
RADIUS = 3000.0          # a cell is paved when a seed is this close
MIN_GROUND = -100.0      # below this is water or riverbed
MAX_SLOPE = 260.0        # corner-to-corner height spread a flat tile can still sit on
Z_LIFT = 2.0             # above the highest corner, well under the road tiles (+12)
ROAD_MARGIN = 20.0       # keep this clear of every road/pavement footprint
PARK_CLEAR = 2100.0      # keep the planted pocket parks free of tiles

SEED_PREFIXES = (
    "Town_House", "Town_Bld", "Town_Road", "Town_Street", "Town_Sidewalk", "Town_Park",
    "RM_Walk", "RM_Street", "RM_House", "RM_Bld",
    "HouseLot", "Lot_Base_Bld", "Lot_", "Center_",
)
ROAD_PREFIXES = (
    "Town_Road", "Town_Street", "Town_Sidewalk", "Town_DirtRoad",
    "RM_Walk", "RM_Street", "Route_Walk", "Route_Car", "Route_Dirt", "River_Walk",
    "Fix_StreetGap", "Fix_WalkGap", "Paved_", "Site_Road", "Dirt_Deco",
    "Center_Plaza", "Center_Parking", "Lot_Access", "Lot_Parking", "Lot_Path",
)

AREAS = {
    "west": (-40000, -6000, -16000, 16000),
    "east": (6000, 47000, -18000, 22000),
    "mid": (-6000, 6000, -18000, 22000),
}

# open-side directions, as (di, dj), and the yaw that turns a piece's local -Y onto them
DIRS = {"S": (0, -1), "E": (1, 0), "N": (0, 1), "W": (-1, 0)}
YAW = {"S": 0.0, "E": 90.0, "N": 180.0, "W": 270.0}
CORNER_YAW = {("E", "S"): 0.0, ("N", "E"): 90.0, ("N", "W"): 180.0, ("S", "W"): 270.0}
# a T is open on three sides; key it by the side that is CLOSED
TEE_YAW = {"N": 0.0, "W": 90.0, "S": 180.0, "E": 270.0}


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else None


def _footprint(a):
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    if not comp or not comp.static_mesh:
        return None
    e = comp.static_mesh.get_bounds().box_extent
    s = a.get_actor_scale3d()
    loc = a.get_actor_location()
    return (loc.x, loc.y, a.get_actor_rotation().yaw, abs(e.x * s.x), abs(e.y * s.y))


def _inside(px, py, fp, margin):
    ax, ay, yaw, hx, hy = fp
    c = math.cos(math.radians(yaw))
    s = math.sin(math.radians(yaw))
    dx, dy = px - ax, py - ay
    u = dx * c + dy * s
    v = -dx * s + dy * c
    return abs(u) <= hx + margin and abs(v) <= hy + margin


def cells(area):
    """Grid cells to pave, as (i, j, x, y, z). Deterministic across batches."""
    x0, x1, y0, y1 = AREAS[area]
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    seeds, roads, parks = [], [], []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        loc = a.get_actor_location()
        if not (x0 - RADIUS <= loc.x <= x1 + RADIUS and y0 - RADIUS <= loc.y <= y1 + RADIUS):
            continue
        if lb.startswith(SEED_PREFIXES):
            seeds.append((loc.x, loc.y))
        if lb.startswith(ROAD_PREFIXES):
            fp = _footprint(a)
            if fp:
                roads.append(fp)
        if lb.startswith("Park_"):
            parks.append((loc.x, loc.y))

    out = []
    r2 = RADIUS * RADIUS
    half = STEP * 0.5
    x = x0
    while x <= x1:
        y = y0
        while y <= y1:
            if any((x - sx) ** 2 + (y - sy) ** 2 <= r2 for sx, sy in seeds) \
               and not any((x - px) ** 2 + (y - py) ** 2 <= PARK_CLEAR ** 2 for px, py in parks) \
               and not any(_inside(x, y, fp, ROAD_MARGIN) for fp in roads):
                corners = [_ground(x + dx, y + dy) for dx in (-half, half) for dy in (-half, half)]
                if all(c is not None for c in corners):
                    lo, hi = min(corners), max(corners)
                    if lo > MIN_GROUND and (hi - lo) <= MAX_SLOPE:
                        out.append((int(round(x / STEP)), int(round(y / STEP)), x, y, hi + Z_LIFT))
            y += STEP
        x += STEP
    return out


def _piece(open_sides):
    """(kind, yaw) for a cell with these open sides."""
    o = set(open_sides)
    if not o:
        return ("flat", 0.0)
    if len(o) == 1:
        return ("edge", YAW[next(iter(o))])
    if len(o) == 2:
        for pair, yaw in CORNER_YAW.items():
            if o == set(pair):
                return ("corner", yaw)
        return ("flat", 0.0)          # two opposite sides: a strip, keep it plain
    if len(o) == 3:
        closed = ({"N", "E", "S", "W"} - o).pop()
        return ("tee", TEE_YAW[closed])
    return ("flat", 0.0)              # an isolated cell


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Pave_")]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def run(area="west", start=0, count=10 ** 9, folder="Town/Pave"):
    al = unreal.EditorAssetLibrary
    meshes = {k: al.load_asset(v) for k, v in TILES.items()}
    mats = {k: al.load_asset(v) for k, v in MAT_BY_NAME.items()}
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    all_cells = cells(area)
    grid = {(i, j) for i, j, _, _, _ in all_cells}
    todo = all_cells[start:start + count]
    made = []
    for n, (i, j, x, y, z) in enumerate(todo):
        open_sides = [d for d, (di, dj) in DIRS.items() if (i + di, j + dj) not in grid]
        kind, yaw = _piece(open_sides)
        a = eas.spawn_actor_from_object(meshes[kind], unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
        a.set_actor_label("Pave_%s_%04d" % (area[0].upper(), start + n))
        a.set_folder_path(folder)
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        sm = comp.static_mesh
        for slot in range(comp.get_num_materials()):
            src = sm.get_material(slot)
            repl = mats.get(src.get_name()) if src else None
            if repl:
                comp.set_material(slot, repl)
        made.append(a)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(made), len(all_cells)
