"""Request 53 (2026-09-28): shortest paths from the 4 lanes if gate A (Obstacle_<crs>_00/01/02) moved by SHIFT more
along the road, WITHOUT moving anything (host python, uses s_shortest.py on s_obstacles_now.json).

    python Tools/Race/gateA_what_if.py Mud -150
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_shortest as SS  # noqa: E402
from s_design import centre  # noqa: E402
import json  # noqa: E402


def override(crs, shift):
    items = json.load(open(os.path.join(SS.OUT, "s_obstacles_now.json")))
    ov = {}
    for o in items:
        if o["label"] in ("Obstacle_%s_00" % crs, "Obstacle_%s_01" % crs, "Obstacle_%s_02" % crs):
            x = o["loc"][0]
            ov[o["label"]] = (shift, float(centre(x + shift) - centre(x)))
    return ov


if __name__ == "__main__":
    crs, shift = sys.argv[1], float(sys.argv[2])
    ov = override(crs, shift)
    print(crs, "shift", shift, {k: (round(v[0]), round(v[1])) for k, v in ov.items()})
    SS.lengths(crs, ov)
