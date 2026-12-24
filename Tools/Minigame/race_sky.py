# 2026-12-24: the side away from the sun was almost black in the race (Lumen on). More sky light, no cost.
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Prototype/RaceSwap/Lvl_RaceSwap')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.SkyLight):
        c = a.get_component_by_class(unreal.SkyLightComponent); a.modify(); c.modify()
        c.set_editor_property('intensity', 2.4)
        k = a.get_package(); print('SKY', c.get_editor_property('intensity'), k.get_name(), unreal.EditorLoadingAndSavingUtils.save_packages([k], False))
