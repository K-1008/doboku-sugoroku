"""Own simple models, made in Python (user 2026-12-24): snowy fir, snowball, concrete pipe, sliding gate, water barrier for the race;
barricade with blinking lamps for the town. One opaque material with vertex colours for all of them, so they cost no texture memory.
Commandlet: nothing = build in memory and print, "-basesave" = write the meshes and put them into BP_RaceObstacle / BP_RaceRoad."""
import math, os, random, sys
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipe_next_meshes as G
from pipe_next_meshes import MB, fbm, noise, pi, sin, cos, add, mul, norm

P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
ME, EAL, BEL = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary
SAVE = '-basesave' in unreal.SystemLibrary.get_command_line()
RACE, TOWN = '/Game/Prototype/RaceSwap/', '/Game/Doboroku/Props/'
MAT = 'M_RaceProp'
SNOW, SHADE = (0.86, 0.91, 0.97), (0.55, 0.68, 0.86)
ORANGE, WHITE, YEL, BLACK, STEEL = (0.90, 0.20, 0.02), (0.84, 0.84, 0.82), (0.92, 0.56, 0.02), (0.018, 0.018, 0.02), (0.42, 0.44, 0.46)


# ------------------------------------------------------------------------------------------------ material
def material():
    p = RACE + MAT
    m = unreal.load_asset(p) if EAL.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(MAT, RACE[:-1], unreal.Material, unreal.MaterialFactoryNew())
    ME.delete_all_material_expressions(m)
    mk = lambda c, x, y: ME.create_material_expression(m, c, x, y)
    e = mk(unreal.MaterialExpressionCustom, -400, 0)
    ins = []
    for n in ('VC', 'UV', 'WP', 'T', 'OP'):
        i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    e.set_editor_property('inputs', ins)
    out = unreal.CustomOutput(); out.set_editor_property('output_name', 'Emis'); out.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    e.set_editor_property('additional_outputs', [out])
    e.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    # uv.y = glow; the lamps of one actor blink together, two actors do not
    e.set_editor_property('code', 'float3 c=pow(max(VC.rgb,0.0),2.2); float on=step(0.5,frac(T*0.8+frac(dot(OP.xy,float2(0.0137,0.0071))))); Emis=c*UV.y*(0.15+9.0*on); return c;')
    for n, c, pin in (('VC', unreal.MaterialExpressionVertexColor, ''), ('UV', unreal.MaterialExpressionTextureCoordinate, ''), ('WP', unreal.MaterialExpressionWorldPosition, ''),
                      ('T', unreal.MaterialExpressionTime, ''), ('OP', unreal.MaterialExpressionObjectPositionWS, '')):
        s = mk(c, -900, len(n) * 60); ME.connect_material_expressions(s, pin, e, n)
    uv = mk(unreal.MaterialExpressionTextureCoordinate, -900, 400); k = mk(unreal.MaterialExpressionComponentMask, -650, 400)
    for a, v in (('r', True), ('g', False), ('b', False), ('a', False)): k.set_editor_property(a, v)
    ME.connect_material_expressions(uv, '', k, '')
    MP = unreal.MaterialProperty
    ME.connect_material_property(e, '', MP.MP_BASE_COLOR); ME.connect_material_property(e, 'Emis', MP.MP_EMISSIVE_COLOR); ME.connect_material_property(k, '', MP.MP_ROUGHNESS)
    ME.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    ME.recompile_material(m)
    if SAVE: EAL.save_asset(p, False)
    P('material', m.get_name())


