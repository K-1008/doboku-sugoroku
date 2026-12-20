"""Sewer-pipe minigame: dirt layout analysis + drawings (2026-09-27, 作業6). Host only; nothing in UE changes.

    python Tools/Race/pipe_plan.py            # tables + Saved/race_course/pipe_top.png, pipe_section.png

Input: Saved/race_course/pipe_dirt.json (dumped from Lvl_PipeCleaner). Geometry measured from the level:
main pipe along X (0..12600), inner radius 1250, centre z 350 (ceiling 1600, floor chord +-1200 at z 0);
branch pipes at X 3150 (+Y), 6300 (-Y), 9450 (+Y), inner radius 1000, centre z 600 (ceiling 1600, floor chord +-800);
manhole chambers at the three branch X (floor 1800 x 3200, ceiling 1650).
Robot: FloatingPawnMovement MaxSpeed 600, accel 4000; box 300 x 180; start P1 (1200,-600) P3 (1200,600) P2 (11400,-600)
P4 (11400,600). Travel = path through the junction (branch X, 0) when either end is in a branch, straight otherwise.
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")
SPEED = 600.0
BR = {3150.0: 1, 6300.0: -1, 9450.0: 1}          # branch X -> side (+Y / -Y)
PTS = {"Sediment": (1, 1.0), "Grease": (2, 1.5), "Debris": (2, 1.5), "Root": (6, 3.0)}
REACH = 150.0                                      # overlap distance the robot needs to be at (no travel inside it)


def node(p):
    """which pipe a point is in: ('main', x) or ('branch', bx)"""
    x, y = p
    for bx, side in BR.items():
        if abs(x - bx) < 900 and y * side > 1300:
            return ("branch", bx)
    return ("main", None)


def dist(a, b):
    na, nb = node(a), node(b)
    if na[0] == "main" and nb[0] == "main":
        return math.hypot(a[0] - b[0], a[1] - b[1])
    if na == nb:
        return math.hypot(a[0] - b[0], a[1] - b[1])
    d = 0.0
    p = a
    if na[0] == "branch":
        j = (na[1], 0.0); d += math.hypot(p[0] - j[0], p[1] - j[1]); p = j
    if nb[0] == "branch":
        j = (nb[1], 0.0); d += math.hypot(p[0] - j[0], p[1] - j[1]); p = j
    return d + math.hypot(p[0] - b[0], p[1] - b[1])


def load():
    d = json.load(open(os.path.join(OUT, "pipe_dirt.json")))
    dirt, robots = [], {}
    for t, x, y, z in d["dirt"]:
        if t.startswith("ROBOT"):
            robots[int(t[5:])] = (float(x), float(y))
        else:
            dirt.append(dict(t=t, p=(float(x), float(y)), z=z, v=PTS[t][0], c=PTS[t][1]))
    return dirt, robots


def simulate(dirt, starts, T=60.0, rule="value_rate"):
    """each robot greedily picks the free dirt with the best value / (travel + clean) (CPU in game: nearest). One claim
    per dirt. Returns points per robot and dirt left."""
    free = list(range(len(dirt)))
    st = {i: dict(p=starts[i], t=0.0, pts=0, n=0) for i in starts}
    while True:
        # the robot that is free earliest acts next
        i = min(st, key=lambda k: st[k]["t"])
        s = st[i]
        if s["t"] >= T or not free:
            break
        best, bs = None, None
        for k in free:
            dd = max(0.0, dist(s["p"], dirt[k]["p"]) - REACH)
            tt = dd / SPEED + dirt[k]["c"]
            if s["t"] + tt > T:
                continue
            sc = dirt[k]["v"] / tt if rule == "value_rate" else -dd
            if bs is None or sc > bs:
                best, bs = k, sc
        if best is None:
            s["t"] = T
            continue
        dd = max(0.0, dist(s["p"], dirt[best]["p"]) - REACH)
        s["t"] += dd / SPEED + dirt[best]["c"]
        s["p"] = dirt[best]["p"]
        s["pts"] += dirt[best]["v"]; s["n"] += 1
        free.remove(best)
    return {i: (s["pts"], s["n"]) for i, s in st.items()}, len(free), sum(dirt[k]["v"] for k in free)


def share(dirt, starts):
    """value of the dirt that is closest (by travel) to each start"""
    out = {i: [0, 0] for i in starts}
    for d in dirt:
        i = min(starts, key=lambda k: dist(starts[k], d["p"]))
        out[i][0] += d["v"]; out[i][1] += 1
    return out


def draw(dirt, starts):
    from PIL import Image, ImageDraw
    s = 0.07
    W, H = int(13200 * s), int(6000 * s)
    img = Image.new("RGB", (W, H + 30), (250, 250, 247)); dr = ImageDraw.Draw(img)
    P = lambda x, y: ((x + 300) * s, H / 2 - y * s)
    dr.rectangle([P(0, 1250), P(12600, -1250)], fill=(215, 215, 208), outline=(90, 90, 90))
    dr.rectangle([P(0, 1200), P(12600, -1200)], outline=(150, 120, 90))
    for bx, side in BR.items():
        y0, y1 = (1250, 1250 + 3000) if side > 0 else (-1250, -1250 - 3000)
        dr.rectangle([P(bx - 1000, max(y0, y1)), P(bx + 1000, min(y0, y1))], fill=(215, 215, 208), outline=(90, 90, 90))
        dr.rectangle([P(bx - 900, 1600), P(bx + 900, -1600)], outline=(60, 110, 200))
    col = {"Sediment": (160, 120, 60), "Grease": (40, 40, 40), "Debris": (120, 120, 200), "Root": (40, 150, 40)}
    for d in dirt:
        x, y = P(*d["p"]); r = 3 + d["v"]
        dr.ellipse([x - r, y - r, x + r, y + r], fill=col[d["t"]])
    pc = {0: (220, 40, 40), 1: (40, 90, 220), 2: (230, 190, 0), 3: (40, 170, 60)}
    for i, p in starts.items():
        x, y = P(*p); dr.rectangle([x - 6, y - 6, x + 6, y + 6], outline=pc[i], width=3); dr.text((x + 8, y - 6), "%dP" % (i + 1), fill=pc[i])
    dr.text((6, H + 8), "top view: brown=sediment(1) black=grease(2) blue=debris(2) green=root(6); squares = start; blue boxes = manholes", fill=(0, 0, 0))
    img.save(os.path.join(OUT, "pipe_top.png"))


def draw_section():
    from PIL import Image, ImageDraw
    s = 0.12
    W, H = int(6600 * s), int(2600 * s)
    img = Image.new("RGB", (W, H + 30), (250, 250, 247)); dr = ImageDraw.Draw(img)

    def pipe(ox, R, zc, col, lab, zc2=None, R2=None):
        P = lambda y, z: (ox + y * s, H - (z + 200) * s)
        pts = [P(R * math.cos(math.radians(a)), zc + R * math.sin(math.radians(a))) for a in range(0, 361, 5)]
        dr.line(pts, fill=col, width=3)
        c = math.sqrt(max(0, R * R - zc * zc))
        dr.line([P(-c, 0), P(c, 0)], fill=(120, 90, 60), width=4)
        if R2:
            pts2 = [P(R2 * math.cos(math.radians(a)), zc2 + R2 * math.sin(math.radians(a))) for a in range(0, 181, 5)]
            dr.line(pts2, fill=(200, 60, 60), width=2)
        # robot + camera (arm 700, pitch -28 from pivot z 70+350)
        dr.rectangle([P(-90, 140), P(90, 0)], outline=(0, 0, 0))
        dr.text(P(-R, zc + R + 180), lab, fill=(0, 0, 0))
    pipe(1600 * s, 1250, 350, (60, 60, 60), "main: R1250 centre 350 (ceiling 1600) / red = semicircle R1200 centre 0", 0, 1200)
    pipe(4600 * s, 1000, 600, (60, 60, 60), "branch: R1000 centre 600 (ceiling 1600) / red = R800 centre 0", 0, 800)
    img.save(os.path.join(OUT, "pipe_section.png"))


def main():
    dirt, robots = load()
    print("dirt", len(dirt), "total points", sum(d["v"] for d in dirt), "total clean time", sum(d["c"] for d in dirt))
    from collections import Counter
    print("types", Counter(d["t"] for d in dirt), "z", Counter(d["z"] for d in dirt))
    print("in branches", Counter(node(d["p"]) for d in dirt))
    print("share by nearest start", share(dirt, robots))
    for i in robots:
        print("alone P%d:" % (i + 1), simulate(dirt, {i: robots[i]})[0])
    for rule in ("value_rate", "nearest"):
        r, left_n, left_v = simulate(dirt, robots, rule=rule)
        print("4 robots (%s):" % rule, {k + 1: v for k, v in r.items()}, "left", left_n, "dirt /", left_v, "points")
    draw(dirt, robots); draw_section()


if __name__ == "__main__":
    main()
