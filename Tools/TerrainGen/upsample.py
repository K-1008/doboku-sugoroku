"""Separable Catmull-Rom upsample of a 16-bit grayscale PNG (LandscapeService.resize_heightmap
byte-swaps 16-bit samples, so we do it ourselves). usage: upsample.py in.png out.png size"""
import zlib, struct, sys
src, dst, M = sys.argv[1], sys.argv[2], int(sys.argv[3])
d = open(src, 'rb').read(); pos = 8; idat = b''
while pos < len(d):
    ln, t = struct.unpack('>I4s', d[pos:pos+8]); b = d[pos+8:pos+8+ln]; pos += 12+ln
    if t == b'IHDR': N = struct.unpack('>I', b[:4])[0]
    elif t == b'IDAT': idat += b
raw = zlib.decompress(idat); st = N*2
rows = []
for y in range(N):
    line = raw[y*(st+1)+1:(y+1)*(st+1)]          # written with filter 0 by gen_terrain.py
    rows.append(list(struct.unpack('>%dH' % N, line)))
def weights(M, N):
    out = []
    for o in range(M):
        s = o*(N-1)/(M-1); i = int(s); t = s-i
        w = (-0.5*t**3 + t*t - 0.5*t, 1.5*t**3 - 2.5*t*t + 1, -1.5*t**3 + 2*t*t + 0.5*t, 0.5*t**3 - 0.5*t*t)
        idx = [min(N-1, max(0, i+k)) for k in (-1, 0, 1, 2)]
        out.append((idx, w))
    return out
WX = weights(M, N)
tmp = []
for r in rows:
    tmp.append([r[a]*w0 + r[b]*w1 + r[c]*w2 + r[e]*w3 for (a, b, c, e), (w0, w1, w2, w3) in WX])
out = bytearray()
for (a, b, c, e), (w0, w1, w2, w3) in WX:
    ra, rb, rc, re = tmp[a], tmp[b], tmp[c], tmp[e]
    out.append(0)
    out += struct.pack('>%dH' % M, *[max(0, min(65535, int(round(ra[i]*w0 + rb[i]*w1 + rc[i]*w2 + re[i]*w3)))) for i in range(M)])
def chunk(t, x): return struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t+x) & 0xffffffff)
open(dst, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', M, M, 16, 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(out), 6)) + chunk(b'IEND', b''))
print("ok", M)