def puddle():
    """same edge as before (the edge is what a machine touches); the water now shows sky, clouds, rings of drops and a wet rim"""
    m = unreal.load_asset(RACE + 'M_RacePuddle')
    ME.delete_all_material_expressions(m)
    mk = lambda c, x, y: ME.create_material_expression(m, c, x, y)
    EDGE = 'float2 p=UV*2-1; float a=atan2(p.y,p.x); float r=length(p)/(0.80+0.07*sin(a*3+1)+0.05*sin(a*5+2)+0.03*sin(a*9)); '
    uv, t = mk(unreal.MaterialExpressionTextureCoordinate, -900, 0), mk(unreal.MaterialExpressionTime, -900, 120)
    col = mk(unreal.MaterialExpressionVectorParameter, -900, 220); col.set_editor_property('parameter_name', 'Color'); col.set_editor_property('default_value', unreal.LinearColor(0.05, 0.04, 0.03, 1))
    ro = mk(unreal.MaterialExpressionScalarParameter, -900, 420); ro.set_editor_property('parameter_name', 'Rough'); ro.set_editor_property('default_value', 0.12)
    F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3

    def cust(code, ins, y, typ):
        e = mk(unreal.MaterialExpressionCustom, -450, y); L = []
        for n, _ in ins:
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
        e.set_editor_property('inputs', L); e.set_editor_property('code', code); e.set_editor_property('output_type', typ)
        for n, s in ins: ME.connect_material_expressions(s, '', e, n)
        return e
    MP = unreal.MaterialProperty
    ME.connect_material_property(cust(EDGE + 'return r<1?1:0;', [('UV', uv)], 0, F1), '', MP.MP_OPACITY_MASK)
    ME.connect_material_property(cust(EDGE + 'float w=smoothstep(0.86,0.90,r); return lerp(C*0.8, C*1.15, w);', [('UV', uv), ('C', col)], 200, F3), '', MP.MP_BASE_COLOR)
    ME.connect_material_property(cust(EDGE + 'return lerp(R,0.55,smoothstep(0.86,0.90,r));', [('UV', uv), ('R', ro)], 420, F1), '', MP.MP_ROUGHNESS)
    sky = EDGE + '''float in1=1-smoothstep(0.80,0.88,r); float2 q=p*2.2+float2(T*0.03,0);
float n=sin(q.x*2.1+1.3*sin(q.y*1.7))*sin(q.y*2.6+1.1*sin(q.x*1.9)); float cl=smoothstep(-0.2,0.9,n);
float g=0; for(int k=0;k<3;k++){ float2 c0=float2(0.45*sin(k*2.4+0.7),0.42*cos(k*2.9)); float ph=frac(T*0.45+k*0.37); float d=length(p-c0); g+=(1-ph)*smoothstep(0.03,0.0,abs(d-ph*0.42)); }
float edge=smoothstep(0.70,0.84,r)*in1; float look=0.30+0.70*pow(1-saturate(V.z),2);
return in1*look*(lerp(float3(0.10,0.22,0.38),float3(0.24,0.36,0.50),cl)+g*0.30+edge*0.16);'''
    ME.connect_material_property(cust(sky, [('UV', uv), ('T', t), ('V', mk(unreal.MaterialExpressionCameraVectorWS, -900, 560))], 620, F3), '', MP.MP_EMISSIVE_COLOR)
    ME.recompile_material(m)
    if SAVE: EAL.save_asset(RACE + 'M_RacePuddle', False)
    P('puddle ok')


# ------------------------------------------------------------------------------------------------ models
def fir():
    """height 575, width about 330, like SM_Fir_02: four skirts of branches, snow lying on top of each"""
    m = MB()
    m.tube([(0, 0, -8), (0, 0, 130)], [19, 13], (0.13, 0.075, 0.04), 7, 0.9)
    seg = 24
    for i, (z0, z1, R) in enumerate(((62, 268, 165), (180, 372, 132), (292, 466, 98), (394, 573, 62))):
        def pt(q, j, dz=0.0):
            t = 2 * pi * (j / seg) + i * 0.4
            tip = 1.0 + (0.13 if j % 2 == 0 else -0.10) * min(1.0, q * 1.4) + 0.10 * noise((cos(t) * 2, sin(t) * 2, i), 3)
            r = max(R * q * tip, 1.2)
            z = z1 + (z0 - z1) * q ** 0.82 - (13 if j % 2 == 0 else -5) * q * q + dz
            return (cos(t) * r, sin(t) * r, z)

        def col(p, n):
            q = math.hypot(p[0], p[1]) / R
            k = q + 0.24 * noise((p[0] / 26, p[1] / 26, i * 3), 7)
            if k < 0.78:
                s = min(1.0, max(0.0, 0.5 + 0.6 * noise((p[0] / 40, p[1] / 40, 2), 9)))
                return tuple(a + (b - a) * s * 0.45 for a, b in zip(SNOW, SHADE)), 0.75
            return (0.035, 0.135, 0.075), 0.85
        m.grid([[pt(q, j) for j in range(seg)] for q in (0.0, 0.30, 0.58, 0.80, 1.0)], col)
        # the dark side under the branches
        m.grid([[pt(1.0, j, -1) for j in range(seg)], [(cos(2 * pi * j / seg) * R * 0.25, sin(2 * pi * j / seg) * R * 0.25, z0 + 34) for j in range(seg)]], (0.014, 0.052, 0.032), 0.95)
    m.blob((0, 0, 566), 9, SNOW, 0.15, 0.1, 3, 8, 5, 0.75)
    return m


