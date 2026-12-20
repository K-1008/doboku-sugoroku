# Replace the remaining glass towers (Eco_Building_Grid: Town_Bld_01/02/04/06/10/12) with the Tripo mid-rise
# buildings, like Town_Bld_05/07/09/11 were on 2026-09-24 (HANDOFF 0.44). 2026-09-26.
#
# For each tower: face the nearest street / road (Tripo front = local +Y, so yaw = angle_to_road - 90), then pick the
# largest scale in [0.6, 1.0] (centre may move up to 1600) whose footprint (oriented box, + MARGIN) touches no obstacle: roads / sidewalks,
# houses, lots, other buildings, props, trees (any non-flat mesh). Flat paving (Fill_ / Band_ / Seam / Patch) is not
# an obstacle. Original values -> tower_swap2_backup.json; undo() restores them.
#   exec(open(r".../tower_swap2.py", encoding="utf-8").read()); plan(); apply()
import unreal, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/TerrainGen"
BACKUP = os.path.join(HERE, "tower_swap2_backup.json")
TOWERS = ["Town_Bld_01", "Town_Bld_02", "Town_Bld_04", "Town_Bld_06", "Town_Bld_10", "Town_Bld_12"]
# neighbours already use Building_Modern / Apartment_Modern / Office_LowPoly_Normal / Apartment_LowPoly
MESHES = ["OfficeBuilding_Normal", "Building_Modern", "Apartment_Modern", "Office_LowPoly_Normal", "Apartment_LowPoly", "OfficeBuilding_Normal"]
ROAD_PREFIX = ("Town_Street", "Town_Road", "Strip_", "Link_", "Route_Car", "Paved_Route", "Town_Sidewalk", "Route_Walk")
FLAT_SKIP = ("Fill_", "Band_", "Seam", "Patch", "Landscape", "Water", "Mark_", "Town_DirtShoulder", "Rain_", "Flood_", "Strip_")
MARGIN = 120.0

def _mesh(n):
    return unreal.load_asset(f"/Game/Doboroku/Map/Models/{n}/SM_DT3D_{n}")

def _obb(center, yaw_deg, hx, hy):
    r = math.radians(yaw_deg)
    ux, uy = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))
    return (center, ux, uy, hx, hy)

def _obb_from_transform(t, bb):
    s = t.scale3d
    lx, ly = (bb.min.x + bb.max.x) * 0.5, (bb.min.y + bb.max.y) * 0.5
    c = t.transform_location(unreal.Vector(lx, ly, 0))
    return _obb((c.x, c.y), t.rotation.rotator().yaw, abs(s.x) * (bb.max.x - bb.min.x) * 0.5, abs(s.y) * (bb.max.y - bb.min.y) * 0.5)

def _sep(a, b):
    (ca, ax, ay, ahx, ahy), (cb, bx, by, bhx, bhy) = a, b
    d = (cb[0] - ca[0], cb[1] - ca[1])
    for u in (ax, ay, bx, by):
        pa = ahx * abs(u[0] * ax[0] + u[1] * ax[1]) + ahy * abs(u[0] * ay[0] + u[1] * ay[1])
        pb = bhx * abs(u[0] * bx[0] + u[1] * bx[1]) + bhy * abs(u[0] * by[0] + u[1] * by[1])
        if abs(d[0] * u[0] + d[1] * u[1]) > pa + pb:
            return True
    return False

def _obstacles(skip_actor, center, radius=9000.0):
    obs, roads = [], []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a == skip_actor:
            continue
        l = a.get_actor_label()
        if l.startswith(FLAT_SKIP):
            continue
        p = a.get_actor_location()
        if abs(p.x - center[0]) > radius + 20000 or abs(p.y - center[1]) > radius + 20000:
            continue
        is_road = l.startswith(ROAD_PREFIX)
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible() or not c.static_mesh:
                continue
            bb = c.static_mesh.get_bounding_box()
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                ts = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
            else:
                ts = [c.get_world_transform()]
            for t in ts:
                h = abs(t.scale3d.z) * (bb.max.z - bb.min.z)
                o = _obb_from_transform(t, bb)
                if max(o[3], o[4]) > 40000:   # sky sphere etc.
                    continue
                if math.hypot(o[0][0] - center[0], o[0][1] - center[1]) > radius + max(o[3], o[4]):
                    continue
                if is_road:
                    roads.append(o)
                    obs.append(o)
                elif h > 150:
                    obs.append(o)
    return obs, roads

