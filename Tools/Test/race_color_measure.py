"""Screen colour measurement for the race level (2026-09-26, RaceCourse phase 2 item 5 / 6).

Editor side (PIE on Lvl_RaceTest, time frozen):
    import race_color_measure as M
    M.pose(x, y, yaw)                          # teleport the human vehicle, call shoot() in a LATER call
    M.shoot("label", [("snowman", actor_or_point, shrink), ...])
shoot() projects each target to the screen (an actor: its bounds box shrunk to the central `shrink` part;
a (x, y, z, half) tuple: a square of +-half UU on the ground), writes Saved/race_color/<label>.json with the
pixel rectangles and takes a HighResShot 1. Then on the host:
    python Tools/Test/race_color_measure.py <label>
prints the mean RGB (0-255, sRGB as shown on screen) inside every rectangle.
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_color")
SHOTS = os.path.join(os.path.dirname(OUT), "Screenshots", "WindowsEditor")

try:
    import unreal
except ImportError:
    unreal = None

if unreal:
    def _w():
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()

    def human():
        acts = unreal.GameplayStatics.get_all_actors_of_class(_w(), unreal.Actor)
        return next(v for v in acts if v.get_class().get_name() in ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
                    and not v.get_editor_property("bIsCPU"))

    def pose(x, y, yaw):
        h = human()
        h.set_actor_location_and_rotation(unreal.Vector(x, y, 160), unreal.Rotator(pitch=0, yaw=yaw, roll=0), False, True)

    def park_cpus(y):
        """move the CPU vehicles behind the start (x -1300) so they stay out of the measured patches"""
        acts = unreal.GameplayStatics.get_all_actors_of_class(_w(), unreal.Actor)
        for i, v in enumerate(a for a in acts if a.get_class().get_name() in ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
                              and a.get_editor_property("bIsCPU")):
            v.set_actor_location_and_rotation(unreal.Vector(-1300, y - 600 + 600 * i, 160), unreal.Rotator(pitch=0, yaw=0, roll=0), False, True)

    def _proj(pc, p):
        r = unreal.GameplayStatics.project_world_to_screen(pc, unreal.Vector(*p), False)
        ok, v = (r[0], r[1]) if isinstance(r, tuple) else (True, r)
        return (v.x, v.y) if ok else None

    def shoot(label, targets):
        w = _w()
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        vs = unreal.WidgetLayoutLibrary.get_viewport_size(w)
        rects = {}
        for name, t, s in targets:
            if isinstance(t, tuple):
                x, y, z, half = t
                pts = [(x + dx, y + dy, z) for dx in (-half, half) for dy in (-half, half)]
            else:
                o, e = t.get_actor_bounds(True)
                pts = [(o.x + sx * e.x * s, o.y + sy * e.y * s, o.z + sz * e.z * s)
                       for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            sp = [q for q in (_proj(pc, p) for p in pts) if q]
            if not sp:
                continue
            rects[name] = [min(q[0] for q in sp), min(q[1] for q in sp), max(q[0] for q in sp), max(q[1] for q in sp)]
        os.makedirs(OUT, exist_ok=True)
        before = set(os.listdir(SHOTS)) if os.path.isdir(SHOTS) else set()
        json.dump({"viewport": [vs.x, vs.y], "rects": rects, "before": sorted(before)}, open(os.path.join(OUT, label + ".json"), "w"))
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
        return rects


def analyze(label):
    from PIL import Image
    import numpy as np
    d = json.load(open(os.path.join(OUT, label + ".json")))
    new = sorted(set(os.listdir(SHOTS)) - set(d["before"]))
    if not new:
        print("no new screenshot yet")
        return
    img = Image.open(os.path.join(SHOTS, new[-1])).convert("RGB")
    a = np.asarray(img).astype(float)
    sx, sy = img.size[0] / d["viewport"][0], img.size[1] / d["viewport"][1]
    print(label, new[-1], img.size)
    for name, (x0, y0, x1, y1) in d["rects"].items():
        X0, Y0, X1, Y1 = int(max(0, x0 * sx)), int(max(0, y0 * sy)), int(min(img.size[0], x1 * sx)), int(min(img.size[1], y1 * sy))
        if X1 <= X0 or Y1 <= Y0:
            print("  %-14s offscreen" % name)
            continue
        m = a[Y0:Y1, X0:X1].reshape(-1, 3).mean(axis=0)
        print("  %-14s rect(%d,%d)-(%d,%d)  mean RGB = (%.0f, %.0f, %.0f)" % (name, X0, Y0, X1, Y1, m[0], m[1], m[2]))
    img.crop((0, 0, img.size[0], img.size[1])).resize((img.size[0] // 3, img.size[1] // 3)).save(os.path.join(OUT, label + "_small.png"))


if __name__ == "__main__" and not unreal:
    analyze(sys.argv[1])
