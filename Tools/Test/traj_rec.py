"""Per-frame race trajectory recorder (2026-09-27, RaceCourse phase 3B step 3).

    import traj_rec as T
    T.arm("before")        # records every vehicle each frame on Lvl_RaceTest; CPU speed factor pinned to 0.9
    ...                    # run a race series (board -> race), wait for it to end
    T.save()               # Saved/race_course/traj_<label>.json
    python Tools/Test/traj_rec.py compare before after     # host: per surface / vehicle, |dY| at equal X
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
VEH = ("BP_Bulldozer_C", "BP_DumpTruck_C", "BP_RoadRoller_C", "BP_WheelLoader_C")
SPEED = 0.9

try:
    import unreal
except ImportError:
    unreal = None

if unreal:
    R = globals().setdefault("R", {"h": None})

    def _tick(dt):
        try:
            w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
            if not w or not w.get_name().endswith("Lvl_RaceTest"):
                return
            gs = unreal.GameplayStatics.get_game_state(w)
            if not gs:
                return
            surf = str(gs.get_editor_property("FieldSurface"))
            if surf not in R["surfaces"]:
                return
            rows = R["data"].setdefault(surf, {})
            for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if v.get_class().get_name() not in VEH:
                    continue
                i = v.get_editor_property("PlayerIndex")
                if v.get_editor_property("bIsCPU") and abs(v.get_editor_property("CpuSpeedFactor") - SPEED) > 1e-6:
                    unreal.DoborokuDebugLibrary.set_property_by_name(v, "CpuSpeedFactor", str(SPEED))
                l = v.get_actor_location()
                rows.setdefault(str(i), []).append((round(l.x, 2), round(l.y, 2), round(v.get_actor_rotation().yaw, 3), round(dt, 5)))
                if R.get("shadow") and v.get_editor_property("bIsCPU"):
                    # values after this frame's CPU tick: steer actually used vs the OLD formula on the same inputs
                    try:
                        cy = v.get_editor_property("CourseCenterY"); ry = v.get_editor_property("CourseRoadYaw")
                        to = v.get_editor_property("TargetOffset"); st = v.get_editor_property("SteerInput")
                        R["shadow_rows"].append((surf, i, cy, ry, to, st, l.y, v.get_actor_rotation().yaw))
                    except Exception as e:
                        R["err"] = str(e)
        except Exception as e:
            R["err"] = str(e)

    def arm(label, surfaces=("Asphalt", "Snow"), shadow=False):
        disarm()
        R.update(label=label, surfaces=set(surfaces), data={}, err=None, shadow=shadow, shadow_rows=[])
        R["h"] = unreal.register_slate_post_tick_callback(_tick)

    def disarm():
        if R.get("h"):
            unreal.unregister_slate_post_tick_callback(R["h"])
            R["h"] = None

    def save():
        os.makedirs(OUT, exist_ok=True)
        p = os.path.join(OUT, "traj_%s.json" % R["label"])
        json.dump(R["data"], open(p, "w"))
        if R.get("shadow_rows"):
            json.dump(R["shadow_rows"], open(os.path.join(OUT, "shadow_%s.json" % R["label"]), "w"))
        return p, {s: {k: len(v) for k, v in d.items()} for s, d in R["data"].items()}, R.get("err")


def compare(a, b):
    import numpy as np
    A = json.load(open(os.path.join(OUT, "traj_%s.json" % a)))
    B = json.load(open(os.path.join(OUT, "traj_%s.json" % b)))
    for surf in sorted(set(A) & set(B)):
        for k in sorted(set(A[surf]) & set(B[surf])):
            pa, pb = np.array(A[surf][k]), np.array(B[surf][k])
            # moving part only (x strictly increasing), compare y and yaw at equal x
            def mono(p):
                keep = [0]
                for i in range(1, len(p)):
                    if p[i, 0] > p[keep[-1], 0] + 0.01:
                        keep.append(i)
                return p[keep]
            ma, mb = mono(pa), mono(pb)
            if len(ma) < 5 or len(mb) < 5:
                print(surf, k, "not moving (human?)", len(pa), len(pb))
                continue
            lo, hi = max(ma[0, 0], mb[0, 0]), min(ma[-1, 0], mb[-1, 0])
            xs = np.linspace(lo, hi, 2000)
            dy = np.interp(xs, ma[:, 0], ma[:, 1]) - np.interp(xs, mb[:, 0], mb[:, 1])
            dyaw = np.interp(xs, ma[:, 0], ma[:, 2]) - np.interp(xs, mb[:, 0], mb[:, 2])
            print("%-8s P%s frames %4d/%4d  x %.0f..%.0f  max|dY| %.2f  max|dYaw| %.3f  final x %.0f / %.0f"
                  % (surf, k, len(pa), len(pb), lo, hi, np.max(np.abs(dy)), np.max(np.abs(dyaw)), pa[-1, 0], pb[-1, 0]))


if __name__ == "__main__" and not unreal:
    compare(sys.argv[2], sys.argv[3])
