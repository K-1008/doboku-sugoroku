# 2026-12-24: SM_Bush_05 is only branches (scaled 8x it looked like burnt trees next to the start and the left tunnel).
# The three Edge_Bush actors that used it become SM_Bush_01 like their neighbours. Commandlet; writes with -treesave.
import unreal, shutil, os
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
SAVE = '-treesave' in unreal.SystemLibrary.get_command_line()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/Doboroku_Main')
new = unreal.load_asset('/Game/BluBlu/FreeLowpolyPack/Models/SM_Bush_01')
mat = unreal.load_asset('/Game/Doboroku/Map/Materials/MI_WW_Leaves')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    c = a.get_component_by_class(unreal.StaticMeshComponent) if a.get_actor_label().startswith('Edge_Bush_') else None
    if not c or c.static_mesh.get_name() != 'SM_Bush_05': continue
    k = a.get_package(); f = unreal.Paths.convert_relative_path_to_full(unreal.PackageTools.package_name_to_filename(k.get_name(), '.uasset')) if hasattr(unreal, 'PackageTools') else k.get_name()
    a.modify(); c.modify(); c.set_static_mesh(new); c.set_material(0, mat)
    P(a.get_actor_label(), c.static_mesh.get_name(), [m.get_name() for m in c.get_materials()], k.get_name())
    if SAVE: P('SAVED', unreal.EditorLoadingAndSavingUtils.save_packages([k], False))
