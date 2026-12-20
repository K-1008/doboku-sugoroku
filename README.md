<p align="center">
  <img src="Media/design/logo.png" alt="土木すごろく ～みんなでつくろう！安全なまち～" width="640">
</p>

<p align="center">
  小学生でも遊べる、4人対戦の3Dすごろくゲーム（Unreal Engine 5.8）<br>
  R08 ソフトウェア作品コンテスト ゲーム部門（テーマ「土木」）応募作品 ／ チーム CULVERT
</p>

---

## PV

<p align="center">
  <a href="Media/PV.mp4"><img src="Media/pv_thumbnail.jpg" alt="PV を再生" width="720"></a><br>
  <sub>画像をクリックすると PV（2分49秒）を開けます</sub>
</p>

## どんなゲーム？

スタート時の街には「橋がない」「堤防がない」「道がガタガタ」といった問題があります。
プレイヤーは**建設マス**に止まるたびに施設を1つ建てて、街の問題を解決していきます。
**豪雨や地震**が起きたときは、それまでに建てた施設が街を守ります。

- 道路舗装・堤防・橋・下水処理場・ダムなど、施設を建てると街の見た目が実際に変わる
- 災害マスで豪雨・地震・土砂崩れが起き、備えがなければ街が被害を受ける
- 4人同時に答える**土木クイズ**
- 4人対戦の**ミニゲーム3種類**（重機レース・下水道管そうじ・橋の点検）
- 人間1～4人で遊べ、足りない人数は **CPU（人間のプレイを模倣学習した AI）** が入る
- Nintendo Switch Pro コントローラー／Xbox 系コントローラー最大4台に対応

| 建設前 | 建設後 |
|:---:|:---:|
| ![建設前](Media/screenshots/before.jpg) | ![建設後](Media/screenshots/after.jpg) |

## スクリーンショット

| タイトル | 盤面 |
|:---:|:---:|
| ![タイトル画面](Media/screenshots/title.jpg) | ![盤面](Media/screenshots/board.jpg) |
| **建設マス** | **災害（豪雨）** |
| ![建設メニュー](Media/screenshots/build.jpg) | ![豪雨で町が水びたしに](Media/screenshots/flood.jpg) |
| **土木クイズ** | **ミニゲーム：重機レース** |
| ![クイズ](Media/screenshots/quiz.jpg) | ![重機レース](Media/screenshots/race.jpg) |
| **ミニゲーム：下水道管そうじ** | **ミニゲーム：橋の点検** |
| ![下水道管そうじ](Media/screenshots/pipe.jpg) | ![橋の点検](Media/screenshots/bridge_insp.jpg) |

## 技術的なポイント

| 項目 | 内容 |
|---|---|
| エンジン | Unreal Engine 5.8（Water、Learning Agents、Modeling Tools など） |
| 言語 | C++（`Source/`、約2万行）、Blueprint、Python（エディタ用の制作ツール・模倣学習） |
| CPU の AI | Learning Agents で、人間の建設・防災の選択を記録して模倣学習したモデルを CPU に使用 |
| 演出 | 豪雨・地震・土砂崩れ・施設の建設演出を C++ で実装（`DoborokuRainDisaster`、`DoborokuQuakeBuildings`、`DoborokuBuiltSwitch` など） |
| UI | UMG ＋ C++。小学生向けに RichTextBlock のデコレーターでふりがな（ルビ）を表示（`DoborokuRubyTextDecorator`） |
| 入力 | Switch Pro コントローラーを HID で直接読み取り、4人分を座席に割り当て（`DoborokuHidGamepad`） |
| 街の制作 | 地形・道路・舗装タイルを Python スクリプトで生成・配置（`Tools/TerrainGen`） |
| 開発支援 | Claude Code と VibeUE（Unreal Engine 用 MCP サーバー）を使った AI 駆動開発 |

### フォルダ構成

```
Source/doboroku_dev/   ゲームの C++ コード（演出、UI、入力、模倣学習 CPU など）
Content/               Blueprint・UI・マップ・音声などのアセット
Config/                プロジェクト設定
Tools/                 制作に使った Python などのスクリプト（地形・道路の生成、テストなど）
SourceArt/             アセットの元データ
Media/                 README 用の画像・PV・ポスター
```

> **注意：このリポジトリだけではプロジェクトを開けません。**
> ライセンスの都合で、Fab／マーケットプレイスのアセット、Tripo で生成した 3D モデル、
> 一部の外部素材は含めていません。コードと自作アセットの閲覧用です。

## デザイン資料

| マップ完成図 | 遊び方説明画面 |
|:---:|:---:|
| ![マップ完成図](Media/design/map_concept.png) | ![遊び方説明画面](Media/design/howto_concept.png) |

## ポスター

| | | |
|:---:|:---:|:---:|
| [![ポスター1](Media/poster/poster_1.png)](Media/poster/poster.pdf) | [![ポスター2](Media/poster/poster_2.png)](Media/poster/poster.pdf) | [![ポスター3](Media/poster/poster_3.png)](Media/poster/poster.pdf) |

PDF 版：[Media/poster/poster.pdf](Media/poster/poster.pdf)

## 動作環境（実行ファイル版）

- Windows 11（64bit）、DirectX 12 対応の GPU
- 動作確認：Intel Core Ultra 7 265K ／ メモリ 80GB ／ NVIDIA GeForce RTX 4060 Ti
- 操作：コントローラー最大4台（キーボード・マウスでも 1P として遊べます）

## 使用した素材・ツール

- 3D モデル生成：Tripo ／ キャラクターアニメーション：Mixamo ／ UI 素材の画像生成：ChatGPT
- フォント：BIZ UDゴシック（SIL Open Font License）
- Fab／マーケットプレイス：Cartoon City Free、Willowwood Free Lowpoly Pack（BluBlu）、Construction VOL2、
  Old West、Modular Rural Cabin、Industrial Props Pack、Procedural Building Generator、Modern Street Props、
  StyleHex Studio、Warehouse Building、Spline VFX、Downwash Dust FX、Classic Dice
- BGM・効果音：[Mixkit](https://mixkit.co/free-sound-effects/game-show/)、[効果音ラボ](https://soundeffect-lab.info/)、
  [OpenGameArt.org](https://opengameart.org/content/racing-game-result)、[OtoLogic](https://otologic.jp/)、
  [ポケットサウンド](https://pocket-se.info/)
