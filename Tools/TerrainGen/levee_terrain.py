"""Regrade the main river's banks so a levee can sit neatly along both sides (2026-09-22).

The river channel (carve_rivers.py) has a smoothstep bank whose rim wanders a little, so a straight
seawall never lined up with it. This pass works in the frame of the Water_River_Main spline
(river_main.json: samples of distance, x, y, tangent x/y, spline width; the spline passes through the
same points as carve_rivers.MAIN and its width is 5.4 x the carve half-width w):

  u <= 1.5w              flat bed      z = -clamp(0.95w, 520, 1450)
  1.5w < u <= 2.2w       planar bank   linear from the bed up to z = 0 at the rim (u = 2.2w)
  2.2w < u <= 2.2w+BERM  levee berm    z = 0   (only on a side that gets a levee)
  then BLEND UU back to the existing ground

Each rule is faded in over RAMP UU at the section ends, and faded out above z=+100 so gorge walls and
rocks are left alone (same guard as carve_rivers.py). It also writes levee_plan.json: for each bank,
the rim line (x, y, outward normal, w, bed) sampled every PATH_STEP UU, which the UE side sweeps into
the levee meshes.

usage: levee_terrain.py hm2017_deep.png river_main.json hm2017_levee.png levee_plan.json
"""
import zlib, struct, math, sys, json

SRC, RIVER, DST, PLAN = sys.argv[1:5]
STEP, ORG, LZ, SZ = 100.0, -100800.0, 100.0, 100.0

BANK_RANGE = (12000.0, 41500.0)                      # spline distance where the bank is made planar
LEVEE = {+1: (12500.0, 40500.0), -1: (13500.0, 36500.0)}   # +1 = east (right of the flow), -1 = west
RAMP = 1200.0
BERM, BLEND = 1200.0, 600.0
PATH_STEP = 150.0

def smooth(t): t = max(0.0, min(1.0, t)); return t*t*(3-2*t)
def bed_of(w): return -max(520.0, min(1450.0, 0.95*w))
def ramp(s, a, b): return smooth((s-a)/RAMP) * smooth((b-s)/RAMP)

# ---------- river frame ----------
S = json.load(open(RIVER))            # [d, x, y, tx, ty, width]
def frame(X, Y, k0, k1):
    """closest point on the spline polyline, samples k0..k1 -> (s, signed u, w)"""
    best = None
    for k in range(max(0, k0), min(len(S)-1, k1)):
        a, b = S[k], S[k+1]
        dx, dy = b[1]-a[1], b[2]-a[2]; L = dx*dx+dy*dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((X-a[1])*dx + (Y-a[2])*dy)/L))
        px, py = a[1]+t*dx, a[2]+t*dy
        dd = (X-px)**2 + (Y-py)**2
        if best is None or dd < best[0]:
            tx, ty = a[3]*(1-t)+b[3]*t, a[4]*(1-t)+b[4]*t
            u = (X-px)*(-ty) + (Y-py)*tx          # + = right of the flow = east
            best = (dd, a[0]+t*(b[0]-a[0]), u, (a[5]*(1-t)+b[5]*t)/5.4)
    return best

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

# ---------- regrade ----------
lo, hi = BANK_RANGE[0]-RAMP, BANK_RANGE[1]+RAMP
seg = [s for s in S if lo-3000 <= s[0] <= hi+3000]
reach = max(s[5] for s in seg)/5.4*2.2 + BERM + BLEND + 200
xs = [s[1] for s in seg]; ys = [s[2] for s in seg]
i0, i1 = int((min(xs)-reach-ORG)/STEP), int((max(xs)+reach-ORG)/STEP)+1
j0, j1 = int((min(ys)-reach-ORG)/STEP), int((max(ys)+reach-ORG)/STEP)+1
coarse = [k for k in range(0, len(S), 6) if lo-3000 <= S[k][0] <= hi+3000]
changed = 0; maxd = 0.0
for j in range(max(0, j0), min(N, j1)):
    Y = ORG + j*STEP
    for i in range(max(0, i0), min(N, i1)):
        X = ORG + i*STEP
        # coarse nearest sample, then the exact frame around it
        dd, kc = min(((X-S[k][1])**2 + (Y-S[k][2])**2, k) for k in coarse)
        if dd > (reach+1200)**2: continue
        f = frame(X, Y, kc-12, kc+12)
        if f is None: continue
        _, s, u, w = f
        au = abs(u); side = 1 if u >= 0 else -1
        z = dec(rows[j][i]); bed = bed_of(w); rim = 2.2*w
        target, wgt = None, 0.0
        if au <= rim:
            wgt = ramp(s, *BANK_RANGE)
            target = bed if au <= 1.5*w else bed*(1.0 - (au-1.5*w)/(0.7*w))
        elif au <= rim + BERM + BLEND:
            wgt = ramp(s, *LEVEE[side]) * (1.0 - smooth((au-rim-BERM)/BLEND))
            target = 0.0
        if target is None or wgt <= 0.0: continue
        k = 1.0 - smooth((z - 100.0)/400.0)
        zn = z + wgt*k*(target - z)
        if abs(zn - z) > 0.5:
            rows[j][i] = enc(zn); changed += 1; maxd = max(maxd, abs(zn-z))
print("changed", changed, "max delta", round(maxd))

# ---------- levee rim lines ----------
def at(dist):
    for k in range(len(S)-1):
        a, b = S[k], S[k+1]
        if a[0] <= dist <= b[0]:
            t = (dist-a[0])/(b[0]-a[0]) if b[0] > a[0] else 0.0
            v = [a[n]*(1-t)+b[n]*t for n in range(6)]
            L = math.hypot(v[3], v[4]); v[3] /= L; v[4] /= L
            return v
    return None
plan = {}
for side, (a, b) in LEVEE.items():
    pts = []
    n = int((b-a)/PATH_STEP)
    for k in range(n+1):
        v = at(a + (b-a)*k/n)
        w = v[5]/5.4; nx, ny = -v[4]*side, v[3]*side     # outward normal
        pts.append({"s": round(v[0], 1), "x": v[1]+nx*2.2*w, "y": v[2]+ny*2.2*w,
                    "nx": nx, "ny": ny, "w": w, "bed": bed_of(w)})
    plan["east" if side > 0 else "west"] = pts
json.dump(plan, open(PLAN, 'w'), indent=0)
print("plan", {k: len(v) for k, v in plan.items()})

# ---------- write ----------
out = bytearray()
for j in range(N):
    out.append(0); out += struct.pack('>%dH' % N, *rows[j])
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open(DST, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 16, 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(out), 6)) + chunk(b'IEND', b''))
print("wrote", DST)
