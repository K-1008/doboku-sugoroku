<p align="center">
  <img src="Media/design/logo.png" alt="土木すごろく ～みんなでつくろう！安全なまち～" width="640">
</p>

<h3 align="center">🏆 R08 ソフトウェア作品コンテスト ゲーム部門 優秀賞 受賞</h3>

<p align="center">
  小学生でも遊べる、4人対戦の3Dすごろくゲーム（Unreal Engine 5.8）<br>
  テーマ「土木」 ／ チーム CULVERT（2名）
</p>

---

## PV

<p align="center">
  <sub>再生ボタンで PV（2分49秒）を見られます。</sub>
</p>



https://github.com/user-attachments/assets/0e46d444-2e24-413b-ae3e-2fe1ecdf3497



## どんなゲーム？

スタート時の街には「橋がない」「堤防がない」「道がガタガタ」といった問題があります。
プレイヤーは**建設マス**に止まるたびに施設を1つ建てて、街の問題を解決していきます。
**豪雨や地震**が起きたときは、それまでに建てた施設が街を守ります。

- 道路舗装・堤防・橋・下水処理場・ダムなど、施設を建てると街の見た目が実際に変わる
- 災害マスで豪雨・地震・土砂崩れが起き、備えがなければ街が被害を受ける
- 4人同時に答える**土木クイズ**
- 4人対戦の**ミニゲーム4種類**（重機レース・下水道管そうじ・橋の点検・トンネルほり）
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

## 開発体制

チーム **CULVERT**（2名）

| メンバー | 担当 |
|---|---|
| 木下（私） | ミニゲーム3種以外の設計（ミニゲーム「トンネルほり」を含む）、AI への指示・確認・修正・調整、素材集め（主な実装は Claude Code） |
| 渡部 | ミニゲーム3種（重機レース・下水道管そうじ・橋の点検） |

## 技術的なポイント

| 項目 | 内容 | 担当 |
|---|---|---|
| エンジン | Unreal Engine 5.8（Water、Learning Agents、Modeling Tools など） | 共通 |
| 言語 | C++（`Source/`、約2万行）、Blueprint、Python（エディタ用の制作ツール・模倣学習） | 共通 |
| CPU の AI | Learning Agents で、人間の建設・防災の選択を記録して模倣学習したモデルを CPU に使用 | 木下 |
| 演出 | 豪雨・地震・土砂崩れ・施設の建設演出を C++ で実装（`DoborokuRainDisaster`、`DoborokuQuakeBuildings`、`DoborokuBuiltSwitch` など） | 木下 |
| UI | UMG ＋ C++。小学生向けに RichTextBlock のデコレーターでふりがな（ルビ）を表示（`DoborokuRubyTextDecorator`） | 木下 |
| 入力 | Switch Pro コントローラーを HID で直接読み取り、4人分を座席に割り当て（`DoborokuHidGamepad`） | 木下 |
| 街の制作 | 地形・道路・舗装タイルを Python スクリプトで生成・配置（`Tools/TerrainGen`） | 木下 |
| ミニゲーム | 重機レース・下水道管そうじ・橋の点検の3種類（`Content/MiniGames/`） | 渡部 |
| ミニゲーム（追加） | トンネルほり（`Source/doboroku_dev/DoborokuTunnelDig.cpp`） | 木下 |
| ミニゲームとの連携 | ミニゲームへの移動と、戻ったときの盤面・コインの状態の保存と復元 | 木下 |
| 開発支援 | Claude Code と VibeUE（Unreal Engine 用 MCP サーバー）を使った AI 駆動開発 | 木下 |

### フォルダ構成

```
Source/doboroku_dev/   ゲームの C++ コード（演出、UI、入力、模倣学習 CPU など）
Content/               Blueprint・UI・マップ・音声などのアセット
Config/                プロジェクト設定
Tools/                 制作に使った Python などのスクリプト（地形・道路の生成、テストなど）
SourceArt/             アセットの元データ
Media/                 README 用の画像・ポスター
```

