# 2026-12-24: on 16:10 screens the grey floor showed under the backdrop of the result screen. Safe to run again.
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/L_Result')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    n = a.get_actor_label()
    if n == 'ResultBackground':
        a.modify(); a.set_actor_location(unreal.Vector(2600, 0, 95), False, False); a.set_actor_scale3d(unreal.Vector(47, 83.5, 1)); k = a.get_outermost()
    elif n == 'ResultFloor':
        a.modify(); a.set_actor_location(unreal.Vector(600, 0, -3200), False, False)
unreal.log_warning('BACKDROP %s' % unreal.EditorLoadingAndSavingUtils.save_packages([k], False))
