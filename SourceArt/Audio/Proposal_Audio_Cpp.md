# C++ の変更案：効果音と BGM（追加仕様書5 の (c)）

2026-09-28 作成。**まだ C++ は変えていない。** 【60】（ミニゲームの順番）と一緒に変えて、ビルドする。

## 0. 前提

- 取り込み済みのアセット（すべて Sound Class `SC_SE`、Volume 1.0、ループなし）
  - `/Game/Audio/SE/Board/SE_Board_Build`（1.26 秒）
  - `/Game/Audio/SE/Board/SE_Board_Earthquake`（10.79 秒）
  - `/Game/Audio/SE/Board/SE_Board_Coin`（1.38 秒）
  - `/Game/Audio/SE/Board/SE_Board_Point`（1.06 秒）
  - `/Game/Audio/SE/Board/SE_Board_Defend`（2.26 秒）
  - `/Game/Audio/SE/Minigame/SE_Minigame_Start`（1.64 秒）
- ミニゲームの開始の音は、C++ が鳴らしているアセット（`/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン`）の中身を `SE_Minigame_Start.wav` に取り込み直した。C++ の変更はいらない（3つのミニゲームとも、この1つのアセットを鳴らしている）。
- **BGM 4曲は、2026-09-28 夜に `/Game/Audio/BGM/` へ MP3 のまま取り込んだ**（Sound Class `SC_BGM`、Volume 1.0、ループ有効）。
  - 長さ：`BGM_Board_Quiz` 103.43 秒、`BGM_Board_FinalTurn` 209.89 秒（この2曲は同じ日に、終わりの無音を切ったものに取り込み直した）、`BGM_Pipe` 432.04 秒、`BGM_Bridge` 301.92 秒。
  - まだどこからも鳴らしていない。下の案の C++ を入れると鳴る。
- 盤面の効果音5つ（建設・地震・コイン・ポイント・防いだ）を Blueprint に入れなかった理由：
  - これらの場面を画面に見せているのは C++ の演出である。建設の演出、橋の演出、地震の建物の演出、豪雨の演出、得点の表示がそれにあたる。
  - Blueprint のルールの関数は、CPU の番では「サイコロを振った瞬間」にまとめて走る。駒が歩く前に走るので、そこで鳴らすと絵より先に音が出る。
  - 演出の側（C++）でも鳴らすようにすると、音が2回鳴る。
  - だから、音は C++ の演出の始まりに付ける。

## 1. `DoborokuAudioDirector.h`

### 1-1. 効果音の種類を増やす

変更前：
```cpp
enum class EDoborokuSE : uint8
{
	Score,        // points / coins gained
	Start,        // minigame start button
	Goal,         // race goal
};
```
変更後：
```cpp
enum class EDoborokuSE : uint8
{
	Score,        // minigame points (pipe / bridge)
	Start,        // minigame start button
	Goal,         // race goal
	BoardBuild,   // a construction / prevention was built (show start)
	BoardQuake,   // an earthquake show starts
	BoardCoin,    // board coins gained (score popups)
	BoardPoint,   // board points gained (score popups)
	BoardDefend,  // a disaster was stopped
};
```

### 1-2. 盤面の効果音の音量と、地震の音を止める関数

変更前（44〜46 行め）：
```cpp
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BGMVolume = 0.5f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float SEVolume = 0.8f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float RainVolume = 0.6f;
```
変更後：
```cpp
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BGMVolume = 0.5f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float SEVolume = 0.8f;
	/** the new board sounds are mixed quieter (avg -19..-32 dB) than the BGM (avg -12 dB): play them at full volume */
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float BoardSEVolume = 1.0f;
	UPROPERTY(BlueprintReadWrite, Category = "Doboroku|Audio") float RainVolume = 0.6f;

	/** Fades out the earthquake sound (10.8 s) when a quake show ends earlier. */
	static void StopQuakeSE(const UObject* WorldContextObject);
```
private に足す：
```cpp
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> QuakeSE;
```

### 1-3. BGM の種類を増やす

変更前（56 行め）：
```cpp
	enum class ETrack : uint8 { None, Title, Board, Minigame, MinigameResult };
```
変更後：
```cpp
	enum class ETrack : uint8 { None, Title, Board, BoardQuiz, BoardFinalTurn, Minigame, PipeGame, BridgeGame, MinigameResult };
```
`WatchMinigame` の引数を、どのミニゲームかが分かる形にする：
```cpp
	// 変更前
	void WatchMinigame(UWorld* World, const UObject* GS, bool bRace);
	// 変更後
	void WatchMinigame(UWorld* World, const UObject* GS, bool bRace, ETrack GameTrack);
```

