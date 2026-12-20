"""Left map: give every house a lot (lawn + driveway + stone path + hedges/fence) facing its street.
Reads left_houses.json + left_scene.json, writes lots_plan.json. Houses are only rotated to face their
street and pushed back to make a front yard; nothing else in the level moves."""
import json, math, random
random.seed(7)
import os
ONLY = [x for x in os.environ.get('LOTS_ONLY', '').split(',') if x]
OUT = os.environ.get('LOTS_OUT', 'lots_plan.json')
H = json.load(open('left_houses.json'))
S = json.load(open('left_scene.json'))
LOCAL = {'SM_DT3D_House_B': (1425, 1338), 'SM_DT3D_House_LowPoly': (1228, 1133),
         'SM_DT3D_House_Stylized': (1425, 1306), 'SM_DT3D_Apartment_LowPoly': (2250, 1884)}
SIDEWALK_BACK = 1050.0   # street centre -> back edge of the sidewalk strip
FRONT_YARD = 700.0
DRIVE_W, SIDE_M, BACK_M = 1200.0, 450.0, 450.0


def rect(cx, cy, ang, hu, hv):          # oriented rectangle: centre, angle of the u axis (deg), half sizes
    r = math.radians(ang); ux, uy = math.cos(r), math.sin(r); vx, vy = -uy, ux
    return [(cx + su*ux*hu + sv*vx*hv, cy + su*uy*hu + sv*vy*hv) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def overlap(p, q, eps=0.0):
    for poly in (p, q):
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i+1) % 4]
            nx, ny = y2-y1, x1-x2; L = math.hypot(nx, ny) or 1; nx, ny = nx/L, ny/L
            a = [x*nx+y*ny for x, y in p]; b = [x*nx+y*ny for x, y in q]
            if max(a) - eps <= min(b) or max(b) - eps <= min(a): return False
    return True


# ---- absolute heights from the carved full-res heightmap (same one imported into the level) ----
import zlib, struct
N2, ORG2, STEP2 = 2017, -100800.0, 100.0
d = open('hm2017_deep.png', 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); pos += 8
    if t == b'IDAT': idat += d[pos:pos+ln]
    pos += ln + 4
raw = zlib.decompress(idat); RW = N2*2+1


def gz(x, y):
    i = int(round((x-ORG2)/STEP2)); j = int(round((y-ORG2)/STEP2))
    i = max(0, min(N2-1, i)); j = max(0, min(N2-1, j))
    v = struct.unpack_from('>H', raw, j*RW + 1 + i*2)[0]
    return 100 + (v-32768)/1.28


def zmax(x, y, ang, hu, hv):
    r = math.radians(ang); ux, uy = math.cos(r), math.sin(r); vx, vy = -uy, ux
    return max(gz(x+ux*hu*su+vx*hv*sv, y+uy*hu*su+vy*hv*sv) for su in (-1, 0, 1) for sv in (-1, 0, 1))




def spread(x, y, ang, hu, hv):
    r = math.radians(ang); ux, uy = math.cos(r), math.sin(r); vx, vy = -uy, ux
    zs = [gz(x+ux*hu*su+vx*hv*sv, y+uy*hu*su+vy*hv*sv) for su in (-1, -.5, 0, .5, 1) for sv in (-1, -.5, 0, .5, 1)]
    return max(zs) - min(zs)


# ---- obstacles ----
obs = []
hl = {h['label'] for h in H}
for o in S:
    lab = o['label']
    if lab in hl: continue
    if lab.startswith('Cell_'):
        r = 1650 if ('Start' in lab or 'Goal' in lab) else 1350
        obs.append((lab, rect(o['x'], o['y'], 0, r, r), 'hard'))
    elif lab.startswith(('Town_Street', 'Town_TunnelRoad')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 760*o['sx'], 760*o['sy']), 'road'))
    elif lab.startswith(('Town_DirtRoad', 'Route_CarDirt')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 50*o['sx'], 50*o['sy']+250), 'road'))
    elif lab.startswith('Town_Sidewalk'):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 750*o['sx'], 750*o['sy']), 'road'))
    elif lab.startswith('Lot_'):
        if 'Plane' in o['mesh'] or o['mesh'] == 'Plane': obs.append((lab, rect(o['x'], o['y'], o['yaw'], 50*o['sx'], 50*o['sy']), 'hard'))
        elif 'Tiles_09' in o['mesh']: obs.append((lab, rect(o['x'], o['y'], o['yaw'], 750*o['sx'], 750*o['sy']), 'hard'))
    elif lab.startswith(('Town_Bld', 'Town_Mid', 'Town_Cityhall', 'Town_Park', 'Facility_', 'Town_Apt', 'Town_House')):
        obs.append((lab, rect(o['bx'], o['by'], 0, o['ex'], o['ey']), 'hard'))
