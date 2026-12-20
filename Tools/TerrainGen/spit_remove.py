"""Remove the sand spit that ran from the goal peninsula to the breakwater (2026-09-25). Host python.

Input  spit_remove_backup.json (landscape heights of the region, read in the editor with get_height_in_region),
       town_fill_plan_all_mask.json (which cells carry the town tiles)
Output spit_remove_new.json (heights to write back with set_height_in_region)

Every vertex above KEEP_ABOVE that is not under the town tiles is lowered towards SEA_FLOOR. The drop starts KEEP
from the tiled edge and reaches the sea floor RAMP further out, like the other coasts. Heights only ever go down.
Undo: write spit_remove_backup.json back.

    python spit_remove.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SEA_FLOOR = -650.0
KEEP_ABOVE = -300.0
KEEP = 100.0
RAMP = 700.0
LAND_X0 = -100800.0      # world x/y of landscape vertex 0
STEP = 100.0


def main():
    b = json.load(open(os.path.join(HERE, "spit_remove_backup.json")))
    m = json.load(open(os.path.join(HERE, "town_fill_plan_all_mask.json")))
    sx, sy, h = b["sx"], b["sy"], b["h"]

    def tiled(i, j):
        x, y = LAND_X0 + (b["x0"] + i) * STEP, LAND_X0 + (b["y0"] + j) * STEP
        mi, mj = int((x - m["x0"]) / m["res"]), int((y - m["y0"]) / m["res"])
        if 0 <= mi < m["w"] and 0 <= mj < m["h"]:
            return m["m"][mj * m["w"] + mi] == "2"
        return False

    # chamfer distance (in vertices x3) to the nearest tiled vertex
    big = 10 ** 9
    d = [0 if tiled(k % sx, k // sx) else big for k in range(sx * sy)]
    for passes in (range(sx * sy), range(sx * sy - 1, -1, -1)):
        for k in passes:
            i, j = k % sx, k // sx
            for di, dj, c in ((-1, 0, 3), (0, -1, 3), (-1, -1, 4), (1, -1, 4)) if passes.step == 1 else \
                    ((1, 0, 3), (0, 1, 3), (1, 1, 4), (-1, 1, 4)):
                ii, jj = i + di, j + dj
                if 0 <= ii < sx and 0 <= jj < sy and d[jj * sx + ii] + c < d[k]:
                    d[k] = d[jj * sx + ii] + c
    out, changed, lowest = list(h), 0, 0.0
    for k in range(sx * sy):
        z = h[k]
        if z <= KEEP_ABOVE or d[k] == 0:
            continue
        dist = d[k] / 3.0 * STEP
        t = max(0.0, min(1.0, (dist - KEEP) / RAMP))
        t = t * t * (3 - 2 * t)
        nz = z + (SEA_FLOOR - z) * t
        if nz < z - 0.5:
            out[k] = round(nz, 2)
            changed += 1
            lowest = max(lowest, z - nz)
    json.dump({"x0": b["x0"], "y0": b["y0"], "sx": sx, "sy": sy, "h": out},
              open(os.path.join(HERE, "spit_remove_new.json"), "w"))
    print("vertices lowered", changed, "max drop", round(lowest))
    # ascii check: # still above water, . under water
    for j in range(sy - 1, -1, -6):
        print("".join("#" if out[j * sx + i] > -150 else ("t" if d[j * sx + i] == 0 else ".") for i in range(0, sx, 3)))


if __name__ == "__main__":
    main()
