"""Left map, pass 2: turn every lot into real ground. Each house lot becomes a low beige paved slab
(a raised plot, like a miniature base) with a darker lawn garden, a concrete parking pad and a stone
approach on top; the house, its hedges, fence and car are lifted onto the slab. Big buildings get a
concrete slab under their footprint. The Landscape itself is not touched.
Reads left_scene.json + hm2017_deep.png, writes ground_plan.json."""
import json, math
src = open('plan_lots.py', encoding='utf-8').read()
exec(src.split('# ---- obstacles ----')[0])            # rect / overlap / gz
S = json.load(open('left_scene.json'))
L = {o['label']: o for o in S}
LIFT, SINK = 22.0, 15.0            # slab top above the highest ground, bottom below the lowest


def axes(yaw):
    r = math.radians(yaw); return (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))


def ground_range(cx, cy, yaw, hu, hv):
    (ux, uy), (vx, vy) = axes(yaw)
    zs = [gz(cx + ux*hu*a + vx*hv*b, cy + uy*hu*a + vy*hv*b) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1)]
    return min(zs), max(zs)


def inside(o, lot, pad=0.0):
    (ux, uy), (vx, vy) = axes(lot['yaw'])
    dx, dy = o['x'] - lot['x'], o['y'] - lot['y']
    return abs(dx*ux + dy*uy) <= lot['sx']*50 + pad and abs(dx*vx + dy*vy) <= lot['sy']*50 + pad


lots = [o for o in S if o['label'].startswith('Lot_Lawn')]
drives = [o for o in S if o['label'].startswith('Lot_Concrete')]
paths = [o for o in S if o['label'].startswith('Lot_Path')]
houses = [o for o in S if o['label'].startswith(('Town_House', 'Town_Apt'))]
props = [o for o in S if o['label'].startswith(('Lot_Bush', 'Lot_Fence', 'Lot_Car', 'Town_Bush'))]
plan = {'slabs': [], 'gardens': [], 'moves': [], 'delete': [], 'types': {}}

# ---- grow every lot evenly until it meets a road, a building, a cell or its neighbour ----
static = []
for o in S:
    lab = o['label']
    if lab.startswith(('Town_StreetLight', 'Town_TrafficLight')):
        static.append(rect(o['x'], o['y'], 0, 250, 250))
    elif lab.startswith(('Town_Street', 'Town_Sidewalk')):
        k = 760 if 'Street' in lab else 750; static.append(rect(o['x'], o['y'], o['yaw'], k*o['sx'], k*o['sy']))
    elif lab.startswith(('Town_DirtRoad', 'Route_', 'Center_Parking')):
        static.append(rect(o['x'], o['y'], o['yaw'], 50*o['sx'] + 250, 50*o['sy'] + 250))
    elif lab.startswith(('Center_Plaza', 'River_Walk')):
        static.append(rect(o['x'], o['y'], o['yaw'], 750*o['sx'] + 150, 750*o['sy'] + 150))
    elif lab.startswith('Cell_'):
        static.append(rect(o['x'], o['y'], 0, 1600, 1600))
    elif lab.startswith(('Town_Bld', 'Town_Mid', 'Town_Cityhall', 'Town_Park', 'Facility_Tunnel')) and o['lb']:
        lb = o['lb']; (ux_, uy_), (vx_, vy_) = axes(o['yaw'])
        cxl = (lb[1]+lb[0])/2*o['sx']; cyl = (lb[3]+lb[2])/2*o['sy']
        static.append(rect(o['x'] + ux_*cxl + vx_*cyl, o['y'] + uy_*cxl + vy_*cyl, o['yaw'], (lb[1]-lb[0])/2*o['sx'] + 300, (lb[3]-lb[2])/2*o['sy'] + 300))
    elif lab.startswith(('Town_Park', 'Facility_')) and not lab.startswith('Facility_Bridge'):
        static.append(rect(o['bx'], o['by'], 0, o['ex'], o['ey']))
