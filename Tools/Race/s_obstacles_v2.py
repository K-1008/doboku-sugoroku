"""S-course obstacles v2 (2026-09-27, morning request 6b). Host python (numpy): writes Saved/race_course/s_obst_v2.json.

    python Tools/Race/s_obstacles_v2.py
Gates = plan C of 作業3 (3 rocks x4.21 per gate, outer gap 1800, hints fire at vehicle X 800 -> -1500, 5300 -> +800,
7200 -> +1500). Added: 3 rocks (x2.5) flush with the wall on the side AWAY from the CPU's current target lateral
offset (so the CPU needs no extra steering), each with a hint holding that same target. Course-local coordinates.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_design as S

HINT_HALF = 900.0
GATES = [(3036, 2202, 4000), (3564, 1353, 4000), (4092, 504, 4000), (9464, 2798, 8500), (8936, 3647, 8500), (8408, 4496, 8500)]  # plan C world-local (x, y), gate centre x
GATE_SCALE = 4.21
ADD_SCALE = 2.5
ROCK_HALF_ACROSS = 101.0          # BP_RaceObstacle_Rock collision half extent Y at scale 1
ADDED = [(1600.0, +1), (6500.0, -1), (10500.0, -1)]          # (x, wall side)
# hints: (box centre x on the centre line, SafeOffset)
HINTS = [(800 + HINT_HALF, -1500.0), (5300 + HINT_HALF, 800.0), (7200 + HINT_HALF, 1500.0),
         (1500.0, -1500.0), (6250.0, 800.0), (10200.0, 1500.0)]


def pt(x, d):
    p = S.offset_curve(d, [x])[0]
    return [round(float(p[0]), 1), round(float(p[1]), 1)]


def main():
    rocks = [dict(loc=[x, y], yaw=round(float(S.road_yaw_deg(g)), 2), scale=GATE_SCALE) for x, y, g in GATES]
    for x, side in ADDED:
        d = side * (S.HALF - ROCK_HALF_ACROSS * ADD_SCALE)
        rocks.append(dict(loc=pt(x, d), yaw=round(float(S.road_yaw_deg(x)), 2), scale=ADD_SCALE, d=d))
    hints = [dict(loc=pt(x, 0.0), yaw=round(float(S.road_yaw_deg(x)), 2), safe=off) for x, off in HINTS]
    out = dict(rocks=rocks, hints=hints)
    json.dump(out, open(os.path.join(S.OUT, "s_obst_v2.json"), "w"), indent=1)
    for r in rocks: print("rock", r)
    for h in hints: print("hint", h)


if __name__ == "__main__":
    main()
