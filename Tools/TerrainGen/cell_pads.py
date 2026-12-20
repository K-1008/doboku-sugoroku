# Paved pads under the board cells whose disc hangs over grass (2026-09-26; "マスが歩道からはみ出す所", HANDOFF 0.43).
#
# The cells are 2400 discs (START/GOAL 3600 squares) but the pieces' walk is 1640 wide, so on the town's edge half a
# disc sat on grass. check() ray-casts 24 points just outside every cell and lists the cells with landscape (grass)
# under them; build() lays a pad of the walk's own tile (M_Tile_1_Dark) under those cells, a little below the cell top
# and above the grass. Cells on the unpaved START->6 stretch get a gravel pad that the road-paving show swaps for the
# tile pad (dirt pad -> BuiltSwitch_RoadPaving.HideWhenBuilt, tile pad -> ShowWhenBuilt; unpaired entries switch
# when the roller passes, so appending is safe). Actors: CellPad_<idx> / CellPad_<idx>_Dirt, folder Board/CellPads.
#   exec(open(r".../cell_pads.py", encoding="utf-8").read()); check(); build()   undo: clear()
import unreal, math

DIR = "/Game/Doboroku/Map/Patches/CellPad"
TILE = "/Game/Doboroku/Map/Materials/CC/M_Tile_1_Dark"
GRAVEL = None   # resolved from Town_DirtRoad_01 at build time
UV_TILE = 375.0
UV_GRAVEL = 1500.0
DISC_R = 1480.0          # normal cell radius is 1200
SQUARE_HALF = 2250.0     # START/GOAL are 3600 squares
SKIRT = 60.0
UNPAVED = (1, 2, 3, 4, 5, 6)   # START->6: gravel until the road paving is built

def _w():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

def _acts():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()

def _cells():
    return sorted([a for a in _acts() if a.get_class().get_name() == "BP_BoardCell_C"], key=lambda a: a.get_editor_property("CellIndex"))

def _hit(x, y, z0, z1):
    t = unreal.SystemLibrary.line_trace_single(_w(), unreal.Vector(x, y, z0), unreal.Vector(x, y, z1),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True).to_tuple()
    return (t[9].get_actor_label() if t[9] else None), (t[4].z if t[0] else None)

def check(r_normal=1250.0, r_square=1900.0):
    out = {}
    for c in _cells():
        idx = c.get_editor_property("CellIndex")
        p = c.get_actor_location()
        R = r_square if idx in (1, 28) else r_normal
        grass = 0
        for k in range(24):
            a = 2 * math.pi * k / 24
            lab, z = _hit(p.x + R * math.cos(a), p.y + R * math.sin(a), p.z + 3000, p.z - 3000)
            if lab and lab.startswith("Landscape"):
                grass += 1
        if grass:
            out[idx] = grass
    print("cells over grass:", out)
    return out

def _mesh(name, square, uv):
    al = unreal.EditorAssetLibrary
    n = 64
    top, bot = [], []
    if square:
        # square outline sampled like a polygon (4 corners), still a fan from the centre
        pts = [(-SQUARE_HALF, -SQUARE_HALF), (SQUARE_HALF, -SQUARE_HALF), (SQUARE_HALF, SQUARE_HALF), (-SQUARE_HALF, SQUARE_HALF)]
    else:
        pts = [(DISC_R * math.cos(2 * math.pi * k / n), DISC_R * math.sin(2 * math.pi * k / n)) for k in range(n)]
    m = len(pts)
    verts = [unreal.Vector(0, 0, 0)] + [unreal.Vector(x, y, 0) for x, y in pts] + [unreal.Vector(x, y, -SKIRT) for x, y in pts]
    tris = []
    for k in range(m):
        a, b = 1 + k, 1 + (k + 1) % m
        tris.append((0, a, b))
        # skirt quad (outward)
        a2, b2 = a + m, b + m
        tris.append((a, a2, b2)); tris.append((a, b2, b))
    dm = None
    for flip in (False, True):
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_MeshEdits.add_vertices_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_vector_list(verts))
        tl = [unreal.IntVector(t[0], t[2], t[1]) if flip else unreal.IntVector(*t) for t in tris]
        unreal.GeometryScript_MeshEdits.add_triangles_to_mesh(dm, unreal.GeometryScript_List.convert_array_to_triangle_list(tl))
        nrm = unreal.GeometryScript_MeshQueries.get_triangle_face_normal(dm, 0)
        nrm = nrm[0] if isinstance(nrm, tuple) else nrm
        if nrm.z > 0:
            break
    so = unreal.GeometryScriptSplitNormalsOptions()
    so.set_editor_property("split_by_opening_angle", True)
    so.set_editor_property("opening_angle_deg", 30.0)
    unreal.GeometryScript_Normals.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())
    unreal.GeometryScript_UVs.set_mesh_u_vs_from_planar_projection(
        dm, 0, unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(), unreal.Vector(uv, uv, 1.0)), unreal.GeometryScriptMeshSelection())
    path = DIR + "/" + name
    if al.does_asset_exist(path):
        sm = al.load_asset(path)
        co = unreal.GeometryScriptCopyMeshToAssetOptions()
        co.set_editor_property("replace_materials", False)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.set_editor_property("enable_collision", False)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    st = ses.get_lod_build_settings(sm, 0)
    st.set_editor_property("recompute_normals", False)
    st.set_editor_property("recompute_tangents", True)
    ses.set_lod_build_settings(sm, 0, st)
    al.save_asset(path, False)
    return sm

