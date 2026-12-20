"""Find a new spot for Town_House_center_33 + HouseLot_center_33 so the riverside road can run north to
Town_Street_095 (2026-09-25). Host python.

The lot's back corner (and half the house) stand in the road's corridor. Search positions near the old one and two
headings (lot front to the old street, or to the new riverside road) for a lot rectangle that hits no house, lot,
building, street / footway piece, board cell or water and keeps clear of the road corridor.

    python house33_move.py
"""
import json
import math
import os

import pave_seams as PS
import road_ends as R
import town_fill as T

HERE = os.path.dirname(os.path.abspath(__file__))
P2, P3 = (5304.0, 10076.0), (5560.0, 19244.0)
ROAD_CLEAR = 900.0 + 100.0                 # road half width + a verge
LOT_W, LOT_D = 2509.0 + 400.0, 2315.0 + 400.0   # the house + a 200 margin (a Tight lot)
OLD = (6276.0, 15420.0)                    # lot bounds centre now
OWN = ("Town_House_center_33", "HouseLot_center_33")
SOFT = ("Band_", "Fill_", "Seam", "Town_Bush", "Town_Tree", "NYC_", "River_Tree")


def rect(cx, cy, yaw, hx, hy):
    return PS.corners(cx, cy, yaw, hx, hy)


def overlap(a, b):
    """separating axis test for two convex quads"""
    for poly in (a, b):
        for i in range(4):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % 4]
            nx, ny = y2 - y1, x1 - x2
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


def main():
    d = json.load(open(os.path.join(HERE, "seam_dump.json")))
    gz = T.ground_sampler(json.load(open(os.path.join(HERE, "ground_all.json"))))
    obst = []
    for b in d["block"]:
        if not b[0].startswith(OWN) and not b[0].startswith(SOFT):
            obst.append((b[0], rect(*b[1:6])))
    for c in d["cover"]:
        if not c[0].startswith(SOFT) and not c[0].startswith(OWN):
            obst.append((c[0], rect(*c[2:7])))
    L = math.hypot(P3[0] - P2[0], P3[1] - P2[1])
    ux, uy = (P3[0] - P2[0]) / L, (P3[1] - P2[1]) / L
    road_yaw = math.degrees(math.atan2(uy, ux))
    corridor = rect(0.5 * (P2[0] + P3[0]), 0.5 * (P2[1] + P3[1]), road_yaw, L / 2 + 1500, ROAD_CLEAR)
    cands = []
    for yaw in (53.3, road_yaw + 90.0 + 180.0):          # front to the old street / to the riverside road
        for dx in range(-4600, 4601, 200):
            for dy in range(-4600, 4601, 200):
                cx, cy = OLD[0] + dx, OLD[1] + dy
                q = rect(cx, cy, yaw, LOT_D / 2, LOT_W / 2)
                if overlap(q, corridor):
                    continue
                if any(math.hypot(c[0] - cx, c[1] - cy) < 1300 + 2300 for c in d["cells"]):
                    continue
                zs = [gz(x, y) for x, y in q + [(cx, cy)]]
                if any(z is None or z < -40 for z in zs):
                    continue
                hit = next((n for n, o in obst if overlap(q, o)), None)
                if hit:
                    continue
                cands.append((math.hypot(dx, dy), yaw, cx, cy))
    cands.sort()
    print(len(cands), "spots")
    for c in cands[:8]:
        print("move %5d  yaw %6.1f  centre (%d, %d)" % c)
    json.dump([list(c) for c in cands[:20]], open(os.path.join(HERE, "house33_spots.json"), "w"))


if __name__ == "__main__":
    main()


