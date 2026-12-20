# 本体担当の PC への引き継ぎ（ミニゲーム担当の PC から）

2026-09-28 夜に作成。ミニゲーム担当の PC での作業は、ここまでで終わりです。残りの作業は、本体担当の PC の Claude Code が、この文書を読んで続けます。

---

## 1. 目的と読み方

- この文書の目的は3つあります。
  - ミニゲーム担当の PC で何を作り、何を変えたかを伝えること。
  - 残っている作業を、進める順に伝えること。
  - まだ確かめていないことを伝えること。
- 次の2つも必ず読むこと。この文書は、その2つの要約と索引です。
  - `HANDOFF.md`（リポジトリ直下）：作業の記録です。新しい節ほど上にあります。ミニゲーム担当の作業は §0.74（重機レースのコース改修）から §1.07 までです。
  - `CLAUDE.md`（リポジトリ直下）：罠と、その直し方のメモです。
    - 同じ内容が2回入っている部分がありますが、今は直さないことになっています。
- ミニゲームの会話（チャットの Claude）の引き継ぎ：`SourceArt/BridgeInspection/HANDOFF_BridgeInspection_Chat2.md`
  - このファイルの今ある文は消さないこと。書き換えもしないこと。
  - 作業のたびに、4章の最後に「【番号】何をしたか・結果・未確認」を書き足すこと。
  - 6章の作業が終わったら、行の先頭に「（済）」を付けること。
- 報告は、いつも日本語で書くこと。報告の最後に「未確認」の一覧を書くこと。

---

## 2. 環境

- Unreal Engine 5.8。プロジェクトの場所（この PC）：`C:\UnrealEngineProject\Doboroku_dev\doboroku_dev\`
- エディタの操作には VibeUE の MCP を使う（`execute_python_code` など）。
  - 接続先は、リポジトリ直下の `.mcp.json` に書いてある（`http://127.0.0.1:8000/mcp`）。
  - 使い方は `CLAUDE.md` の 1〜11 章。
- **エディタ本体の窓を最小化すると、PIE が進まない**（ワールドの時間が 0 のまま）。
  - このとき `capture_image` は「window is minimized」で失敗する。
  - 窓を OS の入力で元に戻してはいけない。ユーザーに戻してもらうこと。
  - 最小化されているかは、エディタの Python から ctypes で調べられる（読むだけ）。`EnumWindows` と `IsIconic`。
- **C++ を変えたとき**
  1. エディタを閉じる。
  2. Visual Studio 2022 で `doboroku_dev.sln` を開く。
  3. 構成を「Development Editor / Win64」にして、`doboroku_dev` をビルドする。
  4. **ビルドは人が Visual Studio で行う。** Live Coding では入れ替わらなかったことがある（`SourceArt/BridgeInspection/Proposal_BoardConnection.md`）。
- **`.sln` は Diversion で届かない**（`.dvignore` に `*.sln` がある）。
  - 無ければ、`doboroku_dev.uproject` を右クリックして「Generate Visual Studio project files」で作る。
- Pro コントローラーを使うため、エディタは Steam から起動していた。
  - Steam に「Steam 以外のゲーム」として `UnrealEditor.exe` を登録する。
  - プロジェクト選択画面で doboroku_dev を選ぶ。
  - なお、Pro コントローラー／DualShock 4 の入力は C++ の `DoborokuHidGamepad`（HID から直接読む）が受けている（`CLAUDE.md` 参照）。
- ミニゲームを盤面から通さずに直接開いたとき
  - `BP_DoborokuGameInstance.bHasSavedGame` は false になる。
  - このとき CPU の強さは「ふつう」になる（3章）。

---

## 3. 3つのミニゲームの今の状態

盤面のミニゲームマスに止まると、C++ の `UDoborokuGameLibrary::PickMinigameLevel()` がレベルを選ぶ。

- 今は、3つの中から「直前に選ばれたもの以外」をランダムに選んでいる。
- これを決まった順番に変えるのが、5章の【60】。

どのミニゲームも4人で遊ぶ。人間が足りない分は CPU になり、順位を盤面に返す。

CPU の強さは、盤面の難易度に合わせてある（【56】、HANDOFF §0.99）。

- 盤面の値：`BP_DoborokuGameInstance.SavedCPUStrengthLevel`（0 やさしい／1 ふつう／2 むずかしい）
- ミニゲームがこれを読むのは、`bHasSavedGame` が true のときだけ。false なら「ふつう」。
- 各ミニゲームの GameState に次のものがある。値を変えるときは、この表（GameState の既定値）だけを直す。
  - `CPULevel`
  - 関数 `ApplyCPULevel()`
  - 表 `Level<名前>` = [やさしい, ふつう, むずかしい]
- 作った道具：`Tools/Minigame/cpu_level.py`

### 3.1 重機レース

