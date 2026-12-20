"""Right map (inside the U road, west of the river branch) residential re-layout, 2026-09-22.
Two E-W living streets (S1 y=4500, S2 y=-4000) enter the U road's west leg at right angles and end on a N-S street C
(x=-26500) that meets the U road's north leg and runs south to the harbour. Houses face these streets on
ADoborokuHouseLot lots; the block between S1 and S2 around (-31250,-250) stays free for the sewage plant.
Writes rm_plan.json and rm_plan.png."""
import json, math, random
from mini_png import Canvas
S = json.load(open('right_scene_now.json'))
rd = sorted([d for d in S if d['mesh'] == 'SM_road_009' and d['label'].startswith('Town_Road')], key=lambda d: int(d['label'].split('_')[-1]))
RP = [(d['x'], d['y']) for d in rd]


def seg_d(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)


def road_d(p): return min(seg_d(p, a, b) for a, b in zip(RP, RP[1:]))


RH = 1140.0; SH = 750.0; WALK = 870.0; FRONT = 1020.0
ZS = 30.0


def tile_clear(cx, cy, ang):
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    return min(road_d((cx+ux*a*SH+vx*b*SH, cy+uy*a*SH+vy*b*SH)) for a in (-1, 1) for b in (-1, 1)) >= RH + 30


def run(x0, y0, x1, y1, from_road=False, to_road=False, name=''):
    """street tiles from (x0,y0) to (x1,y1); from_road/to_road: trim that end until clear of the U road"""
    ang = math.atan2(y1-y0, x1-x0); L = math.hypot(x1-x0, y1-y0); ux, uy = math.cos(ang), math.sin(ang)
    s0, s1 = 0.0, L
    if from_road:
        while not tile_clear(x0+ux*(s0+SH), y0+uy*(s0+SH), ang): s0 += 50
    if to_road:
        while not tile_clear(x0+ux*(s1-SH), y0+uy*(s1-SH), ang): s1 -= 50
    n = max(1, math.ceil((s1-s0)/1500)); step = (s1-s0)/n
    tiles = [dict(x=x0+ux*(s0+step*(i+0.5)), y=y0+uy*(s0+step*(i+0.5)), yaw=math.degrees(ang)-90, sy=step/1500, s=s0+step*(i+0.5), len=step) for i in range(n)]
    return dict(name=name, ang=ang, x0=x0, y0=y0, s0=s0, s1=s1, tiles=tiles)


XC = -26500.0
S1 = run(-41500, 4500, XC-SH, 4500, from_road=True, name='S1')
S2 = run(-42500, -4000, XC-SH, -4000, from_road=True, name='S2')
C = run(XC, -11000, XC, 17500, to_road=True, name='C')
streets = [S1, S2, C]
walks = []
for st in streets:
    ux, uy = math.cos(st['ang']), math.sin(st['ang']); vx, vy = -uy, ux
    for t in st['tiles']:
        for side in (-1, 1):
            if st['name'] == 'C' and side == 1:   # west side of C: leave a gap where S1 / S2 join
                if any(abs(t['y']-yy) < SH + 300 for yy in (4500, -4000)): continue
            wx, wy = t['x']+vx*side*WALK, t['y']+vy*side*WALK
            ln = t['len']
            if st['name'] in ('S1', 'S2') and t is st['tiles'][-1]:   # stop at C's west sidewalk line
                cut = SH + 270; ln -= cut; wx -= ux*cut/2; wy -= uy*cut/2
            walks.append(dict(x=wx, y=wy, yaw=t['yaw'], sy=ln/1500))


def lot_at(st, side, s):
    ux, uy = math.cos(st['ang']), math.sin(st['ang']); vx, vy = -uy, ux
    px, py = st['x0']+ux*s+vx*side*FRONT, st['y0']+uy*s+vy*side*FRONT
    yaw = math.degrees(math.atan2(-vy*side, -vx*side))   # lot +X points back toward the street
    return px, py, yaw


def s_of_x(st, x): return (x-st['x0'])/math.cos(st['ang'])
def s_of_y(st, y): return (y-st['y0'])/math.sin(st['ang'])


L = []
# S1 (y=4500): north side = +1 (left of eastward travel), south side = -1
L += [('S1', 1, s_of_x(S1, -31200), 'Town_House_right_47'), ('S1', -1, s_of_x(S1, -36300), 'Town_House_right_41')]
L += [('S2', -1, s_of_x(S2, -34000), 'Town_House_right_39'), ('S2', -1, s_of_x(S2, -29800), 'Town_House_right_46')]
# C (northward): east side = -1
L += [('C', -1, s_of_y(C, 5600), 'Town_House_right_45'), ('C', -1, s_of_y(C, 10000), 'Town_House_right_43')]
SD = {'S1': S1, 'S2': S2, 'C': C}
MEDIUM = ('House_LowPoly', 'Town_House_right_43', 'Town_House_right_45', 'Town_House_right_46')
DEPTH = 3700.0
lots = []
for sn, side, s, model in L:
    px, py, yaw = lot_at(SD[sn], side, s)
    lots.append(dict(street=sn, side=side, x=px, y=py, yaw=yaw, model=model, preset='Small' if model in MEDIUM else 'Tight'))
