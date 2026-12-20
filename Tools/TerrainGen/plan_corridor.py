"""Split the board route into a central sidewalk (pieces) and an offset roadway (cars).
Reads corridor_backup.json + hm505.png, writes corridor_plan.json."""
import zlib, struct, json, math

OFFSET, ROAD_W, WALK_W = 2000.0, 1500.0, 1600.0
BRIDGE_A, BRIDGE_B = 7167.0, 18067.0      # along the segment-6 straight line
K = 93.46; ORG, STEP, N = -100800.0, 400.0, 505
d = open('hm505.png', 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12 + ln
    if t == b'IDAT': idat += b
raw = zlib.decompress(idat)
H = [[100+(v-32768)*100/128 for v in struct.unpack('>%dH' % N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
def z_at(x, y):
    i = int(round((x-ORG)/STEP)); j = int(round((y-ORG)/STEP))
    return H[j][i] if 0 <= i < N and 0 <= j < N else None
def strip_z(a, b, nx, ny, half):
    zs = []
    for i in range(17):
        t = i/16.0; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        for o in (-half, 0.0, half):
            z = z_at(x+nx*o, y+ny*o)
            zs.append(-9999 if z is None else z)
    return min(zs), max(zs)

bk = json.load(open('corridor_backup.json'))
cells = [r['loc'] for r in bk['cells']]; roads = bk['roads']
def unit(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy); return dx/L, dy/L, L
def yaw_of(ux, uy): return math.degrees(math.atan2(uy, ux)) - 90.0

# which offset is viable per segment (left positive); drop the roadway if none
via = {}
for k in range(len(cells)-1):
    a, b = cells[k], cells[k+1]; ux, uy, L = unit(a, b); nx, ny = -uy, ux
    for off in (2000.0, 1700.0, 1400.0):
        lo, hi = strip_z((a[0]+nx*off, a[1]+ny*off), (b[0]+nx*off, b[1]+ny*off), nx, ny, ROAD_W/2)
        if lo > -60:
            via[k] = off; break
    else: via[k] = None
print('per-segment roadway offset:', {k+1: v for k, v in via.items() if v != 2000.0})

def joint(i, off):                          # mitre vertex of the offset polyline
    if i == 0:   ux, uy, _ = unit(cells[0], cells[1]); bx, by = -uy, ux
    elif i == len(cells)-1: ux, uy, _ = unit(cells[-2], cells[-1]); bx, by = -uy, ux
    else:
        ax, ay, _ = unit(cells[i-1], cells[i]); cx, cy, _ = unit(cells[i], cells[i+1])
        n1 = (-ay, ax); n2 = (-cy, cx)
        bx, by = n1[0]+n2[0], n1[1]+n2[1]; bl = math.hypot(bx, by) or 1.0; bx, by = bx/bl, by/bl
        s = max(0.4, bx*n1[0]+by*n1[1]); bx, by = bx/s, by/s
    return [cells[i][0]+bx*off, cells[i][1]+by*off]

def tile(label, a, b, width, base, dz, mesh=None, kind='roadway'):
    ux, uy, L = unit(a, b); nx, ny = -uy, ux
    lo, hi = strip_z(a, b, nx, ny, width/2)
    return {"label": label, "kind": kind, "mesh": mesh,
            "loc": [(a[0]+b[0])/2, (a[1]+b[1])/2, (hi if hi > -9000 else 0.0)+dz],
            "yaw": yaw_of(ux, uy), "scale": [width/base, L/base, 1.0], "len": round(L)}

# match each paved road actor to its segment
seg_of = {lab: int(lab.rsplit('_', 1)[1]) - 1 for lab in roads if lab.startswith('Town_Road_')}
via[5] = OFFSET          # crossing: only the west approach is paved, and that side is land
plan = {"roadway": [], "sidewalk": [], "new": [], "dropped": []}
for lab in sorted(seg_of):
    k = seg_of[lab]; off = via[k]
    if off is None: plan["dropped"].append({"label": lab, "seg": k+1}); continue
    if k == 5:                                   # river crossing: west approach only
        a0, b0 = cells[5], cells[6]; ux, uy, L = unit(a0, b0); nx, ny = -uy, ux
        a = [a0[0]+ux*BRIDGE_B+nx*off, a0[1]+uy*BRIDGE_B+ny*off]; b = joint(6, off)
    else:
        a, b = joint(k, off), joint(k+1, off)
    t = tile(lab, a, b, ROAD_W, 1500.0, 12.0); t["seg"] = k+1; t["offset"] = off
    plan["roadway"].append(t)
# east dirt approach of the crossing, for the cars waiting at the missing bridge
a0, b0 = cells[5], cells[6]; ux, uy, L = unit(a0, b0); nx, ny = -uy, ux
t = tile("Route_CarDirt_06", [a0[0]+nx*OFFSET, a0[1]+ny*OFFSET],
         [a0[0]+ux*BRIDGE_A+nx*OFFSET, a0[1]+uy*BRIDGE_A+ny*OFFSET], 1300.0, 100.0, 10.0,
         mesh="/Engine/BasicShapes/Plane", kind="dirt")
t["scale"] = [t["scale"][1], t["scale"][0], 1.0]; t["yaw"] = yaw_of(ux, uy)+90.0   # Plane: X=length
t["seg"] = 6; plan["new"].append(t)
# sidewalk on the paved part of the route (segments 6-west .. 27)
for k in range(5, len(cells)-1):
    a, b = cells[k], cells[k+1]
    if k == 5: a = [a[0]+ux*BRIDGE_B, a[1]+uy*BRIDGE_B]
    t = tile("Route_Walk_%02d" % (k+1), a, b, WALK_W, 1500.0, 13.0,
             mesh="/Game/BluBlu/../SM_Set_B_Tiles_09", kind="sidewalk"); t["seg"] = k+1
    plan["sidewalk"].append(t)
# ---- mitre extension so the outer corners close, with a Z stagger against z-fighting ----
def turn_at(i):
    if i <= 0 or i >= len(cells)-1: return 0.0
    ax, ay, _ = unit(cells[i-1], cells[i]); cx, cy, _ = unit(cells[i], cells[i+1])
    return abs(math.degrees(math.atan2(ax*cy-ay*cx, ax*cx+ay*cy)))
for t in plan["roadway"]:
    k = t["seg"]-1
    e0 = ROAD_W/2*math.tan(math.radians(min(80.0, turn_at(k)))/2)
    e1 = ROAD_W/2*math.tan(math.radians(min(80.0, turn_at(k+1)))/2)
    if t["seg"] == 6: e0 = 0.0
    L = t["len"] + e0 + e1
    r = math.radians(t["yaw"] + 90.0)
    t["loc"][0] += math.cos(r)*(e1-e0)/2; t["loc"][1] += math.sin(r)*(e1-e0)/2
    t["loc"][2] += 2.0 * (t["seg"] % 2)
    t["scale"][1] = L/1500.0; t["ext"] = [round(e0), round(e1)]

# ---- props standing inside the new roadway ----
def inside(p, t, w, pad):
    r = math.radians(t["yaw"]+90.0); ux, uy = math.cos(r), math.sin(r)
    dx, dy = p[0]-t["loc"][0], p[1]-t["loc"][1]
    return abs(dx*ux+dy*uy) < t["scale"][1]*1500/2+pad and abs(-dx*uy+dy*ux) < w/2+pad
hits = []
for pr in bk["buildings"]:
    if pr["label"].startswith("Town_Street"): continue
    for t in plan["roadway"]:
        if inside(pr["loc"], t, ROAD_W, 400.0):
            hits.append({"label": pr["label"], "seg": t["seg"]}); break
plan["prop_hits"] = hits
json.dump(plan, open('corridor_plan.json', 'w'), indent=1)
print("props inside the roadway:", len(hits), [h["label"] for h in hits])
print("roadway", len(plan["roadway"]), "sidewalk", len(plan["sidewalk"]), "new", len(plan["new"]), "dropped", plan["dropped"])
