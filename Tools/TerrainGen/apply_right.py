"""Apply rm_plan.json (plan_right.py) in the UE editor: run with exec(open(...).read()) inside execute_python_code.
Deletes the old stub streets listed in rm_delete.json, lays the new streets / sidewalks, puts the right-map houses on
ADoborokuHouseLot lots, moves the office, and adds the park / green belt / street lamps. Everything new is labelled
RM_* in outliner folder Town/RightMap and is always loaded (not spatially streamed)."""
import unreal, json, math
D = r"C:/Users/kinosita/Documents/Unreal Projects/doboroku_dev/Tools/TerrainGen/"
plan = json.load(open(D + "rm_plan.json"))
dele = json.load(open(D + "rm_delete.json"))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LS = unreal.LandscapeService
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
L = unreal.load_asset
log = []

# 1) remove the old stubs and anything already built by a previous run of this script
for lab in dele:
    if lab in acts: eas.destroy_actor(acts[lab]); log.append("DELETED " + lab)
for lab, a in list(acts.items()):
    if lab.startswith("RM_") or lab.startswith("HouseLot_right_"): eas.destroy_actor(a); log.append("DELETED(rerun) " + lab)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

def mats_of(label):
    c = acts[label].static_mesh_component; return [c.get_material(i) for i in range(c.get_num_materials())]
street_mesh = acts["Town_Street_030"].static_mesh_component.static_mesh; street_mats = mats_of("Town_Street_030")
walk_mesh = acts["Town_Sidewalk_207"].static_mesh_component.static_mesh; walk_mats = mats_of("Town_Sidewalk_207")
made = []

def spawn(mesh, mats, x, y, z, yaw, scale, label):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_scale3d(scale); a.set_actor_label(label); a.set_folder_path("Town/RightMap")
    a.set_editor_property("is_spatially_loaded", False)
    for i, m in enumerate(mats): a.static_mesh_component.set_material(i, m)
    made.append(a); return a

zs = plan["z_street"]
for st in plan["streets"]:
    for i, t in enumerate(st["tiles"]):
        spawn(street_mesh, street_mats, t["x"], t["y"], zs, t["yaw"], unreal.Vector(1, t["sy"], 1), "RM_Street_%s_%02d" % (st["name"], i))
for i, w in enumerate(plan["walks"]):
    spawn(walk_mesh, walk_mats, w["x"], w["y"], zs + 12, w["yaw"], unreal.Vector(0.2, w["sy"], 1), "RM_Walk_%02d" % i)

# 2) houses on lots
presets = {"Small": L("/Game/Doboroku/Map/Lots/DA_Lot_Small"), "Tight": L("/Game/Doboroku/Map/Lots/DA_Lot_Tight")}
for i, lt in enumerate(plan["lots"]):
    h = acts.get(lt["model"])
    if h is None: log.append("MISSING house " + lt["model"]); continue
    g = LS.get_height_at_location("Landscape", lt["x"], lt["y"]); gz = g.height if g.valid else 0
    h.modify(); h.set_actor_rotation(unreal.Rotator(pitch=0, yaw=lt["yaw"] - 90, roll=0), False)
    lot = eas.spawn_actor_from_class(unreal.DoborokuHouseLot, unreal.Vector(lt["x"], lt["y"], max(gz, 0) + 2), unreal.Rotator(pitch=0, yaw=lt["yaw"], roll=0))
    lot.set_actor_label("HouseLot_right_%02d" % i); lot.set_folder_path("Town/Lots"); lot.set_editor_property("is_spatially_loaded", False)
    lot.set_editor_property("preset", presets[lt["preset"]]); lot.set_editor_property("house", h)
    if lt["preset"] == "Tight":   # the Tripo B/B2/C/D models bring their own yard: base only
        lot.set_editor_property("garden", unreal.LotGarden.NONE); lot.set_editor_property("parking", unreal.LotParking.NONE)
        for p in ("fence_left", "fence_right", "fence_back"): lot.set_editor_property(p, False)
        lot.set_editor_property("shrub_count", 0)
    lot.set_editor_property("seed", 300 + i)
    lot.call_method("SnapHouseToLot")
    h.set_editor_property("is_spatially_loaded", False)
    made += [lot, h]; log.append("LOT %s -> %s at (%d,%d) yaw %d" % (lot.get_actor_label(), lt["model"], lt["x"], lt["y"], lt["yaw"]))

# 3) office faces the N-S street
o = acts.get(plan["office"]["label"])
if o:
    o.modify(); o.set_actor_location(unreal.Vector(plan["office"]["x"], plan["office"]["y"], o.get_actor_location().z), False, False)
    o.set_actor_rotation(unreal.Rotator(pitch=0, yaw=90, roll=0), False); made.append(o); log.append("MODIFIED office")

# 4) park, green belt, lamps
T1 = acts["River_Tree_0"]; T2 = acts["Town_Tree_30"]; BN = acts["Center_Bench_2"]; LP = acts["Town_StreetLight_02"]
tmpl = {"tree": [T1, T2], "bench": [BN], "lamp": [LP]}
for i, p in enumerate(plan["props"]):
    src = tmpl[p["kind"]][i % len(tmpl[p["kind"]])]
    c = src.static_mesh_component
    g = LS.get_height_at_location("Landscape", p["x"], p["y"]); gz = g.height if g.valid else 0
    yaw = p.get("yaw", (i * 47) % 360 if p["kind"] == "tree" else 0)
    sc = src.get_actor_scale3d() * (1.0 if p["kind"] != "tree" else 0.9 + 0.08 * (i % 4))
    spawn(c.static_mesh, [c.get_material(k) for k in range(c.get_num_materials())], p["x"], p["y"], gz, yaw, sc, "RM_%s_%02d" % (p["kind"].capitalize(), i))

unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made], False)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
open(D + "apply_right_log.txt", "w", encoding="utf-8").write("\n".join(log))
print(len(made), "made;", len([l for l in log if l.startswith("DELETED")]), "deleted")
