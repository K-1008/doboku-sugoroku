import unreal, collections, traceback
L=[]
try:
    les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ar=unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path("/Game/Characters",True):
        c=str(a.asset_class_path.asset_name)
        if c=="SkeletalMesh":
            m=a.get_asset(); b=m.get_bounds(); sk=m.get_editor_property("skeleton")
            L.append(f"SK {a.package_name} skel={sk.get_path_name()} ext={[round(x) for x in b.box_extent.to_tuple()]} org={[round(x) for x in b.origin.to_tuple()]} mats={[str(x.material_interface.get_path_name()) if x.material_interface else None for x in m.materials]}")
        elif c=="AnimSequence":
            s=a.get_asset(); L.append(f"AN {a.package_name} len={s.get_play_length():.2f} skel={s.get_editor_property('skeleton').get_name() if s.get_editor_property('skeleton') else None}")
    les.load_level("/Game/Maps/L_Result"); 
    for act in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        for c in act.get_components_by_class(unreal.SkeletalMeshComponent):
            m=c.get_skeletal_mesh_asset() if hasattr(c,'get_skeletal_mesh_asset') else None
            L.append(f"RES {act.get_name()} {m.get_path_name() if m else None} scale={c.get_world_scale()}")
    les.load_level("/Game/Maps/Doboroku_Main")
    cnt=collections.Counter()
    for act in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        for c in act.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh
            if not m: continue
            n=c.get_instance_count() if isinstance(c,unreal.InstancedStaticMeshComponent) else 1
            cnt[m.get_path_name()]+=n
    for k,v in cnt.most_common(400):
        s=k.lower()
        if any(w in s for w in ("tree","fir","pine","bush","foliage","flower","grass","tunnel","house","hill","mount","ft_","cloud","fence","apartment")): 
            m=unreal.load_asset(k); b=m.get_bounding_box(); L.append(f"MAP {v} {k} tris={m.get_num_triangles(0)} size={[round(q-p) for p,q in zip(b.min.to_tuple(),b.max.to_tuple())]}")
except Exception: L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir()+"ChatRoles/minigame4/probe.txt","w",encoding="utf-8").write("\n".join(L))
