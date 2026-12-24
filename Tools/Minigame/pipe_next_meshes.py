"""Meshes of the NEXT sewer minigame, made in Python (2026-12-23). Only /Game/MiniGames/PipeCleaner/Next/ is written.

    import pipe_next_meshes as G
    G.build()                 # all of them (PIE must be stopped); an existing mesh is rebuilt in place, its users keep it
    G.build("SM_Dirt_Grease_Next")

Vertex colour = linear base colour (the asset keeps it sRGB coded), uv.x = roughness (>= 0.78 = earth grain), uv.y = emissive (x8).
Slot 0 = opaque (M_SewerProp_Next family), slot 1 (dirt only) = stain disc under the dirt (M_SewerStain_Next).
"""
import math
import random

import unreal

NEXT = "/Game/MiniGames/PipeCleaner/Next/"
EAL = unreal.EditorAssetLibrary
pi, sin, cos = math.pi, math.sin, math.cos


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def _h(x, y, z, s):
    v = math.sin(x * 127.1 + y * 311.7 + z * 74.7 + s * 19.19) * 43758.5453
    return v - math.floor(v)


def noise(p, s=0):
    """value noise -1..1"""
    i = [math.floor(c) for c in p]
    f = [c - k for c, k in zip(p, i)]
    f = [c * c * (3 - 2 * c) for c in f]
    r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
                r += w * _h(i[0] + dx, i[1] + dy, i[2] + dz, s)
    return r * 2 - 1


def fbm(p, s=0, o=3):
    a, r = 0.5, 0.0
    for k in range(o):
        r += a * noise(mul(p, 2.0 ** k), s + k)
        a *= 0.5
    return r