- レベル：`/Game/Maps/Lvl_RaceTest`
- 主な Blueprint：`/Game/Blueprints/`
  - `BP_GS_Race`、`BP_GM_RaceTest`、`BP_VehicleBase` と4種の重機
  - `BP_RaceCourse`、`BP_AvoidHint`、`BP_MovingObstacle_Snowman`
- 主な UI：`/Game/UI/`（`WBP_Draft`、`WBP_RaceResult` など）
- 仕様
  - 4種類の重機（ダンプトラック／ホイールローダー／ブルドーザー／ロードローラー）で、4つのコースを走る。
    - コース：アスファルト／雪／泥／砂利
  - 重機と路面の組み合わせで速さが変わる。「その場所に合った重機」が勝つ作り。
  - レースの前に重機を1人ずつ選ぶ（ドラフト、1人 7 秒）。
  - 泥と砂利は S 字で、岩の障害物がある。雪は雪だるまが動く。
  - 重機の速さは、前の版の 1.5 倍。
- 制限時間：アスファルト 15.3 秒、雪 17.5 秒、泥 22.3 秒、砂利 24.4 秒
- 難易度ごとの CPU
  - `LevelCPUBestPickChance` = [0.0, 0.5, 1.0]（ドラフトで、そのコースで最も速い空き重機を選ぶ確率）
  - 走り方は難易度で変わらない。
- 得点とラウンド数の細かい値は、その後も変わっている。使う前に `HANDOFF.md` で最新の値を確かめること。

### 3.2 下水道管そうじ

- レベル：`/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner`
- 主な Blueprint：`BP_GS_PipeCleaner`、`BP_CleanerRobot`、`BP_PipeWave`
- 仕様
  - 清掃ロボットで、管の中の汚れを取る。多く取った人が勝ち。
  - 操作
    - スティックの上下で前進・後退。
    - 左右でその場で回る（120°/秒）。
    - カメラが後ろから追う速さは 14。
  - 画面に「のこり N こ」を出す。
- 制限時間 40 秒。
  - 残り 13 秒で予告が出る。
  - 残り 10 秒で「下水がくるぞ！」の波が来る。
- 難易度ごとの CPU（2.5 秒ごとに狙う汚れを選び直す）

  | | やさしい | ふつう | むずかしい |
  |---|---|---|---|
  | `CPUFarGoalChance`（ランダムな汚れを狙う確率） | 0.35 | 0.15 | 0 |
  | `CPUPauseChance`（少し止まる確率） | 0.35 | 0.15 | 0 |
  | `CPUPauseTime`（止まる秒数） | 1.2 | 0.8 | 0 |

### 3.3 橋の点検（ミニゲーム担当の PC で新しく作った）

- レベル：`/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection`
- アセット：`/Game/MiniGames/BridgeInspection/` の下（Blueprints、UI、Textures、Materials、Input、Maps など）。背景は `/Game/UI/Minigame/T_BridgeInspectBG`。
- 主な Blueprint：`BP_GS_BridgeInspection`、`BP_GM_BridgeInspection`、`BP_BridgeInspectionPC`、`WBP_BridgeInspectHUD`
- 仕様書：`SourceArt/BridgeInspection/`
  - `BridgeInspection_Spec.md`（第2版）
  - 追加仕様書 `_Add2_UI`、`_Add3_Intro`、`_Add4_Legend`
  - `Defects/` の追加仕様書1
- 仕様
  - 4人が同じ画面で、道路の橋を横から見る。
  - 各自の虫めがねを動かし、傷み（変状）を見つけたら A ボタンを押す。
  - 当たりなら点が入る。はずれなら、その人は 3 秒動けない（虫めがねが灰色になる）。
  - 変状は4種類で、各5個がランダムな場所に出る。
    - 鉄筋露出 8点、剥離 6点、腐食 6点、遊離石灰 4点。
    - 並べ方は、前もって作った100通りから選ぶ。
  - 順位は、点数 → その点数に先に届いた順 → くじ。
  - 画面の形が 16:9 でないときのずれを直すため、HUD は 1920×1080 の箱（ScaleBox）に入れてある。
- **制限時間 30 秒**（【59】で 60 秒から変えた）。
  - 置き場所は `BP_GS_BridgeInspection.RemainingTime` の既定値の1か所だけ。
  - 20 個全部見つかれば、その時点で終わる。
- 難易度ごとの CPU

  | | やさしい | ふつう | むずかしい |
  |---|---|---|---|
  | `LevelCPUSpeed`（虫めがねの速さ px/秒） | 500 | 700 | 850 |
  | `LevelCPUMissRate`（外す確率） | 0.25 | 0.10 | 0.05 |
  | `LevelCPUThinkMin`（考える時間の最小、秒） | 4.0 | 3.0 | 2.0 |
  | `LevelCPUThinkMax`（考える時間の最大、秒） | 6.0 | 5.0 | 3.5 |

