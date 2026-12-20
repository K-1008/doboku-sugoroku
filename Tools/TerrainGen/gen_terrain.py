"""Doboroku_Main terrain generator (pure Python, no numpy).

World <-> layout image (Docs/マップ/配置図.png, 1536x1024):
  1 grid band = 42.8 px = 4000 UU  ->  1 px = 93.46 UU
  image center (535.5, 410.5) = world origin
  X = -(px - 535.5) * K     (screen-right = -X for the yaw-90 game camera)
  Y = -(py - 410.5) * K     (screen-up    = +Y)
Landscape: 2017x2017 verts, 100 UU spacing, origin -100800. We build 505x505 (400 UU)
and let LandscapeService.resize_heightmap upsample (bicubic).
"""
import zlib, struct, math, json, sys, random

SRC = r"C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev\Docs\マップ\配置図.png"
OUT = sys.argv[1]
K = 93.46
N = 505
STEP = 400.0
ORG = -100800.0

# ---------- PNG decode (8-bit RGB/RGBA) ----------
def read_png(path):
    data = open(path, 'rb').read()
    pos = 8; idat = b''; w = h = ct = 0
    while pos < len(data):
        ln, typ = struct.unpack('>I4s', data[pos:pos+8]); body = data[pos+8:pos+8+ln]; pos += 12+ln
        if typ == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT': idat += body
        elif typ == b'IEND': break
    bpp = 4 if ct == 6 else 3
    raw = zlib.decompress(idat); stride = w*bpp
    img = bytearray(h*stride); prev = bytearray(stride); p = 0
    for y in range(h):
        f = raw[p]; p += 1; line = bytearray(raw[p:p+stride]); p += stride
        if f == 1:
            for i in range(bpp, stride): line[i] = (line[i] + line[i-bpp]) & 255
        elif f == 2:
            for i in range(stride): line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride): line[i] = (line[i] + ((line[i-bpp] if i >= bpp else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0; b = prev[i]; c = prev[i-bpp] if i >= bpp else 0
                pa, pb, pc = abs(b-c), abs(a-c), abs(a+b-2*c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        img[y*stride:(y+1)*stride] = line; prev = line
    return w, h, bpp, img

W, H, BPP, IMG = read_png(SRC)
def is_water(px, py):
    px = int(px); py = int(py)
    if px < 0 or py < 0 or px >= W or py >= H: return False
    i = (py*W + px)*BPP; r, g, b = IMG[i], IMG[i+1], IMG[i+2]
    return b > 140 and b > r + 50 and b > g + 10

MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 43, 1028, 89, 732
def to_px(X, Y): return 535.5 - X/K, 410.5 - Y/K
def to_world(px, py): return -(px-535.5)*K, -(py-410.5)*K

# ---------- sea mask ----------
sea = [[False]*N for _ in range(N)]
for j in range(N):
    for i in range(N):
        X = ORG + i*STEP; Y = ORG + j*STEP; px, py = to_px(X, Y)
        if MAP_X0 <= px <= MAP_X1 and MAP_Y0 <= py <= MAP_Y1:
            if py < 440: continue            # rivers in the north are carved by hand
            c = sum(is_water(px+dx, py+dy) for dx in (-2, 0, 2) for dy in (-2, 0, 2))
            sea[j][i] = c >= 5
        else:
            if py > MAP_Y1: sea[j][i] = True                       # south: open ocean
            elif px > MAP_X1 and py > 560: sea[j][i] = True       # south-east ocean
            elif px < MAP_X0 and py > 650: sea[j][i] = True       # south-west ocean
# keep only the component connected to the south edge
keep = [[False]*N for _ in range(N)]; stack = [(0, i) for i in range(N) if sea[0][i]]
for s in stack: keep[s[0]][s[1]] = True
while stack:
    j, i = stack.pop()
    for dj, di in ((1,0),(-1,0),(0,1),(0,-1)):
        a, b = j+dj, i+di
        if 0 <= a < N and 0 <= b < N and sea[a][b] and not keep[a][b]:
            keep[a][b] = True; stack.append((a, b))
def morph(m, r, dil):
    out = [[False]*N for _ in range(N)]
    for j in range(N):
        for i in range(N):
            vals = [m[a][b] for a in range(max(0,j-r), min(N,j+r+1)) for b in range(max(0,i-r), min(N,i+r+1))]
            out[j][i] = any(vals) if dil else all(vals)
    return out
sea = morph(morph(keep, 2, True), 2, False)   # close gaps (boats, piers)

# ---------- helpers ----------
def smooth(t): t = max(0.0, min(1.0, t)); return t*t*(3-2*t)
def seg_dist(px, py, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy)), t
def poly_dist(px, py, pts, widths):
    best = (1e9, 0)
    for k in range(len(pts)-1):
        d, t = seg_dist(px, py, pts[k], pts[k+1])
        if d < best[0]: best = (d, widths[k]*(1-t)+widths[k+1]*t)
    return best
random.seed(7)
GR = [[random.random() for _ in range(64)] for _ in range(64)]
def vnoise(x, y):
    xi, yi = int(math.floor(x)), int(math.floor(y)); xf, yf = x-xi, y-yi
    def g(a, b): return GR[a % 64][b % 64]
    u, v = smooth(xf), smooth(yf)
    return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v) + (g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v
def fbm(x, y): return vnoise(x, y)*0.6 + vnoise(x*2.1, y*2.1)*0.3 + vnoise(x*4.3, y*4.3)*0.1

# ---------- layout (image pixels) ----------
MAIN = [(515,20),(512,100),(514,160),(520,210),(532,270),(545,330),(540,390),(520,440),(492,480),(478,530),(490,580),(510,640)]
MAIN_W = [9,9,10,11,12,13,14,15,16,18,22,26]           # half-width px
CHB = [(748,245),(742,300),(731,360),(724,410),(735,460),(760,510),(792,552)]
CHB_W = [4,7,9,10,11,12,14]
CELLS = [(85,358),(128,398),(180,432),(237,460),(297,481),(363,494),(624,441),(667,397),(684,345),(664,289),
         (621,246),(604,206),(645,168),(697,158),(795,188),(838,221),(880,249),(923,273),(965,305),(998,341),
         (1010,386),(1010,433),(1000,478),(984,523),(960,567),(930,607),(905,648),(952,685)]
ROCKS = [(455,622,22,2200),(566,602,16,1600),(432,690,20,2000),(520,700,18,1700),(610,690,14,1300),
         (70,600,28,1800),(1015,705,24,2000),(350,720,14,1200)]
HILLS = []   # 2026-09-19: town hills removed (towns must be flat for buildings/streets)

def north_edge(px):   # py above which mountains begin (lower py = further north)
    pts = [(43,265),(160,215),(300,190),(430,185),(500,165),(560,135),(760,128),(830,175),(930,200),(1028,250)]
    for (a,ya),(b,yb) in zip(pts, pts[1:]):
        if px <= b: return ya + (yb-ya)*(px-a)/(b-a)
    return 250
def height(X, Y):
    px, py = to_px(X, Y)
    z = 0.0
    # --- mountains: north band + west/east outside the map ---
    ne = north_edge(max(MAP_X0, min(MAP_X1, px)))
    m = smooth((ne - py)/70.0)
    if px < MAP_X0: m = max(m, smooth((MAP_X0 - px)/120.0) * smooth((640 - py)/120.0))
    if px > MAP_X1: m = max(m, smooth((px - MAP_X1)/120.0) * smooth((520 - py)/120.0))
    if m > 0:
        far = 1.0 + max(0.0, (ne - py)/200.0) + max(0.0, (MAP_X0-px)/300.0) + max(0.0, (px-MAP_X1)/300.0)
        z += m * (4200*far) * (0.55 + 0.9*fbm(px/55.0, py/55.0))
    # --- gentle hills ---
    for hx, hy, r, hh in HILLS:
        d = math.hypot(px-hx, py-hy)
        if d < r: z += hh * (0.5+0.5*math.cos(math.pi*d/r))
    z += 60*(fbm(px/25.0+11, py/25.0+3)-0.5)
    # --- sea ---
    return z
heights = [[0.0]*N for _ in range(N)]
for j in range(N):
    for i in range(N):
        heights[j][i] = height(ORG+i*STEP, ORG+j*STEP)
# sea: blend using blurred sea fraction (radius 3 samples = 1200 UU)
R = 3
frac = [[0.0]*N for _ in range(N)]
for j in range(N):
    for i in range(N):
        tot = cnt = 0
        for a in range(max(0,j-R), min(N,j+R+1)):
            row = sea[a]
            for b in range(max(0,i-R), min(N,i+R+1)):
                tot += row[b]; cnt += 1
        frac[j][i] = tot/cnt
for j in range(N):
    for i in range(N):
        f = frac[j][i]
        if f > 0:
            depth = -900 - 1500*smooth((f-0.5)/0.5)
            heights[j][i] = heights[j][i]*(1-smooth(f*1.6)) + depth*smooth(f*1.6)
# rocks in the sea / coast
for j in range(N):
    for i in range(N):
        px, py = to_px(ORG+i*STEP, ORG+j*STEP)
        for rx, ry, r, hh in ROCKS:
            d = math.hypot(px-rx, py-ry)
            if d < r:
                heights[j][i] = max(heights[j][i], -600 + (hh+600)*(0.5+0.5*math.cos(math.pi*d/r))*(0.7+0.6*fbm(px/6.0, py/6.0)))
# rivers (rough carve only — see NOTE below)
# NOTE (2026-09-20): at 400 UU per sample this grid cannot hold a river bank, so this pass only
# scoops out a shallow dish and the water read as a puddle. The real channel (flat bed + steep
# bank) is cut afterwards at full resolution by carve_rivers.py. Pipeline:
#   gen_terrain.py hm505.png  ->  upsample.py hm505.png hm2017.png 2017
#   ->  carve_rivers.py hm2017.png hm2017_deep.png  ->  LandscapeService.import_heightmap
# carve_rivers.py only ever LOWERS ground and never touches anything past 2.2w, so it can also be
# re-run on the heightmap that is already in the level (that is how it was first applied).
for j in range(N):
    for i in range(N):
        px, py = to_px(ORG+i*STEP, ORG+j*STEP)
        for pts, ws in ((MAIN, MAIN_W), (CHB, CHB_W)):
            d, w = poly_dist(px, py, pts, ws)
            if d < w*2.2:
                t = smooth((d - w*0.6)/(w*1.6))           # 0 in channel, 1 at bank edge
                bed = -700.0
                heights[j][i] = heights[j][i]*t + bed*(1-t) if heights[j][i] > bed else heights[j][i]
# flat pads under cells + route corridor (cut hills only)
cells_w = [to_world(*c) for c in CELLS]
for j in range(N):
    for i in range(N):
        X, Y = ORG+i*STEP, ORG+j*STEP
        z = heights[j][i]
        for k in range(len(cells_w)-1):
            if k == 5: continue                           # 6->7 crosses the river (bridge)
            (ax, ay), (bx, by) = cells_w[k], cells_w[k+1]
            d, _ = seg_dist(X, Y, (ax, ay), (bx, by))
            if d < 3200 and z > 0:
                z = z * smooth((d-1400)/1800.0)
        for k, (cx, cy) in enumerate(cells_w):
            d = math.hypot(X-cx, Y-cy)
            r0 = 2500 if k in (0, 27) else 1900
            if d < r0 + 1800:
                t = smooth((d - r0)/1800.0)
                z = z*t
        heights[j][i] = 16000.0*math.tanh(z/16000.0) if z > 0 else z

# ---------- write 16-bit grayscale PNG ----------
LZ, SZ = 100.0, 100.0
def enc(z): return max(0, min(65535, int(round(32768 + (z - LZ)*128.0/SZ))))
rows = bytearray()
for j in range(N):
    rows.append(0)
    for i in range(N): rows += struct.pack('>H', enc(heights[j][i]))
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 16, 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(rows), 6)) + chunk(b'IEND', b'')
open(OUT, 'wb').write(png)

# ---------- colored preview (image orientation: left=+X, up=+Y) ----------
PW = 460; PH = 300; prev = bytearray()
for r in range(PH):
    prev.append(0)
    for c in range(PW):
        X = -(c - PW/2)*330.0; Y = -(r - PH/2)*330.0
        i = int(round((X-ORG)/STEP)); j = int(round((Y-ORG)/STEP)); z = heights[j][i]
        if z < -150: col = (40, 110, 200) if z > -1200 else (20, 70, 160)
        elif z < 40: col = (205, 190, 140) if frac[j][i] > 0.05 else (120, 180, 90)
        elif z < 1500: col = (90, 150, 70)
        elif z < 5000: col = (60, 110, 55)
        else: col = (150, 145, 140)
        prev += bytes(col)
for cx, cy in cells_w:
    pass
pimg = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', PW, PH, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(prev), 6)) + chunk(b'IEND', b'')
open(OUT.replace('.png', '_preview.png'), 'wb').write(pimg)
json.dump([[round(x), round(y)] for x, y in cells_w], open(OUT.replace('.png', '_cells.json'), 'w'))
zs = [z for row in heights for z in row]
print("done", min(zs), max(zs))
