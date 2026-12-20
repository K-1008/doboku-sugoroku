"""Left map riverside: a promenade along the east bank of the main river, with benches, trees and lamps.
Reads left_scene.json + hm2017_deep.png, writes river_plan.json."""
import json, math
src = open('plan_lots.py', encoding='utf-8').read()
exec(src.split('# ---- obstacles ----')[0])            # rect / overlap / gz / spread (and loads the lot inputs)
S = json.load(open('left_scene.json'))
MAIN = [(515, 20), (512, 100), (514, 160), (520, 210), (532, 270), (545, 330), (540, 390), (520, 440), (492, 480), (478, 530), (490, 580), (510, 640)]
RV = sorted([(-(px-535.5)*93.46, -(py-410.5)*93.46) for px, py in MAIN], key=lambda p: p[1])


def river_x(y):
    for (x0, y0), (x1, y1) in zip(RV, RV[1:]):
        if y0 <= y <= y1: return x0 + (x1-x0)*(y-y0)/(y1-y0)
    return RV[0][0] if y < RV[0][1] else RV[-1][0]


W_PATH = 800.0
obs = []
for o in S:
    lab = o['label']
    if lab.startswith(('Water_', 'Flood_', 'Landslide_', 'Town_Tree', 'Town_Bush', 'Lot_Bush', 'Bubble_', 'Facility_Bridge')): continue
    if lab.startswith(('Town_Street', 'Town_Sidewalk')):
        k = 760 if 'Street' in lab else 750; obs.append((lab, rect(o['x'], o['y'], o['yaw'], k*o['sx'], k*o['sy'])))
    elif lab.startswith(('Town_DirtRoad', 'Route_', 'Lot_Lawn', 'Lot_Concrete', 'Center_Parking')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 50*o['sx'] + 200, 50*o['sy'] + 200)))
    elif lab.startswith(('Lot_Path', 'Center_Plaza')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 750*o['sx'], 750*o['sy'])))
    elif lab.startswith('Cell_'):
        obs.append((lab, rect(o['x'], o['y'], 0, 2300, 2300)))
    elif lab.startswith(('Town_', 'Lot_', 'Center_', 'Facility_', 'Bridge_')):
        obs.append((lab, rect(o['bx'], o['by'], 0, o['ex'], o['ey'])))
soft = [(o['x'], o['y']) for o in S if o['label'].startswith(('Town_Tree', 'Town_Bush', 'Lot_Bush'))]
cells = [(o['x'], o['y']) for o in S if o['label'].startswith('Cell_')]


def free(poly): return not [l for l, q in obs if overlap(poly, q, 20)]


# bank line: first flat, dry ground east of the channel
pts = []
y = -15000.0
while y <= 21000:
    x = river_x(y) + 400
    run = 0
    while x < river_x(y) + 9000:
        run = run + 1 if gz(x, y) >= -15 else 0
        if run >= 4: break
        x += 100
    pts.append((x + 300 + W_PATH/2, y)); y += 1500
plan = {'tiles': [], 'benches': [], 'trees': [], 'lamps': []}
for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
    L = math.hypot(x1-x0, y1-y0); ang = math.degrees(math.atan2(y1-y0, x1-x0))
    cx, cy = (x0+x1)/2, (y0+y1)/2
    poly = rect(cx, cy, ang, L/2 + 60, W_PATH/2)
    if not free(poly) or spread(cx, cy, ang, L/2, W_PATH/2) > 60: continue
    z = max(gz(cx + math.cos(math.radians(ang))*L/2*s + -math.sin(math.radians(ang))*W_PATH/2*t,
               cy + math.sin(math.radians(ang))*L/2*s + math.cos(math.radians(ang))*W_PATH/2*t) for s in (-1, 0, 1) for t in (-1, 0, 1))
    plan['tiles'].append({'x': cx, 'y': cy, 'z': z + 12, 'yaw': ang - 90, 'sx': W_PATH/1500, 'sy': (L + 40)/1500})
    # land side = +x (east); river side = -x
    nxl, nyl = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    if nxl < 0: nxl, nyl = -nxl, -nyl
    face_river = math.degrees(math.atan2(-nyl, -nxl)) - 90
    if i % 3 == 1:
        bx, by = cx + nxl*(W_PATH/2 + 250), cy + nyl*(W_PATH/2 + 250)
        if free(rect(bx, by, 0, 350, 350)): plan['benches'].append({'x': bx, 'y': by, 'z': gz(bx, by), 'yaw': face_river})
    if i % 2 == 0:
        tx, ty = cx + nxl*(W_PATH/2 + 1100), cy + nyl*(W_PATH/2 + 1100)
        if free(rect(tx, ty, 0, 600, 600)) and min(math.hypot(tx-a, ty-b) for a, b in soft) > 1500 and gz(tx, ty) > -20:
            plan['trees'].append({'x': tx, 'y': ty, 'z': gz(tx, ty)})
    if i % 4 == 3:
        lx, ly = x1 + nxl*(W_PATH/2 + 200), y1 + nyl*(W_PATH/2 + 200)
        if free(rect(lx, ly, 0, 300, 300)): plan['lamps'].append({'x': lx, 'y': ly, 'z': gz(lx, ly)})
json.dump(plan, open('river_plan.json', 'w'), indent=1)
print({k: len(v) for k, v in plan.items()}, 'bank pts', len(pts))