G = []
for lot in sorted(lots, key=lambda o: o['label']):
    hs = [h for h in houses if inside(h, lot)]
    if not hs: continue
    h = hs[0]
    (ux, uy), (vx, vy) = axes(lot['yaw'])
    fr = math.radians(h['yaw'] + 90); fx, fy = math.cos(fr), math.sin(fr)
    sgn = -1.0 if (fx*vx + fy*vy) > 0 else 1.0
    G.append({'lot': lot, 'h': h, 'u': (ux, uy), 'w': (vx*sgn, vy*sgn), 'r': [-lot['sx']*50, lot['sx']*50, -lot['sy']*50, lot['sy']*50]})


def gpoly(g, r, gap=0.0):
    (ux, uy), (wx, wy) = g['u'], g['w']; L_ = g['lot']
    cu, cw = (r[0]+r[1])/2, (r[2]+r[3])/2
    return rect(L_['x'] + ux*cu + wx*cw, L_['y'] + uy*cu + wy*cw, math.degrees(math.atan2(uy, ux)), (r[1]-r[0])/2 + gap, (r[3]-r[2])/2 + gap)


# lots that start on a slope (river bank, hill foot) are first pulled in towards their house
for g in G:
    h = g['h']; lb = h['lb']; a = (lb[1]-lb[0])/2*h['sx'] + 100; b = (lb[3]-lb[2])/2*h['sy'] + 100
    (ux, uy), (wx, wy) = g['u'], g['w']; L_ = g['lot']
    uh = (h['x']-L_['x'])*ux + (h['y']-L_['y'])*uy; wh = (h['x']-L_['x'])*wx + (h['y']-L_['y'])*wy
    for _ in range(80):
        r = g['r']; cu, cw = (r[0]+r[1])/2, (r[2]+r[3])/2
        lo, hi = ground_range(L_['x'] + ux*cu + wx*cw, L_['y'] + uy*cu + wy*cw, math.degrees(math.atan2(uy, ux)), (r[1]-r[0])/2, (r[3]-r[2])/2)
        if hi - lo <= 90: break
        moved = False
        if r[0] < uh - a - 100: r[0] += 100; moved = True
        if r[1] > uh + a + 100: r[1] -= 100; moved = True
        if r[3] > wh + b + 100: r[3] -= 100; moved = True
        if not moved: break
LIM = [2000, 2000, 0, 1500]           # max growth: -u, +u, (front fixed), +w (back)
grown = [[0, 0, 0, 0] for _ in G]
WHY = {}
changed = True
while changed:
    changed = False
    for i, g in enumerate(G):
        for k in (0, 1, 3):
            if grown[i][k] >= LIM[k]: continue
            r = list(g['r']); r[k] += (-100 if k in (0, 2) else 100)
            band = list(g['r'])
            if k == 0: band[1] = band[0]; band[0] -= 100
            elif k == 1: band[0] = band[1]; band[1] += 100
            else: band[2] = band[3]; band[3] += 100
            p = gpoly(g, band)
            if any(overlap(p, q, 10) for q in static): grown[i][k] = LIM[k]; WHY[(i, k)] = 'static'; continue
            if any(overlap(p, gpoly(G[j], G[j]['r'], 60)) for j in range(len(G)) if j != i): grown[i][k] = LIM[k]; WHY[(i, k)] = 'lot'; continue
            (ux, uy), (wx, wy) = g['u'], g['w']; L_ = g['lot']
            cu, cw = (r[0]+r[1])/2, (r[2]+r[3])/2
            lo, hi = ground_range(L_['x'] + ux*cu + wx*cw, L_['y'] + uy*cu + wy*cw, math.degrees(math.atan2(uy, ux)), (r[1]-r[0])/2, (r[3]-r[2])/2)
            if hi - lo > 90: grown[i][k] = LIM[k]; WHY[(i, k)] = 'slope%d' % (hi - lo); continue
            g['r'] = r; grown[i][k] += 100; changed = True
