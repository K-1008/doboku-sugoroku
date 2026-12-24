"""Assets of the tunnel digging PROTOTYPE (2026-12-24). Only /Game/Prototype/TunnelDig/ is written; the real game does not use it.
Run with the editor closed:  UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script=<this file> -unattended -nosplash -nullrhi
"""
import math, os, random, sys, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True
import pipe_next_meshes as G
from pipe_next_meshes import MB, add, sub, mul, cross, dot, norm, sin, cos, pi, fbm

DST = "/Game/Prototype/TunnelDig/"
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
LOG = []
def say(*a):
    LOG.append(" ".join(str(x) for x in a)); unreal.log(LOG[-1])

def P(k=1.0): return (k, 0.0, k)          # "player colour" times k (alpha 0 in the asset)
STEEL, DARK, RUB = (0.30, 0.32, 0.36), (0.06, 0.065, 0.08), (0.035, 0.035, 0.04)
SKIN, HAIR, WHITE, BLACK = (0.86, 0.56, 0.38), (0.05, 0.025, 0.015), (0.9, 0.9, 0.88), (0.01, 0.01, 0.012)
SOIL = (0.27, 0.13, 0.055)

# ------------------------------------------------------------------------------------------------------- materials
def material(name, custom, inputs, blend=None, unlit=False, two=False, outs=("Base",)):
    """one Custom node; inputs = {name: ('s'|'v', default) or 'wp'|'vc'|'uv'|'time'}; float4 out: rgb + a"""
    path = DST + name
    if EAL.does_asset_exist(path):
        m = unreal.load_asset(path); MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DST[:-1], unreal.Material, unreal.MaterialFactoryNew())
    if blend: m.set_editor_property("blend_mode", blend)
    if unlit: m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", two)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0)
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    ins, src = [], []
    y = -400
    for n, k in inputs.items():
        i = unreal.CustomInput(); i.set_editor_property("input_name", n); ins.append(i); y += 130
        if k == "wp": e = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, y); o = ""
        elif k == "vc": e = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -900, y); o = ""
        elif k == "vca": e = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -900, y); o = "A"
        elif k == "uv": e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, y); o = ""
        elif k == "time": e = MEL.create_material_expression(m, unreal.MaterialExpressionTime, -900, y); o = ""
        elif k[0] == "s":
            e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y); o = ""
            e.set_editor_property("parameter_name", n); e.set_editor_property("default_value", k[1])
        else:
            e = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, y); o = "RGBA"
            e.set_editor_property("parameter_name", n); e.set_editor_property("default_value", unreal.LinearColor(*k[1]))
        src.append((e, o, n))
    c.set_editor_property("inputs", ins); c.set_editor_property("code", custom)
    for e, o, n in src:
        if not MEL.connect_material_expressions(e, o, c, n): say("CONNECT FAILED", name, n)
    rgb = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, 0, 0)
    for ch, v in zip("rgba", (True, True, True, False)): rgb.set_editor_property(ch, v)
    a = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, 0, 200)
    for ch, v in zip("rgba", (False, False, False, True)): a.set_editor_property(ch, v)
    MEL.connect_material_expressions(c, "", rgb, ""); MEL.connect_material_expressions(c, "", a, "")
    if blend == unreal.BlendMode.BLEND_MASKED: MEL.connect_material_property(a, "", MP.MP_OPACITY_MASK)
    if unlit:
        MEL.connect_material_property(rgb, "", MP.MP_EMISSIVE_COLOR)
        if blend: MEL.connect_material_property(a, "", MP.MP_OPACITY)
    else:
        MEL.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
        ro = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, 0, 400); ro.set_editor_property("r", 0.85 if "Soil" in name else 0.5)
        MEL.connect_material_property(ro, "", MP.MP_ROUGHNESS)
        sp = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, 0, 480); sp.set_editor_property("r", 0.2)
        MEL.connect_material_property(sp, "", MP.MP_SPECULAR)
        if blend: MEL.recompile_material(m); EAL.save_asset(path, False); say("material", name); return m
        mu = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, 200, 200)
        MEL.connect_material_expressions(rgb, "", mu, "A"); MEL.connect_material_expressions(a, "", mu, "B")
        MEL.connect_material_property(mu, "", MP.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(path, False); say("material", name)
    return m

HASH = "struct H{ float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);} float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);} };H q;"
def materials():
    # painted meshes: vertex colour, alpha 0 = player colour, uv.y = glow
    material("M_TD_Paint", "float3 c=pow(max(VC,0.0001),2.2); c=lerp(c*Tint.rgb,c,step(0.5,VA)); c=lerp(c,Flash.rgb,Flash.a); return float4(c, UV.y*6.0+Flash.a*0.8);",
             {"VC": "vc", "VA": "vca", "UV": "uv", "Tint": ("v", (1, 1, 1, 1)), "Flash": ("v", (1, 0.8, 0.2, 0))}, two=True)
    # earth seen from the side: layers, grain, pebbles; the pattern stays where it is in the world while the tunnel grows
    soil = HASH + """
float2 p=float2(WP.x+Scroll,WP.z-LaneZ);
float w=p.y+26*(q.n(float2(p.x*0.006,3.1))-0.5)*2+9*(q.n(p*0.03)-0.5);
float3 a=float3(0.235,0.112,0.050), b=float3(0.335,0.180,0.085), d=float3(0.165,0.078,0.036);
float3 c=a; c=lerp(c,b,smoothstep(196,200,w)*(1-smoothstep(244,248,w))); c=lerp(c,d,1-smoothstep(58,62,w)); c=lerp(c,b*0.9,smoothstep(70,73,w)*(1-smoothstep(104,107,w)));
float t=smoothstep(116,119,w)*(1-smoothstep(152,155,w)); c=lerp(c,lerp(b,Tint.rgb*0.75,0.72),t*TintAmt);
c*=0.86+0.28*q.n(p*0.045); c*=0.93+0.14*q.h(floor(p/7));
[loop] for(int k=0;k<2;k++){ float s=k==0?74:41; float2 g=floor(p/s); float r=q.h(g+17*k); float2 o=(float2(q.h(g+3.3),q.h(g+9.1))-0.5)*0.5; float2 e=frac(p/s)-0.5-o; float an=atan2(e.y,e.x); float sg=1.0472; float am=an+r*40; float R=(0.09+0.14*q.h(g+5.7))*0.866/cos(am-sg*floor(am/sg)-sg*0.5); if(r>0.72&&length(e)<R){ float3 st=lerp(float3(0.36,0.21,0.11),float3(0.27,0.25,0.24),step(0.86,r)); c=st*(e.y+e.x*-0.5>0?1.15:0.8);} }
"""
    par = {"WP": "wp", "LaneZ": ("s", 0), "Scroll": ("s", 0), "Tint": ("v", (1, 0, 0, 1)), "TintAmt": ("s", 0), "Dark": ("s", 1), "Glow": ("s", 0.0)}
    material("M_TD_Soil", soil + "return float4(c*Dark,Glow);", par, two=True)
    # the undug earth: lies still in the lane (so that it stays sharp while it scrolls) and is cut off at the face
    par = dict(par); par.pop("Glow"); par["Cut"] = ("s", 0.0)
    material("M_TD_SoilCut", soil + "return float4(c*Dark,step(Cut,WP.x));", par, blend=unreal.BlendMode.BLEND_MASKED, two=True)
    # dust, glow of a lamp, red light: a soft round card
    for n, bl in (("M_TD_Puff", unreal.BlendMode.BLEND_TRANSLUCENT), ("M_TD_Glow", unreal.BlendMode.BLEND_ADDITIVE)):
        material(n, "float r=saturate(1-length(UV-0.5)*2); r=r*r*(3-2*r); return float4(Color.rgb,r*Color.a);", {"UV": "uv", "Color": ("v", (1, 0.7, 0.35, 0.6))}, blend=bl, unlit=True, two=True)
    material("M_TD_Zone", "float s=smoothstep(0,0.18,UV.x)*smoothstep(0,0.18,1-UV.x); float st=step(0.5,frac((UV.x*1.6+UV.y)*3.0-T*0.7)); return float4(Color.rgb,Color.a*s*(0.65+0.35*st));",
             {"UV": "uv", "T": "time", "Color": ("v", (1, 0.05, 0.02, 0.5))}, blend=unreal.BlendMode.BLEND_TRANSLUCENT, unlit=True, two=True)
    material("M_TD_Ghost", "return float4(Color.rgb,Color.a*(0.55+0.45*sin(T*9)));", {"T": "time", "Color": ("v", (1, 0.95, 0.6, 0.8))}, blend=unreal.BlendMode.BLEND_TRANSLUCENT, unlit=True, two=True)
    material("M_TD_Sky", "float3 c=lerp(float3(0.62,0.83,0.95),float3(0.16,0.45,0.86),saturate(1-UV.y)); return float4(c,1);", {"UV": "uv"}, unlit=True, two=True)

# ---------------------------------------------------------------------------------------------------------- meshes
def write(name, parts, mats):
    dm = unreal.DynamicMesh()
    for i, p in enumerate(parts):
        for k, c in enumerate(p.c):
            if c[1] == 0.0 and c[0] == c[2] and c[0] > 0: p.c[k] = (c[0], c[0], c[0], 0.0)
        unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, G._buf(p, 1.0), i)
    path = DST + name
    if EAL.does_asset_exist(path):
        sm = unreal.load_asset(path)
        o = unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property("enable_recompute_normals", False); o.set_editor_property("enable_recompute_tangents", True)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, o, unreal.GeometryScriptMeshWriteLOD())
    else:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        for a, v in (("enable_collision", False), ("enable_nanite", False), ("enable_recompute_normals", False), ("enable_recompute_tangents", True)): o.set_editor_property(a, v)
        sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
    while len(sm.static_materials) < len(mats): sm.add_material(None)
    for i, mt in enumerate(mats): sm.set_material(i, unreal.load_asset(DST + mt))
    EAL.save_asset(path, False)
    b = sm.get_bounding_box(); say("mesh", name, sm.get_num_triangles(0), [round(x) for x in b.min.to_tuple()], [round(x) for x in b.max.to_tuple()])