G = json.load(open('rm_ground.json'))
def ground(x, y):
    k = '%d,%d' % (int(round(x/1000))*1000, int(round(y/1000))*1000); return G.get(k, 0) or 0
cells = [(d['x'], d['y']) for d in S if 'cell' in d]
def lot_rect(lt):
    r = math.radians(lt['yaw']); ux, uy = math.cos(r), math.sin(r); vx, vy = -uy, ux
    return [(lt['x']-ux*a+vx*b, lt['y']-uy*a+vy*b) for a in (0, DEPTH) for b in (-2100, 2100)]
for lt in lots:
    P = lot_rect(lt)
    rd_ = min(road_d(p) for p in P); gd = min(ground(*p) for p in P)
    cd = min(math.hypot(p[0]-c[0], p[1]-c[1]) for p in P for c in cells)
    lt['check'] = dict(road=round(rd_), ground=gd, cell=round(cd))
    lt['w'] = 4400 if lt['preset'] == 'Small' else 3000
    print('LOT', lt['model'], lt['street'], round(lt['x']), round(lt['y']), lt['check'])
for i, a in enumerate(lots):
    for b in lots[i+1:]:
        if a['street'] == b['street'] and a['side'] == b['side']:
            gap = math.hypot(a['x']-b['x'], a['y']-b['y']) - (a['w']+b['w'])/2
            if gap < 0: print('OVERLAP', a['model'], b['model'], round(gap))
office = dict(label='Town_Mid_right_44', x=XC+FRONT+1800, y=1500)

# ---- greenery: a park south of S2's south row, a green belt north of S1's north row, lamps along the streets
props = []
random.seed(3)
for i in range(16):
    a = i/16*2*math.pi; props.append(dict(kind='tree', x=-34300+3600*math.cos(a), y=-10600+1500*math.sin(a)))
props += [dict(kind='bench', x=-34300+dx, y=-10600, yaw=90) for dx in (-1500, 1500)]
props += [dict(kind='lamp', x=-34300+dx, y=-10600) for dx in (-2800, 2800)]
for x in range(-39000, -28000, 1700):
    for k in range(2):
        props.append(dict(kind='tree', x=x+random.uniform(-400, 400), y=10200+k*1600+random.uniform(-300, 300)))
for st in streets:
    ux, uy = math.cos(st['ang']), math.sin(st['ang']); vx, vy = -uy, ux
    s = st['s0']+900
    while s < st['s1']-900:
        props.append(dict(kind='lamp', x=st['x0']+ux*s+vx*WALK, y=st['y0']+uy*s+vy*WALK)); s += 6000
props = [p for p in props if road_d((p['x'], p['y'])) > RH + 500 and min(math.hypot(p['x']-c[0], p['y']-c[1]) for c in cells) > 2000 and ground(p['x'], p['y']) > -20]
plan = dict(streets=[dict(name=st['name'], tiles=st['tiles']) for st in streets], walks=walks, lots=lots, office=office, props=props, z_street=ZS)
json.dump(plan, open('rm_plan.json', 'w'), indent=0)

C2 = Canvas(-48000, -16000, -14000, 20000, 900)
for d in S:
    if d['mesh'] == 'SM_road_009' and d['label'].startswith('Town_Road'): C2.rect(d['x'], d['y'], d['yaw'], 760*d['sx'], 760*d['sy'], (130, 130, 140))
for st in streets:
    for t in st['tiles']: C2.rect(t['x'], t['y'], t['yaw'], 750, 750*t['sy'], (90, 90, 100))
for w in walks: C2.rect(w['x'], w['y'], w['yaw'], 150, 750*w['sy'], (200, 200, 190))
for d in S:
    if 'cell' in d: C2.circle(d['x'], d['y'], 1300, (250, 190, 40))
for lt in lots:
    r = math.radians(lt['yaw']); ux, uy = math.cos(r), math.sin(r)
    C2.rect(lt['x']-ux*1900, lt['y']-uy*1900, lt['yaw'], 1900, 2200, (170, 215, 140))
    C2.rect(lt['x']-ux*2000, lt['y']-uy*2000, lt['yaw'], 1400, 1400, (200, 60, 60))
C2.rect(-31250, -250, 0, 2925, 2925, (80, 80, 200))
C2.rect(office['x'], office['y'], 0, 1300, 1300, (60, 60, 160))
for p in props:
    C2.circle(p['x'], p['y'], 350 if p['kind'] == 'tree' else 150, (40, 120, 40) if p['kind'] == 'tree' else (40, 40, 40))
wat = json.load(open('water_now.json'))['Water_River_Branch']
for a, b in zip(wat, wat[1:]): C2.line(a, b, (70, 140, 220), 20)
C2.save('rm_plan.png')
print('streets', [len(s['tiles']) for s in streets], 'walks', len(walks), 'lots', len(lots), 'props', len(props))
print('S1 start x', round(S1['x0']+S1['s0']), 'S2 start x', round(S2['x0']+S2['s0']), 'C end y', round(C['y0']+C['s1']))