def ball():
    """radius 50; rolled snow: bands, clods, a few bits of grass and earth it picked up"""
    m = MB()

    def col(p, n):
        band = 0.5 + 0.5 * sin(p[0] * 0.26 + 2.2 * fbm((p[1] / 30, p[2] / 30, 1), 4))
        s = min(1.0, max(0.0, 0.55 * band + 0.7 * fbm((p[0] / 22, p[1] / 22, p[2] / 22), 5)))
        return tuple(a + (b - a) * s * 0.8 for a, b in zip(SNOW, SHADE)), 0.8
    rows = []
    for i in range(17):
        th = pi * i / 16; row = []
        for j in range(26):
            f = 2 * pi * j / 26
            d = (cos(th), sin(th) * cos(f), sin(th) * sin(f))        # poles on x = the axis it rolls round
            k = 47.5 + 1.6 * sin(d[0] * 13) + 5.5 * fbm(mul(d, 2.6), 6)
            row.append(mul(d, k))
        rows.append(row)
    m.grid(rows, col)
    rnd = random.Random(5)
    for i in range(16):
        d = norm((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        m.blob(mul(d, 46), rnd.uniform(5, 8), SNOW if i % 3 else (0.72, 0.81, 0.93), 0.3, 0.1, i, 7, 5, 0.8)
    return m


def pipe():
    """hollow concrete sewer pipe with a socket: length 600, outside 260; stands along z. The component scales by 2.6 2.6 6"""
    m = MB()

    def con(k):
        def col(p, n):
            g = 1.0 + 0.30 * fbm((p[0] / 60, p[1] / 60, p[2] / 60), 3) + (0.10 if abs(p[2] % 150 - 75) > 72 else 0)
            return tuple(c * k * g for c in (0.40, 0.385, 0.36)), 0.9
        return col
    ring = lambda r, z, s=28: [(cos(2 * pi * j / s) * r, sin(2 * pi * j / s) * r, z) for j in range(s)]
    out = [(127, -300), (127, -150), (127, 0), (127, 150), (127, 196)]
    m.grid([ring(r, z) for r, z in out], con(1.0))
    m.grid([ring(127, 196), ring(146, 214)], con(0.9))
    m.grid([ring(146, 214), ring(146, 300)], con(1.06))
    for z, a, b, sg in ((-300, 127, 100, -1), (300, 146, 116, 1)):       # the ends: flat rings
        A, B = [[m.vert(q, (0, 0, sg), (0.50, 0.48, 0.45), 0.9) for q in ring(r, z)] for r in (a, b)]
        for j in range(28): m.quad(A[j], A[(j + 1) % 28], B[(j + 1) % 28], B[j])
    I = []                                                                # the inside, darker towards the middle
    for r, z, k in ((116, 300, 0.30), (114, 235, 0.16), (100, 225, 0.12), (100, 0, 0.03), (100, -225, 0.12), (100, -300, 0.30)):
        I.append([m.vert(q, norm((-q[0], -q[1], 0)), (k * 0.9, k * 0.86, k * 0.8), 0.95) for q in ring(r, z)])
    for a, b in zip(I, I[1:]):
        for j in range(28): m.quad(a[j], a[(j + 1) % 28], b[(j + 1) % 28], b[j])
    s = (2.6, 2.6, 6.0)
    m.v = [tuple(c / k for c, k in zip(p, s)) for p in m.v]
    m.n = [norm(tuple(c * k for c, k in zip(n, s))) for n in m.n]
    return m


def stripes(m, x0, x1, z0, z1, y, a, b, n, lean=0.0, ro=0.45):
    """board of slanting stripes, both sides"""
    w = (x1 - x0) / n
    m.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, 2 * y - 1.0, z1 - z0), b, ro=ro)
    for i in range(n):
        if i % 2: continue
        for sg in (-1, 1):
            q = [(x0 + i * w, z0), (x0 + (i + 1) * w, z0), (x0 + (i + 1) * w + lean, z1), (x0 + i * w + lean, z1)]
            m.face([(min(max(x, x0), x1), sg * y, z) for x, z in q], a, ro, 0.0, (0, sg, 0))


