# -*- coding: utf-8 -*-
"""
ミニゲーム用テクスチャを UE5 に取り込み、UI用の設定をまとめて適用する。

取り込み先:
  Textures/            -> /Game/UI/Minigame
  Textures_FullScreen/ -> アセットごとに個別（下の FULLSCREEN_DEST）

実行方法（どちらか）:
  ・エディタ: Tools > Execute Python Script... でこのファイルを選ぶ
  ・コマンドライン（エディタを閉じた状態）:
      UnrealEditor-Cmd.exe <プロジェクト>.uproject -run=pythonscript -script="<このファイルの絶対パス>"
  ※ Python Editor Script Plugin が有効であること
何度実行してもよい（同名アセットは上書き）。
"""
import os, json
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_HUD = os.path.join(HERE, "Textures")
SRC_FULL = os.path.join(HERE, "Textures_FullScreen")
REGISTRY = os.path.join(HERE, "texture_registry.json")

DEST_HUD = "/Game/UI/Minigame"
FULLSCREEN_DEST = {
    "T_RaceIntroBG":      "/Game/UI",
    "T_MinigameResultBG": "/Game/UI",
    "T_PipeCleanerBG":    "/Game/MiniGames/PipeCleaner/UI",
}


def import_folder(src_dir, dest_for):
    """dest_for: アセット名 -> 取り込み先パス を返す関数。戻り値は [(name, path), ...]"""
    if not os.path.isdir(src_dir):
        unreal.log_warning("[MinigameUI] フォルダがありません: %s" % src_dir)
        return []
    files = sorted(f for f in os.listdir(src_dir) if f.lower().endswith(".png"))
    if not files:
        unreal.log_warning("[MinigameUI] PNGが見つかりません: %s" % src_dir)
        return []
    tasks, made = [], []
    for f in files:
        name = os.path.splitext(f)[0]
        dest = dest_for(name)
        if dest is None:
            unreal.log_warning("[MinigameUI] 取り込み先が未定義のため飛ばします: %s" % name)
            continue
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", os.path.join(src_dir, f))
        t.set_editor_property("destination_path", dest)
        t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", False)
        tasks.append(t)
        made.append((name, "%s/%s" % (dest, name)))
    if tasks:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    return made


def apply_ui_settings(name, path):
    tex = unreal.EditorAssetLibrary.load_asset(path)
    if not isinstance(tex, unreal.Texture2D):
        return None
    tex.set_editor_property("compression_settings",
                            unreal.TextureCompressionSettings.TC_EDITOR_ICON)  # UserInterface2D (RGBA)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    try:
        return (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
    except Exception:
        return None


def main():
    reg = {}
    if os.path.exists(REGISTRY):
        reg = json.load(open(REGISTRY, encoding="utf-8"))
    expected = {}
    for k, v in reg.get("textures", {}).items():
        expected[k] = tuple(v["texture"])
    for k, v in reg.get("fullscreen", {}).items():
        expected[k] = tuple(v["texture"])

    made = []
    made += import_folder(SRC_HUD, lambda n: DEST_HUD)
    made += import_folder(SRC_FULL, lambda n: FULLSCREEN_DEST.get(n))

    ok, ng, size_ng = 0, [], []
    for name, path in made:
        size = apply_ui_settings(name, path)
        if size is None and not unreal.EditorAssetLibrary.does_asset_exist(path):
            ng.append(name)
            continue
        ok += 1
        if size and name in expected and size != expected[name]:
            size_ng.append("%s: %s (期待 %s)" % (name, size, expected[name]))

    unreal.log("[MinigameUI] 取り込み完了: %d 件" % ok)
    for n in ng:
        unreal.log_error("[MinigameUI] 取り込みに失敗: %s" % n)
    for m in size_ng:
        unreal.log_error("[MinigameUI] サイズが registry と違います: %s" % m)
    if not ng and not size_ng:
        unreal.log("[MinigameUI] サイズもすべて registry と一致しました。")
    unreal.log("[MinigameUI] 表示サイズはテクスチャの半分です（全画面背景を除く）。"
               "Image の Brush は Draw As=Image / Tiling=No Tile / Image Size=表示サイズ にすること。")


main()
