# 2026-12-24: the 91 scattered SM_Tree_07 are trees without a single leaf (all of them out on the mountains; the ones next to the start were bushes, see bare_bushes_to_leafy.py).
# Same height as SM_Tree_01, so only the mesh changes. Run as a commandlet; add "-treesave" to write (no game may be running).
import unreal, sys
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
SAVE = '-treesave' in unreal.SystemLibrary.get_command_line()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/Doboroku_Main')
pk = unreal.load_package('/Game/__ExternalActors__/Maps/Doboroku_Main/0/E6/N2CNDQYNLJ6XRAAQIDWFRJ')
new = unreal.load_asset('/Game/BluBlu/FreeLowpolyPack/Models/SM_Tree_01')
t1 = unreal.load_asset('/Game/Doboroku/Map/Foliage/FT_Tree_01'); t7 = unreal.load_asset('/Game/Doboroku/Map/Foliage/FT_Tree_07')
mats = t1.get_editor_property('override_materials')
C = [o for o in unreal.ObjectIterator(unreal.FoliageInstancedStaticMeshComponent) if o.static_mesh and o.static_mesh.get_name() == 'SM_Tree_07' and o.get_owner() and o.get_owner().get_package() == pk]
P('components', len(C), [c.get_instance_count() for c in C])
t7.modify(); t7.set_editor_property('mesh', new); t7.set_editor_property('override_materials', mats)
C = [o for o in unreal.ObjectIterator(unreal.FoliageInstancedStaticMeshComponent) if o.get_owner() and o.get_owner().get_package() == pk]
for c in C:
    if c.static_mesh and c.static_mesh.get_name() == 'SM_Tree_07':
        n = c.get_instance_count(); c.modify(); c.set_static_mesh(new); c.set_editor_property('override_materials', mats)
        P('swapped', n, '->', c.get_instance_count())
for c in C: P(c.static_mesh.get_name() if c.static_mesh else None, c.get_instance_count(), [m.get_name() if m else None for m in c.get_materials()])
if SAVE: P('SAVED', unreal.EditorLoadingAndSavingUtils.save_packages([t7.get_package(), pk], False))