- BGM と音
  - 今は、下水道管と同じ BGM・開始音・得点音・結果の音楽が鳴る（C++ の `DoborokuAudioDirector`）。
  - 橋の点検だけの BGM `/Game/Audio/BGM/BGM_Bridge` は取り込み済みだが、まだ鳴らしていない（5章）。

### 3.4 音（3つに共通）

- ミニゲームの開始の音は、3つとも同じアセット `/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン` を鳴らしている。
- 下水道管と橋の点検で、開始の音が説明画面を閉じたときに鳴るのは、わざとそうしている（不具合ではない）。
- 取り込んだが、まだ鳴らしていない音（鳴らすには C++ が要る。5章）
  - BGM：`/Game/Audio/BGM/`
    - `BGM_Board_Quiz`（103.43 秒）
    - `BGM_Board_FinalTurn`（209.89 秒）
    - `BGM_Pipe`（432.04 秒）
    - `BGM_Bridge`（301.92 秒）
  - 盤面の効果音：`/Game/Audio/SE/Board/`
    - `SE_Board_Build`、`SE_Board_Earthquake`、`SE_Board_Coin`、`SE_Board_Point`、`SE_Board_Defend`
  - `/Game/Audio/SE/Minigame/SE_Minigame_Start`

---

## 4. ミニゲーム担当の PC で、盤面側と共通のアセットを変えたもの

- 範囲：`HANDOFF.md` のミニゲーム担当の節（§0.74 重機レースのコース改修 〜 §1.07）の記録から集めた。
- この PC では、それより前に盤面・マップの作業もしている（§0.73 以前と、同じ番号で並んでいる盤面側の節）。
  - その変更は `HANDOFF.md` のそれぞれの節に記録してある。ここには並べていない。
- 同じ時期の盤面側の節（例：§0.75「クイズ問題25問」、§0.74「損傷した橋の渡り方」）は、盤面担当の会話の作業で、ここには含めていない。

### 4.1 C++（盤面側）

どちらも【47】で変えた（HANDOFF §0.95）。ビルド済みで、30 回呼んで同じミニゲームが続かないことを確かめた。

- `Source/doboroku_dev/DoborokuGameLibrary.cpp` の `PickMinigameLevel`：`Levels[]` に `/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection` を足した。
- `Source/doboroku_dev/DoborokuAudioDirector.cpp` の `Tick`
  - `else if (Map == TEXT("Lvl_PipeCleaner"))` を `... || Map == TEXT("Lvl_BridgeInspection")` にした。
  - これで、橋の点検で下水道管と同じ BGM・音が鳴る。
- 変える前の控え：`SourceArt/BridgeInspection/Backup_Cpp/`
  - `DoborokuGameLibrary.cpp/.h`、`DoborokuAudioDirector.cpp/.h`
  - 今のファイルとの差は、上の2か所だけ（.h は同じ）。
- 変更の説明：`SourceArt/BridgeInspection/Proposal_BoardConnection.md`
- 本体担当に、C++ を変えたことを伝えたかは未確認（6章）。

### 4.2 ミニゲームの開始の音のアセットの差し替え（【61】、HANDOFF §1.03）

- `/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン` の中身を、`SourceArt/Audio/BGM_mp3/SE_Minigame_Start.wav` に取り込み直した（0.71 → 1.64 秒）。
- アセットの名前・場所・設定は変えていない。3つのミニゲームとも、この音が変わる。
- 控え：`SourceArt/Handoff_Backup/Saved_Backup/Backup_req61/レースゲーム_開始ボタン.uasset`（元の `Saved/Backup_req61/` からコピーしたもの）

### 4.3 IMC（入力の割り当て）の直し

- 実行時に読まれるのは `DefaultKeyMappings.Mappings` で、古い `Mappings` ではない（`CLAUDE.md` 参照）。
- 【35】（HANDOFF §0.95）：`/Game/MiniGames/BridgeInspection/Input/IMC_BridgeInspect`
  - キーが実行時の配列に入っていなかったので、入れた。
  - 移動の修飾（Negate・Swizzle）も付けた。
- 【50】（HANDOFF §0.96、`Tools/Input/imc_live_fix.py`）：次の2つの実行時の配列に、足りなかったキーを足した。古い `Mappings` はそのまま残している。
  - `/Game/Input/IMC_Draft`（重機選択）
  - `/Game/MiniGames/PipeCleaner/Input/IMC_Cleaner`
- `/Game/Input/IMC_Vehicle`（レースの運転）は変えていない。どちらの配列にも矢印キーが無いまま。

### 4.4 盤面側（`/Game/Doboroku/`）

- ミニゲーム担当の期間には、変えていない。
- ミニゲームが盤面の `BP_DoborokuGameInstance` の `SavedCPUStrengthLevel` と `bHasSavedGame` を読むだけ（【56】）。

### 4.5 共通の場所（`/Game/Doboroku/` の外）で、足したもの・変えたもの

