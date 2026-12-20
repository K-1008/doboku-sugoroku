# Import the resident NPC characters from Docs/NPC/アニメーション (Mixamo FBX with skin).
# The first FBX of each character is imported as SkeletalMesh + Skeleton, the rest as animations on
# that same skeleton (otherwise every FBX gets its own skeleton and animations can't be swapped).
# Usage inside the editor:  exec(open(PATH, encoding="utf-8").read()); run("Girl")
import os
import unreal

ROOT = "C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/Docs/NPC/アニメーション/"
DST = "/Game/Doboroku/NPC/"

# id -> (source folder, [(fbx, anim asset name)]) ; the first entry supplies the mesh.
CHARS = {
    "Girl":      ("少女アニメーション",      [("Breathing Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk"), ("Running", "Run"), ("Sitting", "Sit")]),
    "Boy":       ("少年アニメーション",      [("Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk"), ("Running", "Run")]),
    "Woman":     ("成人女性アニメーション",  [("Idle", "Idle"), ("Talking", "Talk"), ("Walk", "Walk"), ("Walk In Circle", "WalkCircle")]),
    "Man":       ("成人男性アニメーション",  [("Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk"), ("Sitting", "Sit")]),
    "Man2":      ("成人男性2アニメーション", [("Happy Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk"), ("Male Sitting Pose", "Sit"), ("Sit To Stand", "SitToStand")]),
    "OldWoman":  ("高齢女性アニメーション",  [("Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk")]),
    "OldWoman2": ("高齢女性2アニメーション", [("Standing Idle", "Idle"), ("Talking", "Talk"), ("Dwarf Walk", "Walk"), ("Walk In Circle", "WalkCircle")]),
    "OldMan":    ("高齢男性アニメーション",  [("Breathing Idle", "Idle"), ("Talking", "Talk"), ("Walking", "Walk"), ("Telling A Secret", "Secret"), ("Type To Sit", "Sit")]),
}


def _task(src, dst, name, ui):
    t = unreal.AssetImportTask()
    t.filename = src
    t.destination_path = dst
    t.destination_name = name
    t.automated = True
    t.save = True
    t.replace_existing = True
    t.options = ui
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return list(t.get_editor_property("imported_object_paths"))


def import_mesh(cid):
    folder, anims = CHARS[cid]
    dst = DST + cid
    ui = unreal.FbxImportUI()
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_animations", True)
    ui.set_editor_property("import_materials", True)
    ui.set_editor_property("import_textures", True)
    ui.set_editor_property("create_physics_asset", False)
    out = _task(ROOT + folder + "/" + anims[0][0] + ".fbx", dst, "SK_" + cid, ui)
    print("MESH", cid, out)


def import_anims(cid):
    folder, anims = CHARS[cid]
    dst = DST + cid
    skel = unreal.load_asset(dst + "/SK_" + cid + "_Skeleton")
    for fbx, name in anims[1:]:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("automated_import_should_detect_type", False)
        ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
        ui.set_editor_property("import_mesh", False)
        ui.set_editor_property("import_animations", True)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        ui.set_editor_property("skeleton", skel)
        out = _task(ROOT + folder + "/" + fbx + ".fbx", dst, "A_" + cid + "_" + name, ui)
        print("ANIM", cid, name, out)
    # the mesh import made "SK_<id>_Anim" from the first FBX -> rename to the uniform name
    first = dst + "/SK_" + cid + "_Anim"
    want = dst + "/A_" + cid + "_" + anims[0][1]
    if unreal.EditorAssetLibrary.does_asset_exist(first) and not unreal.EditorAssetLibrary.does_asset_exist(want):
        unreal.EditorAssetLibrary.rename_asset(first, want)
        print("RENAMED", first, "->", want)


def run(cid):
    if not unreal.EditorAssetLibrary.does_asset_exist(DST + cid + "/SK_" + cid):
        import_mesh(cid)
    import_anims(cid)
