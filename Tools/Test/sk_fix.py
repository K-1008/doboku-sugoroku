"""Characters imported 1 cm tall: keep the imported normals (recomputing breaks tiny triangles) and add LODs. 2026-12-23
One mesh per tick, so the call returns at once. run("normals"). Do NOT use run("lods"): the reducer makes long spikes on these 1 cm meshes; S["log"] tells what is done.
NOTE regenerate_lod saves the package by itself."""
import time, unreal
CH = "/Game/Characters/"
RES = ["/Game/Doboroku/Characters/Result/P%d/SK_Result_P%d" % (i, i) for i in (1, 2, 3, 4)]
NPC = ["/Game/Doboroku/NPC/%s/SK_%s" % (n, n) for n in ("Girl", "Boy", "Woman", "Man", "Man2", "OldWoman", "OldWoman2", "OldMan")]
PIECE = [CH + p for p in ("blue/ConstructionWorker/Walking", "blue/idle/Breathing_Idle", "green/ConstructionWorker_v2/Walking__4_",
         "green/idle/Standing_Idle", "red/ConstructionWorker_v2/Walking__3_", "red/idle/Breathing_Idle__1_",
         "yellow/ConstructionWorker/Standard_Walk", "yellow/idle/Idle", "green/swim/Swim_P4", "red/swim/Swim_Red",
         "blue/swim/Swim_P2", "yellow/swim/Swim_P3", "red/ConstructionWorker/Walking__2_", "green/ConstructionWorker/Walking__1_")]
ALL = PIECE + RES + NPC
S = {"log": [], "job": [], "h": None}


def run(what, paths=None):
    S.update(log=[], job=[(what, p) for p in (paths or ALL)], done=False)
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def _tick(dt):
    if not S["job"]:
        unreal.unregister_slate_post_tick_callback(S["h"]); S["done"] = True; return
    what, p = S["job"].pop(0)
    try:
        t = time.time(); K = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); m = unreal.load_asset(p); m.modify()
        if what == "normals":
            for i in range(K.get_lod_count(m) if K.get_lod_count(m) == 1 else 1):
                b = K.get_lod_build_settings(m, i)
                b.set_editor_property("recompute_normals", False); b.set_editor_property("recompute_tangents", False)
                K.set_lod_build_settings(m, i, b)
            r = not K.get_lod_build_settings(m, 0).get_editor_property("recompute_normals")
        else:
            r = K.regenerate_lod(m, 4, True, False)
        s = unreal.EditorAssetLibrary.save_loaded_asset(m, False)
        S["log"].append((p.split("/")[-1], r, s, [K.get_num_verts(m, i) for i in range(K.get_lod_count(m))], round(time.time() - t, 1)))
    except Exception as e:  # noqa
        S["log"].append((p, repr(e)[:150]))
