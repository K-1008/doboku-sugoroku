# -*- coding: utf-8 -*-
"""DT_TileExplanation texts with furigana markup (<ruby text="よみ">漢字</>).

Rule (user, 2026-09-24): every word containing a kanji taught in grade 4 or later (or not taught
in elementary school) gets a reading; a compound gets one reading over the whole word.

Line breaks (user, 2026-09-25): break by hand at phrase boundaries ("\n"), never inside a word, and keep
every text to at most 2 lines of <= 24 characters. Auto wrap is OFF (2026-09-25): with it on, the text
wrapped at the canvas slot's allotted width (~930 design px, narrower than WRAP_AT) and split words
(e.g. "選ん / で、"). Only the manual breaks and the WRAP_AT safety limit remain.

apply() writes the texts into DT_TileExplanation (run inside the editor).
"""

WRAP_AT = 1150.0
DT = "/Game/Doboroku/Data/Tables/DT_TileExplanation"
WBP = "/Game/Doboroku/Blueprints/UI/WBP_TileExplanation"


def r(kanji, yomi):
    return f'<ruby text="{yomi}">{kanji}</>'


TEXTS = {
    "Construction": (
        f"おっ！ここは{r('建設','けんせつ')}マスだ！{r('街','まち')}に{r('必要','ひつよう')}な{r('建設物','けんせつぶつ')}を\n1つ{r('選','えら')}んで、{r('街','まち')}をもっと{r('便利','べんり')}にしよう！",
        f"{r('建設','けんせつ')}マスだ！{r('建設','けんせつ')}するものを{r('選','えら')}ぼう！",
    ),
    "DisasterPrevention": (
        f"ここは{r('防災','ぼうさい')}マスだ！{r('災害','さいがい')}に{r('備','そな')}える{r('施設','しせつ')}を\n作ったり、{r('被害','ひがい')}を{r('修復','しゅうふく')}したりできるぞ！",
        f"{r('防災','ぼうさい')}マスだ！{r('防災建設','ぼうさいけんせつ')}か{r('修復','しゅうふく')}を{r('選','えら')}ぼう！",
    ),
    "Quiz": (
        f"クイズマスだ！みんなで土木クイズに{r('挑戦','ちょうせん')}しよう！\n{r('正解','せいかい')}すると{r('知識','ちしき')}ポイントをゲットだ！",
        f"クイズマスだ！土木クイズに{r('挑戦','ちょうせん')}しよう！",
    ),
    "Fund": (
        f"ラッキー！{r('資金','しきん')}マスだ！\nこうじコインを2{r('枚','まい')}ゲットだ！",
        f"{r('資金','しきん')}マスだ！こうじコインを2{r('枚','まい')}ゲット！",
    ),
    "Minigame": (
        f"ミニゲームマスだ！みんなで勝負して、\n{r('順位','じゅんい')}に{r('応','おう')}じたポイントとコインをゲットしよう！",
        "ミニゲームマスだ！みんなで勝負しよう！",
    ),
    "Disaster": (
        f"{r('大変','たいへん')}だ！{r('災害','さいがい')}マスだ！{r('豪雨','ごうう')}か{r('地震','じしん')}が発生するぞ。\n{r('街','まち')}への{r('被害','ひがい')}に注意しよう！",
        f"{r('災害','さいがい')}マスだ！{r('街','まち')}に{r('災害','さいがい')}が発生するぞ！",
    ),
    "Goal": (
        f"ついにゴールだ！ここまでの{r('街','まち')}づくりの{r('成果','せいか')}が、\n{r('最終結果','さいしゅうけっか')}につながるぞ！",
        f"ゴールだ！{r('街','まち')}づくりの{r('成果','せいか')}を{r('確認','かくにん')}しよう！",
    ),
}


def apply():
    import json
    import unreal
    dt = unreal.load_asset(DT)
    rows = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
    for row in rows:
        if row["Name"] in TEXTS:
            row["FirstTimeText"], row["RepeatText"] = TEXTS[row["Name"]]
    unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(rows, ensure_ascii=False))
    unreal.EditorAssetLibrary.save_asset(DT, False)
    t = unreal.find_object(None, WBP + ".WBP_TileExplanation:WidgetTree.TXT_Description")
    t.set_editor_property("auto_wrap_text", False)
    t.set_editor_property("wrap_text_at", WRAP_AT)
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(WBP))
    unreal.EditorAssetLibrary.save_asset(WBP, False)
    return [row["Name"] for row in rows]
