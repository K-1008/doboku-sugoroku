"""S-course design check (2026-09-26, RaceCourse phase 3A). Pure host Python (numpy + PIL). Nothing in UE is touched.

    python Tools/Race/s_design.py stats          # curvature / slope of the centre line
    python Tools/Race/s_design.py lines          # straight shortcuts through the empty S (no obstacles)
    python Tools/Race/s_design.py check          # shortcuts left with the proposed obstacles + passage width of the S
    python Tools/Race/s_design.py draw           # Saved/race_course/s_design_<course>.png top views

All in course-local coordinates: X as in the level, y = world Y - C (C = 14000 mud, 26000 gravel).
"""
import math
import os
import sys

import numpy as np

X0, X1 = 2000.0, 10500.0          # S section
SHIFT = 5000.0
HALF = 2400.0                     # inner wall faces from the centre line
XS, XE = -1600.0, 13500.0         # course ends (start wall / end wall inner faces)
VEH_HALF_W = 150.0                # BP_VehicleBase.CollisionBox half extent Y
VEH_HALF_L = 350.0
ROCK = (172.0, 202.0)             # BP_RaceObstacle_Rock collision size X x Y (yaw 0)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "race_course")


def centre(x):
    x = np.asarray(x, float)
    t = np.clip((x - X0) / (X1 - X0), 0, 1)
    return SHIFT / 2 * (1 - np.cos(math.pi * t))


def slope(x):
    x = np.asarray(x, float)
    inside = (x > X0) & (x < X1)
    return np.where(inside, SHIFT / 2 * math.pi / (X1 - X0) * np.sin(math.pi * (x - X0) / (X1 - X0)), 0.0)


def curv(x):
    x = np.asarray(x, float)
    inside = (x >= X0) & (x <= X1)
    k = math.pi / (X1 - X0)
    y2 = np.where(inside, SHIFT / 2 * k * k * np.cos(k * (x - X0)), 0.0)
    return y2 / (1 + slope(x) ** 2) ** 1.5


def road_yaw_deg(x):
    return np.degrees(np.arctan(slope(x)))


def offset_curve(d, xs=None):
    """points at perpendicular distance d (+ = +Y side) from the centre line"""
    xs = np.linspace(XS, XE, 3021) if xs is None else xs
    ys = centre(xs)
    m = slope(xs)
    n = np.stack([-m, np.ones_like(m)], 1) / np.sqrt(1 + m * m)[:, None]
    return np.stack([xs, ys], 1) + d * n


# ---- proposed obstacles (course-local, yaw 0, rocks) ----------------------------------------------
# (x, lateral offset d from the centre line, measured perpendicular) -> world (x', y') computed below
GATE_A = (4000.0, -300.0)          # x, rocks from d=-300 up to the +Y wall (inside of bend 1); gap on the -Y (outside) side
GATE_B = (8500.0, +300.0)          # x, rocks from the -Y wall up to d=+300 (inside of bend 2); gap on the +Y (outside) side
ROW_STEP = 400.0                   # centre spacing of the rocks in a row (inflated rocks overlap: 2*(101+150) = 502 > 450)
WALL_ROCK = 2150.0                 # last rock next to the wall (wall gap 2400-2150-101 = 149 < vehicle width 300)


def _row(x, d_from, d_to):
    ds = list(np.arange(d_from, d_to + 1e-6, ROW_STEP))
    if ds[-1] < d_to - 100:
        ds.append(d_to)
    return [(x, float(d)) for d in ds]


PROPOSAL = _row(GATE_A[0], GATE_A[1], WALL_ROCK) + _row(GATE_B[0], -WALL_ROCK, GATE_B[1])
# CPU lateral target (offset from the centre line) switched by the hints: (hint x, offset)
CPU_OFFSETS = [(800.0, -1400.0), (5400.0, 0.0), (6400.0, +1400.0)]   # (vehicle-centre x where the hint fires, lateral offset)


