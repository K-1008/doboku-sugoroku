"""Plan the town residents next to the board cells the pieces walk past (host Python, no UE).

Inputs: ring_dump.json (ring_dump.py: ground height on rings around every cell) and
        ../TerrainGen/obstacle_dump.json (obstacle_dump.py: every placed thing as an oriented box).
Output: npc_plan.json, applied in the editor by place_npc.apply_plan().

    python plan_npc.py

Rules (user request 2026-09-26: "near the cells the players pass; not necessarily near the construction site")
- A resident stands 1900-2800 from a cell centre: close enough to be seen with the piece, outside the cell disc and
  the pieces' 2x2 cluster, and at least 1500 from the route line between cells.
- Never on a road / street / car lane / the pieces' walk (cars drive there), never in water, never within 300 of a
  building, prop, parked car or tree.
- The game camera looks from the south (-Y): the south side of a cell (between the camera and the piece) is avoided.
- Walkers pace back and forth along an arc of the same ring (every step obstacle-free).
- Construction speakers: the levee resident near cell 7 (the river), the water-gate resident east of cell 9 (the gate
  itself is west of cell 9, where there is no free ground; the speaker need not stand at the site, user 2026-09-26),
  the retaining-wall resident at the first of cells 1 / 3 / 2 with room (the wall is north of cells 1-2).
- Each speaker has a second resident (<Name>After) who says the "after" line once the facility is built: a different
  person standing further back (+Y, away from the camera), 600-1800 from the first (user request 2026-09-28).

    KEEP=1 python plan_npc.py   keeps every resident already in npc_plan.json and only adds missing speakers
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "ring_dump.json"), encoding="utf-8"))
OBS = json.load(open(os.path.join(HERE, "..", "TerrainGen", "obstacle_dump.json"), encoding="utf-8"))
CELLS = {int(k): v for k, v in R["cells"].items()}
ROUTE = [CELLS[i][:2] for i in sorted(CELLS)]

# surfaces a resident may stand on (flat paving, manholes, gravel / dirt decoration)
WALKABLE = ("Town_Sidewalk", "RM_Walk", "River_Walk", "RM_River_Walk", "Band_", "Fix_WalkGap", "Patch_Walk",
            "Center_Plaza", "NYC_Manhole", "Dirt_Deco", "Gravel_", "Paved_Connector_Walk", "RM_Path", "Lot_Base",
            "SF_ConvenienceStore_Apron", "SF_Bakery_Apron", "Town_Sidewalk_Ext", "Mark_", "Patch_Gravel")
# surfaces cars (or the pieces) use
FORBIDDEN = ("Town_Road", "Town_Street", "RM_Street", "Link_", "Strip_", "Paved_", "Town_Tunnel", "Route_",
             "Town_Dirt", "Fix_StreetGap", "Patch_Junction", "Patch_Circle")
IGNORE = ("Seam", "Fill_", "Resident_")
MARGIN = 300.0
ROAD_MARGIN = 350.0


def boxes():
    block, road = [], []
    for lab, cx, cy, yaw, hx, hy, ztop in OBS:
        if lab.startswith(IGNORE):
            continue
        if lab.startswith(FORBIDDEN) and not lab.startswith("Paved_Connector_Walk"):
            road.append((cx, cy, math.radians(yaw), hx + ROAD_MARGIN, hy + ROAD_MARGIN))
        elif lab.startswith(WALKABLE):
            continue
        elif hx > 20000 or hy > 20000:
            continue                                      # landscape-scale helpers
        else:
            block.append((cx, cy, math.radians(yaw), hx + MARGIN, hy + MARGIN))
    return block, road


BLOCK, ROAD = boxes()


def inside(x, y, boxes_):
    for cx, cy, a, hx, hy in boxes_:
        dx, dy = x - cx, y - cy
        if abs(dx) > hx + hy or abs(dy) > hx + hy:
            continue
        c, s = math.cos(a), math.sin(a)
        if abs(dx * c + dy * s) < hx and abs(-dx * s + dy * c) < hy:
            return True
    return False


def route_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(ROUTE, ROUTE[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def cell_dist(x, y):
    return min(math.hypot(x - c[0], y - c[1]) - (1100 if i in (1, 28) else 0) for i, c in CELLS.items())


def ok_point(x, y, land, top):
    if land is None or land < -60:                        # water / river bed
        return False
    if cell_dist(x, y) < 1800 or route_dist(x, y) < 1500:
        return False
    return not inside(x, y, BLOCK) and not inside(x, y, ROAD)


def ok_segment(a, b):
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 200))
    for i in range(1, n):
        t = i / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if inside(x, y, BLOCK) or inside(x, y, ROAD) or route_dist(x, y) < 1400 or cell_dist(x, y) < 1700:
            return False
    return True


PTS = {}
for ci, r, ang, x, y, land, top in R["pts"]:
    PTS[(ci, r, ang)] = (x, y, top if top is not None else 0.0, land)
GOOD = {k: v for k, v in PTS.items() if ok_point(v[0], v[1], v[3], v[2])}
USED = []


def far_from_used(x, y, d=1300):
    return all(math.hypot(x - u[0], y - u[1]) > d for u in USED)


def score(ci, r, ang, pref):
    s = 0.0
    a = ang % 360
    if 200 <= a <= 340:
        s -= 100                                          # between the camera and the piece
    elif 20 <= a <= 160:
        s += 20                                           # behind the piece, in view
    if pref is not None:
        s -= abs(((a - pref + 180) % 360) - 180) / 3.0
    s -= abs(r - 2200) / 40.0
    return s


def pick(ci, pref=None, pair=False):
    """best spot at cell ci; with pair=True two spots 750 apart facing each other"""
    cands = sorted((k for k in GOOD if k[0] == ci), key=lambda k: -score(*k, pref))
    for k in cands:
        x, y, z, _ = GOOD[k]
        if not far_from_used(x, y):
            continue
        if not pair:
            return [(x, y, z)]
        # partner along the ring (tangent direction), both ends clear
        a = math.radians(k[2])
        tx, ty = -math.sin(a), math.cos(a)
        A = (x - tx * 375, y - ty * 375, z)
        B = (x + tx * 375, y + ty * 375, z)
        if all(not inside(p[0], p[1], BLOCK) and not inside(p[0], p[1], ROAD) and route_dist(p[0], p[1]) > 1400
               and cell_dist(p[0], p[1]) > 1700 for p in (A, B)):
            return [A, B]
    return None


def arc(ci, span=4, pref=None):
    """walker path: `span` consecutive ring points (15 deg apart), all good, all legs obstacle-free"""
    best = None
    for r in (2200, 2500, 1900, 2800, 3200):
        for ang in range(0, 360, 15):
            keys = [(ci, r, (ang + 15 * i) % 360) for i in range(span)]
            if not all(k in GOOD for k in keys):
                continue
            pts = [GOOD[k][:3] for k in keys]
            if not all(far_from_used(p[0], p[1], 1100) for p in pts):
                continue
            if not all(ok_segment(pts[i], pts[i + 1]) for i in range(span - 1)):
                continue
            sc = sum(score(ci, r, k[2], pref) for k in keys)
            if best is None or sc > best[0]:
                best = (sc, pts)
    return best[1] if best else None


def yaw_to(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def stand_yaw(p, ci):
    """face the cell, turned halfway toward the camera (south) so the face shows in the board view"""
    to_cell = yaw_to(p, CELLS[ci])
    d = ((-90.0 - to_cell + 180) % 360) - 180
    return to_cell + d * 0.5


plan, report = [], []


def add(name, cid, mode, loc, yaw, **kw):
    e = {"label": "Resident_" + name, "char": cid, "mode": mode, "loc": [round(v, 1) for v in loc], "yaw": round(yaw, 1)}
    e.update(kw)
    plan.append(e)
    USED.append(loc)


# (name, char, mode, cell, preferred angle from the cell centre, extra)
ORDER = [
    ("Levee", "Man", "Stand", 7, 30, {"role": "LeveeSpeaker"}),              # river side of cell 7
    ("WaterGate", "Woman", "Stand", 9, 15, {"role": "WaterGateSpeaker"}),    # east of cell 9: the west side is built up
    ("RetainingWall", "OldWoman", "Stand", (1, 3, 2), 90, {"role": "RetainingWallSpeaker"}),  # the wall is north of 1-2
    # the east cells are crowded: each entry takes the first listed cell that has room
    ("Chat", ("Boy", "Girl"), "Chat", 1, 90, {}),
    ("OldMan", "OldMan", "Stand", 3, 90, {}),
    ("Walk", "Man2", "Walk", (4, 2, 6, 5), 90, {}),
    ("Chat", ("Woman", "OldWoman2"), "Chat", (5, 4, 3, 2, 6), 90, {}),
    ("Gran", "OldWoman", "Stand", 8, 60, {}),
    ("Chat", ("Boy", "OldWoman2"), "Chat", 11, 90, {}),
    ("Man", "Man2", "Stand", 14, 90, {}),
    ("Walk", "Woman", "Walk", 18, 90, {}),
    ("Walk", "Girl", "Walk", 20, 90, {}),
    ("Man", "Man", "Stand", 22, 150, {}),
    ("Walk", "Boy", "Walk", 24, 150, {}),
    ("OldMan", "OldMan", "Stand", 26, 150, {}),
]

# the resident who says the "after" line, per speaker role
AFTER = {"LeveeSpeaker": "Woman", "WaterGateSpeaker": "Man2", "RetainingWallSpeaker": "Boy"}


def pick_behind(ci, p):
    """spot for the "after" resident: at cell ci, further from the camera (+Y) than p, 600-1800 from p"""
    best = None
    for k, v in GOOD.items():
        if k[0] != ci:
            continue
        x, y, z, _ = v
        d = math.hypot(x - p[0], y - p[1])
        if not 600 <= d <= 1800 or y < p[1] + 300:
            continue
        if not all(math.hypot(x - u[0], y - u[1]) > 1100 for u in USED if math.hypot(u[0] - p[0], u[1] - p[1]) > 1):
            continue
        sc = score(*k, None) - abs(d - 1000) / 20.0
        if best is None or sc > best[0]:
            best = (sc, (x, y, z))
    return best[1] if best else None


def pick_speaker(ci, pref):
    """like pick(), but only spots that leave room for the "after" resident behind"""
    for k in sorted((k for k in GOOD if k[0] == ci), key=lambda k: -score(*k, pref)):
        x, y, z, _ = GOOD[k]
        if 200 <= k[2] % 360 <= 340:
            continue                                      # between the camera and the piece
        if far_from_used(x, y) and pick_behind(ci, (x, y, z)):
            return [(x, y, z)]
    return None


KEEP = os.environ.get("KEEP") == "1"
if KEEP:
    for e in json.load(open(os.path.join(HERE, "npc_plan.json"), encoding="utf-8")):
        plan.append(e)
        USED.append(tuple(e["loc"]))
        USED.extend(tuple(p) for p in e.get("waypoints", [])[1:])
HAVE = {e["label"] for e in plan}


def first(fn, cells):
    for c in (cells if isinstance(cells, tuple) else (cells,)):
        r = fn(c)
        if r:
            return c, r
    return (cells[0] if isinstance(cells, tuple) else cells), None


for name, cid, mode, cells, pref, extra in ORDER:
    speaker = "role" in extra
    if KEEP and (not speaker or "Resident_" + name in HAVE):
        continue
    if mode == "Walk":
        ci, pts = first(lambda c: arc(c, 4, pref), cells)
        if not pts:
            report.append("NO WALK PATH at cell %d (%s)" % (ci, name))
            continue
        name = "C%d_%s" % (ci, name)
        add(name, cid, "Walk", pts[0], yaw_to(pts[0], pts[1]), waypoints=[list(p) for p in pts], cell=ci)
        USED.extend(pts[1:])
    elif mode == "Chat":
        ci, pr = first(lambda c: pick(c, pref, pair=True), cells)
        if not pr:
            report.append("NO CHAT SPOT at cell %d (%s)" % (ci, name))
            continue
        a, b = pr
        name = "C%d_%s" % (ci, name)
        add(name + "A", cid[0], "Chat", a, yaw_to(a, b), face="Resident_" + name + "B", cell=ci)
        add(name + "B", cid[1], "Chat", b, yaw_to(b, a), face="Resident_" + name + "A", cell=ci)
    else:
        ci, pr = first(lambda c: (pick_speaker if speaker else pick)(c, pref), cells)
        if not pr:
            report.append("NO SPOT at cell %d (%s)" % (ci, name))
            continue
        name = name if speaker else "C%d_%s" % (ci, name)
        add(name, cid, "Stand", pr[0], stand_yaw(pr[0], ci), cell=ci, **extra)

for e in list(plan):
    role = e.get("role")
    if role not in AFTER or e["label"] + "After" in HAVE:
        continue
    q = pick_behind(e["cell"], e["loc"])
    if not q:
        report.append("NO AFTER SPOT for %s" % e["label"])
        continue
    add(e["label"][len("Resident_"):] + "After", AFTER[role], "Stand", q, stand_yaw(q, e["cell"]), cell=e["cell"],
        after_of=role)

json.dump(plan, open(os.path.join(HERE, "npc_plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for e in plan:
    x, y = e["loc"][:2]
    print("%-24s %-9s %-5s cell %2d  (%7.0f,%7.0f,%5.0f) yaw %6.0f  cellDist %5.0f route %5.0f %s" % (
        e["label"], e["char"], e["mode"], e["cell"], x, y, e["loc"][2], e["yaw"],
        math.hypot(x - CELLS[e["cell"]][0], y - CELLS[e["cell"]][1]), route_dist(x, y),
        ("%d pts" % len(e["waypoints"])) if "waypoints" in e else ""))
print("\n".join(report) or "all placed", "| good ring points", len(GOOD), "of", len(PTS))