def street_spots(lot_w=3190.0, lot_d=3008.0, front_gap=1051.0):
    """lot positions along every street tile's flanks, lot front to the street like the old lot (front edge
    front_gap from the tile centre), nearest to the old spot first"""
    d = json.load(open(os.path.join(HERE, "seam_dump.json")))
    gz = T.ground_sampler(json.load(open(os.path.join(HERE, "ground_all.json"))))
    P = json.load(open(os.path.join(HERE, "road_ends_dump.json")))
    streets = [p for p in P if p[1] == "street" and not p[8]]
    obst = []
    for b in d["block"]:
        if not b[0].startswith(OWN) and not b[0].startswith(SOFT):
            obst.append((b[0], rect(*b[1:6])))
    for c in d["cover"]:
        if not c[0].startswith(SOFT) and not c[0].startswith(OWN):
            obst.append((c[0], rect(*c[2:7])))
    for p in P:
        obst.append((p[0], rect(*p[2:7])))
    rad = [(n, q, sum(q[i][0] for i in range(4)) / 4, sum(q[i][1] for i in range(4)) / 4,
            max(math.hypot(x - sum(q[i][0] for i in range(4)) / 4, y - sum(q[i][1] for i in range(4)) / 4) for x, y in q))
           for n, q in obst]
    L = math.hypot(P3[0] - P2[0], P3[1] - P2[1])
    ux, uy = (P3[0] - P2[0]) / L, (P3[1] - P2[1]) / L
    corridor = rect(0.5 * (P2[0] + P3[0]), 0.5 * (P2[1] + P3[1]), math.degrees(math.atan2(uy, ux)), L / 2 + 1500, ROAD_CLEAR)
    lr = math.hypot(lot_w, lot_d) / 2
    out = []
    for s in streets:
        if s[2] < 3500:                                    # left map only
            continue
        r = math.radians(s[4])
        for nx, ny in ((math.cos(r), math.sin(r)), (-math.cos(r), -math.sin(r)), (-math.sin(r), math.cos(r)), (math.sin(r), -math.cos(r))):
            # a flank: no street tile right next to this side
            if any(R.inside(q, s[2] + nx * 1000, s[3] + ny * 1000, 0) for q in streets if q is not s):
                continue
            for slide in (-600.0, 0.0, 600.0):
                tx, ty = -ny, nx
                cx = s[2] + nx * (front_gap + lot_d / 2) + tx * slide
                cy = s[3] + ny * (front_gap + lot_d / 2) + ty * slide
                yaw = math.degrees(math.atan2(-ny, -nx))
                q = rect(cx, cy, yaw, lot_d / 2, lot_w / 2)
                if overlap(q, corridor):
                    continue
                if any(math.hypot(c[0] - cx, c[1] - cy) < 1300 + lr for c in d["cells"]):
                    continue
                zs = [gz(x, y) for x, y in q + [(cx, cy)]]
                if any(z is None or z < -40 for z in zs) or max(zs) - min(zs) > 150:
                    continue
                if any(math.hypot(ox - cx, oy - cy) < orr + lr and overlap(q, oq) for n, oq, ox, oy, orr in rad):
                    continue
                out.append((round(math.hypot(cx - OLD[0], cy - OLD[1])), round(yaw, 1), round(cx), round(cy), s[0]))
    out.sort()
    for o in out[:10]:
        print("dist %6d yaw %6.1f centre (%d, %d) on %s" % o)
    json.dump(out[:20], open(os.path.join(HERE, "house33_spots.json"), "w"))
    return out


def street_spots2(lot_w=2700.0, lot_d=2700.0, front_gap=1070.0):
    """like street_spots but every placed thing is an obstacle (obstacle_dump.json), not just the known buildings"""
    d = json.load(open(os.path.join(HERE, "seam_dump.json")))
    gz = T.ground_sampler(json.load(open(os.path.join(HERE, "ground_all.json"))))
    P = json.load(open(os.path.join(HERE, "road_ends_dump.json")))
    streets = [p for p in P if p[1] == "street" and not p[8]]
    soft = ("Town_Tree", "Town_Bush", "NYC_", "Edge_Bush", "River_Tree")
    obst = []
    for o in json.load(open(os.path.join(HERE, "obstacle_dump.json"))):
        if o[0].startswith(OWN) or o[0].startswith(soft):
            continue
        q = rect(*o[1:6])
        cx = sum(x for x, _ in q) / 4
        cy = sum(y for _, y in q) / 4
        obst.append((o[0], q, cx, cy, max(math.hypot(x - cx, y - cy) for x, y in q)))
    L = math.hypot(P3[0] - P2[0], P3[1] - P2[1])
    ux, uy = (P3[0] - P2[0]) / L, (P3[1] - P2[1]) / L
    corridor = rect(0.5 * (P2[0] + P3[0]), 0.5 * (P2[1] + P3[1]), math.degrees(math.atan2(uy, ux)), L / 2 + 1500, ROAD_CLEAR)
    lr = math.hypot(lot_w, lot_d) / 2
    out = []
    for s in streets:
        r = math.radians(s[4])
        for nx, ny in ((math.cos(r), math.sin(r)), (-math.cos(r), -math.sin(r)), (-math.sin(r), math.cos(r)), (math.sin(r), -math.cos(r))):
            if any(R.inside(q, s[2] + nx * 1000, s[3] + ny * 1000, 0) for q in streets if q is not s):
                continue
            for slide in (-600.0, -300.0, 0.0, 300.0, 600.0):
                tx, ty = -ny, nx
                cx = s[2] + nx * (front_gap + lot_d / 2) + tx * slide
                cy = s[3] + ny * (front_gap + lot_d / 2) + ty * slide
                yaw = math.degrees(math.atan2(-ny, -nx))
                q = rect(cx, cy, yaw, lot_d / 2, lot_w / 2)
                if overlap(q, corridor):
                    continue
                if any(math.hypot(c[0] - cx, c[1] - cy) < 1300 + lr for c in d["cells"]):
                    continue
                zs = [gz(x, y) for x, y in q + [(cx, cy)]]
                if any(z is None or z < -40 for z in zs) or max(zs) - min(zs) > 150:
                    continue
                if any(math.hypot(ox - cx, oy - cy) < orr + lr and overlap(q, oq) for n, oq, ox, oy, orr in obst):
                    continue
                out.append((round(math.hypot(cx - OLD[0], cy - OLD[1])), round(yaw, 1), round(cx), round(cy), s[0]))
    out.sort()
    for o in out[:10]:
        print("dist %6d yaw %6.1f centre (%d, %d) on %s" % o)
    json.dump(out[:20], open(os.path.join(HERE, "house33_spots.json"), "w"))
    return out