## 2. `DoborokuAudioDirector.cpp`

### 2-1. アセットのパス（無名 namespace に足す）
```cpp
	const TCHAR* const AudQuizBGM      = TEXT("/Game/Audio/BGM/BGM_Board_Quiz.BGM_Board_Quiz");
	const TCHAR* const AudFinalTurnBGM = TEXT("/Game/Audio/BGM/BGM_Board_FinalTurn.BGM_Board_FinalTurn");
	const TCHAR* const AudPipeBGM      = TEXT("/Game/Audio/BGM/BGM_Pipe.BGM_Pipe");
	const TCHAR* const AudBridgeBGM    = TEXT("/Game/Audio/BGM/BGM_Bridge.BGM_Bridge");
	const TCHAR* const AudBuildSE      = TEXT("/Game/Audio/SE/Board/SE_Board_Build.SE_Board_Build");
	const TCHAR* const AudQuakeSE      = TEXT("/Game/Audio/SE/Board/SE_Board_Earthquake.SE_Board_Earthquake");
	const TCHAR* const AudCoinSE       = TEXT("/Game/Audio/SE/Board/SE_Board_Coin.SE_Board_Coin");
	const TCHAR* const AudPointSE      = TEXT("/Game/Audio/SE/Board/SE_Board_Point.SE_Board_Point");
	const TCHAR* const AudDefendSE     = TEXT("/Game/Audio/SE/Board/SE_Board_Defend.SE_Board_Defend");
```

### 2-2. `PlaySE`

変更前：
```cpp
	const TCHAR* Path = Kind == EDoborokuSE::Score ? AudScoreSE : (Kind == EDoborokuSE::Start ? AudStartSE : AudGoalSE);
	if (USoundBase* S = AudLoad(Path)) UGameplayStatics::PlaySound2D(W, S, Self->SEVolume);
```
変更後：
```cpp
	const TCHAR* Path = AudGoalSE;
	switch (Kind)
	{
	case EDoborokuSE::Score:       Path = AudScoreSE; break;
	case EDoborokuSE::Start:       Path = AudStartSE; break;
	case EDoborokuSE::BoardBuild:  Path = AudBuildSE; break;
	case EDoborokuSE::BoardQuake:  Path = AudQuakeSE; break;
	case EDoborokuSE::BoardCoin:   Path = AudCoinSE; break;
	case EDoborokuSE::BoardPoint:  Path = AudPointSE; break;
	case EDoborokuSE::BoardDefend: Path = AudDefendSE; break;
	default: break;
	}
	USoundBase* S = AudLoad(Path);
	if (!S) return;
	const bool bBoard = Kind >= EDoborokuSE::BoardBuild;
	const float Vol = bBoard ? Self->BoardSEVolume : Self->SEVolume;
	if (Kind == EDoborokuSE::BoardQuake)
	{
		if (IsValid(Self->QuakeSE)) Self->QuakeSE->Stop();
		Self->QuakeSE = UGameplayStatics::SpawnSound2D(W, S, Vol);
	}
	else
	{
		UGameplayStatics::PlaySound2D(W, S, Vol);
	}
```
足す関数：
```cpp
void UDoborokuAudioDirector::StopQuakeSE(const UObject* WorldContextObject)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	if (Self && IsValid(Self->QuakeSE)) Self->QuakeSE->FadeOut(1.0f, 0.f);
	if (Self) Self->QuakeSE = nullptr;
}
```
`Tick` でワールドが替わったときに `Rain = nullptr;` と並べて `QuakeSE = nullptr;` も足す。

### 2-3. `SwitchTrack` のパスの選び方

変更前：
```cpp
	case ETrack::Title:          Path = AudTitleBGM; break;
	case ETrack::Board:          Path = AudBoardBGM; break;
	case ETrack::Minigame:       Path = AudMiniBGM; break;
	case ETrack::MinigameResult: Path = AudMiniResult; break;
```
変更後：
```cpp
	case ETrack::Title:          Path = AudTitleBGM; break;
	case ETrack::Board:          Path = AudBoardBGM; break;
	case ETrack::BoardQuiz:      Path = AudQuizBGM; break;
	case ETrack::BoardFinalTurn: Path = AudFinalTurnBGM; break;
	case ETrack::Minigame:       Path = AudMiniBGM; break;
	case ETrack::PipeGame:       Path = AudPipeBGM; break;
	case ETrack::BridgeGame:     Path = AudBridgeBGM; break;
	case ETrack::MinigameResult: Path = AudMiniResult; break;
```
音量は今の BGM と同じ `BGMVolume`（0.5）のまま。フェードインは 1.5 秒のまま。
- クイズの BGM は、クイズが始まってから終わるまでが短い（20 秒と発表の 3 秒ほど）。そのため、フェードを 0.6 秒ほどに縮めるかは、聞いて決める。