def gate():
    """one 268 wide piece of the sliding gate (k = 2.6): steel frame on wheels, orange cross, warning board"""
    m = MB()
    m.box((0, 0, 40), (268, 26, 20), STEEL, ro=0.4)
    for x in (-88, 88):
        m.lathe((x, -13, 19), (0, 1, 0), [(0, 19), (26, 19)], (0.05, 0.05, 0.055), 14, 0.6)
        m.lathe((x, -14.5, 19), (0, 1, 0), [(0, 9), (29, 9)], STEEL, 10, 0.35)
    m.box((0, 0, 243), (268, 18, 16), ORANGE, ro=0.4)
    for x in (-126, 126): m.box((x, 0, 146), (16, 18, 190), ORANGE, ro=0.4)
    for s in (-1, 1): m.tube([(s * 118, 3 * s, 54), (-s * 118, 3 * s, 232)], 6, WHITE, 8, 0.4)
    stripes(m, -118, 118, 118, 168, 12, YEL, BLACK, 7, 24)
    return m


def barrier():
    """268 x 250: plastic water barrier, red and white, that closes the road beside the gate"""
    m = MB()
    prof = [(36, 0), (36, 34), (20, 84), (17, 232), (10, 246)]
    n = 4
    for i in range(n):
        x0, x1, c = -132 + 66 * i, -132 + 66 * (i + 1), (0.80, 0.045, 0.03) if i % 2 == 0 else WHITE
        for sg in (-1, 1):
            for (a, z0), (b, z1) in zip(prof, prof[1:]):
                l = norm((0, sg * (z1 - z0), a - b))
                m.face([(x0, sg * a, z0), (x1, sg * a, z0), (x1, sg * b, z1), (x0, sg * b, z1)], c, 0.4, 0.0, l)
        m.face([(x0, -10, 246), (x1, -10, 246), (x1, 10, 246), (x0, 10, 246)], c, 0.4, 0.0, (0, 0, 1))
    for x, s in ((-132, -1), (132, 1)):
        m.face([(x, -a, z) for a, z in prof] + [(x, a, z) for a, z in reversed(prof)], (0.6, 0.04, 0.03) if s < 0 else (0.7, 0.7, 0.68), 0.5, 0.0, (s, 0, 0))
    for sg in (-1, 1): m.box((0, sg * 19, 170), (228, 4, 20), (0.95, 0.75, 0.10), ro=0.25)
    return m


def blink():
    """barricade for road works, 180 x 105: two striped boards on yellow legs, two red lamps that blink"""
    m = MB()
    for x in (-72, 72):
        for s in (-1, 1): m.tube([(x, s * 26, 0), (x, s * 3, 96)], 2.6, YEL, 7, 0.4)
        m.tube([(x, -19, 28), (x, 19, 28)], 1.8, YEL, 6, 0.4)
        m.box((x, 0, 97), (9, 9, 6), BLACK, ro=0.5)
        rows = [[(x + cos(2 * pi * j / 12) * r, sin(2 * pi * j / 12) * r, z) for j in range(12)] for r, z in ((6.5, 100), (7, 106), (5.6, 112), (2.5, 115.5), (0.2, 116))]
        m.grid(rows, (0.95, 0.05, 0.02), 0.25, 0.9)
    for z0, z1 in ((64, 88), (34, 52)): stripes(m, -90, 90, z0, z1, 5.5, ORANGE, WHITE, 9, 12)
    for x in (-72, 72): m.blob((x, 0, 7), 15, (0.33, 0.35, 0.30), 0.18, 0.05, int(x), 10, 6, 0.95, 0.5)     # sand bags on the feet
    return m