- `/Game/Audio/`
  - BGM 4曲（`/Game/Audio/BGM/`）を足した。
  - 効果音6つ（`/Game/Audio/SE/Board/` の5つ、`/Game/Audio/SE/Minigame/SE_Minigame_Start`）を足した。
  - Sound Class（`SC_*`）と、前からある `/Game/Audio/SE/Quiz/` は変えていない。
- `/Game/UI/Minigame/`
  - `T_BridgeInspectBG` を足した。
  - ほかにも、レース・下水道管の UI の画像を足した（`T_Draft_*`、`T_Pipe_SewageWarning`、`T_Pipe_DirtRemain` など）。
- `/Game/UI/`
  - 変えた：`WBP_Draft`、`WBP_RaceResult`、`WBP_GoalCelebration`、`WBP_RaceHUD`、`WBP_RaceInfo`、`WBP_RaceCaption`
  - 新しく作った：`WBP_RaceCommonHUD`、`WBP_PlayerPlate`
  - 足した画像：`T_RaceIntroBG`、`T_MinigameResultBG`
- `/Game/Blueprints/`
  - `BP_GS_Race`、`BP_GM_RaceTest`、`BP_RacePC`
  - `BP_VehicleBase` と4種の重機
  - `BP_RaceObstacle`、`BP_MovingObstacle_Snowman`、`BP_AvoidHint`
  - `BP_RaceCourse`（新規）
- `/Game/Maps/Lvl_RaceTest`
  - コースの幅を広げ、アーチの天井と S 字のコースを付けた。
  - 障害物と雪だるまの設定を変えた。
- `/Game/Materials/`
  - 新しく作った：`M_RaceCeilingMatte`、`MI_Wall_SCeiling`、`M_BasicShape_Spline`、`M_Surface_Spline`、`MI_Wall_Spline`、`MI_Mud_Spline`、`MI_Gravel_Spline`
  - `M_GoalChecker` などの値を変えた。
  - テスト用の `/Game/Materials/Test/MI_Wall_TwoSidedTest` は削除した（空のフォルダは残っている）。
- `/Game/MiniGames/PipeCleaner/` の下
  - `BP_GS_PipeCleaner`、`BP_CleanerRobot`、`BP_PipeWave`、`BP_GM_PipeCleaner`
  - UI（`WBP_PipeCleanerHUD`、`WBP_PipeCleanerCommonHUD`、`WBP_PipeCleanerResult` など）、`IMC_Cleaner`
  - 試しに作った `FX/NS_PipeWaveSplash` は削除した（空の `FX` フォルダは残っている）。
- `/Game/MiniGames/BridgeInspection/` の下：全部、新しく作ったもの。
- `Config/DefaultEngine.ini`
  - 固定フレームレートを試したあと、控えから元に戻した（差分なし、HANDOFF §0.78）。
  - 控えは `Saved/race_course/DefaultEngine.ini.bak_fixedrate`。コピーが `SourceArt/Handoff_Backup/Saved_Data/race_course/` にある。
- 詳しい変更の中身は、HANDOFF.md の各節の「変えたアセット」の項を見ること。

---

## 5. 残っている作業（進める順）

### 5.1 【60】ミニゲームを決まった順番で出す

- 指示文は下の「【60】の指示文」の欄にある。その内容に従うこと。
- 補足（ミニゲーム担当の PC で調べたこと）
  - 回数を GameInstance（`BP_DoborokuGameInstance`）に置くのは、ミニゲームへ行くと盤面のレベルが開き直し、GameMode や GameState では消えてしまうため。
  - C++ の `PickMinigameLevel` の中の `static FName Last` は、エディタで PIE をやり直しても残ってしまう。
- 参考になる場所
  - 呼ぶ場所：`BP_DoborokuGameMode` の、到着のあとのレベル移動の分岐（`Delay` → `PickMinigameLevel` → `OpenLevel`）。
  - 新しいゲームかミニゲームからの復帰かは、`BP_DoborokuGameInstance.bHasSavedGame` で見分けられる。
    - 例：C++ の `UDoborokuFirstPersonSettings` は、盤面が `bHasSavedGame=false` で開いたときに、値を戻している（`CLAUDE.md` 参照）。
  - 確認に使える道具：`Tools/Test/mini_check.py`（`land_minigame()` で、サイコロの目を固定してミニゲームのマスに止める）。