def obstacles(prop=PROPOSAL):
    out = []
    for x, d in prop:
        p = offset_curve(d, np.array([float(x)]))[0]
        out.append((p[0], p[1]))
    return out


def seg_hits_box(p0, p1, cx, cy, hx, hy):
    """does segment p0-p1 (arrays of shape (N,2)) intersect the axis aligned box centre c, half (hx, hy)? (slab test)"""
    d = p1 - p0
    tmin = np.zeros(len(p0))
    tmax = np.ones(len(p0))
    for k, (c, h) in enumerate(((cx, hx), (cy, hy))):
        lo, hi = c - h, c + h
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (lo - p0[:, k]) / d[:, k]
            t2 = (hi - p0[:, k]) / d[:, k]
        par = np.abs(d[:, k]) < 1e-9
        inside = (p0[:, k] >= lo) & (p0[:, k] <= hi)
        a = np.where(par, np.where(inside, -np.inf, np.inf), np.minimum(t1, t2))
        b = np.where(par, np.where(inside, np.inf, -np.inf), np.maximum(t1, t2))
        tmin = np.maximum(tmin, a)
        tmax = np.minimum(tmax, b)
    return tmin <= tmax


def feasible_lines(obs, clear=VEH_HALF_W, step=20.0):
    """all straight segments from x=X0 to x=X1 (the whole S) whose distance to both walls >= clear and that
    miss every obstacle inflated by clear. Returns array of (y0, y1)."""
    y0s = np.arange(-HALF + clear, HALF - clear + 1e-6, step)
    y1s = np.arange(SHIFT - HALF + clear, SHIFT + HALF - clear + 1e-6, step)
    Y0, Y1 = np.meshgrid(y0s, y1s, indexing="ij")
    Y0, Y1 = Y0.ravel(), Y1.ravel()
    ok = np.ones(len(Y0), bool)
    # walls: sample the offset curves and check the signed distance of each wall point to the line is not crossed.
    # a segment stays inside iff every sample of the +wall lies above the line and every -wall sample below
    # (walls are graphs over x in the S, the segment spans x in [X0, X1]); use distance measured perpendicular to the segment.
    dx = X1 - X0
    L = np.sqrt(dx * dx + (Y1 - Y0) ** 2)
    for d, sign in ((HALF, +1), (-HALF, -1)):
        w = offset_curve(d, np.linspace(X0 - 600, X1 + 600, 900))
        w = w[(w[:, 0] >= X0) & (w[:, 0] <= X1)]
        for wx, wy in w:
            ly = Y0 + (Y1 - Y0) * (wx - X0) / dx
            dist = (wy - ly) * dx / L                         # perpendicular distance, + = wall above line
            ok &= (sign * dist) >= clear
    p0 = np.stack([np.full(len(Y0), X0), Y0], 1)
    p1 = np.stack([np.full(len(Y0), X1), Y1], 1)
    for ox, oy in obs:
        ok &= ~seg_hits_box(p0, p1, ox, oy, ROCK[0] / 2 + clear, ROCK[1] / 2 + clear)
    return np.stack([Y0[ok], Y1[ok]], 1)


def gaps_at(x, obs, clear=VEH_HALF_W):
    """free intervals of lateral offset d on the cross-section at x (perpendicular to the road), minus clearance"""
    blocks = []
    for ox, oy in obs:
        if abs(ox - x) <= ROCK[0] / 2 + clear:
            p = offset_curve(0.0, np.array([float(x)]))[0]
            m = float(slope(np.array([x]))[0])
            n = np.array([-m, 1.0]) / math.sqrt(1 + m * m)
            d = (oy - p[1]) * n[1] + (ox - p[0]) * n[0]
            r = ROCK[1] / 2 * abs(n[1]) + ROCK[0] / 2 * abs(n[0]) + clear
            blocks.append((d - r, d + r))
    free, lo = [], -HALF + clear
    for a, b in sorted(blocks):
        if a > lo:
            free.append((lo, a))
        lo = max(lo, b)
    if HALF - clear > lo:
        free.append((lo, HALF - clear))
    return free