MODELS = {'SM_RaceFirSnow': (fir, 1.0, RACE), 'SM_RaceSnowBall': (ball, 1.0, RACE), 'SM_RacePipe': (pipe, 1.0, RACE), 'SM_RaceGate': (gate, 2.6, RACE),
          'SM_RaceBarrier': (barrier, 2.6, RACE), 'SM_TownBlinkFence': (blink, 1.0, TOWN)}


def build(only=None):
    save = G.EAL.save_asset
    for n, (f, k, d) in MODELS.items():
        if only and n not in only: continue
        G.NEXT = d
        m = f()
        if SAVE: 
            sm = G.write(n, [m], [], k); sm.set_material(0, unreal.load_asset(RACE + MAT)); EAL.save_asset(d + n, False)
            b = sm.get_bounding_box(); P('SAVED', n, sm.get_num_triangles(0), [round(v) for v in b.min.to_tuple() + b.max.to_tuple()])
        else: P(n, len(m.t))


def use():
    """puts them into the two Blueprints of the race; sizes and hits of the obstacles stay as they are"""
    mat = unreal.load_asset(RACE + MAT); L = lambda n: unreal.load_asset(RACE + n)
    bp = RACE + 'BP_RaceObstacle'
    cdo = unreal.get_default_object(unreal.load_object(None, bp + '.BP_RaceObstacle_C'))
    me, ma = list(cdo.get_editor_property('MeshOf')), list(cdo.get_editor_property('MatOf'))
    for i, a in ((4, None), (5, None), (6, L('SM_RaceSnowBall')), (36, L('SM_RacePipe')), (37, None), (39, None)):
        me[i] = a
        if a: ma[i] = mat
    cdo.set_editor_property('MeshOf', me); cdo.set_editor_property('MatOf', ma)
    comp = {}
    for c in (unreal.InstancedStaticMeshComponent,):
        for o in unreal.ObjectIterator(c):
            comp[o.get_path_name()] = o
    unreal.load_asset(RACE + 'BP_RaceRoad')
    for o in unreal.ObjectIterator(unreal.InstancedStaticMeshComponent): comp[o.get_path_name()] = o
    for (b, n), sm in {('BP_RaceObstacle', 'Pan'): 'SM_RaceGate', ('BP_RaceObstacle', 'Fix'): 'SM_RaceBarrier', ('BP_RaceRoad', 'Fir'): 'SM_RaceFirSnow'}.items():
        t = [o for k, o in comp.items() if k.startswith(RACE + b + '.') and k.endswith('.' + n + '_GEN_VARIABLE') or k.endswith(':' + n + '_GEN_VARIABLE') and k.startswith(RACE + b + '.')]
        P(b, n, len(t))
        for o in t:
            o.set_editor_property('static_mesh', L(sm)); o.set_editor_property('override_materials', [mat])
    for b in ('BP_RaceObstacle', 'BP_RaceRoad'):
        a = unreal.load_asset(RACE + b); BEL.compile_blueprint(a); P('SAVED', b, EAL.save_asset(RACE + b, False))
    cdo = unreal.get_default_object(unreal.load_object(None, bp + '.BP_RaceObstacle_C'))
    P('MeshOf', [(i, x.get_name()) for i, x in enumerate(cdo.get_editor_property('MeshOf')) if x and x.get_path_name().startswith(RACE)])


if __name__ == '__main__' or True:
    if SAVE: material(); puddle()
    ONLY = '-ballonly' in unreal.SystemLibrary.get_command_line()
    build(['SM_RaceSnowBall'] if ONLY else None)
    if SAVE and not ONLY: use()