class MB:
    def __init__(self):
        self.v, self.n, self.c, self.uv, self.t = [], [], [], [], []

    def vert(self, p, n, col, ro=0.6, em=0.0, a=1.0):
        self.v.append(p); self.n.append(n); self.c.append((col[0], col[1], col[2], a)); self.uv.append((ro, em))
        return len(self.v) - 1

    def tri(self, a, b, c):
        """wound so that the face looks along its vertex normals (Unreal is left handed)"""
        fn = cross(sub(self.v[b], self.v[a]), sub(self.v[c], self.v[a]))
        vn = add(add(self.n[a], self.n[b]), self.n[c])
        self.t.append((a, c, b) if dot(fn, vn) > 0 else (a, b, c))

    def quad(self, a, b, c, d):
        self.tri(a, b, c); self.tri(a, c, d)

    def face(self, pts, col, ro=0.6, em=0.0, n=None):
        n = n or norm(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])))
        i = [self.vert(p, n, col, ro, em) for p in pts]
        for k in range(1, len(i) - 1):
            self.tri(i[0], i[k], i[k + 1])

    def grid(self, rows, col, ro=0.6, em=0.0, wrap=True, smooth=True):
        """rows of points; smooth normals from neighbours. col = colour or f(point, normal) -> (colour, rough)"""
        R, C = len(rows), len(rows[0])
        cen = mul(tuple(sum(p[k] for r in rows for p in r) for k in range(3)), 1.0 / (R * C))
        ids = []
        for i in range(R):
            line = []
            for j in range(C):
                a, b = rows[max(i - 1, 0)][j], rows[min(i + 1, R - 1)][j]
                e, f = (rows[i][(j - 1) % C], rows[i][(j + 1) % C]) if wrap else (rows[i][max(j - 1, 0)], rows[i][min(j + 1, C - 1)])
                n = cross(sub(b, a), sub(f, e))
                if dot(n, n) < 1e-9:
                    n = sub(rows[i][j], cen)
                line.append((rows[i][j], norm(n)))
            ids.append(line)
        # one orientation for the whole sheet: outwards on average
        s = sum(dot(n, sub(p, cen)) for l in ids for p, n in l)
        sg = 1.0 if s >= 0 else -1.0
        out = []
        for l in ids:
            o = []
            for p, n in l:
                n = mul(n, sg)
                cc, rr = col(p, n) if callable(col) else (col, ro)
                o.append(self.vert(p, n, cc, rr, em))
            out.append(o)
        for i in range(R - 1):
            for j in range(C if wrap else C - 1):
                self.quad(out[i][j], out[i][(j + 1) % C], out[i + 1][(j + 1) % C], out[i + 1][j])

    def tube(self, path, radii, col, seg=8, ro=0.6, em=0.0, caps=True):
        rows, up = [], (0.0, 0.0, 1.0)
        prev = None
        for i, p in enumerate(path):
            t = norm(sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
            if prev is None:
                a = up if abs(dot(t, up)) < 0.9 else (1.0, 0.0, 0.0)
                u = norm(cross(a, t))
            else:
                u = norm(sub(prev, mul(t, dot(prev, t))))
            prev = u
            w = cross(t, u)
            r = radii[i] if isinstance(radii, (list, tuple)) else radii
            rows.append([add(p, add(mul(u, cos(2 * pi * k / seg) * r), mul(w, sin(2 * pi * k / seg) * r))) for k in range(seg)])
        ids = []
        for i, row in enumerate(rows):
            o = []
            for q in row:
                n = norm(sub(q, path[i]))
                cc, rr = col(q, n) if callable(col) else (col, ro)
                o.append(self.vert(q, n, cc, rr, em))
            ids.append(o)
        for i in range(len(rows) - 1):
            for k in range(seg):
                self.quad(ids[i][k], ids[i][(k + 1) % seg], ids[i + 1][(k + 1) % seg], ids[i + 1][k])
        if caps:
            for e, o in ((0, 1), (-1, -2)):
                n = norm(sub(path[e], path[o]))
                cc, rr = col(path[e], n) if callable(col) else (col, ro)
                self.face(rows[e], cc, rr, em, n)

    def cyl(self, a, b, r, col, seg=14, ro=0.6, em=0.0, r2=None):
        self.tube([a, b], [r, r if r2 is None else r2], col, seg, ro, em)

    def lathe(self, a, axis, prof, col, seg=12, ro=0.4, em=0.0):
        """prof = [(distance along axis, radius)], col may be a list per section"""
        axis = norm(axis)
        for i in range(len(prof) - 1):
            c = col[min(i, len(col) - 1)] if isinstance(col, list) else col
            p0, p1 = add(a, mul(axis, prof[i][0])), add(a, mul(axis, prof[i + 1][0]))
            if abs(prof[i][0] - prof[i + 1][0]) < 1e-3:
                continue
            self.tube([p0, p1], [max(prof[i][1], 0.05), max(prof[i + 1][1], 0.05)], c, seg, ro, em, caps=(i in (0, len(prof) - 2)))

    def box(self, c, s, col, yaw=0.0, pitch=0.0, roll=0.0, ro=0.6, em=0.0, bev=0.0):
        cy, sy, cp, sp, cr, sr = cos(yaw), sin(yaw), cos(pitch), sin(pitch), cos(roll), sin(roll)

        def tf(p):
            x, y, z = p
            y, z = y * cr - z * sr, y * sr + z * cr
            x, z = x * cp + z * sp, -x * sp + z * cp
            return add(c, (x * cy - y * sy, x * sy + y * cy, z))
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        for ax in range(3):
            for sg in (-1, 1):
                n = [0, 0, 0]; n[ax] = sg
                o = [k for k in range(3) if k != ax]
                pts = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = [0, 0, 0]
                    q[ax] = sg * (hx, hy, hz)[ax]
                    q[o[0]] = a * ((hx, hy, hz)[o[0]] - bev)
                    q[o[1]] = b * ((hx, hy, hz)[o[1]] - bev)
                    pts.append(tf(q))
                self.face(pts, col, ro, em, norm(sub(tf(n), c)))
        if bev > 0:                                              # simple chamfers along the 12 edges
            for a1 in range(3):
                for a2 in range(a1 + 1, 3):
                    a3 = 3 - a1 - a2
                    H = (hx, hy, hz)
                    for s1 in (-1, 1):
                        for s2 in (-1, 1):
                            pts = []
                            for (u, w, e) in ((0, bev, -1), (bev, 0, -1), (bev, 0, 1), (0, bev, 1)):
                                q = [0, 0, 0]
                                q[a1] = s1 * (H[a1] - u); q[a2] = s2 * (H[a2] - w); q[a3] = e * (H[a3] - bev)
                                pts.append(tf(q))
                            n = [0, 0, 0]; n[a1] = s1; n[a2] = s2
                            self.face(pts, col, ro, em, norm(sub(tf(n), c)))

    def torus(self, c, axis, R, r, col, seg=20, tub=8, ro=0.5, em=0.0, a0=0.0, a1=2 * pi):
        axis = norm(axis)
        a = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
        u = norm(cross(a, axis)); w = cross(axis, u)
        full = abs(a1 - a0 - 2 * pi) < 1e-4
        ids = []
        for i in range(seg + 1):
            t = a0 + (a1 - a0) * i / seg
            d = add(mul(u, cos(t)), mul(w, sin(t)))
            o = []
            for k in range(tub):
                f = 2 * pi * k / tub
                n = add(mul(d, cos(f)), mul(axis, sin(f)))
                o.append(self.vert(add(c, add(mul(d, R), mul(n, r))), n, col, ro, em))
            ids.append(o)
        for i in range(seg):
            for k in range(tub):
                self.quad(ids[i][k], ids[i][(k + 1) % tub], ids[i + 1][(k + 1) % tub], ids[i + 1][k])
        return full

    def blob(self, c, r, col, amp=0.25, freq=0.02, seed=0, nu=14, nv=9, ro=0.6, squash=1.0, flat=False, floor=None):
        """noisy ball; flat = facetted (crumpled paper)"""
        rows = []
        for i in range(nv + 1):
            th = pi * i / nv
            row = []
            for j in range(nu):
                ph = 2 * pi * j / nu
                d = (sin(th) * cos(ph), sin(th) * sin(ph), cos(th))
                k = r * (1 + amp * 2 * fbm(add(mul(d, r * freq * 3), (seed * 7.3, seed, 0)), seed))
                p = add(c, (d[0] * k, d[1] * k, d[2] * k * squash))
                if floor is not None and p[2] < floor:
                    p = (p[0], p[1], floor)
                row.append(p)
            rows.append(row)
        if not flat:
            self.grid(rows, col, ro)
            return
        for i in range(nv):
            for j in range(nu):
                q = [rows[i][j], rows[i][(j + 1) % nu], rows[i + 1][(j + 1) % nu], rows[i + 1][j]]
                for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    n = cross(sub(t[1], t[0]), sub(t[2], t[0]))
                    if dot(n, n) < 1e-6:
                        continue
                    n = norm(n)
                    m = mul(add(add(t[0], t[1]), t[2]), 1 / 3)
                    if dot(n, sub(m, c)) < 0:
                        n = mul(n, -1)
                    k = 0.86 + 0.28 * _h(i, j, t[2][0], seed)
                    self.face(list(t), mul(col, k), ro, 0.0, n)


# ------------------------------------------------------------------------------------------------ asset writing
def _buf(mb, k):
    b = unreal.GeometryScriptSimpleMeshBuffers()
    b.set_editor_property("vertices", [unreal.Vector(p[0] / k, p[1] / k, p[2] / k) for p in mb.v])
    b.set_editor_property("normals", [unreal.Vector(*n) for n in mb.n])
    b.set_editor_property("uv0", [unreal.Vector2D(*u) for u in mb.uv])
    b.set_editor_property("vertex_colors", [unreal.LinearColor(c[0], c[1], c[2], c[3]) for c in mb.c])
    b.set_editor_property("triangles", [unreal.IntVector(*t) for t in mb.t])
    return b


def write(name, parts, mats, k=1.0):
    """parts = list of MB (one per material slot)"""
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE is running")
    dm = unreal.DynamicMesh()
    for i, p in enumerate(parts):
        unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, _buf(p, k), i)
    path = NEXT + name
    if EAL.does_asset_exist(path):
        sm = unreal.load_asset(path)
        o = unreal.GeometryScriptCopyMeshToAssetOptions()
        o.set_editor_property("enable_recompute_normals", False)
        o.set_editor_property("enable_recompute_tangents", True)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, o, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        for a, v in (("enable_collision", False), ("enable_nanite", False), ("enable_recompute_normals", False), ("enable_recompute_tangents", True)):
            o.set_editor_property(a, v)
        sm, res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
        print("CREATED:", path)
    while len(sm.static_materials) < len(mats):
        sm.add_material(None)
    for i, mt in enumerate(mats):
        sm.set_material(i, unreal.load_asset(NEXT + mt))
    EAL.save_asset(path, False)
    print(name, "tris", sm.get_num_triangles(0), "slots", len(sm.static_materials), "size", [round(x) for x in sm.get_bounding_box().max.to_tuple()])
    return sm


