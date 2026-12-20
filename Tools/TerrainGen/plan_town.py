"""Plan Cartoon City Free placements (roads/buildings/park/cars) for Doboroku_Main.
Reads hm505.png + hm505_cells.json, writes town_plan.json and town_plan_preview.png (image orientation)."""
import zlib, struct, json, math, random
K = 93.46; ORG, STEP, N = -100800.0, 400.0, 505
d = open('hm505.png', 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IDAT': idat += b
raw = zlib.decompress(idat)
H = [[100+(v-32768)*100/128 for v in struct.unpack('>%dH' % N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
def z_at(x, y):
    i = int(round((x-ORG)/STEP)); j = int(round((y-ORG)/STEP))
    return H[j][i] if 0 <= i < N and 0 <= j < N else None
def W(px, py): return (-(px-535.5)*K, -(py-410.5)*K)
def P(x, y): return (535.5 - x/K, 410.5 - y/K)
cells = json.load(open('hm505_cells.json'))
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
    return math.hypot(p[0]-(ax+t*dx), p[1]-(ay+t*dy))
# ---- route road segments (world) ----
BANK_W, BANK_E = W(440, 488), W(555, 468)
segs = []
for k in range(27):
    a, b = cells[k], cells[k+1]
    if k == 5:
        segs.append({"a": a, "b": list(BANK_W), "paved": False})
        segs.append({"a": list(BANK_E), "b": b, "paved": True})
    else:
        segs.append({"a": a, "b": b, "paved": k >= 5})
for s in segs:   # max ground under the segment
    zs = []
    for t in [i/12 for i in range(13)]:
        x = s["a"][0]+(s["b"][0]-s["a"][0])*t; y = s["a"][1]+(s["b"][1]-s["a"][1])*t
        for o in (-700, 0, 700):
            dx, dy = s["b"][0]-s["a"][0], s["b"][1]-s["a"][1]; L = math.hypot(dx, dy) or 1
            zs.append(z_at(x - dy/L*o, y + dx/L*o))
    s["z"] = max(zs)
# ---- reserved / keep-empty lots (image px, radius px) ----
KEEP = [(455,330,42,"建設予定地"), (700,215,30,"建設予定地"), (745,170,26,"建設予定地"), (870,395,46,"下水処理場予定地"),
        (820,565,95,"港"), (990,650,34,"灯台"), (105,205,34,"トンネル"), (985,205,34,"トンネル"), (515,120,45,"ダム予定地"),
        (495,480,62,"橋予定地"), (300,357,24,"公園")]
MAIN = [(515,20),(512,100),(514,160),(520,210),(532,270),(545,330),(540,390),(520,440),(492,480),(478,530),(490,580),(510,640)]
CHB = [(748,245),(742,300),(731,360),(724,410),(735,460),(760,510),(792,552)]
def river_d(px, py):
    return min(min(seg_dist((px,py), a, b) for a, b in zip(r, r[1:])) for r in (MAIN, CHB))
# ---- building lots ----
ROUTE_PTS = []
for sg in segs:
    L = math.hypot(sg["b"][0]-sg["a"][0], sg["b"][1]-sg["a"][1]); n = max(1, int(L/1500))
    ROUTE_PTS += [(sg["a"][0]+(sg["b"][0]-sg["a"][0])*i/n, sg["a"][1]+(sg["b"][1]-sg["a"][1])*i/n) for i in range(n+1)]
random.seed(21)
cand = []
for py in range(150, 520, 6):
    for px in range(55, 1025, 6):
        x, y = W(px, py); z = z_at(x, y)
        if z is None or not (-40 <= z <= 60): continue
        # flat footprint check (±1800 UU)
        if any((z_at(x+ox, y+oy) or -999) < -40 or (z_at(x+ox, y+oy) or 999) > 80 for ox in (-1800, 1800) for oy in (-1800, 1800)): continue
        if min(math.hypot(x-c[0], y-c[1]) for c in cells) < 3600: continue
        if min(seg_dist((x, y), s["a"], s["b"]) for s in segs) < 2600: continue
        if river_d(px, py) < 42: continue
        # camera looks from -Y (south): a tall building just south of the route would hide cells/pieces
        if any(0 < ry - y < 10000 and abs(rx - x) < 3500 for rx, ry in ROUTE_PTS): continue
        if any(math.hypot(px-kx, py-ky) < kr+22 for kx, ky, kr, _ in KEEP): continue
        area = "left" if px < 470 else ("center" if px < 760 else "right")
        if area == "right" and py > 480: continue
        cand.append((px, py, area))
random.shuffle(cand)
LIMIT = {"left": 5, "center": 5, "right": 4}
MESHES = ["SM_Eco_Building_Grid", "SM_Eco_Building_Slope", "SM_Eco_Building_Terrace", "SM_Regular_Building_TwistedTower_Large",
          "SM_Eco_Building_Grid", "SM_Eco_Building_Slope", "SM_Regular_Building_TwistedTower_Large"]
blds = []; cnt = {k: 0 for k in LIMIT}
for px, py, area in cand:
    if cnt[area] >= LIMIT[area]: continue
    x, y = W(px, py)
    if any(math.hypot(x-bx, y-by) < 5200 for bx, by, *_ in blds): continue
    m = MESHES[len(blds) % len(MESHES)]
    # face the nearest road segment
    best = min(segs, key=lambda s: seg_dist((x, y), s["a"], s["b"]))
    ax, ay = best["a"]; bx, by = best["b"]; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L)); qx, qy = ax+t*dx, ay+t*dy
    yaw = math.degrees(math.atan2(qy-y, qx-x)) - 90  # building front (-Y local) toward the road
    blds.append((x, y, z_at(x, y), m, round(yaw), area)); cnt[area] += 1
# park (fountain + bushes) + cars beside buildings
px0, py0 = 300, 357; fx, fy = W(px0, py0)
park = {"fountain": [fx, fy, z_at(fx, fy)], "bushes": [[fx+math.cos(a)*1300, fy+math.sin(a)*1300] for a in [i*math.pi/4 for i in range(8)]]}
cars = []
for i, (x, y, z, m, yaw, area) in enumerate(blds[::2]):
    r = math.radians(yaw)
    cars.append([x + math.cos(r)*3400, y + math.sin(r)*3400, z, yaw + 90, i])
json.dump({"segs": segs, "buildings": blds, "park": park, "cars": cars, "keep": KEEP}, open('town_plan.json', 'w'))
print("segs", len(segs), "buildings", len(blds), cnt, "cars", len(cars))
# ---- preview (image-oriented, 1px = 200 UU) ----
PW, PH = 480, 320; img = [[(0, 0, 0)]*PW for _ in range(PH)]
for r in range(PH):
    for c in range(PW):
        X = -(c-PW/2)*200.0; Y = -(r-PH/2)*200.0; z = z_at(X, Y)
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
for x, y, *_ in blds: dot(x, y, (230,40,200), 6)
for c in cells: dot(c[0], c[1], (255,255,255), 5)
for x, y, *_ in cars: dot(x, y, (255,255,0), 2)
dot(fx, fy, (0,255,255), 4)
rows = b''.join(b'\x00' + bytes(v for p in row for v in p) for row in img)
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open('town_plan_preview.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', PW, PH, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows, 6)) + chunk(b'IEND', b''))