> **【60】の指示文**（ユーザーの文をそのまま載せた）
>
> 【60】盤面のミニゲームマスで、ミニゲームを決まった順番で出す
> - 盤面のミニゲームマスに止まるたびに、1回目＝レース、2回目＝下水道管、3回目＝橋の点検、4回目＝レース……と、この順番をくり返して出すようにする。今の「直前以外からランダム」はやめる。
> - この作業だけは、盤面側を変えてよい。変えてよいのは次の3つだけ。
>   1. C++ の UDoborokuGameLibrary::PickMinigameLevel()
>   2. GameInstance（BP_DoborokuGameInstance、または C++ の GameInstance）に、ミニゲームを何回出したかを数える整数を1つ足すこと
>   3. 盤面で「新しいゲームを始める」処理の中で、その数を 0 に戻すこと
> (a) 先に調べて報告すること：新しいゲームを始める処理がどこにあるか。回数を GameInstance に置いたとき、ミニゲームから盤面に戻るときに値が消えないか。
> (b) 回数は、PickMinigameLevel が呼ばれたときに増やす。今ある static の「直前に選んだもの」の変数は、使わないようにする（消さずに残してよい）。
> (c) 変える前の C++ と Blueprint のファイルは、SourceArt/BridgeInspection/Backup_Cpp_req60/ に写しておくこと。
> (d) C++ を書き換えたら、ビルドはしないで、そこで止まって報告すること。ビルドは人が Visual Studio で行う。ビルドしてエディタを起動し直したら、人から「続けて」と送る。
> (e) 「続けて」のあと、確認は走らせずに行う：PickMinigameLevel をエディタから続けて 7 回呼び、レース→下水道管→橋の点検→レース→下水道管→橋の点検→レース の順になることを確かめる。そのあと、「新しいゲームを始める」処理を1回呼んでから、もう一度呼び、レースに戻ることを確かめる。
> - 本体担当に伝えるので、変えた場所（ファイル名、関数名、足した変数の名前）を、報告の最初にまとめて書くこと。
> 盤面側と C++ は、【60】で許した3つ以外は変えないこと。Diversion の操作はしないこと。
> 報告の最後に「未確認」の一覧を書くこと。

### 5.2 音の C++（`SourceArt/Audio/Proposal_Audio_Cpp.md` の内容）

- **この案は、人（とチャットの Claude）が確かめてから入れること。** まだコンパイルもしていない。書いてある行番号は目安。
- 中身
  - `DoborokuAudioDirector.h/.cpp`
    - 効果音の種類を足す：建設、地震、コイン、ポイント、防いだ。
    - 盤面の効果音の音量 `BoardSEVolume` を足す。
    - 地震の音を止める関数を足す。
    - BGM の種類を足す：クイズ中、7ターン目、下水道管、橋の点検。
  - `Tick` で BGM を切り替える。
    - クイズの画面が出ている間は、クイズの BGM。
    - 7ターンモードで `CurrentRound` が `MaxRounds` になったら、7ターン目の BGM。
    - 下水道管と橋の点検を、レベル名で分ける。
  - `DoborokuReflection.h` に、byte を読む関数を足す。
  - 盤面の効果音は、C++ の演出の始まりで鳴らす（建設・橋・地震の建物・豪雨の演出、得点の表示）。
    - Blueprint のルールの関数では鳴らさない。CPU の番では、駒が歩く前に走ってしまうため。
- 開始の音はアセットの差し替えで済んだので、C++ は要らない（4.2）。
- ビルドのあとに確かめることは、案の「4. 確かめること」にある。
- **5.1 と 5.2 は、C++ を1回の変更とビルドにまとめてよい。**
  - C++ を変える前に、変えるファイルの控えを取ること。

### 5.3 そのあとの確認

1. コントローラーを有線でつなぎ、3つのミニゲームで 1P と 2P の入力を確かめる。
   - 説明画面が A で閉じるか。
   - 自分のものだけが動くか。
   - 決定の操作が効くか。
2. 盤面から通しで遊んで確かめる（人間 2〜4 人）。
   - 難易度ごとの CPU（やさしい／ふつう／むずかしい）
   - ミニゲームの順番（5.1）
   - 音（5.2）：BGM が切り替わるか、効果音が BGM に埋もれないか、音が2回鳴らないか
   - 下水道管で CPU が止まったままになっていないか
   - 橋の点検の 30 秒での CPU の強さ（人間とのつり合い）
   - 橋の点検で空振りしたあと、3 秒で虫めがねの色が戻るか

---

## 6. 未確認の一覧

これまでの報告の「未確認」のうち、まだ確かめていないものを並べた。

- あとの作業で済んだと記録があるものは、外した。
  - 例：【55】の説明画面、IMC の古い配列の件、BGM の取り込み。
- 詳しくは、HANDOFF.md の各節の「未確認」を見ること。

### 6.1 盤面とのつながり
1. 本体担当に、C++（`PickMinigameLevel`、`DoborokuAudioDirector`）を変えたことを伝えたか。
2. 実際の盤面プレイで、橋の点検が選ばれること。そのときの BGM・開始音・得点音。
3. 盤面から来たとき（`bHasSavedGame` が true）に、保存された難易度が読まれること。
   - やさしい・むずかしいで走らせたことはない。
4. 盤面でミニゲームのマスに続けて止まったときの選ばれ方。
   - 30 回の確認は、関数を直接呼んだもの。
5. 7ターンモードの最終ラウンドで、最後の人がミニゲームのマスに止まると止まってしまう。
   - `CLAUDE.md` には「Known unfixed (2026-09-26)」とある。
   - ミニゲーム担当は直していない。直ったかどうかも確かめていない。