soft = [o for o in S if o['label'].startswith(('Town_Bush', 'Town_Tree', 'Town_Car'))]
# the other houses are obstacles at their CURRENT footprint until they are planned
for h in H:
    a, b = LOCAL[h['mesh']]
    obs.append((h['label'], rect(h['x'], h['y'], h['yaw'], a, b), 'hard'))


def hits(poly, kinds=('hard', 'road'), skip=()):
    return [lab for lab, q, k in obs if k in kinds and lab not in skip and overlap(poly, q, 30)]


plan = {'houses': [], 'planes': [], 'paths': [], 'bushes': [], 'fences': [], 'cars': [], 'remove': []}
car_budget = 6
for idx, h in enumerate(sorted(H, key=lambda h: h['label'])):
    if ONLY and h['label'] not in ONLY: continue
    s = h['near']
    a, b = LOCAL[h['mesh']]
    if s is None or abs(s['v']) > 4000:
        plan['houses'].append({'label': h['label'], 'skip': 'no street'}); continue
    dang = s['syaw'] + 90.0                          # street direction
    dx, dy = math.cos(math.radians(dang)), math.sin(math.radians(dang))
    sg = 1.0 if s['v'] > 0 else -1.0
    nx, ny = -dy*sg, dx*sg                           # normal, pointing from the street to the house
    ox, oy = s['sx'], s['sy']
    u0 = (h['x']-ox)*dx + (h['y']-oy)*dy             # keep the house where it is along the street
    uang = math.degrees(math.atan2(dy, dx))          # u axis angle

    def P(u, v): return (ox + dx*u + nx*v, oy + dy*u + ny*v)

    def R(u0_, u1_, v0_, v1_):
        c = P((u0_+u1_)/2, (v0_+v1_)/2)
        return rect(c[0], c[1], uang, abs(u1_-u0_)/2, abs(v1_-v0_)/2)
    own = [s['label'], h['label']]
    # push the house back for a front yard, as far as the space behind allows
    vc_now = abs(s['v']); vc = vc_now
    for target in range(int(SIDEWALK_BACK + FRONT_YARD + b), int(vc_now) - 1, -50):
        if not hits(R(u0-a-150, u0+a+150, target-b, target+b+150), skip=own):
            vc = float(target); break
    front, back = vc - b, vc + b
    v0 = SIDEWALK_BACK
    vb = back + BACK_M
    while vb > back + 60 and hits(R(u0-a-SIDE_M, u0+a+SIDE_M, back, vb), skip=own): vb -= 60
    lot_l, lot_r = u0-a-SIDE_M, u0+a+SIDE_M
    while lot_l < u0-a-60 and hits(R(lot_l, u0-a, v0, vb), skip=own): lot_l += 60
    while lot_r > u0+a+60 and hits(R(u0+a, lot_r, v0, vb), skip=own): lot_r -= 60
    def flat(u0_, u1_, v0_, v1_):
        c = P((u0_+u1_)/2, (v0_+v1_)/2)
        return spread(c[0], c[1], uang, abs(u1_-u0_)/2, abs(v1_-v0_)/2) <= 45
    while vb > back + 60 and not flat(lot_l, lot_r, v0, vb): vb -= 60
    while lot_l < u0-a-60 and not flat(lot_l, lot_r, v0, vb): lot_l += 60
    while lot_r > u0+a+60 and not flat(lot_l, lot_r, v0, vb): lot_r -= 60
    drive = None
    for sd in ([1, -1] if idx % 2 == 0 else [-1, 1]):
        dl = front + b*0.9                           # driveway reaches beside the house
        if sd > 0: du0, du1 = u0+a+150, u0+a+150+DRIVE_W
        else:      du0, du1 = u0-a-150-DRIVE_W, u0-a-150
        if not hits(R(du0-150, du1+150, v0, dl), skip=own) and flat(du0, du1, v0, dl):
            drive = (du0, du1, v0, dl, sd); break
    if drive:
        if drive[4] > 0: lot_r = max(lot_r, drive[1]+200)
        else:            lot_l = min(lot_l, drive[0]-200)
    # replace this house's old footprint with its lot
    obs[:] = [t for t in obs if t[0] != h['label']]
    obs.append((h['label']+'_lot', R(lot_l, lot_r, v0, vb), 'hard'))
    yaw_house = math.degrees(math.atan2(-ny, -nx)) - 90.0   # front (+Y) faces the street
    hx, hy = P(u0, vc)
    plan['houses'].append({'label': h['label'], 'x': hx, 'y': hy, 'yaw': yaw_house,
                           'moved': round(math.hypot(hx-h['x'], hy-h['y'])),
                           'rot': round(((h['yaw']-yaw_house+180) % 360)-180), 'drive': bool(drive)})

    def plane(kind, u0_, u1_, v0_, v1_, z):
        c = P((u0_+u1_)/2, (v0_+v1_)/2)
        plan['planes'].append({'kind': kind, 'x': c[0], 'y': c[1], 'yaw': uang, 'su': abs(u1_-u0_)/100,
                               'sv': abs(v1_-v0_)/100, 'dz': z, 'house': h['label']})
    plane('lawn', lot_l, lot_r, v0, vb, 4)
    if drive:
        plane('concrete', drive[0], drive[1], drive[2], drive[3], 7)
        if car_budget > 0 and idx % 3 != 1:
            c = P((drive[0]+drive[1])/2, front + 300)
            plan['cars'].append({'x': c[0], 'y': c[1], 'yaw': math.degrees(math.atan2(ny, nx)) - 90.0, 'house': h['label']})
            car_budget -= 1
    c = P(u0, (v0+front)/2)
    plan['paths'].append({'x': c[0], 'y': c[1], 'yaw': uang,'su': 500/1500, 'sv': max(200.0, front-v0)/1500, 'house': h['label']})
    for (bu, bv) in ((lot_l+250, v0+250), (lot_r-250, v0+250), (lot_l+300, vb-300), (lot_r-300, vb-300)):
        if drive and drive[0]-200 < bu < drive[1]+200: continue
        if abs(bu-u0) < 500: continue
        if random.random() < 0.8:
            q = P(bu, bv)
            plan['bushes'].append({'x': q[0], 'y': q[1], 'yaw': random.uniform(0, 360),
                                   'mesh': random.choice(['SM_Bush_06', 'SM_Bush_07', 'SM_Bush_10']), 'house': h['label']})
    if idx % 2 == 1:
        fu = lot_l if (not drive or drive[4] > 0) else lot_r
        v = v0 + 400
        while v + 1100 <= vb:
            q = P(fu, v + 550); plan['fences'].append({'x': q[0], 'y': q[1], 'yaw': uang, 'house': h['label']}); v += 1100
    for o in soft:
        pt = rect(o['x'], o['y'], 0, 150, 150)
        bad = (drive and overlap(pt, R(drive[0], drive[1], drive[2], drive[3]))) or overlap(pt, R(u0-a, u0+a, v0, back))
        if bad and o['label'] not in plan['remove']: plan['remove'].append(o['label'])
for p in plan['planes']: p['z'] = zmax(p['x'], p['y'], p['yaw'], p['su']*50, p['sv']*50) + p['dz']
for p in plan['paths']: p['z'] = zmax(p['x'], p['y'], p['yaw'], p['su']*750, p['sv']*750) + 10
for k in ('bushes', 'fences', 'cars'):
    for p in plan[k]: p['z'] = gz(p['x'], p['y'])
json.dump(plan, open(OUT, 'w'), indent=1)
for hh in plan['houses']: print(hh)
print({k: len(v) for k, v in plan.items()}, 'remove', plan['remove'])
