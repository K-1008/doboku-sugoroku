# 2026-12-24: the two retaining wall panels are narrower at the top, which left a V shaped gap between them.
# Makes both a little wider and puts them side by side. Run as a commandlet (the actors are external packages).
import unreal, os
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/Doboroku_Main')
W = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
P = {'Facility_RetainingWall': (36076.460635, 19356.543732, 148.0), 'Facility_RetainingWall_2': (38133.835012, 18594.278985, 148.0)}
for n, p in P.items():
    a = W[n]; a.modify()
    a.set_actor_location(unreal.Vector(*p), False, False); a.set_actor_scale3d(unreal.Vector(0.46, 1, 1.35))
    k = a.get_package(); print('WALL', n, k.get_name(), 'saved', unreal.EditorLoadingAndSavingUtils.save_packages([k], False))
