"""結果発表の顔に正面からの光を当てる（L_Result の ResultFillLight だけを変えて保存）"""
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/L_Result')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label()=='ResultFillLight':
        l=a.get_components_by_class(unreal.LightComponentBase)[0]; a.modify(); a.set_actor_rotation(unreal.Rotator(pitch=6,yaw=-12,roll=0),False); l.set_intensity(4.5); l.set_light_color(unreal.LinearColor(1.0,0.96,0.92),True)
        unreal.log_warning('RLIGHT %s %s'%(unreal.EditorLoadingAndSavingUtils.save_packages([a.get_outermost()],False),a.get_actor_rotation()))