### 2-4. `WatchMinigame`（ミニゲームごとの BGM）

変更前：
```cpp
	SwitchTrack(World, bResult ? ETrack::MinigameResult : ETrack::Minigame);
```
変更後：
```cpp
	SwitchTrack(World, bResult ? ETrack::MinigameResult : GameTrack);
```

### 2-5. `Tick`（盤面の BGM の切り替えと、レベル名での振り分け）

変更前：
```cpp
	if (Map == TEXT("Doboroku_Main"))
	{
		const bool bInGame = AudArrayNum(GS, TEXT("ActiveTurnOrder")) > 0 || AudArrayNum(GS, TEXT("TurnOrderPlayers")) > 0;
		SwitchTrack(World, bInGame ? ETrack::Board : ETrack::Title);
	}
	else if (Map == TEXT("Lvl_RaceTest"))
	{
		if (GS) WatchMinigame(World, GS, true);
	}
	else if (Map == TEXT("Lvl_PipeCleaner") || Map == TEXT("Lvl_BridgeInspection"))
	{
		// the bridge inspection GameState has the pipe cleaner's flags (bIntroActive, PlayerScores, bResultsFinalized),
		// so it gets the same BGM, start / score sounds and result jingle (2026-09-28, request 47)
		if (GS) WatchMinigame(World, GS, false);
	}
```
変更後：
```cpp
	if (Map == TEXT("Doboroku_Main"))
	{
		const bool bInGame = AudArrayNum(GS, TEXT("ActiveTurnOrder")) > 0 || AudArrayNum(GS, TEXT("TurnOrderPlayers")) > 0;
		ETrack T = bInGame ? ETrack::Board : ETrack::Title;
		if (bInGame)
		{
			// the quiz panel is on screen (the same flag that holds the turn; set at AddToViewport, cleared at close)
			const bool bQuiz = DoborokuRefl::GetBool(GS, TEXT("bQuizWidgetVisible"), false);
			// 7-turn mode (E_GameModeType 0 = 体験 = 7ターン) and its last round
			const bool bSeven = DoborokuRefl::GetByte(GS, TEXT("CurrentGameMode"), 1) == 0;
			const int32 Round = DoborokuRefl::GetInt(GS, TEXT("CurrentRound"), 0);
			const int32 MaxRounds = DoborokuRefl::GetInt(GS, TEXT("MaxRounds"), 7);
			if (bQuiz) T = ETrack::BoardQuiz;
			else if (bSeven && MaxRounds > 0 && Round >= MaxRounds) T = ETrack::BoardFinalTurn;
		}
		SwitchTrack(World, T);
	}
	else if (Map == TEXT("Lvl_RaceTest"))
	{
		if (GS) WatchMinigame(World, GS, true, ETrack::Minigame);
	}
	else if (Map == TEXT("Lvl_PipeCleaner"))
	{
		if (GS) WatchMinigame(World, GS, false, ETrack::PipeGame);
	}
	else if (Map == TEXT("Lvl_BridgeInspection"))
	{
		// the bridge inspection GameState has the pipe cleaner's flags (bIntroActive, PlayerScores, bResultsFinalized)
		if (GS) WatchMinigame(World, GS, false, ETrack::BridgeGame);
	}
```
注意：
- `DoborokuReflection.h` には `GetBool` / `GetInt` はあるが、`GetByte` が無い（2026-09-28 に確認）。`GetInt` と同じ形で、`FByteProperty` と `FEnumProperty` を読む `GetByte` を足す。`CurrentGameMode` は byte の enum（E_GameModeType）である。`DoborokuImitationTypes.cpp` の `GetByte` を参考にする。
- クイズが終わったあと、7ターン目なら7ターン目の BGM に戻る（クイズの BGM が優先）。
- クイズの BGM から戻るとき、今の作りでは元の曲は最初から始まる（`SwitchTrack` が毎回作り直すため）。途中から続けたい場合は、盤面の曲の AudioComponent を止めずに音量だけ下げる形に変える必要がある。これは聞いてから決める。
- ゴール後クイズ（`bPostGoalQuizPending`）もクイズの BGM にするかは、決めていない。仕様書は「クイズマスのクイズ中」だけなので、上の案では入れていない。

