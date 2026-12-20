"""Landscape heights on a regular grid, for host-side planners (2026-09-24).

    import ground_dump; ground_dump.dump("ground_left.json", 3000, -26000, 50000, 26000, 200)
writes {"x0","y0","step","w","h","z":[row-major, None where no landscape]}
"""
import json
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))


def dump(name, x0, y0, x1, y1, step):
    w = int((x1 - x0) / step) + 1
    h = int((y1 - y0) / step) + 1
    zs = []
    for j in range(h):
        y = y0 + j * step
        for i in range(w):
            r = unreal.LandscapeService.get_height_at_location("Landscape", x0 + i * step, y)
            zs.append(round(r.height, 1) if r.valid else None)
    json.dump({"x0": x0, "y0": y0, "step": step, "w": w, "h": h, "z": zs}, open(os.path.join(HERE, name), "w"))
    return w, h
