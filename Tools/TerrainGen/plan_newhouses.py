# -*- coding: utf-8 -*-
"""Free building spots for the new 住宅B2/C/D models: generated from the street tiles themselves
(both sides, 2400 from the road centre, facing the road), then filtered against everything already
placed, the camera sight lines and the terrain."""
import json, math, struct, zlib, sys

SP = '.'    # scene_now.json is a dump of every level actor (label/x/y/yaw/scale/mesh/extent)
S = json.load(open(SP + '/scene_now.json', encoding='utf-8'))
HOUSE, OFFSET, STEP = 2850.0, 2400.0, 3300.0

# ---- terrain (hm505, 400 UU per sample) ----
d = open('hm505.png', 'rb').read()
pos, idat = 8, b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IDAT': idat += b
raw = zlib.decompress(idat); N = 505; ORG, ST = -100800.0, 400.0
H = [[100+(v-32768)*100/128 for v in struct.unpack('>%dH' % N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
def z_at(x, y):
    i, j = int(round((x-ORG)/ST)), int(round((y-ORG)/ST))
    return H[j][i] if 0 <= i < N and 0 <= j < N else None

def rect(o, pad=0.0):
    return (o['x'], o['y'], math.radians(o['yaw']), o['ex'][0]*abs(o['sx'])/2+pad, o['ex'][1]*abs(o['sy'])/2+pad)

def obb_hit(a, b):
    for (cx, cy, r, hx, hy), (ox, oy, orr, ohx, ohy) in ((a, b), (b, a)):
        for (ux, uy), h in (((math.cos(r), math.sin(r)), hx), ((-math.sin(r), math.cos(r)), hy)):
            c, dd = (math.cos(orr), math.sin(orr)), (-math.sin(orr), math.cos(orr))
            proj = abs(c[0]*ux+c[1]*uy)*ohx + abs(dd[0]*ux+dd[1]*uy)*ohy
            if abs((ox-cx)*ux+(oy-cy)*uy) > h + proj: return False
    return True

BLOCK = ('Town_House', 'Town_Apt', 'Town_Bld', 'Town_Mid', 'Town_Cityhall', 'Facility_', 'Town_Street',
         'Town_Road', 'Town_DirtRoad', 'Town_TunnelRoad', 'Route_', 'Center_', 'River_', 'Lot_',
         'Town_Park', 'Town_Car', 'Landslide_', 'Town_StreetLight', 'Town_TrafficLight', 'Cell_',
         'Bubble_', 'Bridge_', 'SeaRock', 'Town_DirtShoulder', 'HouseLot_', 'Edge_', 'Town_Tree')
blockers, tiles, cells = [], [], []
for o in S:
    lab = o['label']
    if lab.startswith('Cell_'):
        cells.append((o['x'], o['y'])); blockers.append((o['x'], o['y'], 0.0, 1700.0, 1700.0)); continue
    if lab.startswith('Town_Street_') and o['mesh'] == 'SM_Set_B_Tiles_01':
        tiles.append(o)
    if lab.startswith('HouseLot_'):
        blockers.append((o['x'], o['y'], 0.0, 1500.0, 1500.0)); continue   # lot centre body
    if not lab.startswith(BLOCK): continue
    if o['ex'] == [0, 0, 0]:
        blockers.append((o['x'], o['y'], 0.0, 900.0, 900.0)); continue
    pad = -150.0 if lab.startswith(('Town_House', 'Town_Apt')) else 100.0
    blockers.append(rect(o, pad))
occ = cells + [(40853, 19638), (-43003, 19638)]

cands = []
for t in tiles:
    a = math.radians(t['yaw'])                       # road tile: lanes along local +Y -> perpendicular = yaw
    px, py = math.cos(a), math.sin(a)
    for sgn in (1, -1):
        x, y = t['x'] + px*OFFSET*sgn, t['y'] + py*OFFSET*sgn
        face = math.degrees(math.atan2(-py*sgn, -px*sgn))        # look back at the road
        cands.append(dict(x=x, y=y, yaw=face-90.0))              # model front = local +Y
# dedupe on a grid, then filter
cands.sort(key=lambda c: (round(c['x']/STEP), round(c['y']/STEP)))
keep = []
for c in cands:
    if any(math.hypot(c['x']-k['x'], c['y']-k['y']) < STEP for k in keep): continue
    box = (c['x'], c['y'], math.radians(c['yaw']), HOUSE/2, HOUSE/2)
    if any(obb_hit(box, b) for b in blockers): continue
    if any(0 < ry-c['y'] < 10000 and abs(rx-c['x']) < 3500 for rx, ry in occ): continue
    zs = [z_at(c['x']+dx, c['y']+dy) for dx in (-1400, 0, 1400) for dy in (-1400, 0, 1400)]
    if None in zs or max(zs)-min(zs) > 80 or min(zs) < -40: continue
    c['z'] = round(min(zs), 1); c['spread'] = round(max(zs)-min(zs), 1)
    c['x'], c['y'], c['yaw'] = round(c['x'], 1), round(c['y'], 1), round(c['yaw'], 2)
    keep.append(c)
print(len(keep), 'spots')
for c in keep: print(c)
json.dump(keep, open(SP + '/newhouse_spots.json', 'w'), indent=1)