def stain(r, col, a=0.8, seed=1, z=1.6, wob=0.22, ox=0.0, oy=0.0, sx=1.0, sy=1.0):
    """soft disc on the floor: strong in the middle, gone at the ragged edge"""
    m = MB()
    seg, rings = 28, ((0.0, 1.0), (0.55, 1.0), (0.78, 0.72), (1.0, 0.0))
    ids = []
    for q, al in rings:
        o = []
        for j in range(seg):
            t = 2 * pi * j / seg
            k = r * q * (1 + wob * 1.6 * fbm((cos(t) * 1.7, sin(t) * 1.7, seed), seed))
            o.append(m.vert((ox + cos(t) * k * sx, oy + sin(t) * k * sy, z), (0, 0, 1), col, 1.0, 0.0, math.sqrt(a * al)))
        ids.append(o)
    for i in range(len(rings) - 1):
        for j in range(seg):
            m.quad(ids[i][j], ids[i][(j + 1) % seg], ids[i + 1][(j + 1) % seg], ids[i + 1][j])
    return m


# ------------------------------------------------------------------------------------------------ dirt
def sediment():
    """heap of wet sand with pebbles"""
    m = MB()
    R, H = 146.0, 88.0
    rnd = random.Random(4)

    def z_at(x, y):
        d = math.hypot(x, y) / R
        e = 1 + 0.55 * fbm((x / 60, y / 60, 3), 2)
        k = max(0.0, 1 - (d / max(0.55, 0.86 + 0.16 * e - 0.1)) ** 1.7)
        ridge = 0.80 + 0.45 * fbm((x / 46, y / 46, 9), 5)
        return H * k * ridge + 4.0 * fbm((x / 13, y / 13, 1), 8) * min(1, k * 4)

    def col(p, n):
        g = 0.5 + 0.5 * fbm((p[0] / 34, p[1] / 34, p[2] / 34), 11)
        dry = min(1.0, max(0.0, p[2] / 70.0 + (g - 0.5) * 1.1))
        wet, sand = (0.140, 0.074, 0.028), (0.56, 0.335, 0.140)
        return tuple(a + (b - a) * dry for a, b in zip(wet, sand)), 0.92
    rows = []
    nr, nc = 15, 40
    for i in range(nr + 1):
        q = (i / nr) ** 0.85
        e = [1 + 0.30 * fbm((cos(2 * pi * j / nc) * 1.9, sin(2 * pi * j / nc) * 1.9, 2), 14) + 0.12 * noise((cos(2 * pi * j / nc) * 5, sin(2 * pi * j / nc) * 5, 1), 3) for j in range(nc)]
        rows.append([(cos(2 * pi * j / nc) * R * q * e[j], sin(2 * pi * j / nc) * R * q * e[j], 0) for j in range(nc)])
    rows = [[(x, y, max(z_at(x, y), 0.0) + (0.5 if i < nr else -2)) for x, y, _ in r] for i, r in enumerate(rows)]
    m.grid(rows, col)
    for i in range(26):
        a, q = rnd.uniform(0, 2 * pi), rnd.uniform(0.15, 1.05) ** 0.7 * R * 0.95
        x, y = cos(a) * q, sin(a) * q
        r = rnd.uniform(6, 17) * (1.0 if q > R * 0.5 else 0.8)
        c = rnd.choice([(0.30, 0.29, 0.27), (0.20, 0.20, 0.20), (0.40, 0.33, 0.25), (0.27, 0.19, 0.13), (0.46, 0.44, 0.40)])
        m.blob((x, y, max(z_at(x, y), 0) + r * 0.25), r, c, 0.28, 0.03, i, 8, 5, 0.55, 0.72)
    return m, stain(188, (0.040, 0.020, 0.008), 0.86, 3), 3.0


