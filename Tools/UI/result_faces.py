"""結果発表: 3位の「しょんぼり」の首を起こして顔を見せる / 顔に当たる光。lift(p, 角度) は元の値からやり直せない（重ねがけになる）ので1回だけ。"""
import unreal
from unreal import AnimationLibrary as AL
C='/Game/Doboroku/Characters/Result/'
def lift(p,deg):
    s=unreal.load_asset(C+'P%d/A_P%d_Rank3_SadIdle'%(p,p)); n=AL.get_num_frames(s)+1; c=s.controller
    c.open_bracket('lift',False)
    for b,d in deg.items():
        P,R,S=[],[],[]
        for i in range(n):
            t=AL.get_bone_pose_for_frame(s,b,min(i,n-1),False); r=t.rotation.rotator(); r=unreal.Rotator(roll=r.roll+d,pitch=r.pitch,yaw=r.yaw)
            P.append(t.translation); R.append(r.quaternion()); S.append(t.scale3d)
        ok=c.set_bone_track_keys(b,P,R,S,False)
    c.close_bracket(False); return n,ok
def shots(A,tag,fov=13.0,out='C:/Users/kinosita/AppData/Local/Temp/claude/s/552174449324/scratchpad/face/'):
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); cam=A['ResultCamera'].get_actor_location()
    ca=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SceneCapture2D,cam); k=ca.capture_component2d
    rt=unreal.RenderingLibrary.create_render_target2d(w,520,620,unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB); k.texture_target=rt; k.set_editor_property('capture_source',unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR); k.set_editor_property('fov_angle',fov); k.set_editor_property('capture_every_frame',False); k.set_editor_property('always_persist_rendering_state',True)
    for i in range(1,5):
        q=A['CharacterSlot_%d'%i].get_actor_location()+unreal.Vector(0,0,115); ca.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(cam,q),False)
        for _ in range(6): k.capture_scene()
        unreal.RenderingLibrary.export_render_target(w,rt,out,'%s_%d.png'%(tag,i))
    ca.destroy_actor()