def _route_yaw(cells, i):
    a = cells[max(0, i - 1)].get_actor_location(); b = cells[min(len(cells) - 1, i + 1)].get_actor_location()
    return math.degrees(math.atan2(b.y - a.y, b.x - a.x))

def _pad_z(c, R):
    """top of the pad: above every grass point under it, below the cell top (cell z + 15)"""
    p = c.get_actor_location()
    gmax = -1e9
    for rr in (R * 0.55, R * 0.8, R * 0.98):
        for k in range(32):
            a = 2 * math.pi * k / 32
            h = unreal.LandscapeService.get_height_at_location("Landscape", p.x + rr * math.cos(a), p.y + rr * math.sin(a))
            if h.valid:
                gmax = max(gmax, h.height)
    return min(p.z + 11.0, max(gmax + 4.0, p.z - 20.0))

def build(only=None):
    global GRAVEL
    acts = _acts()
    lab = {a.get_actor_label(): a for a in acts}
    GRAVEL = lab["Town_DirtRoad_01"].get_component_by_class(unreal.StaticMeshComponent).get_materials()[0]
    tile = unreal.load_asset(TILE)
    disc_t = _mesh("SM_CellPad_Disc", False, UV_TILE); disc_g = _mesh("SM_CellPad_Disc_Gravel", False, UV_GRAVEL)
    sq_t = _mesh("SM_CellPad_Square", True, UV_TILE); sq_g = _mesh("SM_CellPad_Square_Gravel", True, UV_GRAVEL)
    for sm, mat in ((disc_t, tile), (sq_t, tile), (disc_g, GRAVEL), (sq_g, GRAVEL)):
        sm.set_material(0, mat); unreal.EditorAssetLibrary.save_asset(sm.get_path_name().split('.')[0], False)
    need = only or check()
    cells = _cells()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    bs = lab.get("BuiltSwitch_RoadPaving")
    made = []
    for i, c in enumerate(cells):
        idx = c.get_editor_property("CellIndex")
        if idx not in need:
            continue
        square = idx in (1, 28)
        p = c.get_actor_location()
        z = _pad_z(c, SQUARE_HALF if square else DISC_R)
        yaw = c.get_actor_rotation().yaw if square else _route_yaw(cells, i)
        kinds = [("", sq_t if square else disc_t)]
        if idx in UNPAVED:
            kinds = [("_Dirt", sq_g if square else disc_g), ("", sq_t if square else disc_t)]
        for suf, sm in kinds:
            name = f"CellPad_{idx:02d}{suf}"
            a = lab.get(name)
            if a is None:
                a = eas.spawn_actor_from_object(sm, unreal.Vector(p.x, p.y, z), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
                a.set_actor_label(name)
            a.modify()
            a.set_actor_location_and_rotation(unreal.Vector(p.x, p.y, z - (0.5 if suf == "_Dirt" else 0.0)), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, False)
            a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(sm)
            a.set_folder_path("Board/CellPads")
            a.set_editor_property("is_spatially_loaded", False)
            if idx in UNPAVED:
                a.get_component_by_class(unreal.StaticMeshComponent).set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            made.append(a)
            print("CREATED/MODIFIED:", name, round(z), round(yaw))
        if idx in UNPAVED and bs:
            bs.modify()
            show = list(bs.get_editor_property("show_when_built")); hide = list(bs.get_editor_property("hide_when_built"))
            dirt, tilep = lab.get(f"CellPad_{idx:02d}_Dirt") or made[-2], lab.get(f"CellPad_{idx:02d}") or made[-1]
            if dirt not in hide: hide.append(dirt)
            if tilep not in show: show.append(tilep)
            bs.set_editor_property("show_when_built", show); bs.set_editor_property("hide_when_built", hide)
    pk = [a.get_package() for a in made] + ([bs.get_package()] if bs else [])
    print(unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))

def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = _acts()
    lab = {a.get_actor_label(): a for a in acts}
    bs = lab.get("BuiltSwitch_RoadPaving")
    pads = [a for a in acts if a.get_actor_label().startswith("CellPad_")]
    if bs:
        bs.modify()
        bs.set_editor_property("show_when_built", [x for x in bs.get_editor_property("show_when_built") if x not in pads])
        bs.set_editor_property("hide_when_built", [x for x in bs.get_editor_property("hide_when_built") if x not in pads])
    for a in pads:
        eas.destroy_actor(a)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
