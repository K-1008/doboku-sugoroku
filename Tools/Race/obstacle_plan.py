"""Bigger-obstacle proposals for the 4 race courses (2026-09-27, 作業3). Host only (numpy + PIL); nothing in UE changes.

    python Tools/Race/obstacle_plan.py          # prints the tables + writes Saved/race_course/obst_<plan>.png

Plans: now (current level), pre (before the phase-2 widening: half width 1200, offsets halved), A / B / C.
Straight courses (Asphalt, Snow): the rows stay at the same X. A keeps every passable gap of each row exactly as wide
(in UU) as before the widening; B = gaps x0.8, C = gaps x1.25. The obstacles fill the rest of the (now 4800 wide) road,
scaled sideways only; their order and share of the blocked width follow the pre-widening row.
S courses (Mud, Gravel): each gate becomes 3 big rocks (uniform scale, yaw = road yaw) from the inside wall towards the
outside, leaving one gap on the outside of the bend: A 800 (= the side gap of the old 2-obstacle rows), B 640, C 1000.
The CPU is simulated with the in-game steering formula (s_design.simulate) and rectangle-vs-rectangle collision.
"""
import json
import math
import os

import numpy as np

import s_design as S

OUT = S.OUT
HALF = 2400.0
VW, VL = 300.0, 700.0                     # vehicle collision box (width, length)
BASE = {"Crack": (226.2, 171.2), "Snow": (304.0, 274.0), "Rock": (172.0, 202.0)}   # collision size X x Y at scale 1
TYPE = {"Asphalt": "Crack", "Snow": "Snow", "Mud": "Rock", "Gravel": "Rock"}
C = {"Asphalt": 0.0, "Snow": 7000.0, "Mud": 14000.0, "Gravel": 26000.0}
CPU_LANES = (-300.0, 300.0, 900.0)        # CPU start offsets with 1 human (the human starts at -900)
SPEEDS = (900.0, 1100.0, 1600.0)          # slow surfaces / slow machines .. MaxSpeed


