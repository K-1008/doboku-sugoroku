# Builds the pocket parks planned by plan_plazas.py (plazas_plan.json). Editor python.
# Each park: a 2600 lawn square (MI_Lot_Lawn), a picnic table, two benches, planters and bushes; two trees only where
# the plan allows (not in the game camera's view south of a cell). Actors Plaza_NN_* (folder Town/Plazas).
#   exec(open(...).read()); build()   undo: clear()
import unreal, json, math, os, random

HERE = r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/TerrainGen"
LAWN_MAT = "/Game/Doboroku/Map/Materials/Lot/MI_Lot_Lawn"
PLANE = "/Engine/BasicShapes/Plane"
TREE = ("/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_01", ["/Game/Doboroku/Map/Materials/MI_WW_Leaves", "/Game/Doboroku/Map/Materials/MI_WW_Bark"], 3.0)
BUSH_W = ("/Game/BluBlu/FreeLowpolyPack/Models/SM_Bush_01", ["/Game/Doboroku/Map/Materials/MI_WW_Leaves"], 7.0)
PLANTER = ("/Game/Cartoon_City_Free/Meshes/Vegetation/SM_Bush_07", ["/Game/Doboroku/Map/Materials/CC/M_Color_Dark"], 2.6)
BENCH = ("/Game/Meshes/SM_StreetBank", ["/Game/Materials/MI_StreetBank"], 3.8)
TABLE = ("/Game/Modular_Rural_Cabin/Meshes/Props/Picnic_Table", ["/Game/Modular_Rural_Cabin/Materials/Instances/Picnic_Table"], 5.0)


def _ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def _spawn(label, spec, x, y, z, yaw, made):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mesh, mats, s = spec
    a = eas.spawn_actor_from_object(unreal.load_asset(mesh), unreal.Vector(x, y, z), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    a.set_actor_label(label)
    a.set_folder_path("Town/Plazas")
    a.set_editor_property("is_spatially_loaded", False)
    for i, m in enumerate(mats):
        a.static_mesh_component.set_material(i, unreal.load_asset(m))
    made.append(a)
    return a


def build(start=0, count=99):
    plan = json.load(open(os.path.join(HERE, "plazas_plan.json")))
    made = []
    rnd = random.Random(26)
    for n, p in enumerate(plan[start:start + count], start):
        x, y = p["x"], p["y"]
        zmax = max(_ground(x + ox, y + oy) for ox in (-1300, 0, 1300) for oy in (-1300, 0, 1300))
        top = zmax + 16.0                                   # above the fill / band paving (ground + 2 .. 14)
        tag = f"Plaza_{n:02d}"
        lawn = _spawn(tag + "_Lawn", (PLANE, [LAWN_MAT], 26.0), x, y, top, 0.0, made)
        lawn.set_actor_scale3d(unreal.Vector(26.0, 26.0, 1.0))
        _spawn(tag + "_Table", TABLE, x + 250, y + 150, top, rnd.uniform(-20, 20), made)
        _spawn(tag + "_Bench0", BENCH, x - 700, y - 950, top, 0.0, made)
        _spawn(tag + "_Bench1", BENCH, x + 700, y - 950, top, 0.0, made)
        for k, (ox, oy) in enumerate(((-1050, -1050), (1050, -1050), (-1050, 1050), (1050, 1050))):
            _spawn(f"{tag}_Planter{k}", PLANTER, x + ox, y + oy, top, rnd.uniform(0, 360), made)
        _spawn(tag + "_Bush0", BUSH_W, x - 900, y + 800, top, rnd.uniform(0, 360), made)
        _spawn(tag + "_Bush1", BUSH_W, x + 950, y + 350, top, rnd.uniform(0, 360), made)
        if p.get("trees"):
            _spawn(tag + "_Tree0", TREE, x - 600, y + 500, top - 10, rnd.uniform(0, 360), made)
            _spawn(tag + "_Tree1", TREE, x + 650, y + 800, top - 10, rnd.uniform(0, 360), made)
        print("CREATED:", tag, x, y, round(top), "trees" if p.get("trees") else "")
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)


def clear():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Plaza_")]
    for a in gone:
        eas.destroy_actor(a)
    if gone:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print("DELETED:", len(gone))
