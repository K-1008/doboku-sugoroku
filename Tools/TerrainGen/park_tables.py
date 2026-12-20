"""Picnic tables in the town's pocket parks (2026-09-24, Modular_Rural_Cabin Picnic_Table x5).

Each park (Park_NN_*: a tree, bushes and a bench) gets one table, at the spot round the park's centre that is
furthest from its own props and clear of anything else. Labels Park_NN_Picnic (folder Town/Parks).

    import park_tables as P; P.build()
"""
import collections
import math
import sys

import unreal

sys.path.insert(0, r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen")
import pave_bands as PB  # noqa: E402

TABLE = "/Game/Modular_Rural_Cabin/Meshes/Props/Picnic_Table"
SCALE = 5.0
HALF = 430.0


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else -999.0


def build():
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = eas.get_all_level_actors()
    for a in acts:
        if a.get_actor_label().endswith("_Picnic"):
            eas.destroy_actor(a)
    acts = eas.get_all_level_actors()
    parks = collections.defaultdict(list)
    obst = PB.Grid(3000.0)
    cells = []
    for a in acts:
        lb = a.get_actor_label()
        if a.get_class().get_name() == "BP_BoardCell_C":
            l = a.get_actor_location()
            cells.append((l.x, l.y))
            continue
        if lb.startswith("Park_") and lb.split("_")[1].isdigit():
            l = a.get_actor_location()
            parks[lb.split("_")[1]].append((l.x, l.y))
        if lb.startswith(("Landscape", "Water", "Band_", "Mark_", "Dev_", "Disaster", "BuiltSwitch", "Town_Ambient", "Flood", "Rain")):
            continue
        o, e = a.get_actor_bounds(False)
        if e.x < 20 or e.x > 12000 or e.y > 12000:
            continue
        obst.add(PB.Box(o.x, o.y, 0, e.x, e.y))
    mesh = al.load_asset(TABLE)
    made = []
    for key, pts in sorted(parks.items()):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        best = None
        for r in (700.0, 1000.0, 1300.0, 1600.0):
            for k in range(16):
                ang = k * math.pi / 8
                x, y = cx + math.cos(ang) * r, cy + math.sin(ang) * r
                b = PB.Box(x, y, 0, HALF, HALF)
                if obst.hits(b, eps=0.0):
                    continue
                if any(math.hypot(x - a, y - c) < 2000 for a, c in cells):
                    continue
                zs = [_ground(*p) for p in b.corners()]
                if min(zs) < -20 or max(zs) - min(zs) > 60:
                    continue
                dmin = min(math.hypot(x - p[0], y - p[1]) for p in pts)
                if best is None or dmin > best[0]:
                    best = (dmin, x, y, max(zs))
            if best:
                break
        if not best:
            continue
        _, x, y, z = best
        yaw = math.degrees(math.atan2(cy - y, cx - x))
        a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(yaw=yaw))
        a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
        a.set_actor_label("Park_%s_Picnic" % key)
        a.set_folder_path("Town/Parks")
        a.set_editor_property("is_spatially_loaded", False)
        obst.add(PB.Box(x, y, 0, HALF, HALF))
        made.append(a)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return len(parks), len(made)