# ---------- geometry --------------------------------------------------------------------------------------
def rect(cx, cy, lx, ly, yaw):
    """corners of a rectangle (full sizes lx along its yaw, ly across)"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = []
    for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        dx, dy = a * lx / 2, b * ly / 2
        pts.append((cx + c * dx - s * dy, cy + s * dx + c * dy))
    return np.array(pts)


def overlap(p, q):
    """separating-axis test for two convex quads"""
    for poly in (p, q):
        for i in range(4):
            e = poly[(i + 1) % 4] - poly[i]
            n = np.array([-e[1], e[0]])
            a, b = p @ n, q @ n
            if a.max() < b.min() or b.max() < a.min():
                return False
    return True


def depth(p, q):
    """penetration depth of two convex quads (0 = apart): the smallest overlap over the separating axes"""
    best = 1e18
    for poly in (p, q):
        for i in range(4):
            e = poly[(i + 1) % 4] - poly[i]
            n = np.array([-e[1], e[0]]) / (np.hypot(*e) + 1e-9)
            a, b = p @ n, q @ n
            ov = min(a.max(), b.max()) - max(a.min(), b.min())
            if ov <= 0:
                return 0.0
            best = min(best, ov)
    return best


def lateral_extent(lx, ly, yaw):
    c, s = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    return lx * s + ly * c                    # full size across a straight road (road along X)


# ---------- layouts ---------------------------------------------------------------------------------------
def load_now():
    d = json.load(open(os.path.join(OUT, "obstacles_now.json")))
    out = {k: [] for k in C}
    for o in d:
        y = o["loc"][1]
        crs = "Gravel" if y > 22000 else "Mud" if y > 11000 else "Snow" if y > 3500 else "Asphalt"
        if "Snowman" in o["cls"]:
            continue                            # moving: kept as is in every plan
        typ = o["cls"].split("_")[2]
        bx, by = o["boxes"][0][1][0] * 2, o["boxes"][0][1][1] * 2
        out[crs].append(dict(x=o["loc"][0], y=y - C[crs], lx=bx, ly=by, yaw=o["yaw"], typ=typ))
    return out


def rows_of(obs):
    rows = {}
    for o in obs:
        rows.setdefault(round(o["x"] / 100) * 100, []).append(o)
    return dict(sorted(rows.items()))


def row_gaps(row, half):
    """free intervals across the road at this row (straight road), as (lo, hi) of lateral position"""
    blocks = sorted((o["y"] - lateral_extent(o["lx"], o["ly"], o["yaw"]) / 2, o["y"] + lateral_extent(o["lx"], o["ly"], o["yaw"]) / 2) for o in row)
    free, lo = [], -half
    for a, b in blocks:
        if a > lo:
            free.append((lo, a))
        lo = max(lo, b)
    if half > lo:
        free.append((lo, half))
    return free


def straight_plan(pre_obs, factor, cs=1.0, outer_only=False):
    """rows at the same X. Each pre-widening gap keeps its centre (x2, as the widening did) and gets width
    factor * (pre-widening width); everything else across the road is obstacle. Gaps narrower than the vehicle stay
    closed. Returns obstacles (yaw 0) with their sideways scale."""
    out = []
    for x, row in rows_of(pre_obs).items():
        typ = row[0]["typ"]
        base = BASE[typ]
        gaps = []
        for a, b in row_gaps(row, 1200.0):
            w = (b - a) * factor
            if b - a < VW:                     # closed before -> stays closed
                continue
            c = (a + b) / 2 * cs  # gap centre: as before the widening (cs 1) or doubled like the widening (cs 2)
            lo, hi = max(-HALF, c - w / 2), min(HALF, c + w / 2)
            if outer_only:                     # plan C: only the wall-side gaps grow, outward; inner edges stay
                lo, hi = a * cs, b * cs
                if a <= -1199.0:
                    lo = b * cs - (b - a) * factor
                elif b >= 1199.0:
                    hi = a * cs + (b - a) * factor
            gaps.append((lo, hi))
        lo = -HALF
        for a, b in sorted(gaps) + [(HALF, HALF)]:
            if a - lo > 150:                   # thinner slivers are left out (the neighbouring gap just gets wider)
                w = a - lo
                sy = w / base[1]
                sx = 1.0                       # stretch sideways only (a longer block grazes the CPUs while they steer)
                out.append(dict(x=x, y=(a + lo) / 2, lx=base[0] * sx, ly=w, yaw=0.0, typ=typ, sx=round(sx, 2), sy=round(sy, 2)))
            lo = max(lo, b)
    return out


def pre_layout(now, crs, mud_before):
    if crs in ("Asphalt", "Snow"):
        return [dict(o, y=o["y"] / 2) for o in now[crs]]
    # mud / gravel before the S: same rows as asphalt with rocks (mud_before_s.json), offsets halved
    out = []
    for e in mud_before:
        if e["label"].startswith("Obstacle_Mud_"):
            out.append(dict(x=e["loc"][0], y=(e["loc"][1] - 14000.0) / 2, lx=172.0, ly=202.0, yaw=e.get("rot", 0.0), typ="Rock"))
    return out


def gate_plan(gap, n=3, wall_gap=150.0, between=150.0):
    """S courses: gate A (x 4000, gap on the -Y side) and gate B (x 8500, gap on the +Y side) of n big rocks"""
    out = []
    span = 2 * HALF - gap - wall_gap - (n - 1) * between
    size = span / n
    s = size / BASE["Rock"][1]
    for gx, side in ((4000.0, -1), (8500.0, +1)):
        yaw = float(S.road_yaw_deg(np.array([gx]))[0])
        # lateral positions from the inside wall towards the gap
        d = (HALF - wall_gap - size / 2) * (-side)
        for i in range(n):
            p = S.offset_curve(d, np.array([gx]))[0]
            out.append(dict(x=float(p[0]), y=float(p[1]), lx=BASE["Rock"][0] * s, ly=size, yaw=yaw, typ="Rock", d=round(d), sx=round(s, 2), sy=round(s, 2)))
            d += side * (size + between)
    return out, s


# ---------- hints + simulation ---------------------------------------------------------------------------
def straight_hints(obs, lead=1100.0):
    """lane boxes (half width 300, tiling the road) `lead` before each row. A lane that does not fit a gap points to
    the gap centre that is nearest AND still leaves a gap of the next row within 1.5 x the distance to it."""
    hints = []
    rows = list(rows_of(obs).items())
    for k, (x, row) in enumerate(rows):
        free = [(a + VW / 2 + 60, b - VW / 2 - 60) for a, b in row_gaps(row, HALF) if b - a >= VW + 120]
        nxt = None
        if k + 1 < len(rows):
            nx, nrow = rows[k + 1]
            nxt = (nx - x, [(a + VW / 2 + 60, b - VW / 2 - 60) for a, b in row_gaps(nrow, HALF) if b - a >= VW + 120])
        def ok_next(c):
            if not nxt:
                return True
            dx, nf = nxt
            return any(min(abs(c - a), abs(c - b)) <= 1.5 * dx or a <= c <= b for a, b in nf)
        cands = [(a + b) / 2 for a, b in free if ok_next((a + b) / 2)] or [(a + b) / 2 for a, b in free]
        prev_x = rows[k - 1][0] if k else -1600.0
        x_lo, x_hi = max(prev_x + 500.0, x - 2600.0), x - 450.0     # starts once the previous row is cleared
        hx, hl = (x_lo + x_hi) / 2, max(100.0, (x_hi - x_lo) / 2 - 350.0)
        for lane in np.arange(-2100.0, 2101.0, 600.0):
            fits = any(a <= lane - 300 and lane + 300 <= b for a, b in free) and ok_next(lane)
            if fits or not cands:
                continue
            hints.append((hx, lane, min(cands, key=lambda c: abs(c - lane)), hl))
    return hints


def original_hints(crs, lay):
    """the level's hints for this course at the pre-widening lanes (lateral x0.5, box half width 100), each target
    moved to the nearest gap centre of the first row after the hint"""
    H = json.load(open(os.path.join(OUT, "hints_now.json")))
    rows = rows_of(lay)
    out = []
    for h in H:
        if abs(h["loc"][1] - C[crs]) >= 2500:
            continue
        hy, t = (h["loc"][1] - C[crs]) * 0.5, h["off"] * 0.5
        rx = min((x for x in rows if x > h["loc"][0]), default=None)
        if rx is not None:
            free = [(a + b) / 2 for a, b in row_gaps(rows[rx], HALF) if b - a >= VW + 120]
            if free:
                t = min(free, key=lambda c: abs(c - t))
        out.append((h["loc"][0], hy, t, 900.0))
    return out


def simulate_straight(start, obs, hints, v, dt=1 / 60, lane_half=100.0):
    x, y, yaw, tgt = 200.0, start, 0.0, start
    polys = [rect(o["x"], o["y"], o["lx"], o["ly"], o["yaw"]) for o in obs]
    hits, clr = 0.0, 1e9
    inside = set()
    while x < 11800:
        now_in = set()
        for i, (hx, hy, t, hl) in enumerate(hints):   # box half extents hl x 300; vehicle 350 x 150
            if abs(x - hx) <= hl + 350 and abs(y - hy) <= lane_half + 150:
                now_in.add(i)
                if i not in inside:                # OnComponentBeginOverlap
                    tgt = t
        inside = now_in
        steer = max(-1.0, min(1.0, (tgt - y) * S.GAIN - yaw * S.DAMP))
        yaw += steer * S.TURN * dt
        x += v * math.cos(math.radians(yaw)) * dt
        y += v * math.sin(math.radians(yaw)) * dt
        car = rect(x, y, VL, VW, yaw)
        for p in polys:
            if abs(p[:, 0].mean() - x) < 2000:
                hits = max(hits, depth(car, p))
        clr = min(clr, HALF - abs(y) - VW / 2)
    return round(hits), round(clr), round(11600 / v, 1)


def simulate_s(start, obs, offsets, v):
    X, Y, W = S.simulate(start, offsets, v=v)
    polys = [rect(o["x"], o["y"], o["lx"], o["ly"], o["yaw"]) for o in obs]
    hits = 0.0
    for x, y, w in zip(X[::2], Y[::2], W[::2]):
        car = rect(x, y, VL, VW, w)
        for p in polys:
            if abs(p[:, 0].mean() - x) < 2500:
                hits = max(hits, depth(car, p))
    m = S.slope(X)
    d = (Y - S.centre(X)) / np.sqrt(1 + m * m)
    L = float(np.sum(np.hypot(np.diff(X), np.diff(Y))))
    return round(hits), round(float(np.min(HALF - np.abs(d))) - VW / 2), round(L / v, 1), (X, Y)


# ---------- drawing -----------------------------------------------------------------------------------------
def draw(plan, layouts, paths, label):
    from PIL import Image, ImageDraw
    sx = 0.045
    x_lo, x_hi = -1800, 13700
    panel_h = {"Asphalt": 5400, "Snow": 5400, "Mud": 10400, "Gravel": 10400}
    W = int((x_hi - x_lo) * sx)
    H = int(sum(panel_h.values()) * sx) + 30 * 4 + 40
    img = Image.new("RGB", (W, H), (250, 250, 247))
    dr = ImageDraw.Draw(img)
    top = 0
    for crs in ("Asphalt", "Snow", "Mud", "Gravel"):
        ph = panel_h[crs]
        y_lo = -2700 if crs in ("Asphalt", "Snow") else -2700
        dr.text((6, top + 4), crs, fill=(0, 0, 0))
        top += 18

        def P(x, y, top=top, y_lo=y_lo, ph=ph):
            return ((x - x_lo) * sx, top + (ph - (y - y_lo)) * sx)
        if crs in ("Asphalt", "Snow"):
            dr.polygon([P(-1600, -HALF), P(13500, -HALF), P(13500, HALF), P(-1600, HALF)], fill=(210, 210, 204) if crs == "Asphalt" else (232, 238, 245))
            dr.line([P(-1600, HALF), P(13500, HALF)], fill=(60, 60, 60), width=2)
            dr.line([P(-1600, -HALF), P(13500, -HALF)], fill=(60, 60, 60), width=2)
        else:
            road = [P(*p) for p in S.offset_curve(HALF)] + [P(*p) for p in S.offset_curve(-HALF)[::-1]]
            dr.polygon(road, fill=(214, 200, 176) if crs == "Mud" else (206, 206, 200))
            dr.line([P(*p) for p in S.offset_curve(HALF)], fill=(60, 60, 60), width=2)
            dr.line([P(*p) for p in S.offset_curve(-HALF)], fill=(60, 60, 60), width=2)
        gx = 11800
        gy = 5000 if crs in ("Mud", "Gravel") else 0
        dr.line([P(gx, gy - HALF), P(gx, gy + HALF)], fill=(20, 20, 20), width=3)
        for (X, Y) in paths.get(crs, []):
            dr.line([P(a, b) for a, b in zip(X[::4], Y[::4])], fill=(200, 60, 160), width=1)
        for o in layouts[crs]:
            q = rect(o["x"], o["y"], o["lx"], o["ly"], o["yaw"])
            col = {"Crack": (70, 70, 70), "Snow": (120, 160, 210), "Rock": (100, 75, 50)}[o["typ"]]
            dr.polygon([P(*p) for p in q], fill=col)
        top += int(ph * sx) + 12
    dr.text((6, H - 20), "%s  (pink = simulated CPU paths from lanes -300/+300/+900 at 900/1100/1600)" % label, fill=(0, 0, 0))
    p = os.path.join(OUT, "obst_%s.png" % plan)
    img.save(p)
    return p


# ---------- main ------------------------------------------------------------------------------------------
def summarise_row_gaps(obs, half):
    rows = []
    for x, row in rows_of(obs).items():
        g = [round(b - a) for a, b in row_gaps(row, half)]
        passable = [w for w in g if w >= VW]
        rows.append((x, g, max(passable) if passable else 0))
    return rows


def main():
    now = load_now()
    mud_before = json.load(open(os.path.join(OUT, "mud_before_s.json"), encoding="utf-8"))
    pre = {k: pre_layout(now, k, mud_before) for k in C}
    report = {}
    # baseline tables
    for name, lay, half in (("pre", pre, 1200.0), ("now", now, HALF)):
        for crs in ("Asphalt", "Snow"):
            report.setdefault(name, {})[crs] = summarise_row_gaps(lay[crs], half)
    plans = {}
    for name, f, gap in (("A", 1.0, 1400.0), ("B", 0.9, 1200.0), ("C", 1.25, 1800.0)):
        lay, paths, res = {}, {}, {}
        for crs in ("Asphalt", "Snow"):
            src = [dict(o, typ=TYPE[crs]) for o in pre["Asphalt"]]   # snow uses the asphalt row geometry (same rows)
            lay[crs] = straight_plan(src, f, 1.0, outer_only=(name == "C"))
            # C: the wider wall-side gaps still contain plan A's gap centres, so the hints keep A's targets
            hints = original_hints(crs, straight_plan(src, 1.0, 1.0) if name == "C" else lay[crs])
            r = []
            for s0 in CPU_LANES:
                for v in SPEEDS:
                    h, clr, t = simulate_straight(s0 * 0.5, lay[crs], hints, v)
                    r.append((s0, v, h, clr, t))
            res[crs] = dict(rows=summarise_row_gaps(lay[crs], HALF), sim=r, hints=hints,
                            scales=sorted({(o["typ"], o["sx"], o["sy"]) for o in lay[crs]}))
        for crs in ("Mud", "Gravel"):
            gate, s = gate_plan(gap)
            lay[crs] = gate
            g = -HALF + gap / 2                        # CPU target: centre of the outside gap
            best = None
            for f2 in (5300.0, 5600.0, 5900.0, 6200.0):
                for mid in (0.0, 800.0, -g):
                    for f3 in (6400.0, 6800.0, 7200.0):
                        if f3 <= f2:
                            continue
                        offsets = [(800.0, g), (f2, mid), (f3, -g)]
                        r = [simulate_s(s0, gate, offsets, v)[:3] for s0 in CPU_LANES for v in SPEEDS]
                        score = (max(x[0] for x in r), -min(x[1] for x in r))
                        if best is None or score < best[0]:
                            best = (score, offsets)
            offsets = best[1]
            r, ps = [], []
            for s0 in CPU_LANES:
                for v in SPEEDS:
                    h, clr, t, path = simulate_s(s0, gate, offsets, v)
                    r.append((s0, v, h, clr, t))
                    ps.append(path)
            paths[crs] = ps
            res[crs] = dict(gap=gap, rock_scale=round(s, 2), rocks=[(round(o["x"]), round(o["y"]), o["d"]) for o in gate], offsets=offsets, sim=r)
        plans[name] = (lay, res)
        print(draw(name, lay, paths, "plan %s" % name))
    draw("now", now, {}, "current level")
    json.dump({"baseline": report, "plans": {k: v[1] for k, v in plans.items()}}, open(os.path.join(OUT, "obst_plans.json"), "w"), indent=1, default=str)
    # printable summary
    for name in ("pre", "now"):
        print("==", name)
        for crs, rows in report[name].items():
            print("  ", crs, [(x, g, w, round(w / VW, 2)) for x, g, w in rows])
    for name, (lay, res) in plans.items():
        print("== plan", name)
        for crs in ("Asphalt", "Snow"):
            rr = res[crs]
            fails = [s for s in rr["sim"] if s[2] > 40]
            print("  ", crs, "scales", rr["scales"], "max depth", max(s[2] for s in rr["sim"]))
            print("     rows", [(x, g, w, round(w / VW, 2)) for x, g, w in rr["rows"]])
            print("     hints", len(rr["hints"]), "sim hits", len(fails), "of", len(rr["sim"]), "min wall clr", min(s[3] for s in rr["sim"]), "time@900", max(s[4] for s in rr["sim"]))
        for crs in ("Mud", "Gravel"):
            rr = res[crs]
            fails = [s for s in rr["sim"] if s[2] > 40]
            print("  ", crs, "hints", rr["offsets"], "max depth", max(s[2] for s in rr["sim"]))
            print("  ", crs, "gap", rr["gap"], "ratio", round(rr["gap"] / VW, 2), "rock scale", rr["rock_scale"], "rocks", rr["rocks"])
            print("     sim hits", len(fails), "of", len(rr["sim"]), "min wall clr", min(s[3] for s in rr["sim"]), "time", [s[4] for s in rr["sim"] if s[1] == 900.0][:1])


if __name__ == "__main__":
    main()