6. 同点のとき番号の若い順に決まるので、全員 0 点でも 1P が 1位の報酬を得る（HANDOFF §0.76、直していない）。
7. `GetBoardHumanPlayerCount` は、人間 0 人でも 1P を人間として数える（HANDOFF §0.76、直していない）。

### 6.2 入力（3つとも）
1. 実物のパッド（XInput と Pro Controller の HID）での操作。これまでの確認は、キーの注入（ユーザー0）だけ。
2. 人間 2〜4 人のとき、2P〜4P のパッドで説明画面を閉じられること、自分のものだけが動くこと。
3. 移動の向き（WASD・矢印・スティック）。走らせて確かめていない。
4. 下水道管の ←→ でロボットが回る向き。A・D と同じ向きにしただけ。
5. `IMC_Vehicle` には矢印キーが無い。

### 6.3 重機レース
1. CPU どうしだと走りのばらつきが大きく、「路面に合った重機が勝つ」がくじ引きに近くなっている。
   - 同じ重機で、1台あたりの標準偏差が 2〜4 秒ある。
2. 左右のスタート位置で、有利・不利があるか。
   - 3 回ずつでは分からなかったので、調べるのを打ち切った。
   - ホイールローダー以外の重機では測っていない。
3. 泥で、CPU が全員スタートの少し先で止まるレースが、まれにある。原因は調べていない。
   - 【33】で一部を直した。止まる瞬間そのものは再現していない。
4. 新しい制限時間が、人間が遊ぶと短すぎないか（CPU での実測だけで決めた）。
5. 雪のコースを人間が走ったときの感じ。
6. 大きくした障害物と雪だるまのまわりでの、CPU の走り方と当たり判定。
7. やさしい・ふつうで CPU がランダムに重機を選ぶ場面。ドラフトの画面の表示。
8. 同じ重機を何人かが選んで始まったレース。人間と CPU・時間切れの自動選択が混ざったときの札の並び。
9. ゴール順位の画像、結果画面の名前と CPU マーク、合計点の表示。実際の流れで出た画面では見ていない。
10. 時間切れのとき、ゴールの音が鳴る（HANDOFF §0.85 表の5番、直したかは確かめていない）。
11. `WBP_RaceInfo` の「3回戦中」は固定の文字で、実際は4レースある（HANDOFF §0.76）。
12. S 字の天井と床・壁を、スタート直後以外の場所で見ていない。分割画面と、パッケージしたゲームでも見ていない。
13. 16:9 以外の画面での、ドラフトの札と重機の位置関係。

### 6.4 下水道管そうじ
1. 全員 CPU だと、毎回ほぼ同じ点数・順位になっていた（HANDOFF §0.85）。
   - 【56】で乱数を入れた。その後の点数と順位は確かめていない。
2. やさしい・ふつうで、CPU の「少し止まる」が実際に起きること。点数がどれだけ下がるか。
3. 2P の CPU が 20 秒で 0 点だった回がある（HANDOFF §1.00）。変更によるものかは分からない。
4. 波の見た目（予告の文字の弾む動き、波のあとの汚れの位置）。実際の流れで、波の3秒前に出て、波の瞬間に消えること。
5. 「のこり N こ」が、汚れを取ると減ること。波の間は変わらないこと。
6. 人間 1〜3 人のときの HUD の位置。人間 4 人で、右上の表示が 2P・4P のプレートに重なる件（HANDOFF §0.85 表の6番）。
7. CPU が枝管の奥まで入れるか。
8. 実物のスティックでの回り方。

### 6.5 橋の点検
1. 実際に空振りしたとき、灰色から 3 秒後に色が戻ること。止まった状態は、強制して撮っただけ。
2. 30 秒で、走らせての確認をしていない。
   - 30 から数え始めること、0 で終わること、結果画面へ進むこと。
   - 人間と CPU がどのくらい見つけられるか。
3. 虫めがねを実際に動かしたときの見た目。見つけた印と点数の表示が、新しい画像と重ならないか。
4. 16:9 でない窓での見え方（説明・カウントダウン・結果の画面も）。
5. 人間 2〜4 人のときの、2P〜4P の輪と並べ方。
6. 51 番以外の並べ方を、ゲームの画面で見ていない。
7. 支承に腐食が出た場面。
8. 虫めがねの始めの位置と下の端（y 850）が、一覧の絵にかかる件。直していない。
9. CPU が下の方（y 810）の変状を狙って動くところ。
10. 変状の絵の色が、新しい橋の絵と合っているか。数値では測っていない。
11. 見た目「基本形」「Rodin の模型」を選んだときの見え方。
12. 画面の豆知識と遊離石灰の説明の根拠。ポスター等に書く前に、国土交通省の要領などの原文で確かめること。

