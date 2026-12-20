"""Plan Tripo building placements (houses / apartments / mid-rise) for Doboroku_Main.
Reads hm505.png, hm505_cells.json, town_plan.json (segs/park/cars/keep); writes buildings_plan.json + buildings_plan_preview.png.
Tripo meshes (/Game/Doboroku/Map/Models/<ID>/SM_DT3D_<ID>) are baked Z-up at a nominal real size
(see scratchpad bake_models.SIZE: houses 2850, apartments 4500, mid-rise 4750). Spawn with Rotator(yaw=yaw)
and uniform scale = "scale" (a multiplier ~1). Their front faces local +Y, so yaw = angle_to_road - 90."""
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
cells = json.load(open('hm505_cells.json')); town = json.load(open('town_plan.json'))
segs, KEEP = town["segs"], [k for k in town["keep"] if k[3] != "トンネル"]
# tunnels as placed in UE (portal + the approach in front of it)
KEEP += [(98,200,40,"トンネル"), (125,227,40,"トンネル前"), (996,200,40,"トンネル"), (968,227,40,"トンネル前")]
cars = []  # Cartoon cars removed with the Cartoon buildings
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
    return math.hypot(p[0]-(ax+t*dx), p[1]-(ay+t*dy)), (ax+t*dx, ay+t*dy)
MAIN = [(515,20),(512,100),(514,160),(520,210),(532,270),(545,330),(540,390),(520,440),(492,480),(478,530),(490,580),(510,640)]
CHB = [(748,245),(742,300),(731,360),(724,410),(735,460),(760,510),(792,552)]
def river_d(px, py):
    return min(min(seg_dist((px,py), a, b)[0] for a, b in zip(r, r[1:])) for r in (MAIN, CHB))
ROUTE_PTS = []
for sg in segs:
    L = math.hypot(sg["b"][0]-sg["a"][0], sg["b"][1]-sg["a"][1]); n = max(1, int(L/1500))
    ROUTE_PTS += [(sg["a"][0]+(sg["b"][0]-sg["a"][0])*i/n, sg["a"][1]+(sg["b"][1]-sg["a"][1])*i/n) for i in range(n+1)]
# kind -> (meshes, scale range, half-size, road clearance, cell clearance, occlusion dy, occlusion dx, spacing)
KINDS = {
 "house": (["House_B", "House_LowPoly", "House_Stylized"], (0.92, 1.08), 1500, 2300, 3100, 6000, 3000, 3400),
 "apt":   (["Apartment_LowPoly", "Apartment_Modern"], (0.93, 1.04), 2300, 3000, 3800, 10000, 3500, 5000),
 "mid":   (["Office_LowPoly_Normal", "OfficeBuilding_Normal", "Building_Modern"], (0.95, 1.05), 2400, 3200, 3800, 10000, 3500, 5200),
}
QUOTA = {"left": {"apt": 4, "house": 14}, "center": {"mid": 3, "apt": 1, "house": 10}, "right": {"mid": 3, "house": 10}}
def ok(x, y, kind):
    _, _, hs, road_c, cell_c, ody, odx, _ = KINDS[kind]
    px, py = 535.5 - x/K, 410.5 - y/K
    zs = [z_at(x+ox, y+oy) for ox in (-hs, 0, hs) for oy in (-hs, 0, hs)]
    if None in zs or min(zs) < -40 or max(zs) > 80: return None
    if min(math.hypot(x-c[0], y-c[1]) for c in cells) < cell_c: return None
    if min(seg_dist((x, y), s["a"], s["b"])[0] for s in segs) < road_c: return None
    if river_d(px, py) < 40: return None
    if any(0 < ry - y < ody and abs(rx - x) < odx for rx, ry in ROUTE_PTS): return None   # camera looks from -Y at pitch -55
    if any(math.hypot(px-kx, py-ky) < kr+18 for kx, ky, kr, _ in KEEP): return None
    if any(math.hypot(x-c[0], y-c[1]) < 2600 for c in cars): return None
    return min(zs)