def _nearest_road_dir(center, roads):
    best = None
    for (c, ux, uy, hx, hy) in roads:
        # closest point on the road box
        d = (center[0] - c[0], center[1] - c[1])
        px = max(-hx, min(hx, d[0] * ux[0] + d[1] * ux[1]))
        py = max(-hy, min(hy, d[0] * uy[0] + d[1] * uy[1]))
        q = (c[0] + px * ux[0] + py * uy[0], c[1] + px * ux[1] + py * uy[1])
        dist = math.hypot(q[0] - center[0], q[1] - center[1])
        if best is None or dist < best[0]:
            best = (dist, q)
    return best

_PLAN = {}

def plan():
    _PLAN.clear()
    acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    for i, name in enumerate(TOWERS):
        a = acts[name]
        p = a.get_actor_location()
        center = (p.x, p.y)
        obs, roads = _obstacles(a, center)
        near = _nearest_road_dir(center, roads)
        face = math.degrees(math.atan2(near[1][1] - p.y, near[1][0] - p.x)) if near else a.get_actor_rotation().yaw + 90
        order = [MESHES[i]] + [m for m in MESHES if m != MESHES[i]]
        found = None
        for mn in order:
            bb = _mesh(mn).get_bounding_box()
            hx, hy = (bb.max.x - bb.min.x) * 0.5, (bb.max.y - bb.min.y) * 0.5
            best = None
            for yaw_off in (0, 180, 90, -90):
                yaw = face - 90 + yaw_off
                for s in (1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6):
                    for ox in range(-1600, 1601, 400):
                        for oy in range(-1600, 1601, 400):
                            c2 = (center[0] + ox, center[1] + oy)
                            box = _obb(c2, yaw, hx * s + MARGIN, hy * s + MARGIN)
                            if all(_sep(box, o) for o in obs):
                                score = s * 4 - math.hypot(ox, oy) / 1600 - (0 if yaw_off == 0 else (0.3 if yaw_off == 180 else 0.6))
                                if best is None or score > best[0]:
                                    best = (score, (mn, yaw, s, c2))
            if best:
                found = best[1]
                break
        _PLAN[name] = {"mesh": found[0] if found else None, "yaw": found[1] if found else None, "s": found[2] if found else None,
                       "xy": [round(found[3][0]), round(found[3][1])] if found else None, "move": round(math.hypot(found[3][0] - p.x, found[3][1] - p.y)) if found else None,
                       "road_dist": round(near[0]) if near else None, "n_obs": len(obs)}
        print(name, _PLAN[name])
    return _PLAN

def apply():
    acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    backup = json.load(open(BACKUP, encoding="utf-8")) if os.path.exists(BACKUP) else {}
    pk = []
    for name, pl in _PLAN.items():
        if not pl["mesh"]:
            print("SKIP (no fit):", name); continue
        a = acts[name]
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if name not in backup:
            loc = a.get_actor_location()
            backup[name] = {"mesh": c.static_mesh.get_path_name(), "yaw": a.get_actor_rotation().yaw, "s": a.get_actor_scale3d().x,
                            "x": loc.x, "y": loc.y, "z": loc.z, "mats": [m.get_path_name() for m in c.get_materials()]}
        a.modify(); c.modify()
        m = _mesh(pl["mesh"])
        c.set_static_mesh(m)
        c.set_editor_property("override_materials", [])
        mig = unreal.load_asset(f"/Game/Doboroku/Map/Models/{pl['mesh']}/MIG_DT3D_{pl['mesh']}")
        if mig: c.set_material(0, mig)
        a.set_actor_location_and_rotation(unreal.Vector(pl["xy"][0], pl["xy"][1], -25.0), unreal.Rotator(pitch=0, yaw=pl["yaw"], roll=0), False, False)
        a.set_actor_scale3d(unreal.Vector(pl["s"], pl["s"], pl["s"]))
        pk.append(a.get_package())
        print("MODIFIED:", name, pl)
    json.dump(backup, open(BACKUP, "w", encoding="utf-8"), indent=1)
    print(unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))

def undo():
    acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    backup = json.load(open(BACKUP, encoding="utf-8"))
    pk = []
    for name, b in backup.items():
        a = acts[name]; c = a.get_component_by_class(unreal.StaticMeshComponent)
        a.modify(); c.modify()
        c.set_static_mesh(unreal.load_asset(b["mesh"]))
        for i, mp in enumerate(b["mats"]): c.set_material(i, unreal.load_asset(mp))
        a.set_actor_location_and_rotation(unreal.Vector(b["x"], b["y"], b["z"]), unreal.Rotator(pitch=0, yaw=b["yaw"], roll=0), False, False)
        a.set_actor_scale3d(unreal.Vector(b["s"], b["s"], b["s"]))
        pk.append(a.get_package())
    print(unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))