def cmd_stats():
    xs = np.linspace(X0, X1, 8501)
    k = curv(xs)
    i = np.argmax(np.abs(k))
    print("min radius of the centre line %.0f at x %.0f" % (1 / abs(k[i]), xs[i]))
    print("max road yaw %.2f deg at x %.0f" % (road_yaw_deg(xs).max(), xs[np.argmax(road_yaw_deg(xs))]))
    for d in (-2400, -1800, -1200, 1200, 1800, 2400):
        r = 1 / np.abs(k[i]) - d * np.sign(k[i])
        print("  path at offset %+5d (toward +Y) radius at x %.0f: %.0f" % (d, xs[i], r))
    v = 1600.0
    w = math.radians(70)
    print("vehicle min turn radius v/w = %.0f, x2 = %.0f" % (v / w, 2 * v / w))
    L = np.sum(np.hypot(np.diff(xs), np.diff(centre(xs))))
    print("S centre length %.0f (straight %.0f), total course centre length %.0f (was %.0f)" % (L, X1 - X0, L + (X0 - XS) + (XE - X1), XE - XS))
    # where the road curvature changes sign and how far the inner wall is from being a cusp
    print("inner wall radius at the tightest point: %.0f" % (1 / abs(k[i]) - HALF))
    # monotonic x of the walls
    for d in (-HALF, HALF):
        w = offset_curve(d)
        print("wall %+d: x monotonic %s, min dx %.2f" % (d, bool(np.all(np.diff(w[:, 0]) > 0)), np.diff(w[:, 0]).min()))


def cmd_lines():
    L = feasible_lines([])
    print("straight shortcuts through the empty S: %d of the sampled lines" % len(L))
    if len(L):
        for x in (2500, 3000, 3500, 4000, 4500, 5000, 6250, 7500, 8000, 8500, 9000, 9500, 10000):
            y = L[:, 0] + (L[:, 1] - L[:, 0]) * (x - X0) / (X1 - X0)
            c = float(centre(np.array([x]))[0])
            print("  x %5d: shortcut y %6.0f..%6.0f  (road centre %6.0f, offset from centre %+6.0f..%+6.0f)" % (x, y.min(), y.max(), c, y.min() - c, y.max() - c))
        sl = np.degrees(np.arctan((L[:, 1] - L[:, 0]) / (X1 - X0)))
        print("  shortcut yaw %.1f..%.1f deg" % (sl.min(), sl.max()))


def cmd_check():
    obs = obstacles()
    L = feasible_lines(obs)
    print("obstacles %d, straight shortcuts left: %d" % (len(obs), len(L)))
    L10 = feasible_lines(obs, clear=10.0, step=10.0)
    print("  with a 10 UU clearance instead of the vehicle half width (a thin line): %d" % len(L10))
    for x, d in PROPOSAL:
        pass
    for x in sorted({p[0] for p in PROPOSAL}):
        g = gaps_at(x, obs)
        print("  cross-section x %d: free lateral offsets (vehicle centre, clearance %d) %s" % (x, VEH_HALF_W, ["%+.0f..%+.0f (w %.0f)" % (a, b, b - a) for a, b in g]))
    for (x, d), (ox, oy) in zip(PROPOSAL, obs):
        print("  rock x %5.0f d %+5.0f -> local (%.0f, %.0f)" % (x, d, ox, oy))


def cmd_robust():
    """shift every rock by +-100 in x and d (worst cases) and re-count the shortcuts"""
    import itertools
    worst = 0
    for sx, sd in itertools.product((-100, 0, 100), (-100, 0, 100)):
        prop = [(x + sx, d + sd * (1 if d < 0 else -1)) for x, d in PROPOSAL]
        n = len(feasible_lines(obstacles(prop), step=25.0))
        worst = max(worst, n)
        print("shift x %+d, rocks moved %d toward the gap: shortcuts %d" % (sx, sd, n))
    print("worst", worst)


