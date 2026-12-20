"""Probe: for each route segment, is the left or the right side viable for a roadway?"""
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

bk = json.load(open('corridor_backup.json'))
cells=[r['loc'] for r in bk['cells']]
props=[r for r in bk['buildings'] if not r['label'].startswith(('Town_Street','Town_Bush','Town_Park_Bush'))]
OFF=2000.0; HALF=750.0
print('seg  len   LEFT z[min..max] bld   RIGHT z[min..max] bld')
for k in range(len(cells)-1):
    a,b=cells[k],cells[k+1]
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    row=[]
    for s in (1,-1):
        nx,ny=-uy*s,ux*s
        zs=[];bd=1e9
        for i in range(1,20):
            t=i/20.0; cx,cy=a[0]+dx*t+nx*OFF, a[1]+dy*t+ny*OFF
            for o in (-HALF,0,HALF):
                z=z_at(cx+nx*o,cy+ny*o)
                zs.append(-9999 if z is None else z)
            for p in props:
                bd=min(bd, math.hypot(p['loc'][0]-cx,p['loc'][1]-cy))
        row.append((min(zs),max(zs),bd))
    print('%2d %6d  L %6d..%5d %5d   R %6d..%5d %5d'%(k+1,L,row[0][0],row[0][1],row[0][2],row[1][0],row[1][1],row[1][2]))
