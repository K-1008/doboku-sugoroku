"""Trim any roadway tile back to the stretch that actually sits on solid ground."""
import zlib, struct, json, math
K = 93.46; ORG, STEP, N = -100800.0, 400.0, 505
d = open('hm505.png','rb').read(); pos=8; idat=b''
while pos < len(d):
    ln,t = struct.unpack('>I4s', d[pos:pos+8]); b=d[pos+8:pos+8+ln]; pos+=12+ln
    if t==b'IDAT': idat+=b
raw = zlib.decompress(idat)
H=[[100+(v-32768)*100/128 for v in struct.unpack('>%dH'%N, raw[j*(N*2+1)+1:(j+1)*(N*2+1)])] for j in range(N)]
def z_at(x,y):
    i=int(round((x-ORG)/STEP)); j=int(round((y-ORG)/STEP))
    return H[j][i] if 0<=i<N and 0<=j<N else None
p = json.load(open('corridor_plan.json'))
fix = []
for t in p['roadway']:
    r = math.radians(t['yaw']+90.0); ux,uy = math.cos(r), math.sin(r); nx,ny = -uy, ux
    L = t['scale'][1]*1500.0; W = t['scale'][0]*1500.0
    M = 80
    ok = []
    for i in range(M+1):
        s = (i/M-0.5)*L
        zs = [z_at(t['loc'][0]+ux*s+nx*o, t['loc'][1]+uy*s+ny*o) for o in (-W/2,0.0,W/2)]
        zs = [z for z in zs if z is not None]
        ok.append(bool(zs) and min(zs) > t['loc'][2]-260.0)
    best = (0,0,0); run = None
    for i,v in enumerate(ok+[False]):
        if v and run is None: run = i
        elif not v and run is not None:
            if i-run > best[0]-best[1] or best[0]==best[1]: best = (i-1, run, 0) if False else best
            if (i-1-run) > (best[1]-best[0]): best = (run, i-1, 0)
            run = None
    a,b = best[0], best[1]
    if a == b: print('!! no solid ground under', t['label']); continue
    if a == 0 and b == M: continue
    s0, s1 = (a/M-0.5)*L, (b/M-0.5)*L
    newL = s1-s0; mid = (s0+s1)/2
    t2 = dict(t); t2['loc'] = [t['loc'][0]+ux*mid, t['loc'][1]+uy*mid, t['loc'][2]]
    t2['scale'] = [t['scale'][0], newL/1500.0, 1.0]
    fix.append(t2); print('TRIM', t['label'], round(L), '->', round(newL))
json.dump(fix, open('corridor_trim.json','w'), indent=1)
print('tiles to trim:', len(fix))