random.seed(7)
grid = []
for py in range(150, 520, 4):
    for px in range(40, 1030, 4):
        area = "left" if px < 380 else ("center" if px < 760 else "right")
        if area == "right" and py > 470: continue
        grid.append((px, py, area))
placed = []
def spacing_ok(x, y, kind):
    for q in placed:
        need = max(KINDS[kind][7], KINDS[q["kind"]][7])
        if math.hypot(x-q["x"], y-q["y"]) < need: return False
    return True
for kind in ("mid", "apt", "house"):               # big ones first so they get lots
    for area in ("left", "center", "right"):
        want = QUOTA[area].get(kind, 0)
        if not want: continue
        cand = []
        for px, py, a in grid:
            if a != area: continue
            x, y = W(px, py); z = ok(x, y, kind)
            if z is None: continue
            rd = min(seg_dist((x, y), s["a"], s["b"])[0] for s in segs)
            cand.append((rd + random.uniform(0, 4000) if kind == "house" else random.uniform(0, 1), x, y, z))
        cand.sort()
        n = 0
        for _, x, y, z in cand:
            if n >= want: break
            if not spacing_ok(x, y, kind): continue
            meshes, (s0, s1), *_ = KINDS[kind]
            m = meshes[sum(1 for q in placed if q["kind"] == kind) % len(meshes)]
            best = min(segs, key=lambda s: seg_dist((x, y), s["a"], s["b"])[0])
            qx, qy = seg_dist((x, y), best["a"], best["b"])[1]
            yaw = math.degrees(math.atan2(qy-y, qx-x)) - 90 + random.uniform(-8, 8)
            placed.append({"kind": kind, "area": area, "mesh": m, "x": round(x), "y": round(y), "z": round(z-20), "yaw": round(yaw, 1), "scale": round(random.uniform(s0, s1), 3)})
            n += 1
        print(kind, area, n, "/", want, "cands", len(cand))
json.dump(placed, open('buildings_plan.json', 'w'), indent=0)
# preview (image-oriented, 1px = 200 UU)
PW, PH = 480, 320; img = [[(0, 0, 0)]*PW for _ in range(PH)]
for r in range(PH):
    for c in range(PW):
        z = z_at(-(c-PW/2)*200.0, -(r-PH/2)*200.0) or -999
        img[r][c] = (40,110,200) if z < -150 else ((205,190,140) if z < -40 else ((120,180,90) if z < 300 else (60,110,55)))
def dot(X, Y, col, rad):
    c0, r0 = int(PW/2 - X/200), int(PH/2 - Y/200)
    for r in range(r0-rad, r0+rad+1):
        for c in range(c0-rad, c0+rad+1):
            if 0 <= r < PH and 0 <= c < PW and (r-r0)**2+(c-c0)**2 <= rad*rad: img[r][c] = col
for s in segs:
    for t in [i/40 for i in range(41)]:
        dot(s["a"][0]+(s["b"][0]-s["a"][0])*t, s["a"][1]+(s["b"][1]-s["a"][1])*t, (80,80,80) if s["paved"] else (150,100,50), 3)
for kx, ky, kr, _ in KEEP: dot(*W(kx, ky), (255,140,0), max(2, int(kr*K/200*0.4)))
COL = {"house": (240,60,60), "apt": (60,60,240), "mid": (230,40,200)}
for q in placed: dot(q["x"], q["y"], COL[q["kind"]], 4 if q["kind"] == "house" else 6)
for c in cells: dot(c[0], c[1], (255,255,255), 5)
rows = b''.join(b'\x00' + bytes(v for p in row for v in p) for row in img)
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open('buildings_plan_preview.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', PW, PH, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 6)) + chunk(b'IEND', b''))
print("total", len(placed))