def grease():
    """fat lump: many melted-together lobes on a shiny puddle"""
    m = MB()
    lobes = [((0, 0, 16), 44), ((44, 16, 14), 36), ((-46, 6, 14), 37), ((12, -44, 12), 33), ((-16, 42, 12), 33), ((6, 2, 46), 26),
             ((34, -14, 40), 21), ((-30, -14, 38), 24), ((-10, 28, 36), 20), ((74, -10, 4), 23), ((-76, 26, 4), 22), ((-46, -46, 4), 24),
             ((48, 52, 4), 23), ((-14, -6, 66), 14), ((80, 32, 2), 15), ((22, -78, 2), 18), ((-24, 78, 2), 17), ((30, 10, 58), 12)]

    def sdf(p):
        s = 0.0
        for c, r in lobes:
            s += math.exp(-(math.sqrt(dot(sub(p, c), sub(p, c))) - r) / 4.2)
        return -4.2 * math.log(max(s, 1e-12)) + 1.5 * noise(mul(p, 1 / 9.0), 5)
    rows = []
    nr, nc = 22, 44
    for i in range(nr + 1):
        th = (pi / 2 + 0.12) * (i / nr) ** 0.9
        row = []
        for j in range(nc):
            ph = 2 * pi * j / nc
            d = (sin(th) * cos(ph), sin(th) * sin(ph), cos(th))
            t = 150.0
            o = (0, 0, 2)
            for _ in range(60):
                s = sdf(add(o, mul(d, t)))
                if s < 0.3 or t < 5:
                    break
                t -= max(s * 0.6, 0.3)
            p = add(o, mul(d, t))
            row.append((p[0], p[1], max(p[2], -2.0)))
        rows.append(row)

    def col(p, n):
        g = 0.5 + 0.5 * fbm((p[0] / 26, p[1] / 26, p[2] / 26), 7)
        k = min(1.0, max(0.0, 0.15 + p[2] / 120.0 + (g - 0.5) * 0.9))
        lo, hi = (0.27, 0.145, 0.018), (0.64, 0.44, 0.085)
        if g > 0.66 and n[2] > 0.2:
            return (0.74, 0.62, 0.32), 0.40                      # hardened white-yellow crust
        return tuple(a + (b - a) * k for a, b in zip(lo, hi)), 0.13
    m.grid(rows, col)
    rnd = random.Random(8)                                          # small drops round it
    for i in range(9):
        a = rnd.uniform(0, 2 * pi)
        q = rnd.uniform(92, 128)
        m.blob((cos(a) * q, sin(a) * q, 0), rnd.uniform(6, 13), (0.52, 0.34, 0.05), 0.15, 0.03, i, 9, 5, 0.13, 0.5)
    return m, stain(158, (0.115, 0.060, 0.008), 0.88, 6, wob=0.35), 2.2


