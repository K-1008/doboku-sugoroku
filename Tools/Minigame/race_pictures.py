"""Puts the user's seven Gemini pictures (gemini_art_1224.py) into the game: floors, signs, flags of the race; fence and arrow board for the town.
In an editor: -ExecutePythonScript, switch -basesave.  Steps can be chosen with -steps=floors,signs"""
import os, re, sys
import unreal
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
for d in ('Tools/Minigame', 'Tools/BridgeInspection', 'Tools/UI'): sys.path.insert(0, os.path.join(ROOT, d))
import pipe_next_meshes as G
import gb
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
ME, EAL, BEL, BS, WS = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary, unreal.BlueprintService, unreal.WidgetService
RACE, TOWN = '/Game/Prototype/RaceSwap/', '/Game/Doboroku/Props/'
AT = unreal.AssetToolsHelpers.get_asset_tools()
LC = unreal.LinearColor
SURF = ('Mud', 'Gravel', 'Asphalt', 'Snow')
TEX = {n: RACE for n in ('T_RaceRoad', 'T_RaceRoad_N', 'T_RaceSnowRoad', 'T_RaceSnowRoad_N', 'T_RacePlate', 'T_RacePlateSign', 'T_RaceFlagMark') + tuple('T_RaceIcon_' + s for s in SURF)}
TEX.update({'T_TownFence': TOWN, 'T_TownArrow': TOWN})
L = lambda n: unreal.load_asset(RACE + n)


def textures(names=None):
    for n, d in TEX.items():
        if names and n not in names: continue
        t = unreal.AssetImportTask(); t.filename = ROOT + 'SourceArt/UI/Race1224/%s.png' % n; t.destination_path, t.destination_name = d[:-1], n
        t.automated, t.save, t.replace_existing = True, False, True
        AT.import_asset_tasks([t]); a = unreal.load_asset(d + n)
        if n.endswith('_N'):
            a.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property('srgb', False)
        elif n == 'T_RaceFlagMark':
            a.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE); a.set_editor_property('srgb', False)
        EAL.save_asset(d + n, False); P('TEX', n, a.blueprint_get_size_x(), a.blueprint_get_size_y())


def flagmark(): textures(('T_RaceFlagMark',))


def floors():
    for n, tex, size, tint, rough in (('MI_RaceG_Asphalt', 'T_RaceRoad', 900, (1.35, 1.25, 1.15), .85), ('MI_RaceG_Snow', 'T_RaceSnowRoad', 1500, (.98, .98, 1.0), .95), ('MI_RaceG_SideSnow', 'T_RaceSnowRoad', 2600, (1.02, 1.02, 1.04), .95)):
        for e in ('', '_Edge'):
            i = L(n + e)
            ME.set_material_instance_texture_parameter_value(i, 'Tex', L(tex)); ME.set_material_instance_texture_parameter_value(i, 'Nrm', L(tex + '_N'))
            for k, v in (('Size', size), ('Sat', 0.6 if tex == 'T_RaceRoad' else 1.0), ('Flat', 0.0), ('Rough', rough)): ME.set_material_instance_scalar_parameter_value(i, k, v)
            ME.set_material_instance_vector_parameter_value(i, 'Tint', LC(*tint, 1.0))
            ME.update_material_instance(i); P('SAVED', n + e, EAL.save_asset(RACE + n + e, False))


def wobj(w, n):
    for o in unreal.ObjectIterator(unreal.Widget):
        p = o.get_path_name()
        if p.startswith(RACE + w + '.') and ':WidgetTree.' in p and '_C:' not in p and o.get_name() == n: return o


def picture(w, n, tex, size):
    o = wobj(w, n); b = unreal.SlateBrush()
    b.set_editor_property('resource_object', L(tex)); b.set_editor_property('draw_as', unreal.SlateBrushDrawType.IMAGE)
    o.modify(); o.set_editor_property('brush', b); return o


def place(o, x, y, w, h):
    s = o.slot; s.modify(); s.set_position(unreal.Vector2D(x, y)); s.set_size(unreal.Vector2D(w, h))