### 6.6 音
1. 取り込んだ効果音6つと BGM 4曲を、1つも聞いていない。
2. 開始の音が 1.64 秒になって、カウントダウンの音と重ならないか。
3. BGM の終わりの無音
   - `BGM_Board_Quiz` と `BGM_Board_FinalTurn` は切った。切った後の終わり方と、ループの継ぎ目が自然か。
   - `BGM_Pipe` と `BGM_Bridge` は、無音が残ったまま。
4. MP3 のアセットが、パッケージ化の後も鳴るか。
5. 盤面の新しい効果音と BGM の、大きさのつり合い。
6. 音の C++ の案（5.2）はコンパイルしていない。水門・擁壁の建設の演出がどのクラスか（ビルドの前に確かめる）。

### 6.7 そのほか
1. Niagara が、パッケージしたゲームやスタンドアロンで描画されるか。PIE では描画されなかった。
2. `HANDOFF.md` に、同じ番号の節が2系統ある。直していない。
3. `CLAUDE.md` に、同じ案内が2回入っている。今は直さないことになっている。

---

## 7. 決まり

- 盤面側（`/Game/Doboroku/`）と C++ は、許された作業（5.1・5.2 など、ユーザーが認めたもの）以外では変えない。
- Diversion の操作はしない。コミットはユーザーが行う。
- 確かめていないことは、報告の「未確認」に書く。
- 変える前のファイルは、控えを取る。
  - アセットの控えは `Saved/` に置くと Diversion で届かない。もう一方の PC にも要る控えは、届く場所にコピーすること。
- 作業記録は `HANDOFF.md` に新しい節として足す（先頭に足している）。
- 罠のメモは `CLAUDE.md` に書き足す。

---

## 8. 受け渡しで届くもの・届かないもの（`.dvignore` を読んで判断した）

- Diversion のコマンドは使っていない。`.dvignore` の中身だけから判断した。
- 実際に届いたかは、受け取った PC で確かめること。
- 主な規則
  - 届かない：`SourceArt/**/*.png`、`SourceArt/**/*.tga`、`Saved/*`、`Intermediate/*`、`*.sln`、`*.obj`（どの場所でも）、`*.log`、`*.pdb`、`*.exe`、`*.lib`
  - `!Content/**` で、Content の下は全部届く。

| もの | 届くか | 理由・メモ |
|---|---|---|
| `SourceArt/` の下の .md・.wav・.mp3・.cpp・.h・.uasset・.json・.zip | 届く | 除外の規則に当たらない |
| `SourceArt/` の下の .png（BridgeInspection 25枚、UI/MinigameUI 53枚） | **届かない** | `SourceArt/**/*.png` |
| `SourceArt/BridgeInspection/3Dmodel/base.obj` | **届かない** | `*.obj` |
| `HANDOFF.md`、`CLAUDE.md`、`HANDOFF_MainPC.md` | 届く | |
| `SourceArt/BridgeInspection/HANDOFF_BridgeInspection_Chat2.md` | 届く | |
| `SourceArt/Audio/Proposal_Audio_Cpp.md` | 届く | |
| `SourceArt/BridgeInspection/Proposal_BoardConnection.md` | 届く | |
| `SourceArt/BridgeInspection/Backup_Cpp/`（C++ の控え） | 届く | |
| `Tools/` の下のスクリプト（.py、.ps1、.cs） | 届く | `__pycache__` の .pyc も届くが、不要 |
| `Saved/Backup_*`（アセットの控え） | **届かない** | `Saved/*` → コピーした（下の表） |
| `Saved/` の下のデータ（道具が読む json） | **届かない** | `Saved/*` → コピーした（下の表） |
| `Saved/` の下のスクリーンショット | **届かない** | `Saved/*`。コピーしていない（必要なら撮り直す） |
| `Source/` の C++（.cpp、.h、.cs） | 届く | |
| `doboroku_dev.sln` | **届かない** | `*.sln`。.uproject から作る（2章） |
| `Binaries/Win64/*.dll` | 届く | .pdb・.exe・.lib は届かない。本体担当の PC でビルドし直すので不要 |
| `/Game/MiniGames/BridgeInspection/` | 届く | Content の下 |
| `/Game/Audio/`（BGM・効果音） | 届く | Content の下 |
| `/Game/UI/Minigame/T_BridgeInspectBG` | 届く | Content の下 |

### 8.1 コピーしたもの（`SourceArt/Handoff_Backup/`）

- 元の場所のファイルは、消していない。動かしてもいない（コピーだけ）。
- PNG と .obj は、`SourceArt/` の下に置いても届かない。なので zip にまとめた（.zip は除外の規則に当たらない）。