def debris():
    """household rubbish: bottle, cans, bags, paper, box, snack packet"""
    m = MB()
    bott = [(0, 13), (3, 15), (52, 15), (60, 12), (70, 6.5), (76, 6), (76.1, 7.5), (84, 7.5)]
    blue, cap, lab = (0.010, 0.17, 0.46), (0.75, 0.75, 0.73), (0.72, 0.09, 0.05)
    m.lathe((-92, -44, 17), (0.86, 0.42, 0.16), bott, [blue, blue, blue, blue, blue, cap, cap], 14, 0.10)
    ax = norm((0.86, 0.42, 0.16))
    m.tube([add((-92, -44, 17), mul(ax, 18)), add((-92, -44, 17), mul(ax, 40))], 15.6, (0.86, 0.86, 0.82), 14, 0.5, caps=False)
    gr = (0.008, 0.19, 0.040)
    m.lathe((34, 86, 15), (0.55, -0.80, 0.22), bott, [gr, gr, gr, gr, gr, cap, cap], 14, 0.10)

    def can(a, axis, c):
        m.lathe(a, axis, [(0, 11), (3, 14.5), (38, 14.5), (42, 11.5)], [(0.60, 0.61, 0.62), c, (0.60, 0.61, 0.62)], 14, 0.24)
    can((66, -62, 14), (-0.35, 0.9, 0.1), (0.70, 0.045, 0.030))
    can((82, 6, 13), (0.1, 0.35, 0.95), (0.85, 0.42, 0.02))
    can((-74, 58, 13), (0.9, -0.1, 0.25), (0.05, 0.16, 0.52))
    # bags and paper
    m.blob((-10, 8, 26), 47, (0.46, 0.52, 0.56), 0.22, 0.011, 2, 22, 13, 0.22, 0.80, floor=-2)
    m.tube([(-8, 9, 58), (-6, 10, 70), (-2, 12, 78), (4, 16, 92)], [17, 6, 7, 17], (0.52, 0.58, 0.62), 9, 0.22)
    m.torus((-6, 10, 70), (0.1, 0.1, 1), 7, 2.4, (0.72, 0.09, 0.04), 10, 5)
    m.blob((-52, -4, 14), 27, (0.11, 0.115, 0.13), 0.4, 0.03, 9, 14, 8, 0.24, 0.8, floor=-2)
    m.blob((34, -26, 22), 24, (0.66, 0.60, 0.48), 0.45, 0.04, 3, 9, 6, 0.8 - 0.03, 0.9, True, -2)
    m.blob((-26, 70, 14), 19, (0.72, 0.70, 0.62), 0.45, 0.05, 6, 8, 6, 0.75, 0.9, True, -2)
    m.blob((-30, -72, 13), 17, (0.80, 0.55, 0.06), 0.45, 0.05, 7, 8, 6, 0.35, 0.8, True, -2)
    # cardboard box with open flaps, snack packet
    cb = (0.40, 0.225, 0.095)
    m.box((42, 38, 24), (62, 50, 46), cb, 0.5, 0.10, 0.12, 0.75)
    m.box((14, 58, 52), (6, 48, 34), mul(cb, 1.25), 0.5, -0.9, 0, 0.75)
    m.box((70, 22, 50), (5, 48, 32), mul(cb, 1.15), 0.5, 1.0, 0, 0.75)
    m.box((4, -72, 9), (46, 32, 13), (0.78, 0.07, 0.05), -0.4, 0.12, 0.2, 0.25, bev=4)
    m.box((4.5, -72, 13), (24, 33, 9), (0.90, 0.70, 0.05), -0.4, 0.12, 0.2, 0.25, bev=2)
    return m, stain(150, (0.012, 0.014, 0.014), 0.80, 9), 2.4


