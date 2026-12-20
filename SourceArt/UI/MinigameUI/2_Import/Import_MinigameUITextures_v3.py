# -*- coding: utf-8 -*-
"""
ミニゲーム UI の追加テクスチャ（Textures_v3 の2枚）だけを UE5 に取り込み、UI 用の設定を適用する。
前の一式（Textures/、Textures_FullScreen/、Textures_v2/）には触らない。

取り込み先: Textures_v3/ -> /Game/UI/Minigame
何度実行してもよい（同名アセットは上書き）。
"""
import os, json
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Textures_v3")
REGISTRY = os.path.join(HERE, "texture_registry_v3.json")
DEST = "/Game/UI/Minigame"


def main():
    reg = json.load(open(REGISTRY, encoding="utf-8"))["textures"]
    tasks, names = [], []
    for name in sorted(reg):
        path = os.path.join(SRC, name + ".png")
        if not os.path.exists(path):
            unreal.log_error("[MinigameUI v3] ファイルがありません: %s" % path)
            continue
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", path)
        t.set_editor_property("destination_path", DEST)
        t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", False)
        tasks.append(t)
        names.append(name)
    if tasks:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

    bad = []
    for name in names:
        p = "%s/%s" % (DEST, name)
        tex = unreal.EditorAssetLibrary.load_asset(p)
        if not isinstance(tex, unreal.Texture2D):
            bad.append("%s: 取り込みに失敗" % name)
            continue
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tex.set_editor_property("srgb", True)
        tex.set_editor_property("never_stream", True)
        unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
        size = [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()]
        if size != reg[name]["texture"]:
            bad.append("%s: サイズ %s（期待 %s）" % (name, size, reg[name]["texture"]))

    unreal.log("[MinigameUI v3] 取り込み: %d 件" % len(names))
    for b in bad:
        unreal.log_error("[MinigameUI v3] " + b)
    if not bad:
        unreal.log("[MinigameUI v3] 2枚とも、サイズも registry と一致しました。")


main()
