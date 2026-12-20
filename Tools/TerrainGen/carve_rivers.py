"""Deepen the river channels in an already-generated 2017x2017 heightmap.

gen_terrain.py builds the base terrain at 505x505 (400 UU per sample), which is far too coarse to
hold a river bank: the channel came out as a wide, gently sloping dish, so the water read as a
shallow puddle. This pass runs on the FULL-RESOLUTION heightmap (100 UU per sample) and re-cuts the
rivers as a real channel: a wide flat bed, then a steep bank back up to the plain.

  d <= 1.5w          bed      (-520 .. -1450 UU, deeper where the river is wider)
  1.5w < d <= 2.2w   bank     (smoothstep from the bed back to the existing ground)
  d > 2.2w           untouched

Nothing outside 2.2w moves (that is the footprint the old carve already had), the pass only ever
LOWERS ground, and its strength fades out above z=+100 so sea rocks and gorge walls are left alone.

usage: carve_rivers.py in.png out.png
"""
import zlib, struct, math, sys

SRC, DST = sys.argv[1], sys.argv[2]
K = 93.46           # UU per layout-image pixel
STEP = 100.0        # landscape vertex spacing
ORG = -100800.0
LZ, SZ = 100.0, 100.0

BED_MIN, BED_MAX = 520.0, 1450.0    # channel depth below z=0, by river width
BED_PER_W = 0.95                    # bed depth = 0.95 x half-width
FLAT = 1.5                          # flat bed out to 1.5w
EDGE = 2.2                          # bank reaches the existing ground at 2.2w

MAIN = [(515,20),(512,100),(514,160),(520,210),(532,270),(545,330),(540,390),(520,440),(492,480),(478,530),(490,580),(510,640)]
MAIN_W = [9,9,10,11,12,13,14,15,16,18,22,26]
CHB = [(748,245),(742,300),(731,360),(724,410),(735,460),(760,510),(792,552)]
CHB_W = [4,7,9,10,11,12,14]

def smooth(t): t = max(0.0, min(1.0, t)); return t*t*(3-2*t)
def to_px(X, Y): return 535.5 - X/K, 410.5 - Y/K

# ---------- read ----------
d = open(SRC, 'rb').read(); pos = 8; idat = b''; N = 0
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IHDR': N = struct.unpack('>I', b[:4])[0]
    elif t == b'IDAT': idat += b
raw = zlib.decompress(idat); st = N*2
rows = [list(struct.unpack('>%dH' % N, raw[y*(st+1)+1:(y+1)*(st+1)])) for y in range(N)]
def dec(v): return LZ + (v - 32768)*SZ/128.0
def enc(z): return max(0, min(65535, int(round(32768 + (z - LZ)*128.0/SZ))))

# ---------- closest river segment per pixel, inside the corridor only ----------
best = {}
for pts, ws in ((MAIN, MAIN_W), (CHB, CHB_W)):
    for k in range(len(pts)-1):
        (ax, ay), (bx, by) = pts[k], pts[k+1]
        wmax = max(ws[k], ws[k+1])
        # pixel-index bbox of this segment, in landscape samples
        xs, ys = [], []
        for px, py in ((ax, ay), (bx, by)):
            X, Y = -(px-535.5)*K, -(py-410.5)*K
            xs.append((X-ORG)/STEP); ys.append((Y-ORG)/STEP)
        m = EDGE*wmax*K/STEP + 2
        i0, i1 = int(min(xs)-m), int(max(xs)+m)+1
        j0, j1 = int(min(ys)-m), int(max(ys)+m)+1
        for j in range(max(0, j0), min(N, j1)):
            Y = ORG + j*STEP
            for i in range(max(0, i0), min(N, i1)):
                px, py = to_px(ORG + i*STEP, Y)
                dx, dy = bx-ax, by-ay; L = dx*dx + dy*dy
                tt = 0.0 if L == 0 else max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/L))
                dist = math.hypot(px-(ax+tt*dx), py-(ay+tt*dy))
                w = ws[k]*(1-tt) + ws[k+1]*tt
                if dist >= w*EDGE: continue
                cur = best.get((j, i))
                if cur is None or dist/w < cur[0]/cur[1]: best[(j, i)] = (dist, w)

# ---------- carve ----------
lowered = 0; deepest = 0.0
for (j, i), (dist, w) in best.items():
    z = dec(rows[j][i])
    bed = -max(BED_MIN, min(BED_MAX, BED_PER_W*w*K))
    t = smooth((dist - w*FLAT)/(w*(EDGE-FLAT)))
    zc = z*t + bed*(1-t)
    if zc >= z: continue
    k = 1.0 - smooth((z - 100.0)/400.0)      # leave rocks / gorge walls alone
    zn = z + k*(zc - z)
    if zn < z - 0.5:
        rows[j][i] = enc(zn); lowered += 1; deepest = min(deepest, zn)
print("corridor px", len(best), "lowered", lowered, "deepest", round(deepest))

# ---------- write ----------
out = bytearray()
for j in range(N):
    out.append(0); out += struct.pack('>%dH' % N, *rows[j])
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open(DST, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 16, 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(out), 6)) + chunk(b'IEND', b''))
print("wrote", DST)