def root():
    """tree roots that broke in: a knot with bent, forked, tapering roots"""
    m = MB()
    rnd = random.Random(21)

    def col(p, n):
        g = 0.5 + 0.5 * fbm((p[0] / 9, p[1] / 9, p[2] / 26), 3)
        k = min(1.0, math.hypot(p[0], p[1]) / 130.0)
        a, b = (0.185, 0.078, 0.028), (0.56, 0.30, 0.125)
        t = min(1.0, max(0.0, 0.25 + 0.55 * k + (g - 0.5) * 1.1))
        return tuple(x + (y - x) * t for x, y in zip(a, b)), 0.70

    def grow(p, ang, r, n, step, lift, depth):
        path, rad = [p], [r]
        for i in range(n):
            t = (i + 1) / n
            ang += rnd.uniform(-0.42, 0.42)
            z = p[2] + lift * math.cos(t * pi * 1.05) * step * 0.55 + rnd.uniform(-3, 3)
            p = (p[0] + cos(ang) * step, p[1] + sin(ang) * step, max(z, r * (1 - t) * 0.7 + 1.0))
            path.append(p)
            rad.append(max(r * (1 - t) ** 0.8, 0.9))
            if depth and i in (1, 3) and r > 5:
                grow(p, ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.0), r * (1 - t) ** 0.8 * 0.72, max(n - i - 1, 3), step * 0.8, lift * 0.6, depth - 1)
        m.tube(path, rad, col, 7)
    for i in range(9):
        a = 2 * pi * i / 9 + rnd.uniform(-0.2, 0.2)
        grow((cos(a) * 12, sin(a) * 12, 34 + rnd.uniform(-8, 12)), a, rnd.uniform(9.5, 15), 7, rnd.uniform(16, 21), rnd.uniform(0.5, 1.5), 2)
    m.blob((0, 0, 30), 33, col, 0.4, 0.03, 4, 14, 9, 0.7, 0.95)
    m.tube([(0, 0, 40), (-6, 4, 66), (-20, 10, 92), (-26, 6, 112)], [19, 16, 14, 13], col, 9)
    m.tube([(-26, 6, 112), (-26.4, 5.8, 113)], [13, 11], (0.74, 0.50, 0.26), 9, 0.7)      # sawn end
    for i in range(7):                                                                       # clods of earth
        a, q = rnd.uniform(0, 2 * pi), rnd.uniform(35, 90)
        m.blob((cos(a) * q, sin(a) * q, 1), rnd.uniform(9, 17), (0.17, 0.085, 0.035), 0.3, 0.03, i, 8, 5, 0.92, 0.7)
    return m, stain(150, (0.030, 0.016, 0.007), 0.84, 12, wob=0.4), 2.4


# ------------------------------------------------------------------------------------------------ props
IRON, DARK, YEL, REDP = (0.10, 0.11, 0.11), (0.035, 0.037, 0.04), (0.68, 0.43, 0.012), (0.55, 0.035, 0.02)


def lamp():
    """caged wall lamp. Origin on the wall, +X away from it, Z up"""
    m = MB()
    m.cyl((0, 0, 0), (9, 0, 0), 34, IRON, 20, 0.5)
    m.cyl((9, 0, 0), (16, 0, 0), 27, DARK, 20, 0.5)
    rows = []
    for i in range(8):
        t = pi / 2 * i / 7
        rows.append([(16 + 34 * sin(t), cos(2 * pi * k / 16) * 22 * cos(t) ** 0.6, sin(2 * pi * k / 16) * 22 * cos(t) ** 0.6) for k in range(16)])
    m.grid(rows, (1.0, 0.70, 0.36), 0.3, 0.55)
    for k in range(6):
        a = pi * k / 6
        pts = [(16 + 41 * sin(pi * i / 10), 27 * cos(pi * i / 10) * cos(a), 27 * cos(pi * i / 10) * sin(a)) for i in range(11)]
        if k % 2 == 0:
            m.tube(pts, 1.9, DARK, 5, 0.5)
    m.torus((38, 0, 0), (1, 0, 0), 23, 1.9, DARK, 18, 5)
    m.box((6, 0, 58), (12, 14, 54), DARK, ro=0.5)                        # conduit going up
    m.box((10, 0, 36), (20, 26, 12), IRON, ro=0.5)
    return [m], ["MI_SewerProp_Next"], 1.0


def rail(L=300.0):
    """wall handrail along Y (origin on the wall in the middle, +X away from the wall)"""
    m = MB()
    m.tube([(58, -L / 2, 0), (58, L / 2, 0)], 7.5, YEL, 10, 0.4)
    for s in (-1, 1):
        y = s * (L / 2 - 42)
        m.tube([(0, y, -30), (34, y, -28), (52, y, -14), (58, y, -4)], 6, DARK, 7, 0.5)
        m.cyl((0, y, -30), (5, y, -30), 17, IRON, 12, 0.5)
    for s in (-1, 1):
        m.tube([(58, s * L / 2, 0), (48, s * (L / 2 + 10), 0), (20, s * (L / 2 + 14), 0), (0, s * (L / 2 + 14), 0)], 7.2, YEL, 9, 0.4)
    return [m], ["MI_SewerProp_Next"], 1.0