for idx, g in enumerate(G):
    h = g['h']; r = g['r']
    (ux, uy), (wx0, wy0) = g['u'], g['w']
    L0 = g['lot']
    cu, cw = (r[0]+r[1])/2, (r[2]+r[3])/2
    lot = dict(L0); lot['x'] = L0['x'] + ux*cu + wx0*cw; lot['y'] = L0['y'] + uy*cu + wy0*cw
    lot['sx'] = (r[1]-r[0])/100; lot['sy'] = (r[3]-r[2])/100
    (ux, uy), (vx, vy) = axes(lot['yaw'])
    hu, hv = lot['sx']*50, lot['sy']*50
    fr = math.radians(h['yaw'] + 90); fx, fy = math.cos(fr), math.sin(fr)
    sgn = -1.0 if (fx*vx + fy*vy) > 0 else 1.0          # w axis = away from the street
    wx, wy = vx*sgn, vy*sgn

    def UW(o): dx, dy = o['x']-lot['x'], o['y']-lot['y']; return dx*ux+dy*uy, dx*wx+dy*wy

    def WP(u, w): return lot['x'] + ux*u + wx*w, lot['y'] + uy*u + wy*w
    uh, wh = UW(h)
    plan.setdefault('growth', {})[h['label']] = [round(x) for x in grown[idx]]
    lb = h['lb']; a = (lb[1]-lb[0])/2*h['sx']; b = (lb[3]-lb[2])/2*h['sy']
    zmin, zmax = ground_range(lot['x'], lot['y'], lot['yaw'], hu, hv)
    T = zmax + LIFT
    plan['slabs'].append({'label': 'Lot_Plot_%02d' % idx, 'kind': 'paving', 'x': lot['x'], 'y': lot['y'], 'yaw': lot['yaw'],
                          'sx': hu*2/100, 'sy': hv*2/100, 'top': T, 'bottom': zmin - SINK})
    plan['delete'].append(lot['label'])
    dr = [d for d in drives if inside(d, L0, 200)]
    d_u = None
    if dr:
        du, dw = UW(dr[0]); d_u = du
        plan['moves'].append({'label': dr[0]['label'], 'z': T + 2})
    ps = [p for p in paths if inside(p, L0, 200)]
    t = idx % 4
    if not dr and t in (0, 2): t = 1 if t == 0 else 3       # no parking pad: use a garden type
    plan['types'][h['label']] = 'ABCD'[t]
    for p in ps:
        m = {'label': p['label'], 'z': T + 3}
        if t == 1: m['sx'] = 700/1500
        plan['moves'].append(m)
    # garden patches (lot frame, margins keep a paved rim visible)
    M = 110
    other = -1 if (d_u is not None and d_u > uh) else 1       # side away from the parking pad
    patches = []
    side_u0, side_u1 = (uh + a + 60, hu - M) if other > 0 else (-hu + M, uh - a - 60)
    back_w0, back_w1 = wh + b + 60, hv - M
    front_w0, front_w1 = -hv + 320, wh - b - 150
    if t in (0, 1, 2, 3):
        ww = (-hv + M, hv - M) if t != 2 else (wh - b*0.3, hv - M)
        patches.append((side_u0, side_u1, ww[0], ww[1]))
    if t in (0, 1, 3):
        patches.append((-hu + M, hu - M, back_w0, back_w1))
    if d_u is None:
        o_u0, o_u1 = (-hu + M, uh - a - 60) if other > 0 else (uh + a + 60, hu - M)
        patches.append((o_u0, o_u1, -hv + M, hv - M))
    if t == 1:
        cu0, cu1 = (uh + 450, hu - M) if other > 0 else (-hu + M, uh - 450)
        patches.append((cu0, cu1, front_w0, front_w1))
    for (u0, u1, w0, w1) in patches:
        if u1 - u0 < 230 or w1 - w0 < 230: continue
        cx, cy = WP((u0+u1)/2, (w0+w1)/2)
        plan['gardens'].append({'x': cx, 'y': cy, 'yaw': lot['yaw'], 'su': (u1-u0)/100, 'sv': (w1-w0)/100, 'z': T + 1, 'house': h['label']})
    plan['moves'].append({'label': h['label'], 'z': T - 2})
    for o in props:
        if inside(o, lot, 50):
            plan['moves'].append({'label': o['label'], 'z': T + (14 if 'Car' in o['label'] else 0)})

