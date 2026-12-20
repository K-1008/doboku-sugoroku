"""Tiny rasterizer (no PIL): oriented rectangles / circles / lines into an RGB PNG. For layout previews."""
import zlib, struct, math
class Canvas:
    def __init__(s, x0, y0, x1, y1, px=1000):
        s.x0, s.y0, s.x1, s.y1 = x0, y0, x1, y1; s.W = px; s.H = int(px*(y1-y0)/(x1-x0))
        s.k = px/(x1-x0); s.buf = bytearray([235, 240, 225]*s.W*s.H)
    def P(s, x, y):   # world -> pixel; screen right = -X (game camera yaw 90), screen up = +Y
        return (s.x1-x)*s.k, (s.y1-y)*s.k
    def dot(s, i, j, c):
        if 0 <= i < s.W and 0 <= j < s.H: o = (j*s.W+i)*3; s.buf[o:o+3] = bytes(c)
    def rect(s, x, y, yaw, hx, hy, c):
        r = math.radians(yaw); ca, sa = math.cos(r), math.sin(r)
        pts = [s.P(x+dx*ca-dy*sa, y+dx*sa+dy*ca) for dx, dy in ((hx, hy), (-hx, hy), (-hx, -hy), (hx, -hy))]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        for j in range(max(0, int(min(ys))), min(s.H, int(max(ys))+1)):
            for i in range(max(0, int(min(xs))), min(s.W, int(max(xs))+1)):
                inside = True
                for a in range(4):
                    ax, ay = pts[a]; bx, by = pts[(a+1) % 4]
                    if (bx-ax)*(j+0.5-ay)-(by-ay)*(i+0.5-ax) < 0: inside = False; break
                if not inside:
                    inside = True
                    for a in range(4):
                        ax, ay = pts[a]; bx, by = pts[(a+1) % 4]
                        if (bx-ax)*(j+0.5-ay)-(by-ay)*(i+0.5-ax) > 0: inside = False; break
                if inside: s.dot(i, j, c)
    def circle(s, x, y, r, c):
        cx, cy = s.P(x, y); rr = r*s.k
        for j in range(int(cy-rr), int(cy+rr)+1):
            for i in range(int(cx-rr), int(cx+rr)+1):
                if (i-cx)**2+(j-cy)**2 <= rr*rr: s.dot(i, j, c)
    def line(s, a, b, c, w=1):
        (ax, ay), (bx, by) = s.P(*a), s.P(*b); n = int(max(abs(bx-ax), abs(by-ay)))+1
        for t in range(n+1):
            x = ax+(bx-ax)*t/n; y = ay+(by-ay)*t/n
            for dx in range(-w//2, w//2+1):
                for dy in range(-w//2, w//2+1): s.dot(int(x)+dx, int(y)+dy, c)
    def save(s, path):
        raw = b''.join(b'\x00'+bytes(s.buf[j*s.W*3:(j+1)*s.W*3]) for j in range(s.H))
        def ch(t, d): return struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
        open(path, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', s.W, s.H, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(raw, 6))+ch(b'IEND', b''))
