# クイズ 正解・不正解の効果音 一式（QuizSE）

## フォルダ構成

```
QuizSE_UE/
├─ QuizSE_README.md
├─ 1_Specs/
│   └─ QuizSE_Spec.md        … 仕様書（Claude Code が読む）
└─ 2_Import/
    └─ Audio/
        ├─ SE_Quiz_Correct.wav  … 正解（元 seikai_sound.wav）
        └─ SE_Quiz_Wrong.wav    … 不正解（元 huseikai_sound.wav）
```

## 人が行う作業

1. 本体担当に、盤面のクイズの処理に効果音を足すことを先に伝える（同じ Blueprint を同時に編集しないため）。
2. このフォルダの中身を `<UEプロジェクト>/SourceArt/Audio/QuizSE/` に置く（`Content/` の中には置かない）。
3. 指示文を Claude Code に渡す。