> **注意：このリポジトリだけではプロジェクトを開けません。**
> ライセンスの都合で、Fab／マーケットプレイスのアセット、Tripo で生成した 3D モデル、
> 一部の外部素材は含めていません。コードと自作アセットの閲覧用です。

## 🤖 AI駆動開発について

主な実装は Claude Code で行い、木下は設計・指示・確認・修正・調整を担当しました（開発期間：実働約1か月）。

### なぜ MCP で Unreal Engine につないだか

チャット型の AI は C++ は書けても、Blueprint は直接作れません。
VibeUE（UE 用 MCP サーバー）でエンジンにつなぐことで、AI が Blueprint も作成でき、
ゲームを動かして結果まで確かめられるようにしました。

### 工夫したこと

- **数値と図で伝える**：「マップの上側に」のような言葉の指示では、画面と UE の座標で上下左右がずれて、建物が反対側に置かれました。
  基準を書いたマップ完成図・配置図・座標を渡すことで、大きな配置ミスがなくなりました。
- **知識を分けて渡す**：失敗と対処の記録が 1.9MB まで増え、AI がそれを読み込むだけで作業が進まなくなりました。
  「毎回読む基本ルール」「キーワードで必要な所だけ読む失敗の記録」「作業の引き継ぎ」の3つに分けて解決しました。
- **AI の「完成しました」を信じず確かめる**：クイズの CPU の正答率が、強さを変えても約25%のままだった不具合を実測で見つけました。
  修正後は 29%／60%／90% になることを確認しました。
- **夜間の自動テスト**：完成度が8割を超えてからは、夜間に AI にゲームを通しでプレイさせて不具合を記録させました。
  人の判断が必要なものは記録だけにして、翌日に自分で判断しました。

### うまくいかなかったこと

機能ごとに別々の AI に作らせた結果、ミニゲームを統合したときに盤面やコインの情報が消える問題が起きました。
受け渡す情報を資料にまとめて解決し、タイトルから盤面に戻るまでを通しで確認しました。
次は、機能を分ける前に、機能どうしでやり取りする情報を先に決めたいと考えています。

## デザイン資料

| マップ完成図 | 遊び方説明画面 |
|:---:|:---:|
| ![マップ完成図](Media/design/map_concept.png) | ![遊び方説明画面](Media/design/howto_concept.png) |

## ポスター

| | | |
|:---:|:---:|:---:|
| [![ポスター1](Media/poster/poster_1.png)](Media/poster/poster.pdf) | [![ポスター2](Media/poster/poster_2.png)](Media/poster/poster.pdf) | [![ポスター3](Media/poster/poster_3.png)](Media/poster/poster.pdf) |

PDF 版：[Media/poster/poster.pdf](Media/poster/poster.pdf)

## 動作環境

実行ファイル版は準備中です。

## 今後の展望

オンラインに対応して、離れた場所にいる人どうしでも一緒に遊べるようにしたいと考えています。

## 使用した素材・ツール

- 3D モデル生成：Tripo ／ キャラクターアニメーション：Mixamo ／ UI 素材の画像生成：ChatGPT、Gemini
- フォント：M PLUS Rounded 1c、BIZ UDゴシック（どちらも SIL Open Font License）
- Fab／マーケットプレイス：Cartoon City Free、Willowwood Free Lowpoly Pack（BluBlu）、Construction VOL2、
  Old West、Modular Rural Cabin、Industrial Props Pack、Procedural Building Generator、Modern Street Props、
  StyleHex Studio、Warehouse Building、Spline VFX、Downwash Dust FX、Classic Dice
- BGM・効果音：[Mixkit](https://mixkit.co/free-sound-effects/game-show/)、[効果音ラボ](https://soundeffect-lab.info/)、
  [OpenGameArt.org](https://opengameart.org/content/racing-game-result)、[OtoLogic](https://otologic.jp/)、
  [ポケットサウンド](https://pocket-se.info/)
