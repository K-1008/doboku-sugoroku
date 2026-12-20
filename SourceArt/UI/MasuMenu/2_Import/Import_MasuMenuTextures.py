# -*- coding: utf-8 -*-
"""
建設マス・防災マスのメニュー用テクスチャを UE5 に取り込み、UI用の設定をまとめて適用する。
取り込み先: /Game/UI/Common/Textures

実行方法（どちらか）:
  ・エディタ: Tools > Execute Python Script... でこのファイルを選ぶ
  ・コマンドライン（エディタを閉じた状態）:
      UnrealEditor-Cmd.exe <プロジェクト>.uproject -run=pythonscript -script="<このファイルの絶対パス>"
  ※ Python Editor Script Plugin が有効であること
何度実行してもよい（同名アセットは上書き）。
"""
import os, json
import unreal

DEST = "/Game/UI/Common/Textures"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Textures")
REGISTRY = os.path.join(HERE, "texture_registry.json")  # [名前, 表示幅, 表示高さ]

def main():
    files = sorted(f for f in os.listdir(SRC) if f.lower().endswith(".png"))
    if not files:
        unreal.log_error(f"[MasuMenu] PNGが見つかりません: {SRC}"); return
    tasks = []
    for f in files:
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", os.path.join(SRC, f))
        t.set_editor_property("destination_path", DEST)
        t.set_editor_property("destination_name", os.path.splitext(f)[0])
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", False)
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

    expected = {}
    if os.path.exists(REGISTRY):
        for name, w, h in json.load(open(REGISTRY, encoding="utf-8")):
            expected[name] = (w * 2, h * 2)

    ok, ng, size_ng = 0, [], []
    for f in files:
        name = os.path.splitext(f)[0]; path = f"{DEST}/{name}"
        tex = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(tex, unreal.Texture2D):
            ng.append(name); continue
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)  # UserInterface2D (RGBA)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tex.set_editor_property("srgb", True)
        tex.set_editor_property("never_stream", True)
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        ok += 1
        if name in expected:
            try:
                sz = (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
                if sz != expected[name]: size_ng.append(f"{name}: {sz} (期待 {expected[name]})")
            except Exception as e:
                unreal.log_warning(f"[MasuMenu] サイズ確認をスキップ: {name} ({e})")

    unreal.log(f"[MasuMenu] 完了: {ok}/{len(files)} 枚を {DEST} に取り込みました")
    if ng: unreal.log_error(f"[MasuMenu] 取り込み失敗: {ng}")
    if size_ng: unreal.log_error(f"[MasuMenu] サイズが違う: {size_ng}")

main()
