# 2026-12-24: every text block of the widgets that still used the engine's Roboto (Japanese from DroidSansFallback) -> the rounded font.
# Commandlet; "-basesave" writes. Debug panels and the unused first screens keep theirs.
import unreal
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
EAL, BEL = unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary
SAVE = '-basesave' in unreal.SystemLibrary.get_command_line()
SKIP = {'WBP_DebugHUD', 'WBP_DebugSettings', 'WBP_StartScreen', 'WBP_ResultsScreen', 'WBP_RaceHUD', 'WBP_RaceInfo'}
FONT = unreal.load_asset('/Game/Doboroku/UI/Fonts/F_BIZUDGothicB')
AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True)
W = {}
for a in AR.get_assets_by_path('/Game', True):
    if str(a.asset_class_path.asset_name) == 'WidgetBlueprint' and str(a.asset_name) not in SKIP:
        W[str(a.package_name)] = unreal.load_asset(str(a.package_name))
todo = {}
for t in unreal.ObjectIterator(unreal.TextBlock):
    n = t.get_path_name(); pkg = n.split('.')[0]
    if pkg not in W or ':WidgetTree' not in n or '_C:' in n: continue
    f = t.get_editor_property('font')
    if f.font_object and f.font_object.get_path_name().startswith('/Engine/EngineFonts/Roboto'): todo.setdefault(pkg, []).append(t)
for cls in ('RichTextBlock', 'EditableText', 'EditableTextBox', 'MultiLineEditableText'):
    for t in unreal.ObjectIterator(getattr(unreal, cls)):
        n = t.get_path_name()
        if n.split('.')[0] in W and '_C:' not in n:
            st = t.get_editor_property('default_text_style_override') if cls == 'RichTextBlock' else None
            if st and st.font.font_object and st.font.font_object.get_path_name().startswith('/Engine/EngineFonts/Roboto'): todo.setdefault(n.split('.')[0], []).append(t)
for pkg, L in todo.items():
    small = []
    for t in L:
        rich = isinstance(t, unreal.RichTextBlock)
        st = t.get_editor_property('default_text_style_override') if rich else None
        f = st.font if rich else t.get_editor_property('font')
        f.font_object = FONT; f.typeface_font_name = 'Bold'
        if rich: st.font = f
        if SAVE: t.modify(); t.set_editor_property('default_text_style_override' if rich else 'font', st if rich else f)
        small.append(f.size)
    if SAVE:
        BEL.compile_blueprint(W[pkg]); P('MODIFIED', pkg, len(L), 'saved', EAL.save_asset(pkg, False))
    else: P('would change', pkg, len(L), sorted(set(small)))
