"""Open the kerb where a street meets the side of a road (2026-09-25). Host python. -> junction_mouths.json

SM_road_009 carries its own kerb + footway strip on both sides (mesh local x: lanes |x| < 370 at z -10, kerb
at 380 at +10, footway 400..750 at 0). A street that T-joins the side of such a road therefore looks walled off
by the kerb. For every street end that runs into a road side (street tile with a street neighbour behind it, the
road ahead, meeting the road at more than ~50 degrees) a flat asphalt patch covers the road's kerb + footway strip
across the mouth, 1 above the kerb. SM_road_009 -> road side T-joins (the tunnel link) are handled the same way,
but only across the joining road's lanes, so its own footways meet the other road's footways.

    python junction_mouths.py
"""
import json
import math
import os

import road_ends as R

HERE = os.path.dirname(os.path.abspath(__file__))
LANE, OUTER = 370.0, 750.0         # SM_road_009 local x: lane edge, outer edge
PROBE = 200.0
OUT_PAD = 40.0


def frame(p):
    r = math.radians(p[4])
    return (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))


def to_local(p, x, y):
    ax, ay = frame(p)
    dx, dy = x - p[2], y - p[3]
    return dx * ax[0] + dy * ax[1], dx * ay[0] + dy * ay[1]


def to_world(p, u, v):
    ax, ay = frame(p)
    return p[2] + ax[0] * u + ay[0] * v, p[3] + ax[1] * u + ay[1] * v


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def main():
    P = [p for p in json.load(open(os.path.join(HERE, "road_ends_dump.json"))) if not p[8]]
    roads = [p for p in P if p[1] == "road"]
    streets = [p for p in P if p[1] in ("street", "road")]
    out = []
    for s in streets:
        ax, ay = frame(s)
        if s[1] == "street":
            sides = [(ax, s[5], s[6]), ((-ax[0], -ax[1]), s[5], s[6]), (ay, s[6], s[5]), ((-ay[0], -ay[1]), s[6], s[5])]
        else:                           # a road piece's ends only (length along local Y)
            sides = [(ay, s[6], s[5]), ((-ay[0], -ay[1]), s[6], s[5])]
        for n, (d, h, across) in enumerate(sides):
            px, py = s[2] + d[0] * (h + PROBE), s[3] + d[1] * (h + PROBE)
            ahead = [r for r in roads if r is not s and R.inside(r, px, py, 0)]
            if not ahead:
                continue
            r = ahead[0]
            # the street must continue behind (else it is a lone tile or runs alongside)
            bx, by = s[2] - d[0] * (h + PROBE), s[3] - d[1] * (h + PROBE)
            if not any(q is not s and q[1] in ("street", "road") and R.inside(q, bx, by, 0) for q in P):
                continue
            rax, _ = frame(r)
            if abs(d[0] * rax[0] + d[1] * rax[1]) < 0.6:          # meets the road at < ~53 deg: alongside
                continue
            sc = r[5] / OUTER                                     # the road's width scale
            side = 1.0 if to_local(r, s[2], s[3])[0] > 0 else -1.0
            half = s[5] if s[1] == "street" else LANE * (s[5] / OUTER)
            # the street's mouth corners, and their spread along the road
            px_, py_ = -d[1], d[0]
            m0 = (s[2] + d[0] * h + px_ * half, s[3] + d[1] * h + py_ * half)
            m1 = (s[2] + d[0] * h - px_ * half, s[3] + d[1] * h - py_ * half)
            vs = [to_local(r, *m)[1] for m in (m0, m1)]
            v0, v1 = min(vs), max(vs)
            u_in, u_out = side * LANE * sc, side * (OUTER * sc + OUT_PAD)
            poly = [to_world(r, u, v) for u in (u_in, u_out) for v in (v0, v1)] + [m0, m1]
            out.append({"name": "%s_%d" % (s[0], n), "street": s[0], "road": r[0],
                        "poly": [[round(x, 1), round(y, 1)] for x, y in hull(poly)], "z": round(r[7] + 1.0, 1)})
    json.dump(out, open(os.path.join(HERE, "junction_mouths.json"), "w"), indent=0)
    for o in out:
        print(o["name"], "->", o["road"], "z", o["z"], "pts", len(o["poly"]))
    print(len(out), "mouths")


if __name__ == "__main__":
    main()
