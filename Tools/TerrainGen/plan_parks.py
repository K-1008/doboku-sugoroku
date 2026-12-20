"""Turn a few paved cells back into small green pockets, so the towns are not wall-to-wall paving.

A park replaces a 2x2 block of tiles with lawn (the landscape shows through) plus trees and bushes.
It uses the SAME tree/bush assets and darkened materials the rest of the map already uses, so the
planting matches; the stylised-forest pack reads far brighter than this level's exposure allows.

Parks must clear the roads: the first attempt anchored on tiles that sat beside a carriageway and
dropped trees onto it.

    import importlib, sys
    sys.path.append(r"<project>/Tools/TerrainGen")
    import plan_parks; importlib.reload(plan_parks)
    plan_parks.clear()
    plan_parks.run()
"""

import math

import unreal

TREE = "/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_01.SM_Tree_01"
TREE_MATS = ["/Game/Doboroku/Map/Materials/MI_WW_Leaves.MI_WW_Leaves",
             "/Game/Doboroku/Map/Materials/MI_WW_Bark.MI_WW_Bark"]
BUSH_BIG = "/Game/BluBlu/FreeLowpolyPack/Models/SM_Bush_01.SM_Bush_01"
BUSH_BIG_MATS = ["/Game/Doboroku/Map/Materials/MI_WW_Leaves.MI_WW_Leaves"]
BUSH_SMALL = "/Game/Cartoon_City_Free/Meshes/Vegetation/SM_Bush_07.SM_Bush_07"
BUSH_SMALL_MATS = ["/Game/Doboroku/Map/Materials/CC/M_Color_Dark.M_Color_Dark"]
BENCH = "/Game/Meshes/SM_StreetBank.SM_StreetBank"

STEP = 1500.0
ROAD_CLEAR = 1250.0      # a park's centre must be this far from any road piece
BLD_CLEAR = 1900.0       # ... and this far from a building
ROAD_PREFIXES = (
    "Town_Road", "Town_Street", "Town_Sidewalk", "Town_DirtRoad",
    "RM_Walk", "RM_Street", "Route_Walk", "Route_Car", "Route_Dirt", "River_Walk",
    "Fix_StreetGap", "Fix_WalkGap", "Paved_", "Site_Road", "Dirt_Deco",
    "Center_Plaza", "Center_Parking", "Lot_Access", "Lot_Parking", "Lot_Path",
)
BLD_PREFIXES = ("Town_House", "Town_Bld", "RM_House", "RM_Bld", "Lot_Base_Bld", "HouseLot")
CELL_CLEAR = 2600.0      # never plant on a board cell


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Park_")]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def anchors(spacing=5):
    """Paved cells that can become a park: on the grid, away from roads, buildings and board cells."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    paves, roads, blds, cells = {}, [], [], []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        L = a.get_actor_location()
        if lb.startswith("Pave_"):
            paves[(int(round(L.x / STEP)), int(round(L.y / STEP)))] = a
        elif lb.startswith(ROAD_PREFIXES):
            roads.append((L.x, L.y))
        elif lb.startswith(BLD_PREFIXES):
            blds.append((L.x, L.y))
        elif a.get_class().get_name() == "BP_BoardCell_C":
            cells.append((L.x, L.y))

    out = []
    used = set()
    for (i, j), a in sorted(paves.items()):
        if i % spacing or j % spacing:
            continue
        if (i, j) in used:
            continue
        cx, cy = i * STEP, j * STEP
        if min((math.hypot(cx - rx, cy - ry) for rx, ry in roads), default=9e9) < ROAD_CLEAR:
            continue
        if min((math.hypot(cx - bx, cy - by) for bx, by in blds), default=9e9) < BLD_CLEAR:
            continue
        if min((math.hypot(cx - px, cy - py) for px, py in cells), default=9e9) < CELL_CLEAR:
            continue
        out.append((i, j, cx, cy))
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                used.add((i + di, j + dj))
    return out, paves


def run(spacing=5, limit=100):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    al = unreal.EditorAssetLibrary
    tree, bushb, bushs = al.load_asset(TREE), al.load_asset(BUSH_BIG), al.load_asset(BUSH_SMALL)
    bench = al.load_asset(BENCH)
    mats = {id(tree): [al.load_asset(m) for m in TREE_MATS],
            id(bushb): [al.load_asset(m) for m in BUSH_BIG_MATS],
            id(bushs): [al.load_asset(m) for m in BUSH_SMALL_MATS]}
    spots, paves = anchors(spacing)
    spots = spots[:limit]
    made, removed = [], 0

    def place(mesh, x, y, s, yaw, label, dz=0.0):
        act = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, _ground(x, y) + dz),
                                          unreal.Rotator(0, 0, yaw))
        act.set_actor_scale3d(unreal.Vector(s, s, s))
        act.set_actor_label(label)
        act.set_folder_path("Town/Park")
        comp = act.get_component_by_class(unreal.StaticMeshComponent)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        for k, m in enumerate(mats.get(id(mesh), [])):
            if m:
                comp.set_material(k, m)
        made.append(act)

    for n, (i, j, cx, cy) in enumerate(spots):
        a = paves.get((i, j))
        if a:
            eas.destroy_actor(a)
            removed += 1
        # one tree, a couple of bushes and a bench inside the 1500x1500 pocket
        place(tree, cx - 170, cy - 140, 3.0, 25, "Park_%02d_Tree0" % n, -8)
        for k, (dx, dy) in enumerate([(430, 380), (-450, 400), (330, -430)]):
            mesh = bushb if k % 2 else bushs
            place(mesh, cx + dx, cy + dy, 7.0 if k % 2 else 2.6, k * 57, "Park_%02d_Bush%d" % (n, k), -6)
        if bench:
            place(bench, cx + 40, cy - 560, 3.8, 0, "Park_%02d_Bench" % n, 0)
    if made:
        unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(spots), removed, len(made)