def body():
    m = MB()
    for s in (-1, 1):                                                                 # tracks
        y = s * 46
        pts = [(-96, 24), (-84, 5), (-64, 0), (44, 0), (64, 5), (76, 24), (64, 44), (44, 48), (-64, 48), (-84, 44)]
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            n = norm((b[1] - a[1], 0, -(b[0] - a[0])))
            m.face([(a[0], y - 17, a[1]), (b[0], y - 17, b[1]), (b[0], y + 17, b[1]), (a[0], y + 17, a[1])], RUB, 0.8, 0, n)
        for sy in (-1, 1): m.face([(p[0], y + sy * 17, p[1]) for p in pts], RUB, 0.8, 0, (0, sy, 0))
        for k in range(26):                                                           # shoes
            t = k / 26 * len(pts); i = int(t); f = t - i; a, b = pts[i], pts[(i + 1) % len(pts)]
            c = (a[0] + (b[0] - a[0]) * f, y, a[1] + (b[1] - a[1]) * f)
            m.box(c, (9, 37, 5), DARK, pitch=-math.atan2(b[1] - a[1], b[0] - a[0]))
        for x, r in ((-74, 17), (54, 17)):
            m.cyl((x, y - 19, 24), (x, y + 19, 24), r, STEEL, 18); m.cyl((x, y - 21, 24), (x, y + 21, 24), r * .55, DARK, 14); m.cyl((x, y - 23, 24), (x, y + 23, 24), 4, STEEL, 8)
        for x in (-44, -20, 4, 28): m.cyl((x, y - 18.5, 12), (x, y + 18.5, 12), 9, STEEL, 12)
        m.box((-10, y, 33), (76, 40, 13), P(.8), bev=3)
    m.box((-10, 0, 40), (150, 62, 18), DARK, bev=3)
    m.box((-62, 0, 74), (78, 84, 52), P(1), bev=7)                                      # engine
    for k in range(4): m.box((-64, 0, 60 + k * 9), (44, 87, 3.5), DARK)
    m.box((-62, 0, 101), (60, 66, 5), P(.75), bev=2)
    m.cyl((-78, 20, 98), (-78, 20, 132), 6, STEEL, 12); m.tube([(-78, 20, 130), (-80, 20, 138), (-88, 20, 143)], [7, 7, 7], STEEL, 12)
    m.box((14, 0, 58), (78, 84, 20), P(1), bev=5)                                       # floor of the seat, front
    m.box((44, 0, 78), (26, 84, 38), P(1), bev=7)
    m.box((46, 0, 99), (14, 60, 4), DARK, bev=1)
    m.box((-16, 0, 72), (32, 44, 10), DARK, bev=3); m.box((-26, 0, 90), (9, 44, 34), DARK, bev=3)
    for s in (-1, 1): m.cyl((60, s * 30, 84), (63, s * 30, 84), 7, (1, .85, .5), 14, em=0.5); m.cyl((56, s * 30, 84), (61, s * 30, 84), 9, STEEL, 14)
    m.cyl((36, 0, 92), (24, 0, 112), 2, DARK, 8); m.torus((23, 0, 113), (-.5, 0, .85), 12, 2, BLACK, 16, 6)
    m.box((62, 0, 62), (14, 34, 26), DARK, bev=3)                                       # shoulder
    return m

