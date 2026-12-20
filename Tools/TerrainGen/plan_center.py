"""Left map town centre: plaza in front of the city hall, a visitor car park beside it, bus stop + benches.
Reads left_scene.json, writes center_plan.json. Frame: u = city hall local X, v = local +Y (its front)."""
import json, math
exec(open('plan_lots.py', encoding='utf-8').read().split('# ---- obstacles ----')[0].split('import zlib, struct')[0])  # rect/overlap
S = json.load(open('left_scene.json'))
ch = [o for o in S if o['label'].startswith('Town_Cityhall')][0]
A_, B_ = 2500.0, 1642.0
fy = math.radians(ch['yaw'] + 90); vx, vy = math.cos(fy), math.sin(fy)      # front
ux, uy = vy, -vx                                                             # local X (right-handed with front = +Y)
uang = math.degrees(math.atan2(uy, ux))


def P(u, v): return (ch['x'] + ux*u + vx*v, ch['y'] + uy*u + vy*v)


def R(u0, u1, v0, v1, pad=0.0):
    c = P((u0+u1)/2, (v0+v1)/2)
    return rect(c[0], c[1], uang, abs(u1-u0)/2 + pad, abs(v1-v0)/2 + pad)


obs = []
for o in S:
    lab = o['label']
    if lab == ch['label'] or lab.startswith(('Town_Bush', 'Town_Tree', 'Lot_Bush', 'Facility_Bridge', 'Bubble_')): continue
    if lab.startswith(('Town_Street', 'Town_Sidewalk')):
        k = 760 if 'Street' in lab else 750
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], k*o['sx'], k*o['sy'])))
    elif lab.startswith('Cell_'):
        obs.append((lab, rect(o['x'], o['y'], 0, 1350, 1350)))
    elif lab.startswith(('Town_DirtRoad', 'Route_CarDirt')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 50*o['sx'] + 300, 50*o['sy'] + 300)))
    elif lab.startswith(('Lot_Lawn', 'Lot_Concrete')):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 50*o['sx'], 50*o['sy'])))
    elif lab.startswith('Lot_Path'):
        obs.append((lab, rect(o['x'], o['y'], o['yaw'], 750*o['sx'], 750*o['sy'])))
    elif lab.startswith(('Town_', 'Lot_', 'Facility_')):
        obs.append((lab, rect(o['bx'], o['by'], 0, o['ex'], o['ey'])))


def free(poly): return not [l for l, q in obs if overlap(poly, q, 20)]


plan = {'uang': uang, 'planes': [], 'bus': None, 'benches': [], 'trees': [], 'cars': []}
# the street in front of the facade: plaza goes across it, between that street and the board route
vs = B_
while vs < 6000 and free(R(-200, 200, vs, vs + 100)): vs += 50
while vs < 7000 and not free(R(-A_, A_, vs, vs + 100)): vs += 50      # cross the street + far sidewalk
vs += 100
D = 0
while D < 4500 and free(R(-A_ - 1500, A_ + 1500, vs, vs + D + 100)): D += 100
plan['plaza_start'] = vs; plan['plaza_depth'] = D
if D >= 1500:
    c = P(0, vs + D/2)
    plan['planes'].append({'kind': 'plaza', 'x': c[0], 'y': c[1], 'yaw': uang, 'su': 2*A_/1500, 'sv': D/1500})
    face_street = math.degrees(math.atan2(-vy, -vx)) - 90       # +Y of a prop points back at the city hall
    c = P(A_*0.4, vs + 500); plan['bus'] = {'x': c[0], 'y': c[1], 'yaw': face_street}
    for bu in (-A_*0.6, -A_*0.2, A_*0.55):
        c = P(bu, vs + D*0.6); plan['benches'].append({'x': c[0], 'y': c[1], 'yaw': face_street})
    for bu, bv in ((-A_ + 400, vs + 400), (-A_ + 400, vs + D - 400), (A_ - 400, vs + D - 400)):
        c = P(bu, bv); plan['trees'].append({'x': c[0], 'y': c[1]})
    # car park on the plaza's side, same depth
    for sd in (1, -1):
        W = 0
        while W < 5000:
            u0, u1 = (A_ + 100, A_ + 100 + W + 200) if sd > 0 else (-A_ - 100 - W - 200, -A_ - 100)
            if not free(R(u0, u1, vs, vs + D)): break
            W += 200
        if W >= 2600:
            u0, u1 = (A_ + 100, A_ + 100 + W) if sd > 0 else (-A_ - 100 - W, -A_ - 100)
            c = P((u0+u1)/2, vs + D/2)
            plan['planes'].append({'kind': 'parking', 'x': c[0], 'y': c[1], 'yaw': uang, 'su': W/100, 'sv': D/100})
            for i in range(min(int(W // 1300), 3)):
                c = P(u0 + 650 + i*1300, vs + 1300)
                plan['cars'].append({'x': c[0], 'y': c[1], 'yaw': math.degrees(math.atan2(-vy, -vx)) - 90})
            plan['car_park'] = {'side': sd, 'width': W}
            break
json.dump(plan, open('center_plan.json', 'w'), indent=1)
print({k: (v if not isinstance(v, list) else len(v)) for k, v in plan.items()})