def pipes(L=600.0):
    """bundle on the wall along Y: one big pipe with flanges, one thin copper-green pipe, two cables; tiles every L"""
    m = MB()
    big, thin = (0.150, 0.265, 0.240), (0.40, 0.17, 0.06)
    m.tube([(62, -L / 2, 0), (62, L / 2, 0)], 40, big, 16, 0.42, caps=False)
    for y in (-L / 2 + 60, -L / 2 + 74):
        m.cyl((62, y - 6, 0), (62, y + 6, 0), 54, mul(big, 0.8), 16, 0.5)
    for k in range(8):
        a = 2 * pi * k / 8
        m.cyl((62 + cos(a) * 47, -L / 2 + 50, sin(a) * 47), (62 + cos(a) * 47, -L / 2 + 84, sin(a) * 47), 4, IRON, 6, 0.4)
    m.tube([(36, -L / 2, -72), (36, L / 2, -72)], 15, thin, 10, 0.35, caps=False)
    for z, c in ((66, DARK), (78, (0.16, 0.03, 0.02))):
        m.tube([(12, -L / 2, z), (14, -L / 6, z - 6), (14, L / 6, z - 6), (12, L / 2, z)], 5, c, 6, 0.6, caps=False)
    for y in (0.0, L / 2 - 40):
        m.box((8, y, -4), (16, 22, 176), DARK, ro=0.55)
        m.torus((62, y, 0), (0, 1, 0), 42, 5, DARK, 16, 6)
        m.box((22, y, -72), (30, 16, 10), DARK, ro=0.55)
    return [m], ["MI_SewerProp_Next"], 1.0


def steps(n=11, pitch=125.0):
    """U-shaped iron steps set in the wall (origin on the wall at the floor, +X away)"""
    m = MB()
    for i in range(n):
        z = 90 + i * pitch
        m.tube([(0, -52, z), (30, -52, z), (40, -46, z), (42, -36, z), (42, 36, z), (40, 46, z), (30, 52, z), (0, 52, z)], 7.5, (0.40, 0.20, 0.03) if i % 2 else (0.44, 0.23, 0.04), 7, 0.45)
        for s in (-52, 52):
            m.cyl((0, s, z), (3, s, z), 13, DARK, 8, 0.6)
    return [m], ["MI_SewerProp_Next"], 1.0


def valve():
    """vertical riser with a red hand wheel and a gauge (origin on the wall at the floor, +X away)"""
    m = MB()
    g = (0.150, 0.265, 0.240)
    m.tube([(48, 0, 0), (48, 0, 300), (48, 0, 520), (40, 0, 590), (10, 0, 620), (0, 0, 622)], 30, g, 14, 0.42)
    for z in (30, 210, 380):
        m.cyl((48, 0, z - 6), (48, 0, z + 6), 44, mul(g, 0.8), 16, 0.5)
    m.blob((48, 0, 295), 46, g, 0.0, 0.01, 1, 14, 8, 0.42)
    m.cyl((48, 0, 295), (118, 0, 295), 9, IRON, 8, 0.4)
    m.torus((114, 0, 295), (1, 0, 0), 44, 7, REDP, 22, 8, 0.32)
    for k in range(5):
        a = 2 * pi * k / 5
        m.tube([(114, 0, 295), (114, cos(a) * 44, 295 + sin(a) * 44)], 5, REDP, 6, 0.32)
    m.cyl((114, 0, 295), (124, 0, 295), 12, REDP, 10, 0.32)
    m.cyl((76, 0, 150), (92, 0, 150), 8, IRON, 8, 0.4)
    m.cyl((90, 0, 150), (102, 0, 150), 30, DARK, 18, 0.4)
    m.cyl((102, 0, 150), (103, 0, 150), 25, (0.82, 0.82, 0.76), 18, 0.3)
    m.box((104, 8, 158), (2, 3, 26), REDP, 0, 0, 0.8, ro=0.4)
    return [m], ["MI_SewerProp_Next"], 1.0