# ---- big buildings: concrete slab under the footprint, trimmed to stay off roads / lots / cells ----
obs = []
for o in S:
    lab = o['label']
    if lab.startswith(('Town_StreetLight', 'Town_TrafficLight')):
        obs.append(rect(o['x'], o['y'], 0, 200, 200))
    elif lab.startswith(('Town_Street', 'Town_Sidewalk')):
        k = 760 if 'Street' in lab else 750; obs.append(rect(o['x'], o['y'], o['yaw'], k*o['sx'], k*o['sy']))
    elif lab.startswith(('Town_DirtRoad', 'Route_', 'Lot_Lawn', 'Lot_Concrete', 'Center_Parking')):
        obs.append(rect(o['x'], o['y'], o['yaw'], 50*o['sx'] + 100, 50*o['sy'] + 100))
    elif lab.startswith(('Lot_Path', 'Center_Plaza', 'River_Walk')):
        obs.append(rect(o['x'], o['y'], o['yaw'], 750*o['sx'], 750*o['sy']))
    elif lab.startswith('Cell_'):
        obs.append(rect(o['x'], o['y'], 0, 1500, 1500))
    elif lab.startswith(('Town_House', 'Town_Apt')):
        lb = o['lb']; obs.append(rect(o['x'], o['y'], o['yaw'], (lb[1]-lb[0])/2*o['sx'] + 200, (lb[3]-lb[2])/2*o['sy'] + 200))
bigs = [o for o in S if o['label'].startswith(('Town_Bld', 'Town_Mid', 'Town_Cityhall')) and o['lb']]
for o in bigs:
    lb = o['lb']; a = (lb[1]-lb[0])/2*o['sx']; b = (lb[3]-lb[2])/2*o['sy']
    cxl = (lb[1]+lb[0])/2*o['sx']; cyl = (lb[3]+lb[2])/2*o['sy']
    (ux, uy), (vx, vy) = axes(o['yaw'])
    cx, cy = o['x'] + ux*cxl + vx*cyl, o['y'] + uy*cxl + vy*cyl
    mg = [0.0, 0.0, 0.0, 0.0]        # -u, +u, -v, +v  (grow each side into free ground, band by band)
    for k in range(4):
        while mg[k] < 700:
            u0, u1, v0, v1 = -a - mg[0], a + mg[1], -b - mg[2], b + mg[3]
            if k == 0: band = (u0 - 100, u0, v0, v1)
            elif k == 1: band = (u1, u1 + 100, v0, v1)
            elif k == 2: band = (u0, u1, v0 - 100, v0)
            else: band = (u0, u1, v1, v1 + 100)
            bx_, by_ = cx + ux*(band[0]+band[1])/2 + vx*(band[2]+band[3])/2, cy + uy*(band[0]+band[1])/2 + vy*(band[2]+band[3])/2
            if any(overlap(rect(bx_, by_, o['yaw'], (band[1]-band[0])/2, (band[3]-band[2])/2), q, 10) for q in obs): break
            mg[k] += 100
    u0, u1, v0, v1 = -a - mg[0], a + mg[1], -b - mg[2], b + mg[3]
    px, py = cx + ux*(u0+u1)/2 + vx*(v0+v1)/2, cy + uy*(u0+u1)/2 + vy*(v0+v1)/2
    poly = rect(px, py, o['yaw'], (u1-u0)/2, (v1-v0)/2)
    if sum(mg) < 400:
        plan.setdefault('skipped_big', []).append(o['label']); continue
    zmin, zmax = ground_range(px, py, o['yaw'], (u1-u0)/2, (v1-v0)/2)
    if zmax - zmin > 80:
        plan.setdefault('skipped_big', []).append(o['label'] + ' (slope)'); continue
    T = zmax + LIFT
    plan['slabs'].append({'label': 'Lot_Base_' + o['label'][5:], 'kind': 'concrete', 'x': px, 'y': py, 'yaw': o['yaw'],
                          'sx': (u1-u0)/100, 'sy': (v1-v0)/100, 'top': T, 'bottom': zmin - SINK})
    obs.append(poly)
    plan['moves'].append({'label': o['label'], 'z': o['z'] + LIFT})
plan['why'] = {G[i]['h']['label'][5:] + ':' + 'LRFB'[k]: v for (i, k), v in WHY.items()}
json.dump(plan, open('ground_plan.json', 'w'), indent=1)
from collections import Counter
print({k: len(v) for k, v in plan.items()}, Counter(plan['types'].values()), plan.get('skipped_big'))
