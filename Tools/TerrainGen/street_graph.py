"""Street-tile graph of the left map (host python): dead ends and what lies ahead of them (2026-09-24)."""
import json, math, os
import pave_seams as P

ST = ("Town_Street", "Fix_StreetGap", "RM_Street", "Town_Road", "Town_TunnelRoad", "Paved_")


def corners(c, g=0.0):
    return P.corners(c[0], c[1], c[2], c[3] + g, c[4] + g)


def sat(a, b):
    for poly in (a, b):
        for i in range(4):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % 4]
            nx, ny = y1 - y2, x2 - x1
            pa = [nx * x + ny * y for x, y in a]; pb = [nx * x + ny * y for x, y in b]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


def load(x_min=3500.0):
    d = P.load()
    S = [c for c in d["cover"] if c[0].startswith(ST) and c[2] > x_min]
    return S


def graph(S, grow=80.0):
    B = [corners(c[2:7], grow) for c in S]
    nb = {i: [] for i in range(len(S))}
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            if math.hypot(S[i][2] - S[j][2], S[i][3] - S[j][3]) < 3000 and sat(B[i], B[j]):
                nb[i].append(j); nb[j].append(i)
    return B, nb


if __name__ == "__main__":
    S = load()
    B, nb = graph(S)
    for i in nb:
        if len(nb[i]) > 1:
            continue
        c = S[i]
        dx = dy = 0.0
        if nb[i]:
            o = S[nb[i][0]]
            dx, dy = c[2] - o[2], c[3] - o[3]
            L = math.hypot(dx, dy) or 1.0
            dx, dy = dx / L, dy / L
        best = None
        if dx or dy:
            for t in range(1, 50):
                px, py = c[2] + dx * 300 * t, c[3] + dy * 300 * t
                pb = P.corners(px, py, 0, 60, 60)
                for k, b in enumerate(B):
                    if k != i and k not in nb[i] and math.hypot(S[k][2] - px, S[k][3] - py) < 2500 and sat(pb, b):
                        best = (300 * t, S[k][0]); break
                if best:
                    break
        print(c[0], [round(v) for v in c[2:5]], "deg", len(nb[i]), "dir", (round(dx, 2), round(dy, 2)), "ahead", best)
