"""Build the levee meshes from levee_plan.json (run inside the UE editor with execute_python_code).

Each bank is split into segments; each segment is one StaticMesh (swept with GeometryScript) and one
level actor Levee_E<n> / Levee_W<n> (folder Facilities/Levee, always loaded, Movable so the construction
show can raise it). Cross-section, U = outward from the bank rim, V = z (the rim is at z = 0 after
levee_terrain.py):
  material 0 (concrete): levee front face + crown           (0..560 wide, 600 high)
  material 1 (grass):    land-side slope                    (540..870)
  material 0 (concrete): revetment on the planar river bank (U -0.7w..0, V bed..0, scaled per frame)
Segments overlap by one path point and are swept without end caps (coinciding caps rendered as black
triangles at the joints); at the two ends of a bank the profile is scaled down to nothing instead.
"""
import unreal, json, math

PLAN = r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen/levee_plan.json"
DIR = "/Game/Doboroku/Map/Models/Levee"
WEST_END = 31800.0          # stops before Town_Bld_00's lot
SEGMENTS = {"east": 6, "west": 4}
MATS = ["/Game/Doboroku/Map/Materials/Levee/MI_Levee_Concrete.MI_Levee_Concrete",
        "/Game/Doboroku/Map/Materials/Levee/MI_Levee_Grass.MI_Levee_Grass"]
V2 = unreal.Vector2D
# counter-clockwise in (U right, V up): the clockwise order renders the faces inside-out
LEVEE = [V2(560, -100), V2(560, 600), V2(150, 600), V2(0, 0), V2(0, -100)]
SLOPE = [V2(870, -100), V2(870, 0), V2(540, 590), V2(540, -100)]
REVET = [V2(0.02, -0.15), V2(0.02, 0.03), V2(-1.0, -0.97), V2(-1.1, -0.97), V2(-1.1, -1.12)]

GS, MT = unreal.GeometryScript_Primitives, unreal.GeometryScript_MeshTransforms
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P = json.load(open(PLAN))
P["west"] = [p for p in P["west"] if p["s"] <= WEST_END]

def frames(ps, scale_fn):
    out = []
    for i, p in enumerate(ps):
        a, b = ps[max(0, i-1)], ps[min(len(ps)-1, i+1)]
        yaw = math.degrees(math.atan2(b["y"]-a["y"], b["x"]-a["x"]))
        out.append(unreal.Transform(unreal.Vector(p["x"], p["y"], 0), unreal.Rotator(pitch=0, yaw=yaw, roll=0), scale_fn(p)))
    return out

def sweep(dm, mat, poly, fr):
    o = unreal.GeometryScriptPrimitiveOptions(); o.set_editor_property("material_id", mat)
    GS.append_sweep_polygon(dm, o, unreal.Transform(), poly, fr, False, False)

made = []
for side, n in SEGMENTS.items():
    pts = P[side] if side == "east" else list(reversed(P[side]))   # walk so that "right" = outward
    for i, p in enumerate(pts):                                      # taper the bank ends shut
        p["taper"] = max(0.02, min(1.0, i/4.0, (len(pts)-1-i)/4.0))
    per = (len(pts)-1)/n
    for k in range(n):
        ps = pts[int(round(k*per)):int(round((k+1)*per))+1]
        cx = sum(p["x"] for p in ps)/len(ps); cy = sum(p["y"] for p in ps)/len(ps)
        dm = unreal.DynamicMesh()
        sweep(dm, 0, LEVEE, frames(ps, lambda p: unreal.Vector(1, p["taper"], p["taper"])))
        sweep(dm, 1, SLOPE, frames(ps, lambda p: unreal.Vector(1, p["taper"], p["taper"])))
        sweep(dm, 0, REVET, frames(ps, lambda p: unreal.Vector(1, 0.7*p["w"], -p["bed"])))
        MT.translate_mesh(dm, unreal.Vector(-cx, -cy, 0))
        name = "SM_Levee_%s%d" % (side[0].upper(), k+1)
        path = DIR + "/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            sm = unreal.EditorAssetLibrary.load_asset(path)
            o2 = unreal.GeometryScriptCopyMeshToAssetOptions(); o2.set_editor_property("replace_materials", False)
            unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, o2, unreal.GeometryScriptMeshWriteLOD())
        else:
            opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
            sm, outcome = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
        sm.set_editor_property("static_materials", [unreal.StaticMaterial(material_interface=unreal.load_asset(m), material_slot_name=("Concrete", "Grass")[i]) for i, m in enumerate(MATS)])
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
        label = "Levee_%s%d" % (side[0].upper(), k+1)
        a = next((x for x in eas.get_all_level_actors() if x.get_actor_label() == label), None)
        if a is None:
            a = eas.spawn_actor_from_object(sm, unreal.Vector(cx, cy, 0), unreal.Rotator(0, 0, 0))
            a.set_actor_label(label)
        else:
            a.set_actor_location(unreal.Vector(cx, cy, 0), False, False)
        a.modify()
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_static_mesh(sm)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for i, m in enumerate(MATS): c.set_material(i, unreal.load_asset(m))
        a.set_folder_path("Facilities/Levee")
        a.set_editor_property("is_spatially_loaded", False)
        made.append(a)
        print("MADE", label, round(cx), round(cy), len(ps))
unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