def cabinet():
    """electric box with a yellow stripe and small green / red lights (origin on the wall, +X away)"""
    m = MB()
    m.box((32, 0, 0), (64, 120, 170), (0.135, 0.17, 0.165), ro=0.42, bev=5)
    m.box((65.5, 0, -4), (3, 100, 140), (0.17, 0.21, 0.205), ro=0.42, bev=1)
    m.box((68, 40, 0), (4, 6, 30), DARK, ro=0.4)
    for i in range(7):
        m.box((68, -42 + i * 14, -62), (1.5, 9, 14), YEL if i % 2 else DARK, 0, 0, 0.5, ro=0.45)
    for i, (c, e) in enumerate((((0.10, 0.95, 0.25), 0.7), ((0.10, 0.95, 0.25), 0.7), ((1.0, 0.10, 0.05), 0.5))):
        m.cyl((66, -30 + i * 22, 50), (70, -30 + i * 22, 50), 6.5, c, 10, 0.3, e)
    for y in (-30, 0, 30):
        m.tube([(30, y, 84), (30, y, 200), (18, y, 330)], 7, DARK, 7, 0.5)
    return [m], ["MI_SewerProp_Next"], 1.0


def beam():
    """light fan on the floor in front of a robot, 0..700 along +X"""
    m = MB()
    L, W, n = 720.0, 330.0, 8
    ids = []
    for i in range(n + 1):
        x = L * i / n
        a = [m.vert((x, s * W, 0), (0, 0, 1), (1, 1, 1), i / n, (s + 1) / 2) for s in (-1, 0, 1)]
        ids.append(a)
    for i in range(n):
        for k in range(2):
            m.quad(ids[i][k], ids[i][k + 1], ids[i + 1][k + 1], ids[i + 1][k])
    return [m], ["M_RobotBeam_Next"], 1.0


def gear():
    """things bolted on a robot (origin = floor below its middle, +X forward): two headlights, camera with a glass eye, tail lights"""
    m = MB()
    for s in (-1, 1):
        m.cyl((100, s * 47, 50), (122, s * 47, 47), 12.5, DARK, 12, 0.4, r2=14.5)
        m.cyl((122, s * 47, 47), (123.5, s * 47, 46.8), 11.5, (1.0, 0.86, 0.58), 12, 0.2, 0.9)
        m.box((92, s * 47, 40), (10, 8, 22), DARK, ro=0.5)
        m.box((-141, s * 44, 44), (6, 18, 8), (0.9, 0.010, 0.006), ro=0.3, em=0.25)
    m.tube([(28, 0, 88), (28, 0, 112)], 11, (0.30, 0.31, 0.32), 10, 0.35)
    m.box((34, 0, 122), (46, 34, 27), (0.045, 0.048, 0.052), ro=0.35, bev=4)
    m.cyl((57, 0, 122), (66, 0, 122), 12, (0.35, 0.36, 0.37), 14, 0.25)
    m.cyl((66, 0, 122), (67.5, 0, 122), 9.5, (0.03, 0.30, 0.55), 14, 0.06, 0.12)
    m.cyl((20, 0, 135), (20, 0, 143), 5, (1.0, 0.33, 0.02), 10, 0.25, 0.30)
    return [m], ["MI_RobotGear_Next"], 1.0


def shadow():
    """dark contact shadow of a robot (250 x 150)"""
    return [stain(100, (0.0, 0.0, 0.0), 0.80, 2, 0.0, 0.0, sx=1.72, sy=1.08)], ["M_SewerStain_Next"], 1.0


def shaft():
    """open cone of daylight below a manhole: top radius 300 at z 1650, floor radius 620"""
    m = MB()
    rows = []
    for i in range(6):
        t = i / 5
        r = 640 - 330 * t
        rows.append([(cos(2 * pi * k / 28) * r, sin(2 * pi * k / 28) * r, 10 + 1640 * t) for k in range(28)])
    m.grid(rows, (1, 1, 1))
    return [m], ["M_ManholeShaft_Next"], 1.0


DIRT = {"SM_Dirt_Sediment_Next": sediment, "SM_Dirt_Grease_Next": grease, "SM_Dirt_Debris_Next": debris, "SM_Dirt_Root_Next": root}
PROPS = {"SM_SewerLamp_Next": lamp, "SM_SewerRail_Next": rail, "SM_SewerPipes_Next": pipes, "SM_SewerSteps_Next": steps, "SM_SewerValve_Next": valve,
         "SM_SewerCabinet_Next": cabinet, "SM_RobotBeam_Next": beam, "SM_RobotGear_Next": gear, "SM_RobotShadow_Next": shadow, "SM_ManholeShaft_Next": shaft}


def build(only=None):
    for n, f in DIRT.items():
        if only in (None, n):
            a, b, k = f()
            write(n, [a, b], ["MI_SewerDirt_Next", "M_SewerStain_Next"], k)
    for n, f in PROPS.items():
        if only in (None, n):
            parts, mats, k = f()
            write(n, parts, mats, k)