| コピー先 | 元 | 中身・何に使うか |
|---|---|---|
| `SourceArt/Handoff_Backup/Saved_Backup/Backup_req56/` | `Saved/Backup_req56/` | 【56】の前の `BP_GS_Race`、`BP_GS_PipeCleaner`、`BP_CleanerRobot`、`BP_GS_BridgeInspection` |
| `SourceArt/Handoff_Backup/Saved_Backup/Backup_req57/` | `Saved/Backup_req57/` | 【57】の前の `BP_GS_BridgeInspection`、`WBP_BridgeInspectHUD` |
| `SourceArt/Handoff_Backup/Saved_Backup/Backup_req58/` | `Saved/Backup_req58/` | 【58】の前の `BP_GS_BridgeInspection` |
| `SourceArt/Handoff_Backup/Saved_Backup/Backup_req59/` | `Saved/Backup_req59/` | 【59】の前の `BP_GS_BridgeInspection`（制限時間 60 秒の版） |
| `SourceArt/Handoff_Backup/Saved_Backup/Backup_req61/` | `Saved/Backup_req61/` | 差し替える前の開始の音 `レースゲーム_開始ボタン.uasset`（0.71 秒の版） |
| `SourceArt/Handoff_Backup/Saved_Data/BridgeInspection/` | `Saved/BridgeInspection/*.json` | 橋の点検の変状の候補・100通りの並べ方（`grid_layouts.json` など）、HUD の配置の控え（`hud_slots_before49.json`） |
| `SourceArt/Handoff_Backup/Saved_Data/race_course/` | `Saved/race_course/*.json`・`*.txt`・`DefaultEngine.ini.bak_fixedrate` | レースのコースを広げる前の座標（`widen_backup.json`）、障害物・ヒント・雪だるまの控え、下水道管の汚れの配置、計測の記録 |
| `SourceArt/Handoff_Backup/Saved_Data/root/` | `Saved/bridge_look_*.json` | 橋の見た目の合わせの計算結果（`Tools/BridgeInspection/bridge_look.py` などが読む） |
| `SourceArt/Handoff_Backup/SourceArt_png_obj.zip` | `SourceArt/` の下の .png 78枚と .obj 1つ | 仕様書の見本・取り込み前の画像・橋の3D模型（取り込み直すときに要る）。中のフォルダ構成は元と同じ |

- 控えのアセット（.uasset）の使い方
  - 戻したいアセットのファイル（`Content/...` の同じ名前のもの）を、エディタを閉じてから上書きする。
  - アセットの置き場所は、HANDOFF.md の各節に書いてある。
- 道具のスクリプトは `Saved/...` のパスを読む。控えのデータを使うときは、コピー先から `Saved/` の同じ場所へ戻してから使う。

---

## 9. コミットしてほしいもの（ユーザーが自分でコミットする）

ミニゲーム担当の PC で足したもの・変えたもの（Diversion の状態は見ていないので、実際の差分と照らし合わせること）

- 文書
  - `HANDOFF_MainPC.md`（新規）
  - `HANDOFF.md`
  - `CLAUDE.md`
  - `SourceArt/BridgeInspection/HANDOFF_BridgeInspection_Chat2.md`
- `SourceArt/`
  - `SourceArt/Handoff_Backup/`（新規：控えと zip）
  - `SourceArt/BridgeInspection/`：仕様書の .md、`Proposal_BoardConnection.md`、`Backup_Cpp/`（.png と .obj は届かないので、zip の方で渡す）
  - `SourceArt/Audio/Proposal_Audio_Cpp.md`
  - `SourceArt/Audio/BGM_mp3/`：`Audio_Spec_Add5.md`、.mp3 4つ、.wav 6つ
  - `SourceArt/UI/MinigameUI/` の .md
- C++（【47】で変えたもの）
  - `Source/doboroku_dev/DoborokuGameLibrary.cpp`
  - `Source/doboroku_dev/DoborokuAudioDirector.cpp`
- `Tools/`
  - `Tools/Audio/`、`Tools/BridgeInspection/`、`Tools/Minigame/`、`Tools/Input/`、`Tools/Race/`、`Tools/Test/`、`Tools/UI/`
  - `__pycache__` は不要。
- `Content/`
  - `Content/MiniGames/BridgeInspection/`（新規、全部）
  - `Content/Audio/BGM/`、`Content/Audio/SE/Board/`、`Content/Audio/SE/Minigame/`（新規）
  - `Content/MiniGames/racegame/sound/start/レースゲーム_開始ボタン.uasset`（中身を差し替えた）
  - `Content/MiniGames/PipeCleaner/`（Blueprints・UI・Input・Maps を変えた）
  - `Content/UI/Minigame/`（`T_BridgeInspectBG` ほか、足した画像）
  - `Content/UI/`（レースの UI、`T_RaceIntroBG`、`T_MinigameResultBG`）
  - `Content/Blueprints/`（レースの Blueprint）
  - `Content/Materials/`（`*_Spline` と天井のマテリアル）
  - `Content/Maps/Lvl_RaceTest.umap`
  - `Content/Input/IMC_Draft.uasset`
- コミットしなくてよいもの
  - `Binaries/`：本体担当の PC でビルドし直す。
  - `Saved/`：届かない。必要なものはコピーした。
