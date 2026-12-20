"""Road markings from existing assets (2026-09-24): zebra crossings at street junctions and white parking lines.

No crosswalk / parking-line asset exists, so both are /Engine/BasicShapes/Plane strips with M_RoadMarking (unlit
white paint; lit upward surfaces wash out in this level). All markings are labelled Mark_* in folder Town/Markings
and can be rebuilt at any time (clear() + build()).

  * Crossings: the town streets are plain 1500 tiles (SM_Set_B_Tiles_01, Town_Street_* / RM_Street_* /
    Fix_StreetGap_*). A tile with neighbours in 3+ directions is a junction; each neighbouring tile gets a zebra
    crossing on its edge facing the junction (stripes run along the traffic).
  * Parking: every ADoborokuHouseLot's "Parking" ISM instance gets lines on its two long sides and the back;
    Center_Parking (the plaza car park) gets a row of stalls on each long side.

    import road_markings as M; M.build_material(); M.clear(); M.build()
"""
import math

import unreal

MAT = "/Game/Doboroku/Map/Materials/M_RoadMarking"
PLANE = "/Engine/BasicShapes/Plane"
STREET_PREFIX = ("Town_Street", "RM_Street", "Fix_StreetGap")
WALK_PREFIX = ("RM_Walk", "Town_Sidewalk")
TILE = 1500.0
LIFT = 11.5                     # the tile top is +10 over the actor
STRIPE_L, STRIPE_W, STRIPE_GAP = 520.0, 120.0, 110.0
LINE_W = 45.0