def signs():
    for w in ('WBP_RaceSign', 'WBP_RaceStart', 'WBP_RaceGoal'):
        a = L(w); sign = w == 'WBP_RaceSign'
        picture(w, 'Back', 'T_RacePlateSign' if sign else 'T_RacePlate', (1600, 300))
        t = wobj(w, 'Txt_1'); f = t.get_editor_property('font')
        f.set_editor_property('font_object', unreal.load_asset('/Game/UI/F_RaceJP')); f.set_editor_property('size', 122 if sign else 150)
        o = f.get_editor_property('outline_settings'); o.set_editor_property('outline_size', 6); o.set_editor_property('outline_color', LC(0.045, 0.014, 0.006, 1)); f.set_editor_property('outline_settings', o)
        t.modify(); t.set_editor_property('font', f); c = unreal.SlateColor(); c.set_editor_property('specified_color', LC(0.045, 0.014, 0.006, 1)); t.set_editor_property('color_and_opacity', c)
        if not sign: place(t, 0, 30, 1600, 220)
        if sign:
            place(t, 300, 40, 1260, 220)
            if not wobj(w, 'Img_Icon'): P('ADDED Img_Icon', WS.add_component(RACE + w, 'Image', 'Img_Icon', 'Root').success)
            place(picture(w, 'Img_Icon', 'T_RaceIcon_Mud', (204, 204)), 92, 48, 204, 204)
        BEL.compile_blueprint(a); P('SAVED', w, EAL.save_asset(RACE + w, False))
    bp, g = RACE + 'BP_RaceSign', 'EventGraph'; a = unreal.load_asset(bp)
    ns = {n.node_id[:6]: n.node_id for n in BS.get_nodes_in_graph(bp, g)}
    if 'SurfaceIcons' not in [str(v).split('.')[-1] for v in BEL.list_member_variable_names(a)]:
        P('ADDED SurfaceIcons', BS.add_member_variable(bp, 'SurfaceIcons', 'Texture2D', '', True)); BEL.compile_blueprint(a)
        q = gb.G(bp, g); N = lambda k: gb.N(q, ns[k])
        img = q.mget('WBP_RaceSign_C', 'Img_Icon', gb.Src(N('7AB6C6'), 'AsWBP Race Sign'))
        tex = q.aget(q.get('SurfaceIcons'), gb.Src(N('9BB0F2'), 'ReturnValue'))
        s = q.call('Image', 'SetBrushFromTexture', self_=img, Texture=tex, bMatchSize=False)
        BS.disconnect_pin(bp, g, ns['85BD68'], 'then'); q.chain(N('85BD68'), s, N('80CC66'))
        P(gb.report(q.run(layout=False)))
    P('pin', BS.set_node_pin_value(bp, g, ns['2074FB'], 'X', '300.0'), BS.set_node_pin_value(bp, g, ns['2074FB'], 'Y', '40.0'))
    BEL.compile_blueprint(a)
    o = unreal.get_default_object(BEL.generated_class(a)); o.set_editor_property('SurfaceIcons', [L('T_RaceIcon_' + s) for s in SURF])
    BEL.compile_blueprint(a); o = unreal.get_default_object(BEL.generated_class(a)); P('icons', [t.get_name() for t in o.get_editor_property('SurfaceIcons')])
    P('SAVED sign', EAL.save_asset(bp, False))


def flag():
    """M_RaceMark: white mark in the middle of the 180 x 120 flag"""
    m = L('M_RaceMark'); ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_path_name().startswith(RACE + 'M_RaceMark.')]
    if any(isinstance(e, unreal.MaterialExpressionTextureSampleParameter2D) for e in ex): return P('flag done before')
    MP = unreal.MaterialProperty; mk = lambda c, x, y: ME.create_material_expression(m, c, x, y)
    base = ME.get_material_property_input_node(m, MP.MP_BASE_COLOR); em = ME.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    P('inputs', base.get_class().get_name(), em.get_class().get_name() if em else None)
    ring = [e for e in ex if isinstance(e, unreal.MaterialExpressionScalarParameter) and str(e.get_editor_property('parameter_name')) == 'Ring'][0]
    tc = mk(unreal.MaterialExpressionTextureCoordinate, -1400, 600)

    def cust(code, ins, y, typ):
        e = mk(unreal.MaterialExpressionCustom, -700, y); q = []
        for n, _ in ins:
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); q.append(i)
        e.set_editor_property('inputs', q); e.set_editor_property('code', code); e.set_editor_property('output_type', typ)
        for n, s in ins: ME.connect_material_expressions(s[0], s[1], e, n)
        return e
    F1, F2, F3 = [getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % i) for i in (1, 2, 3)]
    uv = cust('return (UV-0.5)*float2(1.5,1.0)/0.84+0.5;', [('UV', (tc, ''))], 600, F2)
    t = mk(unreal.MaterialExpressionTextureSampleParameter2D, -450, 600); t.set_editor_property('parameter_name', 'Mark'); t.set_editor_property('texture', L('T_RaceFlagMark')); t.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    ME.connect_material_expressions(uv, '', t, 'UVs')
    k = 'float2 q=abs(UV-0.5); float k=(q.x<0.5&&q.y<0.5&&Ring<0.5)?M:0; return lerp(C,%s,k);'
    for src, pr, w, y in ((base, MP.MP_BASE_COLOR, 'float3(0.9,0.9,0.9)', 800), (em, MP.MP_EMISSIVE_COLOR, 'float3(0.45,0.45,0.45)', 1000)):
        if src: ME.connect_material_property(cust(k % w, [('UV', (uv, '')), ('Ring', (ring, '')), ('M', (t, 'R')), ('C', (src, ''))], y, F3), '', pr)
    ME.recompile_material(m); P('SAVED flag', EAL.save_asset(RACE + 'M_RaceMark', False))