def cmd_draw():
    from PIL import Image, ImageDraw
    os.makedirs(OUT, exist_ok=True)
    obs = obstacles()
    L0 = feasible_lines([])
    for name, C in (("Mud", 14000.0), ("Gravel", 26000.0)):
        sx, W, H = 0.08, 0, 0                 # 1 px = 12.5 UU
        x_lo, x_hi, y_lo, y_hi = XS - 400, XE + 400, -3000 - 300, SHIFT + 3000 + 300
        W, H = int((x_hi - x_lo) * sx), int((y_hi - y_lo) * sx)
        img = Image.new("RGB", (W, H + 60), (250, 250, 247))
        dr = ImageDraw.Draw(img)

        def P(x, y):                           # +X right, +Y up
            return ((x - x_lo) * sx, H - (y - y_lo) * sx)
        for gx in range(-2000, 14001, 1000):
            dr.line([P(gx, y_lo), P(gx, y_hi)], fill=(226, 226, 226))
            dr.text(P(gx + 40, y_lo + 300), str(gx), fill=(150, 150, 150))
        for gy in range(-3000, 8001, 1000):
            dr.line([P(x_lo, gy), P(x_hi, gy)], fill=(226, 226, 226))
            dr.text(P(x_lo + 60, gy + 120), "%+d" % gy, fill=(150, 150, 150))
        road = [tuple(P(*p)) for p in offset_curve(HALF)] + [tuple(P(*p)) for p in offset_curve(-HALF)[::-1]]
        dr.polygon(road, fill=(214, 200, 176) if name == "Mud" else (206, 206, 200))
        # a sample of the empty-S shortcuts (thin) and the two extreme ones
        if len(L0):
            idx = np.linspace(0, len(L0) - 1, 40).astype(int)
            for y0, y1 in L0[idx]:
                dr.line([P(X0, y0), P(X1, y1)], fill=(240, 150, 150), width=1)
            for y0, y1 in (L0[np.argmin(L0[:, 1] - L0[:, 0])], L0[np.argmax(L0[:, 1] - L0[:, 0])]):
                dr.line([P(X0, y0), P(X1, y1)], fill=(210, 40, 40), width=3)
        for d, col in ((HALF, (60, 60, 60)), (-HALF, (60, 60, 60))):
            dr.line([P(*p) for p in offset_curve(d)], fill=col, width=4)
        dr.line([P(*p) for p in offset_curve(0.0)], fill=(40, 90, 200), width=2)
        for d in (-1800, 1800):
            dr.line([P(*p) for p in offset_curve(d)], fill=(140, 170, 230), width=1)
        dr.line([P(XS, -HALF - 25), P(XS, HALF + 25)], fill=(60, 60, 60), width=4)
        dr.line([P(XE, SHIFT - HALF - 25), P(XE, SHIFT + HALF + 25)], fill=(60, 60, 60), width=4)
        dr.line([P(100, -HALF), P(100, HALF)], fill=(255, 255, 255), width=3)
        dr.line([P(11800, SHIFT - HALF), P(11800, SHIFT + HALF)], fill=(20, 20, 20), width=6)
        for s0, col in ((-900.0, (240, 140, 0)), (900.0, (170, 0, 170))):
            Xs, Ys, _ = simulate(s0, CPU_OFFSETS, v=1600.0)
            dr.line([P(a, b) for a, b in zip(Xs[::3], Ys[::3])], fill=col, width=2)
        for ox, oy in obs:
            a, b = P(ox - ROCK[0] / 2, oy + ROCK[1] / 2), P(ox + ROCK[0] / 2, oy - ROCK[1] / 2)
            dr.rectangle([a, b], fill=(90, 70, 50))
        for (hx, hy), (fx, off) in zip(hints(), CPU_OFFSETS):
            e = offset_curve(np.array([-HALF, HALF]), np.array([hx, hx])) if False else None
            m = float(slope(np.array([hx]))[0]); n = np.array([-m, 1.0]) / math.sqrt(1 + m * m)
            a, b = np.array([hx, hy]) - HALF * n, np.array([hx, hy]) + HALF * n
            dr.line([P(*a), P(*b)], fill=(30, 150, 60), width=3)
            dr.text(P(*(b + np.array([60, 250]))), "hint -> %+d" % off, fill=(20, 110, 40))
        for gx, lab in ((GATE_A[0], "gate A (8 rocks)"), (GATE_B[0], "gate B (8 rocks)")):
            dr.text(P(gx - 700, float(centre(np.array([gx]))[0]) + (2900 if gx < 6000 else -2700)), lab, fill=(90, 60, 30))
        dr.text((10, H + 8), "%s (C=%d): world Y = C + graph y. blue = centre line (light: +-1800), dark = walls, brown = rocks (proposal), green = hints (full road width), orange/purple = simulated CPU from start lanes -900/+900 at 1600,"
                % (name, C), fill=(20, 20, 20))
        dr.text((10, H + 26), "red = straight shortcuts through the EMPTY S (sample; thick = steepest / flattest). With the proposed rocks none remain (see check).", fill=(20, 20, 20))
        p = os.path.join(OUT, "s_design_%s.png" % name)
        img.save(p)
        print(p, img.size)


