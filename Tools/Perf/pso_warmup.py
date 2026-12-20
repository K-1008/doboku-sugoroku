"""Fill the PSO warm-up actor (ADoborokuPSOWarmup, label PSO_Warmup) in Doboroku_Main (2026-09-29).

    import sys; sys.path.append(r"C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Tools/Perf")
    import pso_warmup as W
    W.build()     # places / refreshes PSO_Warmup and saves it

What it lists (everything that is created while playing, so its PSOs are not requested at level load):
  ActorClasses : the board pieces, the dice and the town-traffic car classes (their component templates)
  Meshes       : every static / skeletal mesh the presentation actors (Doboroku* C++ actors placed in the level),
                 the pieces and the dice reference directly (per-colour and swim meshes, roller, puffs ...), and
                 every surface material they reference, put on a sphere.
Re-run after adding a new runtime-spawned mesh / material to one of those.
"""
import unreal

LABEL = "PSO_Warmup"
PIECE = "/Game/Doboroku/Blueprints/Board/BP_PlayerPiece"
DICE = "/Game/Doboroku/Blueprints/Board/BP_Dice"
CARRIER = "/Engine/BasicShapes/Sphere.Sphere"


def _deps(package_names):
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False,
                                                include_hard_package_references=True,
                                                include_searchable_names=False,
                                                include_soft_management_references=False,
                                                include_hard_management_references=False)
    out = set()
    for p in package_names:
        for d in reg.get_dependencies(p, opt) or []:
            out.add(str(d))
    return out


def _class_of(path):
    bp = unreal.load_asset(path)
    return bp.generated_class() if bp else None


def build():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    classes = [c for c in (_class_of(PIECE), _class_of(DICE)) if c]
    pkgs = {PIECE, DICE}
    for a in actors:
        cn = a.get_class().get_name()
        if cn == "DoborokuAmbientTraffic":
            classes += [c for c in a.get_editor_property("car_classes") if c]
        if cn.startswith("Doboroku") and cn not in ("DoborokuHouseLot", "DoborokuPSOWarmup"):
            pkgs.add(a.get_package().get_name())
    # materials already on placed components are precached at level load anyway
    placed = set()
    for a in actors:
        for c in a.get_components_by_class(unreal.MeshComponent):
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m:
                    placed.add(m.get_path_name())
    meshes = []
    mats = []
    for d in sorted(_deps(pkgs)):
        if not d.startswith("/Game/"):
            continue
        data = unreal.EditorAssetLibrary.find_asset_data(d)
        if not data or not data.is_valid():
            continue
        cls = str(data.asset_class_path.asset_name)
        if cls in ("StaticMesh", "SkeletalMesh"):
            meshes.append(data.get_asset())
        elif cls in ("Material", "MaterialInstanceConstant"):
            m = data.get_asset()
            base = m.get_base_material()
            if base and base.get_editor_property("material_domain") == unreal.MaterialDomain.MD_SURFACE \
                    and m.get_path_name() not in placed:
                mats.append(m)
    carrier = unreal.load_asset(CARRIER)
    def entry(mesh, mat_list):
        e = unreal.DoborokuPSOWarmupMesh()
        e.set_editor_property("mesh", mesh)
        e.set_editor_property("materials", mat_list)
        return e
    entries = [entry(m, []) for m in meshes] + [entry(carrier, [m]) for m in mats]

    w = next((a for a in actors if a.get_actor_label() == LABEL), None)
    if not w:
        w = eas.spawn_actor_from_class(unreal.DoborokuPSOWarmup, unreal.Vector(0, 0, -20000))
        w.set_actor_label(LABEL)
        w.set_folder_path("System")
        w.set_editor_property("is_spatially_loaded", False)
    w.modify()
    w.set_editor_property("actor_classes", list({c.get_path_name(): c for c in classes}.values()))
    w.set_editor_property("meshes", entries)
    unreal.EditorLoadingAndSavingUtils.save_packages([w.get_package()], False)
    return "PSO_Warmup: %d classes, %d meshes, %d materials" % (len(set(classes)), len(meshes), len(mats))