def town():
    n = 'M_TownPicture'; p = TOWN + n
    m = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, TOWN[:-1], unreal.Material, unreal.MaterialFactoryNew())
    ME.delete_all_material_expressions(m); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    mk = lambda c, x, y: ME.create_material_expression(m, c, x, y); MP = unreal.MaterialProperty
    t = mk(unreal.MaterialExpressionTextureSampleParameter2D, -500, 0); t.set_editor_property('parameter_name', 'Tex'); t.set_editor_property('texture', unreal.load_asset(TOWN + 'T_TownFence'))
    r = mk(unreal.MaterialExpressionConstant, -300, 300); r.set_editor_property('r', 0.55)
    ME.connect_material_property(t, 'RGB', MP.MP_BASE_COLOR); ME.connect_material_property(t, 'A', MP.MP_OPACITY_MASK); ME.connect_material_property(r, '', MP.MP_ROUGHNESS)
    ME.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES); ME.recompile_material(m); EAL.save_asset(p, False)
    for i, tx in (('MI_TownFence', 'T_TownFence'), ('MI_TownArrow', 'T_TownArrow')):
        a = unreal.load_asset(TOWN + i) if EAL.does_asset_exist(TOWN + i) else AT.create_asset(i, TOWN[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ME.set_material_instance_parent(a, m); ME.set_material_instance_texture_parameter_value(a, 'Tex', unreal.load_asset(TOWN + tx)); EAL.save_asset(TOWN + i, False)
    G.NEXT = TOWN; W = (1, 1, 1); GREY, DARK = (.62, .64, .66), (.12, .12, .13)

    def pic(b, x0, x1, z0, z1, y, s):
        """one side of a flat picture; seen from either side the picture reads the right way round"""
        v = [b.vert((x, y, z), (0, s, 0), W, u, w) for x, z, u, w in ((x0, z1, 0, 0), (x1, z1, 1, 0), (x1, z0, 1, 1), (x0, z0, 0, 1))]
        if s < 0:
            for i in v: b.uv[i] = (1 - b.uv[i][0], b.uv[i][1])
        b.quad(*v)
    f, post = G.MB(), G.MB()
    for s in (-1, 1): pic(f, -205, 205, 0, 300, s * 3, s)
    for x in (-150, 150):
        post.box((x, 14, 140), (7, 7, 280), GREY, ro=.5); post.tube([(x, 14, 190), (x, 95, 4)], 3, GREY, 6, .5); post.box((x, 95, 8), (34, 26, 16), (.5, .5, .48), ro=.9)
    a, leg = G.MB(), G.MB()
    for s in (-1, 1): pic(a, -45, 45, 40, 130, s * 2, s)
    for x in (-28, 28): leg.box((x, 0, 22), (4, 3, 44), GREY, ro=.5)
    leg.box((0, 0, 3), (80, 34, 6), DARK, ro=.8)
    for n, parts, mi in (('SM_TownWorkFence', [f, post], 'MI_TownFence'), ('SM_TownArrowBoard', [a, leg], 'MI_TownArrow')):
        sm = G.write(n, parts, []); sm.set_material(0, unreal.load_asset(TOWN + mi)); sm.set_material(1, L('M_RaceProp')); EAL.save_asset(TOWN + n, False)
        b = sm.get_bounding_box(); P('SAVED', n, sm.get_num_triangles(0), sm.get_num_sections(0), [round(v) for v in b.min.to_tuple() + b.max.to_tuple()])


mm = re.search(r'-steps=([\w,]+)', unreal.SystemLibrary.get_command_line())
for k in (mm.group(1).split(',') if mm else ('textures', 'floors', 'signs', 'flag', 'town')):
    try: globals()[k]()
    except Exception as e:
        import traceback; unreal.log_error('%s: %s' % (k, traceback.format_exc()[-600:].replace('\n', ' | ')))
