"""Re-lay the car road around cell 6 and its link down to the south street (left map, lower right).

Before (2026-09-23) the paved state was a patchwork: three road_009 pieces of different width and angle
(Route_CarDirt_06 / Route_Gap / DirtShoulder_Paving) overlapping at kinks, a 1500-wide link running due
south at x=20171 that met the south street (yaw -74.1) at 74 deg with no corner, and one link piece
poking out toward the rock at the coast. The road-paving roller drives these pieces in list order, so
it jumped between them.

Now the road is one centreline polyline:
    W (bridge end, unchanged line of Route_CarDirt_06) -> B (bend below cell 6) -> J (junction)
    -> stub east of J (the parked speaker car Town_Car_3 stays on it)
    J -> C along the south street's normal: the link meets the street at a true right angle,
    C = the corner square that continues the south street one tile west.
All car road pieces are 1500 wide (the bridge's car lane width). Corners are mitred: each piece is
extended by half-width * tan(theta/2) and the later piece sits 2 higher.

    import road_fix_se; road_fix_se.apply()    # backs up to road_fix_se_backup.json first
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "road_fix_se_backup.json")

ROAD_HW = 750.0          # road_009 / Tiles_01 half width at scale X 1
WALK_OFF = 870.0         # street sidewalk centre offset (matches Town_Sidewalk_Ext_*)
WALK_HW = 150.0
STUB_LEN = 2600.0        # dead-end past the junction (Town_Car_3 is parked ~1300 along it)
DIRT_W = 1700.0          # unpaved state is a bit wider than the paved road

LABELS = [
    "Paved_Route_CarDirt_06", "Paved_Route_Gap", "Paved_Town_DirtShoulder_Paving",
    "Paved_Connector_A_0", "Paved_Connector_A_1", "Paved_Connector_A_2", "Paved_Connector_A_3",
    "Paved_Connector_Ext", "Paved_Connector_Walk_0", "Paved_Connector_Walk_1",
    "Paved_Connector_Walk_2", "Paved_Connector_Walk_3", "Paved_Connector_Walk_Ext",
    "Route_CarDirt_06", "Town_DirtRoad_Gap", "Town_DirtShoulder_Paving",
    "Town_DirtConnector_A", "Town_DirtConnector_Ext", "Town_Car_3", "Bubble_RoadPaving",
]


def v2(x, y):
    return (float(x), float(y))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, s):
    return (a[0] * s, a[1] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def norm(a):
    l = math.hypot(*a)
    return (a[0] / l, a[1] / l)


def right_vec(yaw):
    r = math.radians(yaw)
    return (-math.sin(r), math.cos(r))


def yaw_for_axis_y(d):
    """Actor yaw whose local +Y points along d (road_009, Tiles_*)."""
    return math.degrees(math.atan2(d[1], d[0])) - 90.0


def yaw_for_axis_x(d):
    """Actor yaw whose local +X points along d (/Engine/BasicShapes/Plane)."""
    return math.degrees(math.atan2(d[1], d[0]))


def intersect(p, d, q, e):
    """p + d*t == q + e*s -> t"""
    den = d[0] * e[1] - d[1] * e[0]
    w = sub(q, p)
    return (w[0] * e[1] - w[1] * e[0]) / den


def ground(x, y):
    h = unreal.LandscapeService.get_height_at_location("Landscape", x, y)
    return h.height if h.valid else 0.0


def ground_max(a, b, hw, n=9):
    """highest ground under the strip a->b of half width hw"""
    d = norm(sub(b, a))
    nn = (-d[1], d[0])
    best = -1e9
    for i in range(n):
        p = add(a, mul(sub(b, a), i / (n - 1)))
        for s in (-hw, 0.0, hw):
            q = add(p, mul(nn, s))
            best = max(best, ground(*q))
    return best


def plan():
    # --- fixed references (unchanged actors) ---
    e1 = norm(mul(right_vec(78.5), -1.0))              # Route_CarDirt_06, heading east
    c1 = v2(12212, -9051)
    W = sub(c1, mul(e1, 3583.0))                         # bridge end, keep
    e2 = norm(mul(right_vec(101.1), -1.0))             # old shoulder line, heading east
    S = v2(19583, -9110)
    u = right_vec(-74.1)                                 # south street axis (Town_Street_Ext_*), heading east
    n = (-u[1], u[0])                                    # its normal, heading north
    ext06 = v2(21820, -16207)
    C = sub(ext06, mul(u, 1500.0))                       # corner square centre

    B = add(W, mul(e1, intersect(W, e1, S, e2)))
    tJ = intersect(C, n, S, e2)
    J = add(C, mul(n, tJ))

    th = math.acos(max(-1.0, min(1.0, dot(e1, e2))))
    mit = ROAD_HW * math.tan(th / 2.0)

    out = {"B": B, "J": J, "C": C, "tJ": tJ, "mitre": mit}
    road = {}

    def strip(label, a, b, width, axis="y", zbase=None, zadd=12.0):
        d = norm(sub(b, a))
        L = math.hypot(*sub(b, a))
        c = mul(add(a, b), 0.5)
        z = (ground_max(a, b, width * 0.5) if zbase is None else zbase) + zadd
        if axis == "y":
            road[label] = dict(x=c[0], y=c[1], z=z, yaw=yaw_for_axis_y(d), sx=width / 1500.0, sy=L / 1500.0, sz=1.0)
        else:  # Plane 100x100, local X = length
            road[label] = dict(x=c[0], y=c[1], z=z, yaw=yaw_for_axis_x(d), sx=L / 100.0, sy=width / 100.0, sz=1.0)
        return road[label]

    # paved car road
    r1 = strip("Paved_Route_CarDirt_06", W, add(B, mul(e1, mit)), 2 * ROAD_HW)
    stub_end = add(J, mul(e2, STUB_LEN))
    zroad2 = ground_max(sub(B, mul(e2, mit)), stub_end, ROAD_HW)
    strip("Paved_Route_Gap", sub(B, mul(e2, mit)), J, 2 * ROAD_HW, zbase=max(zroad2, r1["z"] - 12.0), zadd=14.0)
    strip("Paved_Town_DirtShoulder_Paving", J, stub_end, 2 * ROAD_HW, zbase=max(zroad2, r1["z"] - 12.0), zadd=14.0)
    zj = road["Paved_Route_Gap"]["z"]

    # road south edge, as a line: points q with (q - J).nr == -ROAD_HW
    nr = (-e2[1], e2[0])

    def to_edge(p0, dirv, hw=ROAD_HW):
        return (dot(sub(J, p0), nr) - hw) / dot(dirv, nr)

    # link from the road's south edge to C (4 pieces). It must not reach into the junction: road_009's
    # lanes sit lower than its kerbs, so any overlap shows through. The roller turns across that gap.
    Js = add(J, mul(n, to_edge(J, n)))
    out["Js"] = Js
    zlink = ground_max(Js, C, ROAD_HW, n=17) + 12.0
    for i in range(4):
        a = add(Js, mul(sub(C, Js), i / 4.0))
        b = add(Js, mul(sub(C, Js), (i + 1) / 4.0))
        strip("Paved_Connector_A_%d" % i, a, b, 2 * ROAD_HW, zbase=zlink, zadd=0.0)
    road["Paved_Connector_Ext"] = dict(x=C[0], y=C[1], z=zlink + 2.0, yaw=-74.1, sx=1.0, sy=1.0, sz=1.0)

    zw = zlink + 12.0
    # west sidewalk: from the corner's outer edge up to the road edge; east: from the street's north walk
    wo = add(C, mul(u, -WALK_OFF))
    w0 = add(wo, mul(n, -(WALK_OFF + WALK_HW)))
    w1 = add(wo, mul(n, to_edge(wo, n)))
    eo = add(C, mul(u, WALK_OFF))
    e0 = add(eo, mul(n, WALK_OFF - WALK_HW))
    e1b = add(eo, mul(n, to_edge(eo, n)))
    for lab, a, b in (("Paved_Connector_Walk_0", w0, mul(add(w0, w1), 0.5)),
                      ("Paved_Connector_Walk_1", mul(add(w0, w1), 0.5), w1),
                      ("Paved_Connector_Walk_2", e0, mul(add(e0, e1b), 0.5)),
                      ("Paved_Connector_Walk_3", mul(add(e0, e1b), 0.5), e1b)):
        strip(lab, a, b, 2 * WALK_HW, zbase=zw, zadd=0.0)
    so = add(C, mul(n, -WALK_OFF))
    strip("Paved_Connector_Walk_Ext", add(so, mul(u, -(WALK_OFF + WALK_HW))), add(so, mul(u, 750.0)),
          2 * WALK_HW, zbase=zw, zadd=0.0)

    # unpaved state (Planes)
    zd = lambda a, b, w: ground_max(a, b, w * 0.5) + 6.0
    strip("Route_CarDirt_06", W, add(B, mul(e1, mit)), DIRT_W, axis="x", zbase=zd(W, B, DIRT_W), zadd=0.0)
    strip("Town_DirtRoad_Gap", sub(B, mul(e2, mit)), J, DIRT_W, axis="x", zbase=zd(B, J, DIRT_W) + 1.0, zadd=0.0)
    strip("Town_DirtShoulder_Paving", J, stub_end, 2000.0, axis="x", zbase=zd(J, stub_end, 2000.0) + 1.0, zadd=0.0)
    Jd = add(J, mul(n, to_edge(J, n, DIRT_W * 0.5)))
    strip("Town_DirtConnector_A", Jd, add(C, mul(n, ROAD_HW)), DIRT_W, axis="x",
          zbase=zd(Jd, C, DIRT_W), zadd=0.0)
    road["Town_DirtConnector_Ext"] = dict(x=C[0], y=C[1], z=zd(add(C, mul(u, -900)), add(C, mul(u, 900)), 1800.0) + 1.0,
                                          yaw=-74.1, sx=18.0, sy=18.0, sz=1.0)
    out["tiles"] = road
    return out


def _actors():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label() in LABELS}


def backup():
    if os.path.exists(BACKUP):
        return "exists"
    data = {}
    for lb, a in _actors().items():
        l, r, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d()
        data[lb] = dict(x=l.x, y=l.y, z=l.z, pitch=r.pitch, yaw=r.yaw, roll=r.roll, sx=s.x, sy=s.y, sz=s.z)
    with open(BACKUP, "w") as f:
        json.dump(data, f, indent=1)
    return "saved %d" % len(data)


def apply():
    print(backup())
    p = plan()
    acts = _actors()
    moved = []
    for lb, t in p["tiles"].items():
        a = acts[lb]
        a.modify()
        a.set_actor_location(unreal.Vector(t["x"], t["y"], t["z"]), False, False)
        a.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=t["yaw"], roll=0.0), False)
        a.set_actor_scale3d(unreal.Vector(t["sx"], t["sy"], t["sz"]))
        moved.append(a)
    # the speaker car and its bubble: onto the stub's centreline, facing along the road
    stub = p["tiles"]["Paved_Town_DirtShoulder_Paving"]
    J, e = p["J"], norm(sub((stub["x"], stub["y"]), p["J"]))
    carp = add(J, mul(e, 1400.0))
    zc = stub["z"] + 4.0
    for lb in ("Town_Car_3", "Bubble_RoadPaving"):
        a = acts[lb]
        a.modify()
        old = a.get_actor_location()
        a.set_actor_location(unreal.Vector(carp[0], carp[1], zc if lb == "Town_Car_3" else old.z), False, False)
        moved.append(a)
    unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in moved], False)
    return p
