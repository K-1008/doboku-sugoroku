"""Right map infill (2026-09-24): more houses on lots along the right-map streets (RM_Street_S1/S2/C).

plan_right.py placed only 6 houses. This walks both sides of every right-map street and puts a house on an
ADoborokuHouseLot wherever a lot-sized rectangle is free (no street, sidewalk, route, cell, building, lot, park,
reserved sewage-plant site, water). Street geometry is read from the RM_Street tiles themselves.

    import rm_infill as R; plan = R.plan(); R.apply(plan)
"""
import math
import sys

import unreal

sys.path.insert(0, r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen")
import pave_bands as PB  # noqa: E402

FRONT = 1020.0             # lot front edge from the street centre line (the HouseLot's X = 0)
DEPTH = 3700.0
WIDTH = {"Small": 4400.0, "Tight": 3000.0}
STEP = 500.0
MODELS = [  # mesh, preset, south-only (white back)
    ("/Game/Doboroku/Map/Models/House_B/SM_DT3D_House_B", "Tight", False),
    ("/Game/Doboroku/Map/Models/House_D/SM_DT3D_House_D", "Tight", False),
    ("/Game/Doboroku/Map/Models/House_LowPoly/SM_DT3D_House_LowPoly", "Small", False),
    ("/Game/Doboroku/Map/Models/House_B2/SM_DT3D_House_B2", "Tight", False),
    ("/Game/Doboroku/Map/Models/House_C/SM_DT3D_House_C", "Tight", True),
]
RESERVED = [(-31250.0, -250.0, 3200.0)]    # sewage plant site (x, y, half size)
SOFT = ("Town_Tree", "Town_Bush", "Town_StreetLight", "RM_Tree", "RM_Lamp", "RM_Bench", "Sewer_")   # props: removed, not avoided
OBST = ("RM_", "Town_", "Route_", "HouseLot", "Lot_", "Center_", "Park_", "Facility_", "Paved_", "River_", "Fix_",
        "Sewer_", "WaterGate_", "Site_")


def _streets():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = {}
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        if lb.startswith("RM_Street_"):
            name = lb.split("_")[2]
            b = PB._box_of(a)
            out.setdefault(name, []).append(b)
    res = []
    for name, tiles in out.items():
        ax = (tiles[0].ux, tiles[0].uy)                 # tiles: local X = across, Y = along
        along = (-ax[1], ax[0])
        ss = [t.cx * along[0] + t.cy * along[1] for t in tiles]
        k0, k1 = min(range(len(ss)), key=lambda i: ss[i]), max(range(len(ss)), key=lambda i: ss[i])
        a0 = (tiles[k0].cx - along[0] * tiles[k0].hy, tiles[k0].cy - along[1] * tiles[k0].hy)
        L = ss[k1] - ss[k0] + tiles[k0].hy + tiles[k1].hy
        res.append(dict(name=name, p0=a0, d=along, L=L))
    return res


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else -999.0


def plan():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    obst = PB.Grid(3000.0)
    cells = []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        if a.get_class().get_name() == "BP_BoardCell_C":
            l = a.get_actor_location()
            cells.append((l.x, l.y))
            continue
        if not lb.startswith(OBST) or lb.startswith(SOFT):
            continue
        if a.get_class().get_name() == "DoborokuHouseLot":
            l = a.get_actor_location()
            r = math.radians(a.get_actor_rotation().yaw)
            obst.add(PB.Box(l.x - math.cos(r) * DEPTH / 2, l.y - math.sin(r) * DEPTH / 2, a.get_actor_rotation().yaw, DEPTH / 2, 2300))
            continue
        b = PB._box_of(a)
        if b and b.r < 20000:
            obst.add(b)
    lots = []
    placed = PB.Grid(3000.0)
    mi = 0
    for st in sorted(_streets(), key=lambda s: s["name"]):
        d = st["d"]
        n = (-d[1], d[0])
        for side in (1, -1):
            s = 900.0
            while s < st["L"] - 900.0:
                preset_try = MODELS[mi % len(MODELS)]
                w = WIDTH[preset_try[1]]
                c = (st["p0"][0] + d[0] * (s + w / 2), st["p0"][1] + d[1] * (s + w / 2))
                front = (c[0] + n[0] * side * FRONT, c[1] + n[1] * side * FRONT)
                yaw = math.degrees(math.atan2(-n[1] * side, -n[0] * side))      # lot +X points back to the street
                faces_south = -n[1] * side < -0.5
                ctr = (front[0] + n[0] * side * DEPTH / 2, front[1] + n[1] * side * DEPTH / 2)
                box = PB.Box(ctr[0], ctr[1], yaw, DEPTH / 2, w / 2)
                ok = not obst.hits(box, eps=60.0) and not placed.hits(box, eps=-200.0)
                ok = ok and all(math.hypot(ctr[0] - cx, ctr[1] - cy) > 1400 + box.r for cx, cy in cells)
                ok = ok and all(abs(ctr[0] - rx) > rh + DEPTH / 2 or abs(ctr[1] - ry) > rh + DEPTH / 2 for rx, ry, rh in RESERVED)
                if ok:
                    zs = [_ground(*p) for p in box.corners()] + [_ground(*ctr)]
                    ok = min(zs) > -20 and max(zs) - min(zs) < 260
                if ok:
                    # pick a model this side can show (white-backed C only when its front faces the camera, south)
                    model = preset_try
                    if model[2] and not faces_south:
                        model = MODELS[(mi + 1) % len(MODELS)]
                    placed.add(box)
                    lots.append(dict(x=front[0], y=front[1], yaw=yaw, mesh=model[0], preset=model[1], z=max(zs), street=st["name"], side=side))
                    mi += 1
                    s += w + 400.0
                else:
                    s += STEP
    return lots


def apply(lots, start_index=20):
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    presets = {"Small": al.load_asset("/Game/Doboroku/Map/Lots/DA_Lot_Small"), "Tight": al.load_asset("/Game/Doboroku/Map/Lots/DA_Lot_Tight")}
    mats = {}
    for a in eas.get_all_level_actors():
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh and a.get_actor_label().startswith("Town_House") and c.static_mesh.get_path_name() not in mats:
            mats[c.static_mesh.get_path_name()] = [c.get_material(i) for i in range(c.get_num_materials())]
    made = []
    removed = 0
    bands = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("Band_", "RM_Tree", "RM_Bench", "Town_Tree", "Town_Bush"))]
    for i, lt in enumerate(lots):
        mesh = al.load_asset(lt["mesh"])
        h = eas.spawn_actor_from_object(mesh, unreal.Vector(lt["x"], lt["y"], lt["z"]), unreal.Rotator(pitch=0, yaw=lt["yaw"] - 90, roll=0))
        h.set_actor_label("Town_House_rmx_%02d" % i)
        h.set_folder_path("Town/RightMap")
        h.set_editor_property("is_spatially_loaded", False)
        for k, m in enumerate(mats.get(mesh.get_path_name(), [])):
            h.static_mesh_component.set_material(k, m)
        lot = eas.spawn_actor_from_class(unreal.DoborokuHouseLot, unreal.Vector(lt["x"], lt["y"], lt["z"] + 2), unreal.Rotator(pitch=0, yaw=lt["yaw"], roll=0))
        lot.set_actor_label("HouseLot_right_%02d" % (start_index + i))
        lot.set_folder_path("Town/Lots")
        lot.set_editor_property("is_spatially_loaded", False)
        lot.set_editor_property("preset", presets[lt["preset"]])
        lot.set_editor_property("house", h)
        if lt["preset"] == "Tight":
            lot.set_editor_property("garden", unreal.LotGarden.NONE)
            lot.set_editor_property("parking", unreal.LotParking.NONE)
            for p in ("fence_left", "fence_right", "fence_back"):
                lot.set_editor_property(p, False)
            lot.set_editor_property("shrub_count", 0)
        lot.set_editor_property("seed", 500 + i)
        lot.call_method("SnapHouseToLot")
        made += [h, lot]
        # paving pieces now under the lot go
        r = math.radians(lt["yaw"])
        ctr = (lt["x"] - math.cos(r) * DEPTH / 2, lt["y"] - math.sin(r) * DEPTH / 2)
        box = PB.Box(ctr[0], ctr[1], lt["yaw"], DEPTH / 2, WIDTH[lt["preset"]] / 2)
        for b in list(bands):
            bb = PB._box_of(b)
            if bb and PB._overlap(box, bb, eps=0.0):
                eas.destroy_actor(b)
                bands.remove(b)
                removed += 1
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    if removed:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(lots), removed
