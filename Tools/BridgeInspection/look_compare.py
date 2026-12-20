"""Request 38: compare the Rodin model with the basic-shape bridge on the 1920x1080 design screen (host Python).

Input : Saved/bridge_look_model_screen_{a,b,c}.json  (bridge_look.raycast_front: world Y of the nearest model
        surface per screen px, -1 = no model), Saved/bridge_look_cands.json (GS CandPos/CandSize/CandY defaults)
Output: per-member edge offsets (px, model - basic shape) and the candidate spots that leave the model's member.
    python Tools/BridgeInspection/look_compare.py
"""
import json
import os
import statistics

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "Saved")
S, CAM_Z = 3.45, 759.0

rows = {}
for t in "abc":
    d = json.load(open(os.path.join(ROOT, "bridge_look_model_screen_%s.json" % t)))
    for i, r in enumerate(d["rows"]):
        rows[d["y0"] + i] = r


def depth(px, py):
    px, py = int(round(px)), int(round(py))
    r = rows.get(py)
    if r is None or not 0 <= px < 1920:
        return -1
    return r[px]


def spx(X):
    return 960 + X / S


def spy(Z):
    return 540 + (CAM_Z - Z) / S


JUMP = 12.0  # cm: a depth step at least this large counts as a member boundary (edge search)
MEMBER_JUMP = 50.0  # cm: inside a candidate circle, a step this large = another member / a ledge (model relief is < 30)


def boundary(a, b):
    if (a < 0) != (b < 0):
        return True
    return a >= 0 and b >= 0 and abs(a - b) >= JUMP


def find_edge(line, base, reach=45):
    """line(t) -> depth along a scan; base = expected edge coordinate. nearest boundary within reach, or None"""
    best = None
    for off in range(-reach, reach):
        t = base + off
        if boundary(line(t), line(t + 1)):
            e = t + 0.5
            if best is None or abs(e - base) < abs(best - base):
                best = e
    return best


# basic-shape members: name, X0, X1, Z0, Z1 (front view)
MEMBERS = [("床版", -3000, 3000, 1270, 1390), ("鋼桁", -1170, 1170, 760, 1270)]
for s, n in ((-1, "左"), (1, "右")):
    MEMBERS += [("コンクリート桁" + n, *sorted((2680 * s, 1170 * s)), 880, 1270),
                ("橋脚の柱" + n, 1190 * s - 320, 1190 * s + 320, 0, 500),
                ("橋脚の梁" + n, 1190 * s - 370, 1190 * s + 370, 500, 700),
                ("胸壁" + n, *sorted((3070 * s, 2680 * s)), 700, 1390),
                ("支承(橋台)" + n, *sorted((2660 * s, 2380 * s)), 700, 880),
                ("支承(橋脚・コンクリート桁)" + n, *sorted((1480 * s, 1200 * s)), 700, 880),
                ("支承(橋脚・鋼桁)" + n, *sorted((1120 * s, 870 * s)), 700, 760)]
MEMBERS += [("高欄の上の横棒", -2980, 2980, 1515, 1550)]

# which edges are real silhouette/boundary edges worth measuring (ground at Z 0 is hidden by the ground)
SKIP = {("橋脚の柱", "下"), ("胸壁", "上"), ("床版", "下")}


def member_edges(name, x0, x1, z0, z1):
    out = {}
    base_name = name.rstrip("左右")
    px0, px1, pyt, pyb = spx(x0), spx(x1), spy(z1), spy(z0)
    ys = [pyt + (pyb - pyt) * f for f in (0.3, 0.5, 0.7)]
    xs = [px0 + (px1 - px0) * f for f in (0.3, 0.5, 0.7)]
    for side, base, scans, horiz in (("左", px0, ys, True), ("右", px1, ys, True),
                                     ("上", pyt, xs, False), ("下", pyb, xs, False)):
        if (base_name, side) in SKIP:
            continue
        found = []
        for c in scans:
            if horiz:
                e = find_edge(lambda t, c=c: depth(t, c), base)
            else:
                e = find_edge(lambda t, c=c: depth(c, t), base)
            if e is not None:
                found.append(e - base)
        out[side] = round(statistics.median(found)) if found else None
    return out


def core_depth(x0, x1, z0, z1):
    v = []
    for i in range(1, 10):
        for j in range(1, 10):
            d = depth(spx(x0 + (x1 - x0) * i / 10.0), spy(z0 + (z1 - z0) * j / 10.0))
            if d >= 0:
                v.append(d)
    return (round(statistics.median(v), 1), round(len(v) / 81.0, 2)) if v else (None, 0.0)