## 3. 盤面の効果音を鳴らす場所

どれも「演出が始まる所」に1行足すだけで、ルールは変えない。

### 3-1. 建設（`SE_Board_Build`）
- `DoborokuBuiltSwitch.cpp` `ADoborokuBuiltSwitch::StartShow()`：道路舗装・堤防・下水処理場・ダムの建設の演出の始まり。
  ```cpp
  	DoborokuShows::Acquire(this);
  	UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardBuild);   // 足す
  ```
- 同じファイルの `StartUpgrade()`（グレードアップ）にも付けるかは、聞いて決める（案では付けない）。
- `DoborokuBridge.cpp` `ADoborokuBridge::StartSequence()`：`Running` が `Build`（橋を建てた）か `Reinforce`（耐震補強）のとき。
- `DoborokuQuakeBuildings.cpp` `StartSequence()`：`Running == EQuakeSequence::Reinforce`（建物の耐震補強）のとき。
- 水門・擁壁の建設の演出がどのクラスか（`ADoborokuBuiltSwitch` を使っているか）は、ビルドの前に確かめる。`BuiltSwitch_*` のアクターの `MajorIndex` / 防災の添字を読めば分かる。

### 3-2. 地震（`SE_Board_Earthquake`、10.8 秒）
地震の演出の始まり（全景を映すところ）で鳴らし、演出が終わる所（`EndSequence()`）で `StopQuakeSE` を呼んでフェードアウトする。
- `ADoborokuBridge::StartSequence()`：`Running == EBridgeSequence::Damage || Running == EBridgeSequence::QuakeDefended` の分岐の中。
- `ADoborokuQuakeBuildings::StartSequence()`：`Running == Damage || Defended || NoDamage` のとき。
- `ADoborokuRainDisaster::StartSequence()`：`bRunningQuake && Running != ERainSequence::Repair` のとき（地震の土砂崩れ）。
- 例（`ADoborokuQuakeBuildings::StartSequence()`）：
  ```cpp
  	CameraIn(Running == EQuakeSequence::Damage || Running == EQuakeSequence::Defended || Running == EQuakeSequence::NoDamage);
  	if (Running == EQuakeSequence::Damage || Running == EQuakeSequence::Defended || Running == EQuakeSequence::NoDamage)
  		UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardQuake);   // 足す
  ```
  `EndSequence()` の始めに `UDoborokuAudioDirector::StopQuakeSE(this);` を足す（3つのクラスとも）。

### 3-3. 災害を防いだ（`SE_Board_Defend`）
「防いだ」ことを伝えるメッセージを出す所で鳴らす。
- `ADoborokuRainDisaster::TickSequence()` の `case ERainSequence::Defended:` の中で、メッセージ（`ShowMessage`）を出す行の直前。
  - 588 行めあたり、`if (Running == ERainSequence::Defended)` の分岐。
- `ADoborokuQuakeBuildings::TickSequence()` の `Defended` のメッセージを出す所。
- `ADoborokuBridge::TickSequence()` の `QuakeDefended` のメッセージを出す所。
- 地震で防いだときは、地震の音 → 防いだ音の順になる。防いだ音を出す所で `StopQuakeSE` も呼ぶと、重なりが減る。

### 3-4. コインとポイント（`SE_Board_Coin` / `SE_Board_Point`）
`DoborokuScorePopupWidget.cpp` の得点の表示（173 行めあたり）。今は、盤面の得点でも、ミニゲームの得点の音（`得点音`）が鳴っている。

変更前：
```cpp
			bool bGain = false;
			for (const TPair<int32, FIntPoint>& Q : Queued) bGain |= Q.Value.X > 0 || Q.Value.Y > 0;
			if (bGain) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::Score);
```
変更後：
```cpp
			bool bPointGain = false, bCoinGain = false;
			for (const TPair<int32, FIntPoint>& Q : Queued) { bPointGain |= Q.Value.X > 0; bCoinGain |= Q.Value.Y > 0; }
			if (bPointGain) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardPoint);
			if (bCoinGain)  UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardCoin);
```
- 資金マスのコイン、クイズの正解、建設・防いだときのポイントは、どれもこの表示を通る。
- コインとポイントが同時に出るときは、2つの音が同時に鳴る。気になる場合は、コインの音を 0.3 秒遅らせる（タイマー）か、どちらか1つにする。

