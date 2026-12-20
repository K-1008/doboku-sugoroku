"""Left map, pass 3: choose an ADoborokuHouseLot configuration for every house.
The lot rectangle is computed exactly like ADoborokuHouseLot::ComputeLayout (C++). For each house a list of
configurations is tried in a per-house order (so neighbours differ) and the first one that stays off roads,
buildings, cells, other lots and slopes is kept. Writes lotsys_plan.json."""
import json, math
src = open('plan_lots.py', encoding='utf-8').read()
exec(src.split('# ---- obstacles ----')[0])            # rect / overlap / gz / spread
S = json.load(open('left_scene.json'))
PRESET = {'Tight': dict(side=0, back=0, minm=50), 'Small': dict(side=500, back=400), 'Medium': dict(side=800, back=700), 'Large': dict(side=1200, back=1000)}
MINM, PW, PD, GAP, EW = 150.0, 1200.0, 2300.0, 150.0, 500.0
SIDEWALK_BACK = 1050.0


def layout(preset, parking, right, garden, HW, HD, setback, off=0.0):
    p = PRESET[preset]; MINM = p.get('minm', 150.0)
    side = p['side'] if garden == 'Standard' else p['side']*0.5 if garden == 'Small' else MINM
    backm = p['back'] if garden == 'Standard' else p['back']*0.5 if garden == 'Small' else MINM
    if parking == 'Front' and setback < PD + 100: parking = 'Side'
    pad = GAP + PW + MINM if parking == 'Side' else GAP + 2*PW + MINM if parking == 'SideDouble' else 0.0
    hl, hr = off - HW/2, off + HW/2
    left, rightE = hl - max(side, MINM), hr + max(side, MINM)
    if pad:
        if right: rightE = hr + pad
        else: left = hl - pad
    back = -setback - HD - max(backm, MINM)
    return back, left, rightE, parking


obs = []
for o in S:
    lab = o['label']
    if lab.startswith(('Town_StreetLight', 'Town_TrafficLight')):
        obs.append(rect(o['x'], o['y'], 0, 90, 90))
    elif lab.startswith(('Town_Street', 'Town_Sidewalk')):
        k = 760 if 'Street' in lab else 750; obs.append(rect(o['x'], o['y'], o['yaw'], k*o['sx'], k*o['sy']))
    elif lab.startswith(('Town_DirtRoad', 'Route_', 'Center_Parking')):
        obs.append(rect(o['x'], o['y'], o['yaw'], 50*o['sx'] + 250, 50*o['sy'] + 250))
    elif lab.startswith(('Center_Plaza', 'River_Walk')):
        obs.append(rect(o['x'], o['y'], o['yaw'], 750*o['sx'] + 100, 750*o['sy'] + 100))
    elif lab.startswith('Cell_'):
        obs.append(rect(o['x'], o['y'], 0, 1600, 1600))
    elif lab.startswith(('Town_Bld', 'Town_Mid', 'Town_Cityhall')) and o['lb']:
        lb = o['lb']; r = math.radians(o['yaw']); ux, uy, vx, vy = math.cos(r), math.sin(r), -math.sin(r), math.cos(r)
        cxl = (lb[1]+lb[0])/2*o['sx']; cyl = (lb[3]+lb[2])/2*o['sy']
        obs.append(rect(o['x'] + ux*cxl + vx*cyl, o['y'] + uy*cxl + vy*cyl, o['yaw'], (lb[1]-lb[0])/2*o['sx'] + 50, (lb[3]-lb[2])/2*o['sy'] + 50))
    elif lab.startswith(('Town_Park', 'Facility_Tunnel', 'Lot_Base')):
        obs.append(rect(o['bx'], o['by'], 0, o['ex'], o['ey']))
LEFT = {h['label'] for h in json.load(open('left_houses.json'))}
houses = sorted([o for o in S if o['label'] in LEFT], key=lambda o: o['label'])
allhouses = [o for o in S if o['label'].startswith(('Town_House', 'Town_Apt'))]
hobs = {}
for h in allhouses:
    lb = h['lb']; a = (lb[1]-lb[0])/2*h['sx']; b = (lb[3]-lb[2])/2*h['sy']
    hobs[h['label']] = rect(h['x'], h['y'], h['yaw'], a + 80, b + 80)
streets = [o for o in S if o['label'].startswith('Town_Street') and not o['label'].startswith(('Town_StreetLight', 'Town_TrafficLight'))]
sidewalks = [o for o in S if o['label'].startswith('Town_Sidewalk')]

