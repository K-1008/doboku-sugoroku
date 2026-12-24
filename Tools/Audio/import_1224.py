"""2026-12-24: the user's sounds of SourceArt/Audio/Minigame1224 (33 effects + the tunnel music "2_Low", chosen by the user) and the two
own tracks of Tools/Audio/make_bgm.py (SourceArt/Audio/BGM1224). Commandlet, "-basesave" writes. Names ending in _Loop and the music loop."""
import glob, os, unreal
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
EAL = unreal.EditorAssetLibrary
SAVE = '-basesave' in unreal.SystemLibrary.get_command_line()
R = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'SourceArt/Audio/'
J = [(f, '/Game/Audio/SE/' + ('Construction' if '03_' in f else 'Minigame'), os.path.basename(f)[:-4]) for f in sorted(glob.glob(R + 'Minigame1224/0[123]_*/*.wav'))]
J += [(R + 'Minigame1224/04_BGM/BGM_Tunnel_2_Low.wav', '/Game/Audio/BGM', 'BGM_Tunnel')]
J += [(f, '/Game/Audio/BGM', os.path.basename(f)[:-4]) for f in sorted(glob.glob(R + 'BGM1224/*.wav'))]
T = []
for f, d, n in J:
    t = unreal.AssetImportTask()
    for k, v in (('filename', f), ('destination_path', d), ('destination_name', n), ('automated', True), ('replace_existing', True), ('save', False)): t.set_editor_property(k, v)
    T.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T)
for f, d, n in J:
    s = unreal.load_asset(d + '/' + n); bgm = n.startswith('BGM_')
    s.set_editor_property('sound_class_object', unreal.load_asset('/Game/Audio/SC_BGM' if bgm else '/Game/Audio/SC_SE'))
    s.set_editor_property('volume', 1.0); s.set_editor_property('looping', bgm or n.endswith('_Loop'))
    P('IMPORTED', d + '/' + n, round(s.get_editor_property('duration'), 2), 'loop', s.get_editor_property('looping'), 'saved', EAL.save_asset(d + '/' + n, only_if_is_dirty=False) if SAVE else '-')
