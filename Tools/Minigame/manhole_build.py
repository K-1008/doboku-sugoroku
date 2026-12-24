"""Sewer game, opening: lid as a real model with its own picture, road with zebra crossing, camera high enough to see all of the lid,
lid closed for half a second before it slides away (user 2026-12-24). In an editor: -ExecutePythonScript, switch -basesave."""
import math, os, sys
import unreal
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
for d in ('Tools/Minigame', 'Tools/BridgeInspection'): sys.path.insert(0, os.path.join(ROOT, d))
import pipe_next_meshes as G
import gb
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
ME, EAL, BEL, BS = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary, unreal.BlueprintService
D = '/Game/MiniGames/PipeCleaner/Next/'
AT = unreal.AssetToolsHelpers.get_asset_tools()


def textures():
    for n in ('T_ManholeLid', 'T_ManholeRoad'):
        t = unreal.AssetImportTask(); t.filename = ROOT + 'SourceArt/UI/Manhole/%s.png' % n; t.destination_path, t.destination_name = D[:-1], n
        t.automated, t.save, t.replace_existing = True, False, True
        AT.import_asset_tasks([t]); a = unreal.load_asset(D + n); EAL.save_asset(D + n, False); P('TEX', n, a.blueprint_get_size_x())


def material(name, tex, road):
    m = unreal.load_asset(D + name) if EAL.does_asset_exist(D + name) else AT.create_asset(name, D[:-1], unreal.Material, unreal.MaterialFactoryNew())
    ME.delete_all_material_expressions(m)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED if road else unreal.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    mk = lambda c, x, y: ME.create_material_expression(m, c, x, y)

    def cust(code, ins, y, typ):
        e = mk(unreal.MaterialExpressionCustom, -700, y); L = []
        for n, _ in ins:
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
        e.set_editor_property('inputs', L); e.set_editor_property('code', code); e.set_editor_property('output_type', typ)
        for n, s in ins: ME.connect_material_expressions(s, '', e, n)
        return e
    F1, F2 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT2
    wp, op = mk(unreal.MaterialExpressionWorldPosition, -1000, 0), mk(unreal.MaterialExpressionObjectPositionWS, -1000, 150)
    k = 3200.0 if road else 720.0
    uv = cust('float2 d=WP.xy-OP.xy; return float2(0.5+d.y/%.1f, 0.5-d.x/%.1f);' % (k, k), [('WP', wp), ('OP', op)], 0, F2)   # picture upright for the camera: right = +Y, up = +X
    t = mk(unreal.MaterialExpressionTextureSampleParameter2D, -400, 0); t.set_editor_property('parameter_name', 'Tex'); t.set_editor_property('texture', unreal.load_asset(D + tex))
    ME.connect_material_expressions(uv, '', t, 'UVs')
    br = mk(unreal.MaterialExpressionScalarParameter, -400, 300); br.set_editor_property('parameter_name', 'Bright'); br.set_editor_property('default_value', 0.9 if road else 1.15)
    mu = mk(unreal.MaterialExpressionMultiply, -150, 0); ME.connect_material_expressions(t, 'RGB', mu, 'A'); ME.connect_material_expressions(br, '', mu, 'B')
    MP = unreal.MaterialProperty
    ME.connect_material_property(mu, '', MP.MP_EMISSIVE_COLOR)      # unlit: the lamp straight above burnt the lid out; light and shade are in the picture
    if road: ME.connect_material_property(cust('return length(WP.xy-OP.xy)>345.0?1:0;', [('WP', wp), ('OP', op)], 300, F1), '', MP.MP_OPACITY_MASK)
    ME.recompile_material(m); EAL.save_asset(D + name, False); P('MAT', name)