def build_material():
    al = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    if al.does_asset_exist(MAT):
        m = al.load_asset(MAT)
        mel.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_RoadMarking", "/Game/Doboroku/Map/Materials",
                                                                    unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 0)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.92, 0.92, 0.88, 1.0))
    br = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 150)
    br.set_editor_property("parameter_name", "Brightness")
    br.set_editor_property("default_value", 900.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 50)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(br, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    al.save_asset(MAT, False)
    return m


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Mark_")]
    for a in old:
        eas.destroy_actor(a)
    return len(old)


def _strip(eas, plane, mat, cx, cy, z, dir_deg, length, width, label, made):
    """a flat white strip centred at (cx, cy); its length runs along dir_deg"""
    a = eas.spawn_actor_from_object(plane, unreal.Vector(cx, cy, z), unreal.Rotator(pitch=0, yaw=dir_deg, roll=0))
    a.set_actor_scale3d(unreal.Vector(length / 100.0, width / 100.0, 1.0))
    a.set_actor_label(label)
    a.set_folder_path("Town/Markings")
    a.set_editor_property("is_spatially_loaded", False)
    c = a.static_mesh_component
    c.set_material(0, mat)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_cast_shadow(False)
    made.append(a)


def crossings(eas, plane, mat, made):
    tiles = []
    for a in eas.get_all_level_actors():
        lb = a.get_actor_label()
        if not lb.startswith(STREET_PREFIX):
            continue
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if not c or not c.static_mesh or c.static_mesh.get_name() != "SM_Set_B_Tiles_01":
            continue
        l = a.get_actor_location()
        s = a.get_actor_scale3d()
        tiles.append((l.x, l.y, l.z, a.get_actor_rotation().yaw, s.x, s.y))
    # sidewalk strips (oriented 1500 tiles): their corners, to find where a side street's kerbs begin
    walks = []
    for a in eas.get_all_level_actors():
        if not a.get_actor_label().startswith(WALK_PREFIX):
            continue
        l, yw, s = a.get_actor_location(), a.get_actor_rotation().yaw, a.get_actor_scale3d()
        ax, ay = math.cos(math.radians(yw)), math.sin(math.radians(yw))
        hx, hy = TILE / 2 * s.x, TILE / 2 * s.y
        walks.append([(l.x + ax * i * hx - ay * j * hy, l.y + ay * i * hx + ax * j * hy) for i in (-1, 1) for j in (-1, 1)])
    n_cross = 0
    for i, (x, y, z, yaw, _, _) in enumerate(tiles):
        nb = []
        for j, (x2, y2, z2, yaw2, sx2, sy2) in enumerate(tiles):
            if j == i:
                continue
            d = math.hypot(x2 - x, y2 - y)
            if TILE * 0.85 < d < TILE * 1.15:
                nb.append((x2, y2, z2, math.degrees(math.atan2(y2 - y, x2 - x)), yaw2, sx2, sy2))
        # distinct directions (a straight run has 2, a junction 3 or 4)
        dirs = []
        for q in nb:
            if all(abs((q[3] - p[3] + 180) % 360 - 180) > 40 for p in dirs):
                dirs.append(q)
        if len(dirs) < 3:
            continue
        for (x2, y2, z2, ang, yaw2, sx2, sy2) in dirs:
            # crossing on the neighbour tile, on its edge facing the junction. The stripes follow the neighbour
            # tile's OWN axis nearest to the junction direction (2026-09-29: using the centre-to-centre direction
            # tilted the zebra 10-33 deg where a short / trimmed tile sits off the junction's grid), and the
            # tile's real (scaled) length / width.
            best = None
            for k_ax, (axis, half_len, half_w) in enumerate(((yaw2, TILE / 2 * sx2, TILE / 2 * sy2),
                                                            (yaw2 + 90.0, TILE / 2 * sy2, TILE / 2 * sx2))):
                for sgn in (0.0, 180.0):
                    a_deg = axis + sgn
                    dev = abs((a_deg - ang + 180) % 360 - 180)
                    if best is None or dev < best[0]:
                        best = (dev, a_deg, half_len, half_w)
            _, ang, half_len, half_w = best
            ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            vx, vy = -uy, ux
            # default: at the tile's junction-side edge. Where the side street's kerbs start further out (a wide
            # corner, e.g. RM_Street_S1_07), start the zebra at the kerb line instead, like the other crossings.
            along = -max(0.0, half_len - STRIPE_L / 2 - 60)
            kerb = None
            for cs in walks:
                al_ = [(px - x2) * ux + (py - y2) * uy for px, py in cs]
                lat = [abs((px - x2) * vx + (py - y2) * vy) for px, py in cs]
                if min(lat) < half_w - 60 or min(lat) > half_w + 400 or max(lat) - min(lat) > 600:
                    continue            # not a sidewalk flanking this street (the main street's run across it)
                if min(al_) < -half_len - 100 or min(al_) > half_len + 1500:
                    continue            # too far down the side street
                kerb = min(al_) if kerb is None else min(kerb, min(al_))
            if kerb is not None:
                along = max(along, min(kerb - 40 + STRIPE_L / 2, half_len + 600))
            cx, cy = x2 + ux * along, y2 + uy * along
            k = 0
            off = -(half_w - 130) + STRIPE_W / 2
            while off + STRIPE_W / 2 <= half_w - 130:
                _strip(eas, plane, mat, cx + vx * off, cy + vy * off, z2 + LIFT, ang, STRIPE_L, STRIPE_W,
                       "Mark_Cross_%03d_%d" % (n_cross, k), made)
                off += STRIPE_W + STRIPE_GAP
                k += 1
            n_cross += 1
    return n_cross


def parking(eas, plane, mat, made):
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "DoborokuHouseLot":
            continue
        for ism in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if ism.get_name() != "Parking" or not ism.static_mesh:
                continue
            e = ism.static_mesh.get_bounds().box_extent
            for i in range(ism.get_instance_count()):
                t = ism.get_instance_transform(i, True)
                p, r, s = t.translation, t.rotation.rotator(), t.scale3d
                hx, hy = e.x * s.x, e.y * s.y
                if hx < 250 or hy < 250:
                    continue
                yaw = r.yaw
                ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                vx, vy = -uy, ux
                z = p.z + 3
                # the long axis is the car's direction; lines run along it on both sides, and one across the back
                if hx >= hy:
                    along, across, la, lw = (ux, uy), (vx, vy), hx, hy
                else:
                    along, across, la, lw = (vx, vy), (ux, uy), hy, hx
                ang = math.degrees(math.atan2(along[1], along[0]))
                for sgn in (-1, 1):
                    _strip(eas, plane, mat, p.x + across[0] * sgn * (lw - 60), p.y + across[1] * sgn * (lw - 60), z, ang,
                           2 * la - 160, LINE_W, "Mark_Park_%03d_%d" % (n, sgn + 1), made)
                n += 1
    # the plaza car park: stalls along both long sides
    cp = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Center_Parking"]
    if cp:
        a = cp[0]
        l, yaw, s = a.get_actor_location(), a.get_actor_rotation().yaw, a.get_actor_scale3d()
        hx, hy = 50 * s.x, 50 * s.y
        ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        vx, vy = -uy, ux
        stall_w, stall_d = 820.0, 1450.0
        k = int((2 * hx - 200) // stall_w)
        x0 = -k * stall_w / 2
        for side in (-1, 1):
            base = side * (hy - stall_d / 2 - 60)
            for i in range(k + 1):
                u = x0 + i * stall_w
                _strip(eas, plane, mat, l.x + ux * u + vx * base, l.y + uy * u + vy * base, l.z + 3,
                       math.degrees(math.atan2(vy, vx)), stall_d, LINE_W, "Mark_Plaza_%d_%02d" % (side + 1, i), made)
            # the line closing the stall row toward the aisle
            ab = side * (hy - stall_d - 60)
            _strip(eas, plane, mat, l.x + vx * ab, l.y + vy * ab, l.z + 3, yaw, k * stall_w, LINE_W,
                   "Mark_Plaza_%d_back" % (side + 1), made)
    return n


def build():
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    plane = al.load_asset(PLANE)
    mat = al.load_asset(MAT)
    made = []
    nc = crossings(eas, plane, mat, made)
    npk = parking(eas, plane, mat, made)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    return nc, npk, len(made)


def rebuild_crossings():
    """delete every Mark_Cross_* and build the zebra crossings again (parking lines untouched)"""
    al = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Mark_Cross_")]
    for a in old:
        eas.destroy_actor(a)
    made = []
    nc = crossings(eas, al.load_asset(PLANE), al.load_asset(MAT), made)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    return len(old), nc, len(made)