def arm():
    m = MB()
    e, d = (40, 0, 46), (100, 0, -8)
    for a, b, w in (((0, 0, 0), e, 24), (e, d, 20)):
        v = sub(b, a); L = math.sqrt(dot(v, v)); m.box(mul(add(a, b), .5), (L + 8, w, 21), P(1), pitch=-math.atan2(v[2], v[0]), bev=4)
    for c, r in (((0, 0, 0), 15), (e, 15), (d, 11)):
        m.cyl((c[0], -17, c[2]), (c[0], 17, c[2]), r, P(.75), 16); m.cyl((c[0], -20, c[2]), (c[0], 20, c[2]), r * .5, STEEL, 12)
    m.cyl((8, 14, 4), (60, 14, 26), 4, STEEL, 10); m.cyl((8, 14, 4), (34, 14, 15), 6.5, DARK, 10)
    m.box((100, 21, -8), (22, 6, 14), DARK, bev=2); m.box((100, -21, -8), (22, 6, 14), DARK, bev=2)
    return m

def drum():
    m = MB()
    m.cyl((0, -26, 0), (0, 26, 0), 31, STEEL, 20); m.cyl((0, -30, 0), (0, 30, 0), 20, (.42, .44, .48), 18); m.cyl((0, -33, 0), (0, 33, 0), 9, DARK, 12)
    for row, y in enumerate((-19, 0, 19)):
        for k in range(9):
            a = 2 * pi * (k + row / 3) / 9
            u, t = (cos(a), 0, sin(a)), (-sin(a), 0, cos(a))
            c = add(mul(u, 29), (0, y, 0)); tip = add(add(mul(u, 47), mul(t, 7)), (0, y, 0))
            base = [add(add(c, mul(t, i * 9)), (0, j * 7, 0)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for q in range(4):
                A, B = base[q], base[(q + 1) % 4]; n = norm(cross(sub(B, A), sub(tip, A)))
                if dot(n, sub(mul(add(add(A, B), tip), 1 / 3), add(c, mul(u, 8)))) < 0: n = mul(n, -1)
                m.face([A, B, tip], (.58, .60, .64), 0.4, 0, n)
    return m

def driver(mood):
    """origin = seat; looks along +X, a little towards the camera (+Y)"""
    m = MB(); hy = 0.55                                                               # the head is turned by hy (rad)
    def H(x, y, z): return (x * cos(hy) - y * sin(hy) + 2, x * sin(hy) + y * cos(hy), z + 62)
    def ball(c, r, col, sx=1, sy=1, sz=1, nu=18, nv=12):
        m.grid([[(c[0] + r * sx * sin(pi * i / nv) * cos(2 * pi * j / nu), c[1] + r * sy * sin(pi * i / nv) * sin(2 * pi * j / nu), c[2] + r * sz * cos(pi * i / nv)) for j in range(nu)] for i in range(nv + 1)], col)
    m.lathe((0, 0, 0), (0, 0, 1), [(0, 17), (8, 20), (26, 17), (37, 11)], P(.8), 16)      # body
    m.box((9, 14, 18), (12, 5, 22), P(1), yaw=.4, bev=1)
    for s in (-1, 1): m.tube([(4, s * 10, 6), (20, s * 11, 6), (30, s * 11, -4)], [8, 7.5, 7], P(.45), 10); m.box((34, s * 11, -8), (18, 12, 9), DARK, bev=3)
    ball(H(0, 0, 0), 25, SKIN, .96, .96, .95)
    for s in (-1, 1): ball(H(-1, s * 24, -2), 5.5, SKIN)
    # helmet
    rows = []
    for i in range(9):
        th = pi * .5 * i / 8 * 1.06
        rows.append([H(28.5 * sin(th) * cos(2 * pi * j / 24) - 1.5, 28.5 * sin(th) * sin(2 * pi * j / 24), 5 + 25 * cos(th)) for j in range(24)])
    m.grid(rows, P(1))
    br = [H((29 + (13 * max(0, cos(2 * pi * j / 28)) ** .7 if cos(2 * pi * j / 28) > 0 else 1.5)) * cos(2 * pi * j / 28) - 1.5, 29.5 * sin(2 * pi * j / 28), 5) for j in range(28)]
    m.tube([H(-1.5, 0, 3.6), H(-1.5, 0, 6.6)], 29.5, P(.85), 28)
    m.face([add(p, (0, 0, 1.4)) for p in br], P(.9), n=(0, 0, 1)); m.face([add(p, (0, 0, -1.2)) for p in br], P(.6), n=(0, 0, -1))
    for j in range(28): m.face([add(br[j], (0, 0, 1.4)), add(br[(j + 1) % 28], (0, 0, 1.4)), add(br[(j + 1) % 28], (0, 0, -1.2)), add(br[j], (0, 0, -1.2))], P(.8), n=norm(sub(br[j], H(0, 0, 5))))
    m.tube([H(-1.5 + 28.8 * sin(t), 0, 5 + 25.6 * cos(t)) for t in [(-1.45 + 2.9 * k / 12) for k in range(13)]], 3.2, P(.9), 8)
    # face
    def f(y, z, d=0.0):                                                                # a point on the front of the head
        return H(math.sqrt(max(24.4 ** 2 - y * y - z * z, 1)) + d, y, z)
    for s in (-1, 1):
        ball(f(s * 8.5, -2), 3.4, BLACK, .8, .9, 1.45 if mood != "cheer" else .55); ball(f(s * 8.5 + 1.2, .5, 2.4), 1.1, WHITE)
        dz = (2.2 if mood == "worry" else -1.0) * 1
        m.tube([f(s * 5, 6 + dz * .8, .8), f(s * 9, 6.5, .8), f(s * 12.5, 5.5 - dz, .8)], 1.0, HAIR, 6)
        ball(f(s * 14, -8, -.6), 3, (.9, .33, .25), .5, 1, .7)
    ball(f(0, -5.5, .8), 2.3, (.80, .45, .30))
    if mood == "worry": m.tube([f(-5, -14.5, .5), f(0, -11.5, .8), f(5, -14.5, .5)], 1.1, BLACK, 6)
    elif mood == "cheer": ball(f(0, -11.5, -.8), 5.2, (.35, .03, .03), .6, 1, .85)
    else: m.tube([f(-5.5, -10.5, .6), f(-2.5, -12.6, .8), f(2.5, -12.6, .8), f(5.5, -10.5, .6)], 1.1, BLACK, 6)
    # arms
    for s in (-1, 1):
        if mood == "drive": path = [(0, s * 15, 31), (12, s * 19, 20), (28, s * 11, 28)]
        elif mood == "worry": path = [(0, s * 15, 31), (-4, s * 36, 46), (-10, s * 33, 72)]
        else: path = [(0, s * 15, 31), (2, s * 31, 48), (4, s * 38, 74)]
        m.tube(path, [6.5, 6, 5.5], P(.8), 10); ball(path[-1], 7.5, WHITE)
    return m

def arch():
    """half of a steel arch in front of the back wall, drawn slanted so that it reads as an arch from the side"""
    m = MB(); H0, D = 200, 215
    path = [(0, 6, H0 - 6)] + [(62 * (1 - cos(t)) ** .9, -D * sin(t), 118 + (H0 - 124) * cos(t)) for t in [pi / 2 * k / 9 for k in range(1, 10)]] + [(62, -D, 24)]
    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]; v = sub(b, a); L = math.sqrt(dot(v, v)) + 2.5
        u = norm(v); xx = norm(sub((1, 0, 0), mul(u, u[0]))); nn = cross(u, xx); c = mul(add(a, b), .5)
        for off, w, h, col in ((-9, 27, 5, P(1)), (9, 27, 5, P(1)), (0, 6, 18, P(.7))):   # I-beam: two flanges and a web
            o = add(c, mul(nn, off)); X, N, U = mul(xx, w / 2), mul(nn, h / 2), mul(u, L / 2)
            for n, p, q in ((X, N, U), (N, X, U), (U, X, N)):
                for s in (-1, 1): m.face([add(add(add(o, mul(n, s)), mul(p, i)), mul(q, j)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col, .45, 0, norm(mul(n, s)))
    m.box((62, -D, 22), (52, 40, 8), P(.8), bev=2); m.box((0, 4, H0 - 2), (40, 14, 6), P(.8), bev=1)
    return m

def jack():
    """the lift of the machine that pushes the arch up; as high as the arch, the C++ scales both"""
    m = MB(); Y = (.95, .62, .06)
    m.box((0, 0, 6), (44, 34, 12), DARK, bev=2); m.cyl((0, 0, 8), (0, 0, 108), 12, Y, 14); m.cyl((0, 0, 104), (0, 0, 116), 14.5, DARK, 14)
    m.cyl((0, 0, 110), (0, 0, 186), 6.5, (.78, .80, .84), 12); m.box((26, 0, 188), (92, 30, 9), P(.9), bev=2)
    return m

def lamp():
    m = MB(); m.box((0, 0, 14), (14, 14, 5), DARK, bev=1); m.lathe((0, 0, -12), (0, 0, 1), [(0, 4), (4, 8.5), (18, 8.5), (24, 6)], (1, .78, .36), 14, em=.42)
    for k in range(4): a = k * pi / 2 + .7; m.cyl((9.5 * cos(a), 9.5 * sin(a), -12), (9.5 * cos(a), 9.5 * sin(a), 12), 1.2, DARK, 6)
    for z in (-6, 4): m.torus((0, 0, z), (0, 0, 1), 9.5, 1.1, DARK, 16, 6)
    return m

def rock(seed, col, r=50): m = MB(); m.blob((0, 0, 0), r, col, .30, .014, seed, 9, 6, flat=True, squash=.88); return m

TILE = 1200.0                                            # the ground is laid in tiles of this length, one after the other
X1 = 1800.0                                              # the mountain ends here in the meshes of the exit
FL, CE, DEP = 42.0, 246.0, 250.0                          # floor, ceiling, depth of the tunnel; a lane is 300 high
def wave(x, s, a):                                        # uneven line that repeats after one tile
    return a * sum(w * sin(2 * pi * k * x / TILE + s * 2.3 + k * k * 1.7) for k, w in ((2, .5), (5, .35), (9, .3), (16, .2), (27, .14)))

def section():
    """the cut through the ground of one lane, one tile: above and below the tunnel. slot 0 front, slot 1 inside (darker)"""
    f, b = MB(), MB(); n = 44; xs = [TILE * i / n for i in range(n + 1)]
    top = [CE + 8 + wave(x, 3, 9) for x in xs]; bot = [FL - 4 + wave(x, 8, 5) for x in xs]
    for i in range(n):
        x, y = xs[i], xs[i + 1]
        f.face([(x, 0, top[i]), (y, 0, top[i + 1]), (y, 0, 301), (x, 0, 301)], SOIL, n=(0, 1, 0))
        f.face([(x, 0, -1), (y, 0, -1), (y, 0, bot[i + 1]), (x, 0, bot[i])], SOIL, n=(0, 1, 0))
        rows = [(0, bot[i], bot[i + 1]), (-40, FL, FL), (-DEP, FL + 12, FL + 12)]                       # floor
        for (ya, a0, a1), (yb, b0, b1) in zip(rows, rows[1:]): f.face([(x, ya, a0), (y, ya, a1), (y, yb, b1), (x, yb, b0)], SOIL, n=(0, .5, .86))
        k = .35 * _j(i); f.face([(x, 0, top[i]), (y, 0, top[i + 1]), (y, -DEP, CE - 14), (x, -DEP, CE - 14)], SOIL, n=norm((k, .55, -.8)))
        for z0, z1 in ((FL, 112), (112, 180), (180, CE)):                                             # back wall, a little uneven
            d = [-DEP + wave(q, zz * .02 + 7, 11) for q, zz in ((x, z0), (y, z0), (y, z1), (x, z1))]
            pts = [(x, d[0], z0), (y, d[1], z0), (y, d[2], z1), (x, d[3], z1)]
            for t in ((0, 1, 2), (0, 2, 3)):
                q = [pts[c] for c in t]; nn = norm(cross(sub(q[1], q[0]), sub(q[2], q[0]))); nn = nn if nn[1] > 0 else mul(nn, -1); b.face(q, SOIL, n=nn)
    return [f, b]
def _j(i): return math.sin(i * 12.9898) * 43758.5453 % 2 - 1

def wall():
    """the end of the tunnel: round corners; x 0 = where the block of undug earth begins"""
    m = MB(); n = 18
    def cx(z):
        t = (z - (FL + CE) / 2) / ((CE - FL) / 2 + 8); return -62 * abs(t) ** 3.2 + 9 * fbm((z * .05, 2, 2), 6)
    zs = [FL - 8 + (CE - FL + 24) * k / n for k in range(n + 1)]
    for a, b in zip(zs, zs[1:]):
        m.face([(cx(a), .6, a), (3, .6, a), (3, .6, b), (cx(b), .6, b)], SOIL, n=(0, 1, 0))
        for k in range(4):
            y0, y1 = .6 - k * DEP / 4, .6 - (k + 1) * DEP / 4
            j = lambda z, y: cx(z) - (10 * abs(fbm((z * .03, y * .03, 9), 2)) + (abs(y) / DEP) ** 2 * 20 if y < 0 else 0)
            q = [(j(a, y0), y0, a), (j(b, y0), y0, b), (j(b, y1), y1, b), (j(a, y1), y1, a)]
            for t in ((0, 1, 2), (0, 2, 3)):
                p = [q[c] for c in t]; nn = norm(cross(sub(p[1], p[0]), sub(p[2], p[0]))); nn = nn if nn[0] < 0 else mul(nn, -1); m.face(p, SOIL, n=norm(add(nn, (0, .35, .1))))
    return m

def unit():
    m = MB(); m.face([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], SOIL, n=(0, 1, 0)); return m

def boulders(plug):
    """the rim of the mountain; plug = the part the tunnel breaks through"""
    m = MB(); rnd = random.Random(3)
    for k in range(9):
        z = 16 + k * 34; inside = FL + 8 < z < CE - 6
        if inside != plug: continue
        for y in (-8, -110, -200):
            c = (X1 + 4 + rnd.uniform(-12, 14), y, z + rnd.uniform(-8, 8)); m.blob(c, rnd.uniform(34, 46), mul((.36, .20, .10), rnd.uniform(.8, 1.15)), .26, .014, k * 3 + abs(y), 8, 6, flat=True, squash=.9)
    return m

def outside():
    """the valley right of the mountain: meadow, the new road, hills, clouds, the goal gate. Trees and houses are those of the
    board map and are put there by the C++"""
    m = MB(); x0, x1 = X1 - 10, X1 + 1500; GR = (.33, .60, .13)
    n = 30; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; h = [FL - 4 + 3 * fbm((x * .01, 1, 1), 2) for x in xs]
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        m.face([(a, 30, h[i]), (b, 30, h[i + 1]), (b, -620, FL + 40), (a, -620, FL + 40)], GR, n=(0, .3, .95))
        m.face([(a, 30, h[i] - 13), (b, 30, h[i + 1] - 13), (b, 30, h[i + 1]), (a, 30, h[i])], mul(GR, .7), n=(0, 1, 0))
        m.face([(a, 29, -1), (b, 29, -1), (b, 29, h[i + 1] - 12), (a, 29, h[i] - 12)], mul(SOIL, .8), n=(0, 1, 0))
    def gz(y): return FL + 2 + 40 * (30 - y) / 650
    def strip(xa, xb, ya, yb, up, col): m.face([(xa, ya, gz(ya) + up), (xb, ya, gz(ya) + up), (xb, yb, gz(yb) + up), (xa, yb, gz(yb) + up)], col, n=(0, .06, 1))
    strip(x0, x1, -18, -188, 2.0, (.30, .31, .34)); strip(x0, x1, -10, -20, 3.5, (.86, .86, .84)); strip(x0, x1, -186, -196, 3.5, (.86, .86, .84))   # road, kerbs
    for k in range(19): strip(x0 + 50 + k * 80, x0 + 92 + k * 80, -99, -107, 3.0, (.96, .96, .93))
    gx = X1 + 300                                                                       # goal gate over the road
    for y in (-6, -204):
        m.cyl((gx, y, gz(y)), (gx, y, 226), 7, WHITE, 12); m.cyl((gx, y, gz(y)), (gx, y, gz(y) + 26), 10, (.85, .12, .08), 12)
    for i in range(20):
        for j in range(4): m.box((gx, -200 + i * 10, 186 + j * 10), (6, 10, 10), WHITE if (i + j) % 2 else BLACK)
    for i in range(9):                                                                  # a big chequered flag on the far post, waving
        for j in range(6): m.box((gx - 14 - i * 11, -204 + 7 * sin(i * .8), 168 + j * 11 + 4 * sin(i * .8)), (11.3, 3, 11.3), WHITE if (i + j) % 2 else BLACK)
    m.lathe((gx, -204, 226), (0, 0, 1), [(0, 2), (4, 10), (12, 12), (20, 9), (24, 1)], (1, .72, .10), 14)
    return m

def fossil(kind):
    """things in the ground that the drill eats: flat, in front of the undug earth"""
    m = MB(); IV = (.80, .70, .50)
    if kind == 0:                                                                       # ammonite
        pts, rr = [], []
        for k in range(64): t = k / 63 * 2 * pi * 2.4; r = 5 + 34 * (k / 63) ** 1.25; pts.append((r * cos(t), 3, r * sin(t))); rr.append(1.5 + 9.5 * k / 63)
        m.tube(pts, rr, IV, 8)
        for k in range(10, 64, 3): p, r = pts[k], rr[k]; m.blob((p[0], p[1] + r * .55, p[2]), r * .5, mul(IV, .72), .1, .02, k, 6, 4, flat=True)
    elif kind == 1:                                                                     # bone
        a, b = (-36, 3, -14), (36, 3, 14); m.cyl(a, b, 7.5, IV, 12)
        for c, s in ((a, -1), (b, 1)):
            for d in (-1, 1): m.blob((c[0] + s * 5 - d * 4, 4, c[2] + d * 9 + s * 2), 11, mul(IV, 1.05), .06, .02, 3 + d + s, 10, 7)
    else:                                                                               # crystals
        for k, (x, L, r, a) in enumerate(((0, 44, 10, 0), (-15, 31, 8, -.42), (16, 33, 8, .40), (-28, 18, 6, -.8), (28, 19, 6, .85))):
            c = ((.25, .80, .95), (.62, .42, .95), (.35, .92, .72))[k % 3]; u = (sin(a), .12, cos(a)); o = (x * .5, 3, -20)
            m.cyl(o, add(o, mul(u, L * .72)), r, c, 6, em=.10); m.cyl(add(o, mul(u, L * .72)), add(o, mul(u, L)), r, mul(c, 1.15), 6, r2=.6, em=.16)
    return m

_outside = outside
def crack():
    m = MB(); rnd = random.Random(5)
    for x, z, L, a in ((0, 246, 62, 1.45), (-26, 247, 44, 1.95), (30, 246, 40, 1.0)):
        w = 6.0
        for k in range(5):
            a2 = a + rnd.uniform(-.55, .55); nx, nz = x + cos(a2) * L / 5 * 1.3, z + sin(a2) * L / 5 * 1.3
            px, pz, w2 = sin(a2), -cos(a2), w * .74
            m.face([(x - px * w, 1.6, z - pz * w), (x + px * w, 1.6, z + pz * w), (nx + px * w2, 1.6, nz + pz * w2), (nx - px * w2, 1.6, nz - pz * w2)], (.025, .012, .006), n=(0, 1, 0)); x, z, w = nx, nz, w2
    return m

def pile():
    m = MB(); rnd = random.Random(9)
    m.blob((0, -40, 0), 78, mul(SOIL, 1.0), .22, .012, 4, 14, 9, flat=True, squash=1.15, floor=0)
    for k in range(11): m.blob((rnd.uniform(-84, 60), rnd.uniform(-40, 30), rnd.uniform(4, 60) * (1 if k % 2 else .3)), rnd.uniform(9, 19), mul((.36, .22, .12), rnd.uniform(.7, 1.2)), .25, .03, k, 8, 5, flat=True)
    return m

def meshes():
    pm = ["M_TD_Paint"]; so = ["M_TD_Soil"]
    for n, f in (("Body", body), ("Arm", arm), ("Drum", drum), ("Arch", arch), ("Lamp", lamp), ("Jack", jack), ("Outside", outside), ("Crack", crack), ("Pile", pile)): write("SM_TD_" + n, [f()], pm)
    for k in range(3): write("SM_TD_Fossil%d" % k, [fossil(k)], pm)
    write("SM_TD_Rim", [boulders(False)], pm); write("SM_TD_Plug", [boulders(True)], pm)
    for i, c in enumerate(((.36, .21, .11), (.30, .28, .27), (.22, .11, .05))): write("SM_TD_Rock%d" % i, [rock(i * 5 + 2, c)], pm)
    write("SM_TD_Section", section(), so * 2); write("SM_TD_Wall", [wall()], so); write("SM_TD_Unit", [unit()], ["M_TD_SoilCut"])

def view():
    """the picture of the valley (made by the user with Gemini) behind the exit"""
    texture("T_TD_View", "T_TD_View.png", False)
    n = "M_TD_View"; path = DST + n
    if EAL.does_asset_exist(path): m = unreal.load_asset(path); MEL.delete_all_material_expressions(m)
    else: m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, DST[:-1], unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("two_sided", True)
    t = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, 0); t.set_editor_property("texture", unreal.load_asset(DST + "T_TD_View"))
    say("view", MEL.connect_material_property(t, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)); MEL.recompile_material(m); EAL.save_asset(path, False)

def intro(): texture("T_TunnelDigIntro", "T_TunnelDigIntro.png", True)

def texture(name, file, ui):
    t = unreal.AssetImportTask(); src = os.path.abspath(os.path.join(HERE, "../../../Saved/ChatRoles/intro_art/" + file))
    for k, v in (("filename", src), ("destination_path", DST[:-1]), ("destination_name", name), ("automated", True), ("replace_existing", True), ("save", False)): t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = unreal.load_asset(DST + name)
    x.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7); x.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    if ui: x.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    say("texture", EAL.save_asset(DST + name, False), x.blueprint_get_size_x())

def level():
    path = DST + "Lvl_TunnelDig"; les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not EAL.does_asset_exist(path): say("new level", les.new_level(path))
    else: les.load_level(path)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    gm = unreal.load_class(None, "/Script/doboroku_dev.DoborokuTunnelGameMode")
    w.get_world_settings().set_editor_property("default_game_mode", gm); say("game mode", gm)
    say("level saved", unreal.EditorLoadingAndSavingUtils.save_packages([w.get_outermost()], False))

try:
    what = os.environ.get("TD_ONLY", "materials,meshes,level").split(",")
    for w in what: globals()[w]() if w in ('materials', 'meshes', 'level', 'intro', 'view') else write('SM_TD_' + w.capitalize(), [globals()['_' + w]()], ['M_TD_Paint'])
except Exception: say(traceback.format_exc())
open(os.path.join(unreal.Paths.project_saved_dir(), "ChatRoles/minigame4/assets_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))