plan = []
for idx, h in enumerate(houses):
    lb = h['lb']; HW = (lb[1]-lb[0])*h['sx']; HD = (lb[3]-lb[2])*h['sy']
    fr = math.radians(h['yaw'] + 90); fx, fy = math.cos(fr), math.sin(fr)          # house front = lot +X
    # distance from the house centre to the street centre line straight ahead
    best = None
    for s in streets:
        dx, dy = s['x']-h['x'], s['y']-h['y']
        along = dx*fx + dy*fy; side = abs(-dx*fy + dy*fx)
        if along > 0 and side < 900 and (best is None or along < best): best = along
    if best is None: plan.append({'house': h['label'], 'skip': 'no street ahead'}); continue
    setback = max(0.0, best - SIDEWALK_BACK - HD/2)
    ox, oy = h['x'] + fx*(HD/2 + setback), h['y'] + fy*(HD/2 + setback)
    lyaw = h['yaw'] + 90.0
    ux, uy = fx, fy; vx, vy = -fy, fx                                                # lot local X / Y in world
    preset = 'Large' if HW*HD > 12e6 else 'Medium' if HW*HD > 7e6 else 'Small'
    k = idx % 3
    order = {0: [('Side', True), ('Side', False), ('None', True)],
             1: [('Side', False), ('Side', True), ('None', True)],
             2: [('SideDouble', True), ('Side', True), ('Side', False), ('None', True)]}[k]
    if preset == 'Small': order = [o for o in order if o[0] != 'SideDouble']
    sides = [o for o in order if o[0] != 'None']
    if preset == 'Small':
        combos = [(p, g) for g in ('Small', 'None') for p in sides] + [(('None', True), 'Small'), (('None', True), 'None')]
    else:
        combos = [(p, g) for g in ('Standard', 'Small', 'None') for p in sides] + [(('None', True), g) for g in ('Standard', 'Small', 'None')]
    chosen = None
    for (parking, right), garden in combos:
        if True:
            back, left, rgt, pk = layout(preset, parking, right, garden, HW, HD, setback)
            cx, cy = (back + 0)/2, (left + rgt)/2
            wx_, wy_ = ox + ux*cx + vx*cy, oy + uy*cx + vy*cy
            poly = rect(wx_, wy_, lyaw, (0 - back)/2, (rgt - left)/2)
            if any(overlap(poly, q, 25) for q in obs): continue
            if any(overlap(poly, q, 25) for l, q in hobs.items() if l != h['label']): continue
            if spread(wx_, wy_, lyaw, (0-back)/2, (rgt-left)/2) > (70 if garden != 'None' or parking != 'None' else 260): continue
            chosen = (garden, pk, right, back, left, rgt, poly, wx_, wy_); break
    if not chosen:      # squeezed between big buildings: the Tight preset (50 margin, no garden / parking)
        back, left, rgt, pk = layout('Tight', 'None', True, 'None', HW, HD, setback)
        cx, cy = back/2, (left+rgt)/2
        wx_, wy_ = ox + ux*cx + vx*cy, oy + uy*cx + vy*cy
        poly = rect(wx_, wy_, lyaw, -back/2, (rgt-left)/2)
        if not any(overlap(poly, q, 25) for q in obs) and not any(overlap(poly, q, 25) for l, q in hobs.items() if l != h['label']):
            preset = 'Tight'; chosen = ('None', 'None', True, back, left, rgt, poly, wx_, wy_)
    shift = 0.0
    if not chosen:      # last resort: slide the house (and its lot) along the street, at most 800
        for d in (100, -100, 200, -200, 300, -300, 400, -400, 500, -500, 600, -600, 700, -700, 800, -800):
            back, left, rgt, pk = layout('Tight', 'None', True, 'None', HW, HD, setback)
            cx, cy = back/2, (left+rgt)/2 + d
            wx_, wy_ = ox + ux*cx + vx*cy, oy + uy*cx + vy*cy
            poly = rect(wx_, wy_, lyaw, -back/2, (rgt-left)/2)
            if not any(overlap(poly, q, 25) for q in obs) and not any(overlap(poly, q, 25) for l, q in hobs.items() if l != h['label']):
                shift = d; ox, oy = ox + vx*d, oy + vy*d
                preset = 'Tight'; chosen = ('None', 'None', True, back, left - 0, rgt, poly, wx_, wy_); break
    if not chosen:
        back, left, rgt, pk = layout(preset, 'None', True, 'None', HW, HD, setback)
        cx, cy = back/2, (left+rgt)/2
        poly = rect(ox + ux*cx + vx*cy, oy + uy*cx + vy*cy, lyaw, -back/2, (rgt-left)/2)
        why = [l for l, q in hobs.items() if l != h['label'] and overlap(poly, q, 25)][:2]
        why += ['static%d' % i for i, q in enumerate(obs) if overlap(poly, q, 25)][:3]
        plan.append({'house': h['label'], 'skip': 'no room', 'why': why, 'sp': round(spread(ox + ux*cx + vx*cy, oy + uy*cx + vy*cy, lyaw, -back/2, (rgt-left)/2))}); continue
    garden, pk, right, back, left, rgt, poly, wx_, wy_ = chosen
    obs.append(poly)
    zz = [gz(ox + ux*x + vx*y, oy + uy*x + vy*y) for x in (back, back/2, -50) for y in (left, (left+rgt)/2, rgt)]
    zs = max(zz) if max(zz) - min(zz) < 80 else (max(zz) + min(zz)) / 2
    sw = min(sidewalks, key=lambda s: math.hypot(s['x']-ox, s['y']-oy))
    fence = garden == 'Standard' and idx % 4 == 3
    plan.append({'house': h['label'], 'preset': preset, 'x': ox, 'y': oy, 'z': zs + 3, 'yaw': lyaw,
                 'HW': HW, 'HD': HD, 'setback': setback, 'parking': pk, 'right': right, 'garden': garden,
                 'fence_left': fence and not (pk.startswith('Side') and not right), 'fence_right': fence and not (pk.startswith('Side') and right),
                 'access_z': sw['z'], 'seed': idx*7 + 3, 'shift': shift, 'size': [round(rgt-left), round(-back)]})
json.dump(plan, open('lotsys_plan.json', 'w'), indent=1)
from collections import Counter
ok = [p for p in plan if 'skip' not in p]
print(len(ok), 'lots;', 'skipped', [p['house'] for p in plan if 'skip' in p])
print(Counter((p['preset'], p['parking'], p['garden']) for p in ok))
