# 2026-12-24 (user): the words of the game in M PLUS Rounded 1c Bold (Google Fonts, SIL OFL 1.1; ttf + licence in SourceArt/UI/Fonts).
# Imports the face, puts it into the three Japanese fonts of the project, and moves the text blocks that used the engine's Roboto
# (whose Japanese comes from the thin DroidSansFallback) to the same font. Commandlet; "-basesave" writes (in a real editor).
import unreal, os
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
EAL = unreal.EditorAssetLibrary
SAVE = '-basesave' in unreal.SystemLibrary.get_command_line()
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DIR, NAME = '/Game/Doboroku/UI/Fonts', 'FF_MPlusRounded1c_Bold'
FACE = DIR + '/' + NAME
FONTS = ['/Game/Doboroku/UI/Fonts/F_BIZUDGothicB', '/Game/UI/F_RaceJP', '/Game/MiniGames/PipeCleaner/UI/F_PipeCleanerJP']
if not EAL.does_asset_exist(FACE):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(ROOT, 'SourceArt/UI/Fonts/MPLUSRounded1c/MPLUSRounded1c-Bold.ttf')
    t.destination_path, t.destination_name = DIR, NAME
    t.factory = unreal.FontFileImportFactory()
    t.automated, t.save = True, False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    P('CREATED', FACE, [str(x) for x in t.get_editor_property('imported_object_paths')])
face = unreal.load_asset(FACE)
# height of the line: set in the game, DoborokuUIFit.cpp
P('face', face, face.get_editor_property('hinting') if face else '')
for p in FONTS:
    f = unreal.load_asset(p)
    c = f.get_editor_property('composite_font')
    old = c.export_text()
    import re
    new = re.sub(r"FontFaceAsset=\"[^\"]*\"", "FontFaceAsset=\"/Script/Engine.FontFace'%s.%s'\"" % (FACE, NAME), old)
    c.import_text(new)
    try: f.set_editor_property('composite_font', c)
    except Exception as e: P('set failed', p, str(e)[:200])
    P('MODIFIED', p, f.get_editor_property('composite_font').export_text()[:260])
    if SAVE: P('SAVED', p, EAL.save_asset(p, False))
if SAVE: P('SAVED', FACE, EAL.save_asset(FACE, False))