def hints():
    """proposed BP_AvoidHint boxes (x, local y of the box centre on the centre line)"""
    # the box fires when the vehicle front (+350) reaches its near face (-900): box centre = fire x + 1250
    return [(hx + 1250, float(centre(np.array([hx + 1250]))[0])) for hx, _ in CPU_OFFSETS]


def cpu_path(start_offset=0.0, xs=None):
    """the path a CPU would follow: target offset changes at each hint, eased over 1500 UU (the steering reaction),
    returned as world-local points"""
    xs = np.linspace(XS + 1800, XE - 1500, 4000) if xs is None else xs
    d = np.full_like(xs, start_offset)
    cur = start_offset
    for hx, off in CPU_OFFSETS:
        t = np.clip((xs - hx) / 1500.0, 0, 1)
        e = t * t * (3 - 2 * t)
        d = np.where(xs >= hx, cur + (off - cur) * e, d)
        cur = off
    pts = []
    for x, dd in zip(xs, d):
        pts.append(offset_curve(dd, np.array([x]))[0])
    return np.array(pts), d


def cmd_path():
    obs = obstacles()
    for s0 in (-900.0, -300.0, 300.0, 900.0):
        P, d = cpu_path(s0)
        dx, dy = np.gradient(P[:, 0]), np.gradient(P[:, 1])
        ddx, ddy = np.gradient(dx), np.gradient(dy)
        k = (dx * ddy - dy * ddx) / (dx * dx + dy * dy) ** 1.5
        i = np.argmax(np.abs(k))
        # clearance to rocks along the path (vehicle body as a 150 half-width band)
        cl = min(max(abs(px - ox) - ROCK[0] / 2, abs(py - oy) - ROCK[1] / 2) for (px, py) in P[::4] for (ox, oy) in obs)
        wall = min(HALF - abs(dd) for dd in d)
        print("start lane %+5.0f: min radius %.0f at x %.0f, min clearance to rock edges %.0f (vehicle half width 150), min distance to walls %.0f"
              % (s0, 1 / abs(k[i]), P[i, 0], cl, wall))


# ---- CPU simulation with the proposed controller ------------------------------------------------------
GAIN, DAMP, TURN = 0.0015, 0.045, 70.0      # BP_VehicleBase defaults (SteerGain, YawDamp, TurnRateDegPerSec)


