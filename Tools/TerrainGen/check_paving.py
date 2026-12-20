"""Overlap / isolation check for blocks_plan.json paving (roads 1500x1500, sidewalks 300x1500, tunnel roads)."""
import json, math
d = json.load(open('blocks_plan.json')); cells = json.load(open('hm505_cells.json'))
def rect(x, y, yaw, w, h):          # w along local X, h along local Y
    r = math.radians(yaw); ax, ay, bx, by = math.cos(r), math.sin(r), -math.sin(r), math.cos(r)
    return [(x + sx*ax*w/2 + sy*bx*h/2, y + sx*ay*w/2 + sy*by*h/2) for sx, sy in ((-1,-1), (1,-1), (1,1), (-1,1))]
def overlap(p, q, eps=40):          # SAT; eps tolerates edge contact
    for poly in (p, q):
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i+1) % 4]
            nx, ny = y2-y1, x1-x2; L = math.hypot(nx, ny); nx, ny = nx/L, ny/L
            a = [px*nx+py*ny for px, py in p]; b = [px*nx+py*ny for px, py in q]
            if max(a) - eps <= min(b) or max(b) - eps <= min(a): return False
    return True
def yaw_of_dir(dx, dy): return math.degrees(math.atan2(dy, dx)) - 90
items = [("road", i, rect(t["x"], t["y"], t["yaw"], 1500, 1500)) for i, t in enumerate(d["streets"])]
items += [("tunnel", i, rect(t["x"], t["y"], yaw_of_dir(t["dir"][0], t["dir"][1]), 1500, 1530)) for i, t in enumerate(d["tunnel_roads"])]
items += [("walk", i, rect(t["x"], t["y"], t["yaw"], 300, 1500)) for i, t in enumerate(d["sidewalks"])]
bad = []
for i in range(len(items)):
    for j in range(i+1, len(items)):
        (ka, ia, pa), (kb, ib, pb) = items[i], items[j]
        if overlap(pa, pb): bad.append((ka, ia, kb, ib))
print("overlaps", len(bad))
from collections import Counter; print(Counter((a, b) for a, _, b, _ in bad))
cell_hits = [(k, i) for k, i, p in items for ci, c in enumerate(cells) if overlap(p, rect(c[0], c[1], 0, 3000 if ci in (0, 27) else 2400, 3000 if ci in (0, 27) else 2400), eps=0)]
print("on cells", cell_hits)
# isolated road tiles: no other road tile edge-adjacent
roads = [(k, i, p) for k, i, p in items if k != "walk"]
iso = []
for k, i, p in roads:
    grown = [(x + (x - sum(q[0] for q in p)/4)*0.08, y + (y - sum(q[1] for q in p)/4)*0.08) for x, y in p]
    if not any(overlap(grown, q, eps=0) for k2, i2, q in roads if (k2, i2) != (k, i)): iso.append((k, i))
print("isolated", iso)
json.dump({"overlaps": bad, "cells": cell_hits, "isolated": iso}, open('paving_check.json', 'w'))