def lid():
    """disc of 100 x 100 like the plane it replaces (the actor scales x and y by 7.2, z by 1): thick rim, slightly raised middle"""
    m = G.MB(); s = 64
    ring = lambda r, z: [(math.cos(2 * math.pi * j / s) * r, math.sin(2 * math.pi * j / s) * r, z) for j in range(s)]
    col = (0.2, 0.2, 0.2)
    top = [m.vert(p, (0, 0, 1), col) for p in ring(47.4, 34)]; c = m.vert((0, 0, 34), (0, 0, 1), col)
    for j in range(s): m.tri(c, top[j], top[(j + 1) % s])
    for (r0, z0), (r1, z1) in (((47.4, 34), (48, 30)), ((48, 30), (48, 0))):
        a, b = [[m.vert(p, G.norm((p[0], p[1], 0)), col) for p in ring(r, z)] for r, z in ((r0, z0), (r1, z1))]
        for j in range(s): m.quad(a[j], a[(j + 1) % s], b[(j + 1) % s], b[j])
    G.write('SM_ManholeLid', [m], ['M_ManholeLid'])


def level():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(D + 'Lvl_PipeCleaner_Next')
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        n = a.get_actor_label()
        if n not in ('PN_IntroLid', 'PN_IntroGround', 'PN_IntroLight'): continue
        a.modify()
        if n == 'PN_IntroLight': a.set_actor_location(unreal.Vector(6300, 0, 4700), False, False); a.point_light_component.set_editor_property('intensity', 12000.0); continue
        c = a.static_mesh_component
        if n == 'PN_IntroLid': c.set_static_mesh(unreal.load_asset(D + 'SM_ManholeLid')); c.set_material(0, unreal.load_asset(D + 'M_ManholeLid'))
        else: c.set_material(0, unreal.load_asset(D + 'M_ManholeRoad'))
        P(n, c.static_mesh.get_name(), [m.get_name() for m in c.get_materials()])
    P('SAVED level', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())


def timing():
    bp, g = D + 'BP_GS_PipeCleaner_Next', 'UpdateManholeIntro'
    ids = {n.node_id[:6]: n.node_id for n in BS.get_nodes_in_graph(bp, g)}
    pin = lambda k, p, v: P(k, p, v, BS.set_node_pin_value(bp, g, ids[k], p, v))
    pin('BA1F21', 'InRangeA', '0.22'); pin('BA1F21', 'InRangeB', '0.50')       # lid: closed for half a second
    pin('9E5D6E', 'InRangeA', '0.33')                                          # camera goes down when the hole is open
    B = gb.G(bp, g)
    x = B.m('FInterpEaseInOut', A=6085.0, B=6240.0, Alpha=gb.N(B, ids['9E5D6E'])['ReturnValue'], Exponent=1.7)
    B.wire(gb.N(B, ids['1FD57B']), {'X': x.o()})
    P(gb.report(B.run(layout=False)))
    a = unreal.load_asset(bp); BEL.compile_blueprint(a)
    unreal.get_default_object(unreal.load_object(None, bp + '.BP_GS_PipeCleaner_Next_C')).set_editor_property('IntroTopZ', 4750.0)
    BEL.compile_blueprint(a); P('SAVED bp', EAL.save_asset(bp, False), [(p.pin_name, p.default_value, list(p.connections)) for p in BS.get_node_details(bp, g, ids['1FD57B']).input_pins])


def tidy():
    bp, g = D + 'BP_GS_PipeCleaner_Next', 'UpdateManholeIntro'
    for n in BS.get_nodes_in_graph(bp, g):
        o = BS.get_node_details(bp, g, n.node_id)
        if any(p.pin_name == 'A' and p.default_value.startswith('6085') for p in o.input_pins) and not any(p.connections for p in o.output_pins): P('DELETED unused node', n.node_title, BS.delete_node(bp, g, n.node_id))
    a = unreal.load_asset(bp); BEL.compile_blueprint(a); P('SAVED bp', EAL.save_asset(bp, False))


STEPS = dict(textures=textures, road=lambda: material('M_ManholeRoad', 'T_ManholeRoad', True), cover=lambda: material('M_ManholeLid', 'T_ManholeLid', False), lid=lid, timing=timing, level=level, tidy=tidy)
for k in ('road', 'cover'): STEPS[k]()      # first time: textures cover road lid timing level
