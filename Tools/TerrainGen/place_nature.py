"""Compute Willowwood foliage placements from the generated heightmap (hm505.png, 400 UU/sample).
Writes nature_points.json: {"trees": [[x,y,z],...], "coast_rocks": [...], "big_rocks": [...]}.
usage: place_nature.py hm505.png out.json"""
import zlib, struct, json, math, random, sys
src, dst = sys.argv[1], sys.argv[2]
d = open(src, 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IHDR': N = struct.unpack('>I', b[:4])[0]
    elif t == b'IDAT': idat += b
raw = zlib.decompress(idat)
H = [[100 + (v-32768)*100/128 for v in struct.unpack('>%dH' % N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
ORG, STEP = -100800.0, 400.0
def z_at(x, y):
    fi, fj = (x-ORG)/STEP, (y-ORG)/STEP; i, j = int(fi), int(fj)
    if not (0 <= i < N-1 and 0 <= j < N-1): return None
    u, v = fi-i, fj-j
    return (H[j][i]*(1-u)+H[j][i+1]*u)*(1-v) + (H[j+1][i]*(1-u)+H[j+1][i+1]*u)*v
def slope(x, y):
    a, b, c, e = z_at(x+400, y), z_at(x-400, y), z_at(x, y+400), z_at(x, y-400)
    if None in (a, b, c, e): return 90
    return math.degrees(math.atan(math.hypot(a-b, c-e)/800.0))
random.seed(11)
trees, coast, big = [], [], []
# visible band only (game camera looks north from the sea side)
X0, X1, Y0, Y1 = -85000, 85000, -30000, 85000
g = 1700.0
y = Y0
while y < Y1:
    x = X0
    far = max(0.0, (y-35000)/50000.0) + max(0.0, (abs(x)-55000)/40000.0)
    while x < X1:
        sp = g*(1+1.2*max(0.0, (y-35000)/50000.0)+0.8*max(0.0, (abs(x)-55000)/30000.0))
        px, py = x + random.uniform(-0.45, 0.45)*sp, y + random.uniform(-0.45, 0.45)*sp
        z = z_at(px, py)
        if z is not None:
            s = slope(px, py)
            if 250 < z < 12500 and s < 40:
                trees.append([round(px), round(py), round(z)])
            elif -450 < z < -60 and random.random() < 0.18:
                coast.append([round(px), round(py), round(z)])
        x += sp
    y += g
# big rocks on the sea stacks (peaks of the rock bumps in gen_terrain.ROCKS)
K = 93.46
for rx, ry, r, hh in [(455,622,22,2200),(566,602,16,1600),(432,690,20,2000),(520,700,18,1700),(610,690,14,1300),(1015,705,24,2000),(350,720,14,1200)]:
    X, Y = -(rx-535.5)*K, -(ry-410.5)*K
    big.append([round(X), round(Y), round(z_at(X, Y) or 0), round(r*K)])
json.dump({"trees": trees, "coast_rocks": coast, "big_rocks": big}, open(dst, 'w'))
print("trees", len(trees), "coast", len(coast), "big", len(big))