## 4. 確かめること（ビルドの後）
- 7ターンモードの7ターン目で BGM が変わること（`CurrentRound` が `MaxRounds` と同じになった時点）。
- クイズマスでクイズの画面が出ている間だけ、クイズの BGM になること。
- 下水道管と橋の点検で、別の BGM が鳴ること。結果の音楽は、今までどおり共通。
- 地震の演出が短く終わったとき、地震の音が残らないこと。
- 盤面の効果音が BGM に埋もれないこと。
  - 埋もれる場合は、`BoardSEVolume` を上げるのではなく（1.0 が上限の目安）、`BGMVolume` を下げるか、効果音のアセットの Volume を 1.5 ほどに上げる。

## 5. 本体担当の PC での確認結果（2026-09-28 夜、C++ はまだ変えていない）

今のソースとレベルに照らし合わせた。案はそのまま入れられる。ただし、下の「直した方がよい点」がある。

### 案どおりだったこと
- `DoborokuAudioDirector.h/.cpp` の「変更前」は、今のファイルと一致（行番号 44〜46、56 も合っている）。
- `DoborokuScorePopupWidget.cpp` 172〜173 行め。`FIntPoint` の X＝ポイント、Y＝コイン（157 行め）。コインとポイントの分け方は案どおりでよい。
- `CurrentGameMode` は byte（E_GameModeType）。PIE で7ターンモードを始めると `CurrentGameMode = 0`、`MaxRounds = 7`、`CurrentRound = 1`。案の「0 = 7ターン」は正しい。
- `GetByte` の参考は `DoborokuImitationTypes.cpp` 78 行め（`FByteProperty` と `FEnumProperty` の両方を読む）。
- **水門・擁壁の建設は `ADoborokuBuiltSwitch`**（`BuiltSwitch_WaterGate`＝DisasterPreventionStates[2]、`BuiltSwitch_RetainingWall`＝[3]）。だから `StartShow` に1行足せば、道路舗装・堤防・下水処理場・ダム・水門・擁壁の6つで鳴る。
- `BuiltSwitch_Bridge` は `bPlayShow = false`（グレードアップだけ）。橋の建設は `ADoborokuBridge` だけが見せるので、建設の音は2回鳴らない。
- 「被害なし」の地震は `ADoborokuQuakeBuildings`、豪雨は `ADoborokuRainDisaster` だけが出す（`LastDisasterType` で分けている）。地震の音が2つの演出から同時に鳴ることはない。
- 豪雨の「防いだ」のメッセージは 590〜595 行め（案の「588 行めあたり」）。

### 直した方がよい点
1. **地震の音を鳴らす場所**：案は `StartSequence()` だが、そこからまず `CameraBlendTime`（1.0 秒）のカメラ移動があり、揺れはそのあと（Phase 1）に始まる。`StartSequence` で鳴らすと、揺れの 1 秒前に音が出る。
   - 「{地震|じしん}が来た！」のメッセージを出す所（揺れの始まり）で鳴らす方がよい。
   - `ADoborokuQuakeBuildings::TickSequence` 323 行め、`ADoborokuBridge::TickQuakeIntro` 570 行め、`ADoborokuRainDisaster::TickSequence` 537 行め（`bRunningQuake` の枝）。3つとも `if (bEnter)` の中。
2. **建設の音を鳴らす場所**：案の `StartShow()` / `StartSequence()` も、同じく 1.0〜1.2 秒のカメラ移動の前。
   - 建設の途中に鳴らすなら `BuiltSwitch::TickShow` の case 1 の `bEnter`（546 行め、「〇〇をつくるよ」）。
   - 完成で鳴らすなら case 3 の `DoneMessage`（598 行め）、橋は 649 行め（Build）・711 行め（Reinforce）、建物の耐震補強は `QuakeBuildings` 387 行め。
   - どちらにするかは、音を聞いて決める（まだ聞いていない）。
3. 豪雨で川の水が増えたが堤防が守った場面（`RainDisaster` 649 行め）は、演出の種類が Damage なので、案では「防いだ音」は鳴らない。鳴らすかは決める。

### 決めること（案に書いてあるものも含む）
- 建設の音：作り始めか、完成か（上の 2）。
- グレードアップ（`StartUpgrade`）でも建設の音を鳴らすか。
- ゴール後クイズ（`bPostGoalQuizPending`）もクイズの BGM にするか。
- クイズの BGM から戻ったとき、盤面の BGM が最初からになってよいか。
