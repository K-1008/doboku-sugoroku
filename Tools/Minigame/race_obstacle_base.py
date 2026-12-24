# 2026-12-24: BP_RaceObstacles.MakePlan always took 2 obstacles a section + a chance of a third one. The fixed 2 becomes the
# variables Base1 (first half) / Base2 (second half), so that the project settings can also ask for fewer. Commandlet, "-basesave" writes.
import unreal
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
BS, BEL = unreal.BlueprintService, unreal.BlueprintEditorLibrary
bp, g = '/Game/Prototype/RaceSwap/BP_RaceObstacles', 'MakePlan'
SAVE = '-basesave' in unreal.SystemLibrary.get_command_line()
a = unreal.load_asset(bp)
ns = {n.node_id: n.node_title for n in BS.get_nodes_in_graph(bp, g)}
det = {i: BS.get_node_details(bp, g, i) for i in ns}
names = [str(v).split('.')[-1] for v in BEL.list_member_variable_names(a)]
P('vars', 'Base1' in names, 'Base2' in names)
cnt = [i for i, t in ns.items() if t.startswith('Set Cnt')][0]
def src(i, pin):
    for p in det[i].input_pins:
        if p.pin_name == pin and p.connections: return p.connections[0].split(':')[0]
mn = src(cnt, 'Cnt'); add = src(mn, 'B')
two = [p for p in det[add].input_pins if p.pin_name == 'A'][0]
P('before', ns[add], two.default_value, list(two.connections))
if SAVE and not two.connections:
    import sys, os
    sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/BridgeInspection'))
    import gb
    for v in ('Base1', 'Base2'):
        if v not in names: P('ADDED', v, BS.add_member_variable(bp, v, 'int', '2'))
    BEL.compile_blueprint(a)
    G = gb.G(bp, g)
    late = G.m('EqualEqual_IntInt', A=G.get('Late'), B=1)
    pick = G.m('SelectInt', A=G.get('Base2'), B=G.get('Base1'), bPickA=late)
    G.wire(gb.N(G, add), {'A': pick})
    P(gb.report(G.run(layout=False)))
    BEL.compile_blueprint(a)
    o = unreal.get_default_object(unreal.load_object(None, bp + '.BP_RaceObstacles_C'))
    P('defaults', [o.get_editor_property(v) for v in ('Base1', 'Base2', 'More1', 'More2')])
    d = BS.get_node_details(bp, g, add)
    P('after', [(p.pin_name, p.default_value, list(p.connections)) for p in d.input_pins])
    P('SAVED', unreal.EditorAssetLibrary.save_asset(bp, False))
