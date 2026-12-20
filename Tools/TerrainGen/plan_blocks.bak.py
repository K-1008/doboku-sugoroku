"""Plan an orderly residential grid (side streets + rows of Tripo houses facing them) for Doboroku_Main.
Reads hm505.png, hm505_cells.json, town_plan.json (route segs, keep lots, Cartoon buildings/cars/park).
Writes blocks_plan.json {"streets": [tiles], "buildings": [...]} and blocks_plan_preview.png.
Tripo meshes are baked Z-up at nominal size (bake_models.SIZE); spawn with Rotator(yaw) and scale ~1, front = local +Y.
Street tiles: SM_road_009 (1500 square, lanes along local +Y) -> yaw = street_angle - 90."""
import zlib, struct, json, math, random
K = 93.46; ORG, STEP, N = -100800.0, 400.0, 505
d = open('hm505.png', 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IDAT': idat += b
raw = zlib.decompress(idat)
H = [[100+(v-32768)*100/128 for v in struct.unpack('>%dH' % N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
def z_at(x, y):
    fi, fj = (x-ORG)/STEP, (y-ORG)/STEP; i, j = int(fi), int(fj)
    if not (0 <= i < N-1 and 0 <= j < N-1): return None
    u, v = fi-i, fj-j
    return (H[j][i]*(1-u)+H[j][i+1]*u)*(1-v) + (H[j+1][i]*(1-u)+H[j+1][i+1]*u)*v
def W(px, py): return (-(px-535.5)*K, -(py-410.5)*K)
def P(x, y): return (535.5 - x/K, 410.5 - y/K)
cells = json.load(open('hm505_cells.json')); town = json.load(open('town_plan.json', encoding='utf-8'))
segs = town["segs"]
# tunnels as placed in UE (portal + the approach in front of it)
KEEP = [k for k in town["keep"] if k[2] != 34 or k[1] != 205] + [(98, 200, 40, "tunnel"), (125, 227, 40, "tunnel front"), (996, 200, 40, "tunnel"), (968, 227, 40, "tunnel front")]
OBST = []   # filled by the Cartoon strip below
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
    return math.hypot(p[0]-(ax+t*dx), p[1]-(ay+t*dy))
MAIN = [(515,20),(512,100),(514,160),(520,210),(532,270),(545,330),(540,390),(520,440),(492,480),(478,530),(490,580),(510,640)]
CHB = [(748,245),(742,300),(731,360),(724,410),(735,460),(760,510),(792,552)]
def river_d(px, py): return min(min(seg_dist((px, py), a, b) for a, b in zip(r, r[1:])) for r in (MAIN, CHB))
ROUTE_PTS = []
for sg in segs:
    L = math.hypot(sg["b"][0]-sg["a"][0], sg["b"][1]-sg["a"][1]); n = max(1, int(L/1500))
    ROUTE_PTS += [(sg["a"][0]+(sg["b"][0]-sg["a"][0])*i/n, sg["a"][1]+(sg["b"][1]-sg["a"][1])*i/n) for i in range(n+1)]
OCC_PTS = ROUTE_PTS + [(40853, 19638), (-43003, 19638)]   # route + tunnel portals must stay visible from the camera
def route_d(x, y): return min(seg_dist((x, y), s["a"], s["b"]) for s in segs)
def flat(x, y, hs, lo=-60, spread=250):
    zs = [z_at(x+ox, y+oy) for ox in (-hs, 0, hs) for oy in (-hs, 0, hs)]
    return None if None in zs or min(zs) < lo or max(zs) - min(zs) > spread else zs
def common_ok(x, y, pad):
    px, py = P(x, y)
    if min(math.hypot(x-c[0], y-c[1]) for c in cells) < 1700 + pad: return False
    if river_d(px, py) < 30 + pad/K: return False
    if any(math.hypot(px-kx, py-ky) < kr + pad/K for kx, ky, kr, _ in KEEP): return False
    if any(math.hypot(x-ox, y-oy) < r + pad*0.5 for ox, oy, r in OBST): return False
    return True
def lot_ok(x, y, tall):
    zs = flat(x, y, 1500)
    if zs is None or not common_ok(x, y, 1000) or route_d(x, y) < 2300: return None
    ody, odx = (10000, 3500) if tall else (6000, 3000)          # camera looks from -Y at pitch -55
    if any(0 < ry - y < ody and abs(rx - x) < odx for rx, ry in OCC_PTS): return None
    return min(zs)
def tile_ok(x, y):
    zs = flat(x, y, 750)
    if zs is None or not common_ok(x, y, 300): return None
    if min(math.hypot(x-c[0], y-c[1]) for c in cells) < 2000: return None
    return max(zs)
# ---- Cartoon City mid-rise strip: a row facing the paved main road (7 -> GOAL), like a shopping street ----
CC_MESH = ["SM_Eco_Building_Grid", "SM_Eco_Building_Slope", "SM_Regular_Building_TwistedTower_Large", "SM_Eco_Building_Terrace"]
CC_FRONT = {"SM_Eco_Building_Grid": 991, "SM_Eco_Building_Slope": 1580, "SM_Regular_Building_TwistedTower_Large": 1275, "SM_Eco_Building_Terrace": 1550}
CC_SCALE, CC_N, CC_GAP = 1.3, 14, 4800.0
def seg_frame(sg):
    (ax, ay), (bx, by) = sg["a"], sg["b"]; L = math.hypot(bx-ax, by-ay)
    return ax, ay, (bx-ax)/L, (by-ay)/L, L
cc_cand = []
for si, sg in enumerate(segs):
    if not sg["paved"]: continue
    ax, ay, tx, ty, L = seg_frame(sg)
    for side in (1, -1):
        nx, ny = -ty*side, tx*side
        n = max(1, int(L // CC_GAP)); u0 = (L - (n-1)*CC_GAP) / 2
        for k in range(n):
            u = u0 + k*CC_GAP
            m = CC_MESH[(si + k) % len(CC_MESH)]
            off = 750 + 550 + CC_FRONT[m]*CC_SCALE
            x, y = ax + tx*u + nx*off, ay + ty*u + ny*off
            zs = flat(x, y, 2000, spread=400)
            if zs is None or route_d(x, y) < off - 300: continue
            if min(math.hypot(x-c[0], y-c[1]) for c in cells) < 3300: continue
            if not common_ok(x, y, 1300): continue
            if any(0 < ry - y < 10000 and abs(rx - x) < 3500 for rx, ry in OCC_PTS): continue   # never hide cells from the camera
            yaw = math.degrees(math.atan2(-ny, -nx)) + 90         # Cartoon front is local -Y
            cc_cand.append({"x": x, "y": y, "z": min(zs), "mesh": m, "yaw": yaw, "seg": si})
CCB = []
for c in sorted(cc_cand, key=lambda c: c["seg"]):
    if len(CCB) >= CC_N: break
    if any(math.hypot(c["x"]-o["x"], c["y"]-o["y"]) < CC_GAP - 200 for o in CCB): continue
    CCB.append(c)
OBST = [(c["x"], c["y"], 3400) for c in CCB]
print("cartoon strip", len(CCB), "of", len(cc_cand))
AREAS = {"left": (40, 380), "center": (380, 760), "right": (760, 1030)}
CAP = {"left": (45, "apt", 2), "center": (16, "mid", 1), "right": (12, "mid", 1)}
# Town grid per district: streets every PITCH (v), houses on both sides facing them (back-to-back between streets),
# lots of LOT along the street, and a cross street after every BLOCK lots.
LOT, BLOCK, XGAP, PITCH, ROW = 3300.0, 4, 1800.0, 7500.0, 2400.0
# Everything along a street sits on one 1500 tile lattice: a block (BLOCK*LOT + XGAP) is 15000 = 10 tiles and PITCH is 5 tiles,
# so cross streets land exactly on a tile and meet it with the T-junction piece SM_road_019. Cross streets of neighbouring
# blocks are shifted half a block (7500) so no 4-way crossing is needed (the pack has no 2-lane crossroads).
PHASE = (BLOCK*LOT + XGAP) / 2
def block_phase(blk): return PHASE if blk % 2 else 0.0
def area_of(x, y):
    px, py = P(x, y)
    if not (130 <= py <= 560): return None
    a = "left" if px < 380 else ("center" if px < 760 else "right")
    return None if (a == "right" and py > 500) else a
def lot_u(iu, u0):                     # lot centre along the street; a cross-street gap after every BLOCK lots
    b, j = divmod(iu, BLOCK)
    return u0 + b*(BLOCK*LOT + XGAP) + j*LOT
def grid_lots(area, th, u0, v0):
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    xy = lambda u, v: (u*c - v*s, u*s + v*c)
    lots = []
    for iv in range(-14, 15):
        vs = v0 + iv*PITCH
        for iu in range(-40, 41):
            for side in (1, -1):
                u = lot_u(iu, u0 + block_phase(iv if side == 1 else iv - 1))
                sx, sy = xy(u, vs)
                x, y = xy(u, vs + side*ROW)
                if area_of(x, y) != area: continue
                z = lot_ok(x, y, False)
                if z is None: continue
                if tile_ok(sx, sy) is None or route_d(sx, sy) <= 1500: continue
                lots.append({"iv": iv, "iu": iu, "side": side, "u": u, "x": x, "y": y, "z": z, "yaw": round((th - 180) if side == 1 else th, 1)})
    # keep only lots with a neighbour on the same street (no lonely houses)
    have = {(l["iv"], l["iu"], l["side"]) for l in lots}
    return [l for l in lots if (l["iv"], l["iu"]-1, l["side"]) in have or (l["iv"], l["iu"]+1, l["side"]) in have]
def route_angle(area):                 # mean direction of the route inside the district, folded to [-45, 45)
    sx = sy = 0.0
    for sg in segs:
        mx, my = (sg["a"][0]+sg["b"][0])/2, (sg["a"][1]+sg["b"][1])/2
        if area_of(mx, my) != area: continue
        a = math.atan2(sg["b"][1]-sg["a"][1], sg["b"][0]-sg["a"][0]) * 4      # 4x: 90-degree symmetric
        L = math.hypot(sg["b"][0]-sg["a"][0], sg["b"][1]-sg["a"][1]); sx += math.cos(a)*L; sy += math.sin(a)*L
    return math.degrees(math.atan2(sy, sx)) / 4
buildings, streets = [], []
CITYHALL = []
MESH = {"house": ["House_B", "House_Stylized", "House_LowPoly"], "apt": ["Apartment_LowPoly", "Apartment_Modern"], "mid": ["Office_LowPoly_Normal", "OfficeBuilding_Normal", "Building_Modern"]}
random.seed(5)
TREE_SPOTS = []
for area in ("left", "center", "right"):
    base = route_angle(area); top = None
    for th in [base + d for d in (-15, -10, -5, 0, 5, 10, 15)]:
        for u0 in [k*LOT/3 for k in range(3)]:
            for v0 in [k*PITCH/8 for k in range(8)]:
                lots = grid_lots(area, th, u0, v0)
                if top is None or len(lots) > len(top[3]): top = (th, u0, v0, lots)
    th, u0, v0, lots = top
    nh, big, nb = CAP[area]
    # fill streets nearest the route first, whole streets at a time
    streets_by = {}
    for l in lots: streets_by.setdefault(l["iv"], []).append(l)
    order = sorted(streets_by, key=lambda iv: min(route_d(l["x"], l["y"]) for l in streets_by[iv]))
    chosen = []
    for iv in order:
        row = sorted(streets_by[iv], key=lambda l: (l["iu"], l["side"]))
        if len(chosen) + len(row) > nh + nb and len(chosen) >= (nh + nb) * 0.6: continue
        chosen += row[: max(0, nh + nb - len(chosen))]
    # remaining Cartoon mid-rises take two adjacent lots in the same block, nearest the main road first
    taken = set()
    if area == "left":
        key = {(l["iv"], l["iu"], l["side"]): l for l in chosen}
        pairs = [(l, key.get((l["iv"], l["iu"]+1, l["side"]))) for l in chosen if l["iu"] % BLOCK != BLOCK-1]
        pairs = sorted([(a, b) for a, b in pairs if b], key=lambda ab: route_d(ab[0]["x"], ab[0]["y"]))
        ci = len(CCB)
        def setback(l, front):            # push a deep building back so its front stays behind the sidewalk (1300 from the street)
            r = math.radians(l["yaw"] + 90); back = max(0.0, 1300 - (ROW - front))
            return -math.cos(r)*back, -math.sin(r)*back
        for a, b in pairs:                # city hall first: the best downtown site
            x, y = (a["x"]+b["x"])/2, (a["y"]+b["y"])/2
            if lot_ok(x, y, True) is None: continue
            ox, oy = setback(a, 1643)
            CITYHALL.append({"kind": "cityhall", "area": "left", "mesh": "CityHall", "x": round(x+ox), "y": round(y+oy), "z": round(min(a["z"], b["z"])-20), "yaw": a["yaw"], "scale": 1.0})
            taken |= {id(a), id(b)}; break
        for a, b in pairs:
            if len(CCB) >= CC_N: break
            if id(a) in taken or id(b) in taken: continue
            x, y = (a["x"]+b["x"])/2, (a["y"]+b["y"])/2
            if lot_ok(x, y, True) is None or any(math.hypot(x-o["x"], y-o["y"]) < 6000 for o in CCB): continue
            if any(math.hypot(x-o["x"], y-o["y"]) < 6000 for o in CITYHALL): continue
            m = ["SM_Eco_Building_Grid", "SM_Regular_Building_TwistedTower_Large"][len(CCB) % 2]   # shallow designs fit the row depth
            ox, oy = setback(a, CC_FRONT[m]*CC_SCALE)
            x, y = x + ox, y + oy
            CCB.append({"x": x, "y": y, "z": min(a["z"], b["z"]), "mesh": m, "yaw": a["yaw"] + 180, "seg": -1})
            taken |= {id(a), id(b)}
        chosen = [l for l in chosen if id(l) not in taken]
    # lots on the grid that stay empty become garden trees (inside the blocks, so the town reads as green, not bare)
    used_ids = {id(l) for l in chosen} | taken
    TREE_SPOTS += [l for l in lots if id(l) not in used_ids]
    # tall buildings: the lot at the end of a street run, back from the route
    ends = sorted(chosen, key=lambda l: -route_d(l["x"], l["y"]))
    talls = set()
    for l in ends:
        if len(talls) >= nb: break
        if lot_ok(l["x"], l["y"], True) is not None: talls.add(id(l))
    for l in chosen:
        kind = big if id(l) in talls else "house"
        m = MESH[kind][(l["iu"] + l["iv"] + (l["side"] > 0)) % len(MESH[kind])]
        buildings.append({"kind": kind, "area": area, "mesh": m, "x": round(l["x"]), "y": round(l["y"]), "z": round(l["z"]-20),
                          "yaw": l["yaw"], "scale": 1.0 if kind != "house" else round(random.uniform(0.97, 1.03), 3)})
    # streets on the 1500 lattice (anchored on the cross-street gaps), T-junction pieces where cross streets join,
    # and one height per street so tiles do not step at the joints
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    xy = lambda u, v: (u*c - v*s, u*s + v*c)
    A = lot_u(BLOCK - 1, u0) + LOT/2 + XGAP/2
    def zdense(x, y):
        return max(z_at(x+ox, y+oy) for ox in (-750, -375, 0, 375, 750) for oy in (-750, -375, 0, 375, 750))
    def tile_at(x, y, yaw, mesh="SM_road_009"):
        if tile_ok(x, y) is None or route_d(x, y) <= 900: return None
        if any(math.hypot(x-b["x"], y-b["y"]) < 2050 for b in buildings): return None
        return {"x": round(x), "y": round(y), "zg": zdense(x, y), "yaw": round(yaw, 1), "mesh": mesh}
    used_iv = sorted({l["iv"] for l in chosen})
    lines = {}
    for iv in used_iv:
        us = [l["u"] for l in chosen if l["iv"] == iv]; vs = v0 + iv*PITCH
        k0, k1 = math.floor((min(us) - LOT*0.75 - A) / 1500), math.ceil((max(us) + LOT*0.75 - A) / 1500)
        lines[iv] = {}
        for k in range(k0, k1 + 1):
            t = tile_at(*xy(A + k*1500, vs), th - 90)
            if t: lines[iv][k] = t
        # extend each end toward the main road if it is close ahead, so side streets join the route instead of dead-ending
        for kend, step in ((k0, -1), (k1, 1)):
            ext, k = [], kend + step
            for _ in range(6):
                x, y = xy(A + k*1500, vs); rd = route_d(x, y)
                if rd < 1400: break
                t = tile_at(x, y, th - 90) if rd > 900 else None
                if t is None: ext = []; break
                ext.append((k, t))
                if rd < 2300:
                    for kk, tt in ext: lines[iv][kk] = tt
                    break
                k += step
    cross = []
    for iv in used_iv:                   # cross streets through the block gaps between street iv and iv+1
        if iv + 1 not in used_iv: continue
        blk_lots = [l for l in chosen if (l["iv"] == iv and l["side"] == 1) or (l["iv"] == iv + 1 and l["side"] == -1)]
        bs = {l["iu"] // BLOCK for l in blk_lots}
        for b in sorted(bs):
            if b + 1 not in bs: continue
            ug = lot_u(b*BLOCK + BLOCK - 1, u0 + block_phase(iv)) + LOT/2 + XGAP/2
            k = round((ug - A) / 1500)
            if k not in lines[iv] or k not in lines[iv+1]: continue
            run = [tile_at(*xy(ug, v0 + iv*PITCH + j*1500), th) for j in range(1, int(PITCH // 1500))]
            if any(t is None for t in run): continue
            run[0]["mesh"] = run[-1]["mesh"] = "SM_road_022"; run[0]["yaw"] = round(th + 180, 1)
            lines[iv][k].update({"mesh": "SM_road_019", "yaw": round(th - 90, 1), "open": -1})      # 019 opens on local -X (= +v here)
            lines[iv+1][k].update({"mesh": "SM_road_019", "yaw": round(th + 90, 1), "open": -1})
            cross.append((iv, run))
    zline = {iv: max(t["zg"] for t in ts.values()) + 14 for iv, ts in lines.items() if ts}
    for iv, ts in lines.items():
        for t in ts.values(): t["z"] = round(zline[iv]); streets.append(t)
    for iv, run in cross:
        zc = max([t["zg"] + 14 for t in run] + [zline[iv], zline[iv+1]])
        for t in run: t["z"] = round(zc); streets.append(t)
    print(area, "angle", round(th, 1), "grid lots", len(lots), "placed", len(chosen), "streets", len(used_iv))
# ---- sidewalks: SM_Set_B_Tiles_09 strips (600 wide) along both edges of every side-street tile ----
SW_OFF, SW_W = 900.0, 300.0
sidewalks = []
for t in streets:
    r = math.radians(t["yaw"]); ax_, ay_ = math.cos(r), math.sin(r)        # tile local X (across the street)
    for sd in (1, -1):
        if t.get("open") == sd: continue
        x, y = t["x"] + ax_*SW_OFF*sd, t["y"] + ay_*SW_OFF*sd
        if any(math.hypot(x-o["x"], y-o["y"]) < 760 for o in streets if o is not t): continue   # crossing: the road wins
        if route_d(x, y) < 1300 or min(math.hypot(x-c[0], y-c[1]) for c in cells) < 1900: continue
        sidewalks.append({"x": round(x), "y": round(y), "z": t["z"] + 10, "yaw": t["yaw"]})
print("sidewalk tiles", len(sidewalks))
buildings += CITYHALL
# ---- street planting: Cartoon bushes on the sidewalk, only in the gaps between buildings ----
bushes = []
allb = [(b["x"], b["y"]) for b in buildings] + [(c["x"], c["y"]) for c in CCB]
for i, t in enumerate(sidewalks):
    if min(math.hypot(t["x"]-x, t["y"]-y) for x, y in allb) < 2300: continue
    if any(math.hypot(t["x"]-b["x"], t["y"]-b["y"]) < 3000 for b in bushes): continue
    bushes.append({"x": t["x"], "y": t["y"], "z": t["z"], "yaw": round(random.uniform(0, 360)), "mesh": "SM_Bush_06" if i % 2 else "SM_Bush_07"})
print("bushes", len(bushes))
# ---- tunnel roads: from each portal (as placed in UE) straight to the nearest street tile / route point ----
TUNNELS = [((40853, 19638), (-0.7071, -0.7071)), ((-43003, 19638), (0.7071, -0.7071))]
tunnel_roads = []
for (cx, cy), (dx, dy) in TUNNELS:
    sx, sy = cx + dx*2400, cy + dy*2400
    targets = [(t["x"], t["y"]) for t in streets] + ROUTE_PTS
    tx_, ty_ = min(targets, key=lambda p: math.hypot(p[0]-sx, p[1]-sy))
    L = math.hypot(tx_-sx, ty_-sy); ux, uy = (tx_-sx)/L, (ty_-sy)/L
    n = int((L - 650 - 750) // 1500) + 1          # last tile reaches into the target road
    for k in range(n):
        x, y = sx + ux*(750 + k*1500), sy + uy*(750 + k*1500)
        if min(math.hypot(x-bx, y-by) for bx, by in allb) < 2300: break
        z0, z1 = z_at(x - ux*750, y - uy*750), z_at(x + ux*750, y + uy*750)
        zc = max(z_at(x+ox, y+oy) for ox in (-600, 0, 600) for oy in (-600, 0, 600))
        tunnel_roads.append({"x": round(x), "y": round(y), "z": round(max(zc, (z0+z1)/2) + 12), "dir": [round(ux, 4), round(uy, 4), round((z1-z0)/1500, 4)]})
print("tunnel road tiles", len(tunnel_roads))
# ---- cars: in the lanes of the paved main road (away from the cells) and on side streets, pointing along the road ----
random.seed(9)
CARS = ["SM_Car_06", "SM_Car_13", "SM_Car_16", "SM_Car_19", "SM_Futuristic_Car_1", "SM_Van"]
car_spots = []
for si, sg in enumerate(segs):
    if not sg["paved"]: continue
    ax, ay, tx, ty, L = seg_frame(sg)
    for u in (L*0.5,):
        lane = random.choice((1, -1))
        x, y = ax + tx*u - ty*lane*380, ay + ty*u + tx*lane*380
        if min(math.hypot(x-c[0], y-c[1]) for c in cells) < 2400: continue
        yaw = math.degrees(math.atan2(ty, tx)) - 90 + (180 if lane < 0 else 0)
        car_spots.append({"x": x, "y": y, "z": sg["z"] + 22, "yaw": yaw})
random.shuffle(car_spots)
cars = car_spots[:5]
for t in random.sample(streets, min(2, len(streets))):
    cars.append({"x": t["x"], "y": t["y"], "z": t["z"] + 10, "yaw": t["yaw"]})
for i, c in enumerate(cars):
    c.update({"bp": CARS[i % len(CARS)], "x": round(c["x"]), "y": round(c["y"]), "z": round(c["z"]), "yaw": round(c["yaw"], 1)})
cartoon = [{"mesh": c["mesh"], "x": round(c["x"]), "y": round(c["y"]), "z": round(c["z"] - 20), "yaw": round(c["yaw"], 1), "scale": CC_SCALE} for c in CCB]
random.seed(13)
trees = []
BLD = [(b["x"], b["y"]) for b in buildings] + [(c["x"], c["y"]) for c in CCB]
PAVE = [(t["x"], t["y"]) for t in streets + sidewalks]
for gy in range(-30000, 30001, 1200):   # town greenery: gaps near buildings, clear of buildings, paving, cells and the route
    for gx in range(-60000, 60001, 1200):
        x, y = gx + random.uniform(-400, 400), gy + random.uniform(-400, 400)
        if area_of(x, y) is None: continue
        dmin = min(math.hypot(x-bx, y-by) for bx, by in BLD)
        if not (2700 < dmin < 7000): continue
        if any(math.hypot(x-px_, y-py_) < 1300 for px_, py_ in PAVE): continue
        if any(math.hypot(x-t["x"], y-t["y"]) < 2600 for t in trees): continue
        z = lot_ok(x, y, False)
        if z is None: continue
        trees.append({"x": round(x), "y": round(y), "z": round(z - 10), "yaw": round(random.uniform(0, 360)), "scale": round(random.uniform(2.8, 3.4), 2), "ft": random.choice(["FT_Tree_01", "FT_Tree_02"])})
print("garden trees", len(trees))
json.dump({"streets": streets, "sidewalks": sidewalks, "bushes": bushes, "trees": trees, "tunnel_roads": tunnel_roads, "buildings": buildings, "cartoon": cartoon, "cars": cars}, open('blocks_plan.json', 'w'), indent=0)
# preview (image-oriented, 1px = 200 UU)
PW, PH = 480, 320; img = [[(0, 0, 0)]*PW for _ in range(PH)]
for r in range(PH):
    for cc in range(PW):
        z = z_at(-(cc-PW/2)*200.0, -(r-PH/2)*200.0) or -999
        img[r][cc] = (40,110,200) if z < -150 else ((205,190,140) if z < -40 else ((120,180,90) if z < 300 else (60,110,55)))
def dot(X, Y, col, rad):
    c0, r0 = int(PW/2 - X/200), int(PH/2 - Y/200)
    for r in range(r0-rad, r0+rad+1):
        for cc in range(c0-rad, c0+rad+1):
            if 0 <= r < PH and 0 <= cc < PW and (r-r0)**2+(cc-c0)**2 <= rad*rad: img[r][cc] = col
for sg in segs:
    for t in [i/40 for i in range(41)]:
        dot(sg["a"][0]+(sg["b"][0]-sg["a"][0])*t, sg["a"][1]+(sg["b"][1]-sg["a"][1])*t, (80,80,80) if sg["paved"] else (150,100,50), 3)
for t in streets: dot(t["x"], t["y"], (160,160,160), 3)
for b in CCB: dot(b["x"], b["y"], (255,255,0), 6)
COL = {"house": (240,60,60), "apt": (60,60,240), "mid": (230,40,200), "cityhall": (255,255,255)}
for b in buildings: dot(b["x"], b["y"], COL[b["kind"]], 5 if b["kind"] != "house" else 3)
for cl in cells: dot(cl[0], cl[1], (255,255,255), 5)
rows = b''.join(b'\x00' + bytes(v for p in row for v in p) for row in img)
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open('blocks_plan_preview.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', PW, PH, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 6)) + chunk(b'IEND', b''))
print("total", len(buildings), "street tiles", len(streets))
