# Map inspection sweep (2026-09-26, order ①): the map is split into a 10x10 grid and every cell is photographed from
# the south at the game camera's angle, so each one can be checked for broken panels / seams / odd objects.
# Editor world only (not during PIE): uses topcap.cam (one reused SceneCapture2D).
#
#   import map_sweep as M; M.shoot(0, 20)   -> Saved/VibeUE/Captures/sweep_RC.png   (R = row 0..9 south->north, C = col)
import os
import unreal
import topcap

X0, X1 = -56000.0, 56000.0
Y0, Y1 = -36000.0, 34000.0
N = 10
H = 11000.0          # camera height above the tile centre
PITCH = -55.0
FOV = 50.0


def tile(i):
    r, c = divmod(i, N)
    tw, th = (X1 - X0) / N, (Y1 - Y0) / N
    # screen left = +X for the yaw-90 camera, so column 0 is the east (+X) edge
    cx = X1 - (c + 0.5) * tw
    cy = Y0 + (r + 0.5) * th
    return r, c, cx, cy


def ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def shoot(start=0, count=10, h=H):
    import math
    out = []
    for i in range(start, min(N * N, start + count)):
        r, c, cx, cy = tile(i)
        gz = max(0.0, ground(cx, cy))
        back = h / math.tan(math.radians(-PITCH))
        loc = unreal.Vector(cx, cy - back, gz + h)
        p = topcap.cam(loc, unreal.Rotator(pitch=PITCH, yaw=90.0, roll=0.0), f"sweep_{r}{c}", fov=FOV, w=1280, h=720)
        out.append(p)
    return out


# ---- PIE version (SceneCapture renders white here): move a borrowed show camera over each tile and HighResShot ----
SWEEP = globals().get("SWEEP", {"queue": [], "i": 0, "t": 0.0, "done": [], "handle": None})
SHOT_DIR = os.path.join(unreal.Paths.project_saved_dir(), "Screenshots", "WindowsEditor")


def _pie_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def _sweep_tick(dt):
    import time, math
    S = SWEEP
    if not S["queue"]:
        return
    now = time.time()
    w = _pie_world()
    if not w:
        return
    if S.get("stage") == "move" and now - S["t"] > 0.3:
        i = S["queue"][0]
        r, c, cx, cy = tile(i)
        gz = max(0.0, ground(cx, cy))
        back = S["h"] / math.tan(math.radians(-PITCH))
        cams = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_class().get_name() == "CameraActor"]
        cam = cams[-1]
        cam.set_actor_location_and_rotation(unreal.Vector(cx, cy - back, gz + S["h"]), unreal.Rotator(pitch=PITCH, yaw=90.0, roll=0.0), False, False)
        cam.camera_component.set_editor_property("field_of_view", FOV)
        cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
        unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(cam, 0.0)
        S["before"] = set(os.listdir(SHOT_DIR)) if os.path.isdir(SHOT_DIR) else set()
        S["stage"], S["t"] = "shoot", now
    elif S.get("stage") == "shoot" and now - S["t"] > 1.2:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
        S["stage"], S["t"] = "wait", now
    elif S.get("stage") == "wait" and now - S["t"] > 1.0:
        after = set(os.listdir(SHOT_DIR)) if os.path.isdir(SHOT_DIR) else set()
        new = sorted(after - S["before"])
        i = S["queue"].pop(0)
        r, c, _, _ = tile(i)
        if new:
            import shutil
            dst = os.path.join(unreal.Paths.project_saved_dir(), "VibeUE", "Captures", f"sweep_{r}{c}.png")
            shutil.copyfile(os.path.join(SHOT_DIR, new[-1]), dst)
            S["done"].append(dst)
        else:
            S["done"].append(f"MISSING {r}{c}")
        S["stage"], S["t"] = "move", now


def pie_sweep(tiles, h=H):
    """queue tiles (indices 0..99) for the PIE sweep; needs a running PIE"""
    import time
    SWEEP["queue"] = list(tiles)
    SWEEP["done"] = []
    SWEEP["h"] = h
    SWEEP["stage"], SWEEP["t"] = "move", time.time()
    if SWEEP.get("handle") is None:
        SWEEP["handle"] = unreal.register_slate_post_tick_callback(_sweep_tick)