def main():
    print("== 部材ごとのずれ (px, 1920x1080の画面。+は右/下へずれ。None=辺が見つからない) ==")
    for m in MEMBERS:
        e = member_edges(*m)
        cd = core_depth(*m[1:])
        print("%-22s %s  中央の奥行きY=%s 模型の面が有る割合=%s" % (m[0], e, cd[0], cd[1]))

    c = json.load(open(os.path.join(ROOT, "bridge_look_cands.json")))
    faces = [("コンクリート桁", 380), ("鋼桁", 380), ("支承", 300), ("橋脚の柱", 250)]
    print("\n== 変状の候補の場所 (%d か所) ==" % len(c["CandPos"]))
    bad = []
    for i, ((px, py), size, cy) in enumerate(zip(c["CandPos"], c["CandSize"], c["CandY"])):
        X, Z = (px - 960) * S, CAM_Z - (py - 540) * S
        mem = [m for m in MEMBERS if m[1] <= X <= m[2] and m[3] <= Z <= m[4]]
        if not mem and abs(X) >= 2360:
            mem = [("橋台", 0, 0, 0, 0)]
        mname = mem[0][0] if mem else "?"
        r = size / 2.0 * 0.85
        pts = [(px + r * a, py + r * b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        ds = [depth(x, y) for x, y in pts]
        centre = depth(px, py)
        miss = sum(1 for d in ds if d < 0)
        # the member's own model depth: median over the member core (abutment: sample near the candidate)
        spread = max(ds) - min(d for d in ds if d >= 0) if miss < 9 else 0
        note = []
        if centre < 0:
            note.append("中心が模型の外(空)")
        elif miss:
            note.append("円の%d/8点が模型の外" % miss)
        if miss < 9 and spread >= MEMBER_JUMP:
            note.append("円の中で奥行きが%.0fcm変わる(別の部材か段差にかかる)" % spread)
        elif miss < 9 and spread >= JUMP:
            note.append("(同じ部材の凹凸 %.0fcm)" % spread)
        if note:
            bad.append((i, mname, round(px), round(py), size, "; ".join(note)))
    real = [b for b in bad if not b[5].startswith("(")]
    for b in bad:
        print("  #%d %s 画面(%d,%d) 大きさ%dpx: %s" % b)
    print("  模型の部材から出る候補: %d / %d" % (len(real), len(c["CandPos"])))
    return [b[0] for b in real]


if __name__ == "__main__":
    main()


def overlay(path=os.path.join(ROOT, "bridge_look_compare.png")):
    """model depth (grey, near = light) + basic-shape outlines (red) + candidate circles (green; flagged = yellow)."""
    import struct
    import zlib
    y0, y1 = min(rows), max(rows) + 1
    W, H = 1920, y1 - y0
    img = [bytearray(W * 3) for _ in range(H)]
    for py in range(y0, y1):
        r = rows[py]
        line = img[py - y0]
        for px, d in enumerate(r):
            v = 30 if d < 0 else int(max(60, min(250, 250 - (240 - d) * 4)))
            line[px * 3:px * 3 + 3] = bytes((v, v, v if d >= 0 else 60))

    def put(x, y, c):
        x, y = int(round(x)), int(round(y)) - y0
        if 0 <= x < W and 0 <= y < H:
            img[y][x * 3:x * 3 + 3] = bytes(c)

    for m in MEMBERS:
        px0, px1, pyt, pyb = spx(m[1]), spx(m[2]), spy(m[4]), spy(m[3])
        for x in range(int(px0), int(px1) + 1):
            put(x, pyt, (255, 40, 40)); put(x, pyb, (255, 40, 40))
        for y in range(int(pyt), int(pyb) + 1):
            put(px0, y, (255, 40, 40)); put(px1, y, (255, 40, 40))
    for s in (-1, 1):  # abutment trapezoid
        for zz in range(0, 700, 3):
            put(spx(s * (3170 - 100 * zz / 700.0)), spy(zz), (255, 40, 40)); put(spx(s * 2360), spy(zz), (255, 40, 40))
    c = json.load(open(os.path.join(ROOT, "bridge_look_cands.json")))
    import math
    flagged = set(main())
    for i, ((px, py), size) in enumerate(zip(c["CandPos"], c["CandSize"])):
        col = (255, 220, 0) if i in flagged else (60, 230, 60)
        for k in range(72):
            a = k * math.pi / 36
            put(px + size / 2 * math.cos(a), py + size / 2 * math.sin(a), col)
        put(px, py, (60, 230, 60))
    raw = b"".join(b"\x00" + bytes(l) for l in img)
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)
    return path