def simulate(start_y, offsets, v=1600.0, dt=1 / 60.0, straight=False, old_formula=False):
    """kinematic CPU: yaw += clamp(steer) * TURN * dt, moves forward at v. offsets: [(hint trigger x, lateral offset)].
    New formula: steer = (centre(x) + off - y) * GAIN - (yaw - roadYaw(x)) * DAMP. straight=True uses a flat road
    (centre 0, road yaw 0); old_formula=True uses the current BP formula with TargetY = off (world)."""
    x, y, yaw = 200.0, float(start_y), 0.0
    tgt = float(start_y)                      # SetCPU: TargetY = spawn Y (offset = spawn offset on a straight road)
    xs, ys, yaws = [x], [y], [yaw]
    hi = 0
    while x < 11800 and len(xs) < 20000:
        while hi < len(offsets) and x >= offsets[hi][0]:
            tgt = offsets[hi][1]
            hi += 1
        cy = 0.0 if straight else float(centre(np.array([x]))[0])
        ry = 0.0 if straight else float(road_yaw_deg(np.array([x]))[0])
        if old_formula:
            steer = (tgt - y) * GAIN - yaw * DAMP
        else:
            steer = (cy + tgt - y) * GAIN - (yaw - ry) * DAMP
        steer = max(-1.0, min(1.0, steer))
        yaw += steer * TURN * dt
        x += v * math.cos(math.radians(yaw)) * dt
        y += v * math.sin(math.radians(yaw)) * dt
        xs.append(x); ys.append(y); yaws.append(yaw)
    return np.array(xs), np.array(ys), np.array(yaws)


def sim_report(offsets, label=""):
    obs = obstacles()
    worst = []
    for s0 in (-900.0, -300.0, 300.0, 900.0):
        for v in (1100.0, 1600.0):
            X, Y, W = simulate(s0, offsets, v=v)
            pts = np.stack([X, Y], 1)
            # vehicle as a 700 x 300 box: approximate by 3 discs of radius 150 along its axis (-200, 0, +200)
            clr = 1e9
            for off in (-200.0, 0.0, 200.0):
                cx = X + off * np.cos(np.radians(W)); cy = Y + off * np.sin(np.radians(W))
                for ox, oy in obs:
                    dx = np.maximum(np.abs(cx - ox) - ROCK[0] / 2, 0); dy = np.maximum(np.abs(cy - oy) - ROCK[1] / 2, 0)
                    clr = min(clr, float(np.min(np.hypot(dx, dy))) - 150)
            m = slope(X)
            d = (Y - centre(X)) / np.sqrt(1 + m * m)
            wall = float(np.min(HALF - np.abs(d))) - 150
            reached = X[-1] >= 11800
            worst.append((s0, v, round(clr), round(wall), reached))
    for w in worst:
        print("  %s start %+5.0f v %4.0f: min gap to rocks %5d, to walls %5d, reached goal %s" % (label, *w))
    return worst


def cmd_sim():
    # 1) straight course: the new formula must equal the old one
    offs_old = [(1900 - 900, -900.0), (4100 - 900, 300.0)]
    Xo, Yo, _ = simulate(300.0, offs_old, straight=True, old_formula=True)
    Xn, Yn, _ = simulate(300.0, offs_old, straight=True, old_formula=False)
    n = min(len(Xo), len(Xn))
    print("straight road, old vs new formula: max |dx| %.3g, max |dy| %.3g over %d steps" % (np.max(np.abs(Xo[:n] - Xn[:n])), np.max(np.abs(Yo[:n] - Yn[:n])), n))
    # 2) the S with the proposed hints
    sim_report(CPU_OFFSETS, "S")

if __name__ == "__main__":
    {"stats": cmd_stats, "lines": cmd_lines, "check": cmd_check, "draw": cmd_draw, "path": cmd_path, "robust": cmd_robust, "sim": cmd_sim}[sys.argv[1]]()
