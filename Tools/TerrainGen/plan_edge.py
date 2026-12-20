"""Left map: a thin green belt (bushes + small trees) where the town meets the forested slopes.
Candidate points sit at the foot of the slope (ground 40..260 above the plain), near houses, away from
everything else, and never on the camera side of the board route. Writes edge_plan.json."""
import json, math, random
src = open('plan_lots.py', encoding='utf-8').read()
exec(src.split('# ---- obstacles ----')[0])
random.seed(5)
S = json.load(open('left_scene.json'))
houses = [(o['x'], o['y']) for o in S if o['label'].startswith(('Town_House', 'Town_Apt'))]
cells = [(o['x'], o['y']) for o in S if o['label'].startswith('Cell_')]
solid = []
for o in S:
    lab = o['label']
    if lab.startswith(('Water_', 'Flood_', 'Landslide_', 'Facility_Bridge', 'Bubble_')): continue
    if lab.startswith(('Town_Street', 'Town_Sidewalk', 'Town_TunnelRoad')):
        k = 760 if 'Sidewalk' not in lab else 750; solid.append(rect(o['x'], o['y'], o['yaw'], k*o['sx']+300, k*o['sy']+300))
    elif lab.startswith(('Town_DirtRoad', 'Route_', 'Lot_Lawn', 'Lot_Concrete', 'Center_Parking')):
        solid.append(rect(o['x'], o['y'], o['yaw'], 50*o['sx']+400, 50*o['sy']+400))
    elif lab.startswith(('Lot_Path', 'Center_Plaza', 'River_Walk')):
        solid.append(rect(o['x'], o['y'], o['yaw'], 750*o['sx']+300, 750*o['sy']+300))
    elif lab.startswith(('Town_', 'Lot_', 'Center_', 'River_', 'Facility_', 'Bridge_')):
        solid.append(rect(o['bx'], o['by'], 0, o['ex']+400, o['ey']+400))


def route_south(x, y):   # camera looks from -Y: keep the strip south of the route free of tall props
    return any(abs(x-cx) < 5000 and cy - 10000 < y < cy for cx, cy in cells)


placed = []
plan = {'bushes': [], 'trees': []}
for gy in range(-15000, 22001, 1100):
    for gx in range(6000, 48001, 1100):
        x, y = gx + random.uniform(-400, 400), gy + random.uniform(-400, 400)
        z = gz(x, y)
        if not (40 <= z <= 260): continue
        if min(math.hypot(x-a, y-b) for a, b in houses) > 7000: continue
        if min(math.hypot(x-a, y-b) for a, b in cells) < 3000: continue
        if placed and min(math.hypot(x-a, y-b) for a, b in placed) < 1600: continue
        pt = rect(x, y, 0, 250, 250)
        if any(overlap(pt, q) for q in solid): continue
        tall = random.random() < 0.4 and not route_south(x, y)
        (plan['trees'] if tall else plan['bushes']).append({'x': x, 'y': y, 'z': z, 'yaw': random.uniform(0, 360), 's': random.uniform(0.75, 1.0) if tall else random.uniform(2.0, 2.8)})
        placed.append((x, y))
json.dump(plan, open('edge_plan.json', 'w'), indent=1)
print({k: len(v) for k, v in plan.items()})
