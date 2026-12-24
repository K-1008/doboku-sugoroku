"""Same camera, before/after of LOD work, in the editor viewport (nothing saved). 2026-12-23
start("before") -> status() -> files Saved/Screenshots/lod/<tag>_<k>.png"""
import os, unreal
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Saved/Screenshots/lod/"
VIEWS = [((42000, -16000, 15000), (-28, 140)), ((15000, 5000, 6000), (-20, 150)), ((30000, 10000, 9000), (-30, 100)), ((0, 0, 30000), (-30, 60))]
S = {}


def start(tag):
    os.makedirs(P, exist_ok=True)
    S.update(tag=tag, k=-1, task=None, wait=0, done=False)
    S["h"] = unreal.register_slate_post_tick_callback(_tick)


def _tick(dt):
    try:
        if S["task"] and not S["task"].is_task_done():
            return
        S["wait"] -= 1
        if S["wait"] > 0:
            return
        if S.get("moved"):
            S["moved"] = False
            S["task"] = unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, P + "%s_%d.png" % (S["tag"], S["k"]))
            S["wait"] = 5; return
        S["k"] += 1
        if S["k"] >= len(VIEWS):
            unreal.unregister_slate_post_tick_callback(S["h"]); S["done"] = True; return
        (l, r) = VIEWS[S["k"]]
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(*l), unreal.Rotator(pitch=r[0], yaw=r[1], roll=0))
        S["moved"] = True; S["wait"] = 60
    except Exception as e:  # noqa
        unreal.unregister_slate_post_tick_callback(S["h"]); S["done"] = repr(e)[:200]
