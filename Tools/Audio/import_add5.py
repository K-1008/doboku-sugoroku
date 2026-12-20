"""Audio spec add-5 (2026-09-28, request 61): import the sound effects; swap the shared minigame start sound.

    import import_add5 as I; I.sounds(); I.swap_start(); I.report()
- SE_Board_Build / Earthquake / Coin / Point / Defend -> /Game/Audio/SE/Board/, SE_Minigame_Start -> /Game/Audio/SE/Minigame/
  (SourceArt/Audio/BGM_mp3/*.wav). Settings follow the existing sound effects: SoundWave Volume 1.0, Sound Class SC_SE,
  not looping. (The C++ plays minigame SEs at UDoborokuAudioDirector::SEVolume 0.8; board BP one-shots use 1.0.)
- The minigame start sound the C++ plays for all 3 minigames is ONE asset, /Game/MiniGames/racegame/sound/start/
  レースゲーム_開始ボタン: its audio is re-imported from SE_Minigame_Start.wav (asset name, class and volume kept;
  the old .uasset is in Saved/Backup_req61/).
- BGM_* (MP3) are not imported: the files were not in SourceArt/Audio/BGM_mp3/ (SoundFactory accepts .mp3).
"""
import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
SRC = "C:/UnrealEngineProject/Doboroku_dev/doboroku_dev/SourceArt/Audio/BGM_mp3/"
SC_SE = "/Game/Audio/SC_SE"
BOARD = ["SE_Board_Build", "SE_Board_Earthquake", "SE_Board_Coin", "SE_Board_Point", "SE_Board_Defend"]
START_OLD = "/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン"


def _import(src, dst_dir, name):
    t = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", dst_dir), ("destination_name", name), ("automated", True),
                 ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    AT.import_asset_tasks([t])
    return list(t.get_editor_property("imported_object_paths"))


def _setup(path, loop=False):
    s = EAL.load_asset(path)
    s.set_editor_property("sound_class_object", EAL.load_asset(SC_SE))
    s.set_editor_property("volume", 1.0)
    s.set_editor_property("looping", loop)
    return EAL.save_asset(path, only_if_is_dirty=False)


def sounds():
    out = []
    for n in BOARD:
        out += _import(SRC + n + ".wav", "/Game/Audio/SE/Board", n)
        _setup("/Game/Audio/SE/Board/" + n)
    out += _import(SRC + "SE_Minigame_Start.wav", "/Game/Audio/SE/Minigame", "SE_Minigame_Start")
    _setup("/Game/Audio/SE/Minigame/SE_Minigame_Start")
    return out


def swap_start():
    """re-import the shared start sound's audio from SE_Minigame_Start.wav into the SAME asset"""
    old = EAL.load_asset(START_OLD)
    keep = {k: old.get_editor_property(k) for k in ("sound_class_object", "volume", "looping")}
    r = _import(SRC + "SE_Minigame_Start.wav", "/Game/MiniGames/racegame/sound/start", "レースゲーム_開始ボタン")
    s = EAL.load_asset(START_OLD)
    for k, v in keep.items():
        s.set_editor_property(k, v)
    EAL.save_asset(START_OLD, only_if_is_dirty=False)
    return r, keep


BGMS = ["BGM_Board_Quiz", "BGM_Board_FinalTurn", "BGM_Pipe", "BGM_Bridge"]
SC_BGM = "/Game/Audio/SC_BGM"


def bgms():
    """2026-09-28: the 4 BGM MP3s, imported as MP3 (no conversion) to /Game/Audio/BGM/, set like the existing BGM
    (SC_BGM, Volume 1.0, looping). Only imported: nothing plays them until the C++ in Proposal_Audio_Cpp.md is built."""
    out = []
    for n in BGMS:
        out += _import(SRC + n + ".mp3", "/Game/Audio/BGM", n)
        p = "/Game/Audio/BGM/" + n
        s = EAL.load_asset(p)
        s.set_editor_property("sound_class_object", EAL.load_asset(SC_BGM))
        s.set_editor_property("volume", 1.0)
        s.set_editor_property("looping", True)
        EAL.save_asset(p, only_if_is_dirty=False)
    return out


def bgm_report():
    rows = []
    for p in ["/Game/Audio/BGM/" + n for n in BGMS] + ["/Game/Doboroku/Audio/BGM/T_BGM_Map"]:
        s = EAL.load_asset(p)
        rows.append((p, round(s.get_editor_property("duration"), 2), s.get_editor_property("volume"),
                     s.get_editor_property("looping"), s.get_editor_property("sound_class_object").get_name(),
                     s.get_editor_property("sample_rate") if hasattr(s, "sample_rate") else None,
                     s.get_editor_property("num_channels")))
    return rows


def report():
    rows = []
    for p in ["/Game/Audio/SE/Board/" + n for n in BOARD] + ["/Game/Audio/SE/Minigame/SE_Minigame_Start", START_OLD]:
        s = EAL.load_asset(p)
        rows.append((p, round(s.get_editor_property("duration"), 2), s.get_editor_property("volume"),
                     s.get_editor_property("looping"), s.get_editor_property("sound_class_object").get_name(),
                     s.get_editor_property("asset_import_data").get_first_filename().rsplit("/", 1)[-1]))
    return rows
