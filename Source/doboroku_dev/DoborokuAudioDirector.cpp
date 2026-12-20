#include "DoborokuAudioDirector.h"
#include "DoborokuReflection.h"
#include "Components/AudioComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundClass.h"

namespace
{
	const TCHAR* const AudTitleBGM   = TEXT("/Game/Doboroku/Audio/BGM/T_BGM_Title.T_BGM_Title");
	const TCHAR* const AudBoardBGM   = TEXT("/Game/Doboroku/Audio/BGM/T_BGM_Map.T_BGM_Map");
	const TCHAR* const AudMiniBGM    = TEXT("/Game/MiniGames/racegame/sound/ingame/レースゲームBGM.レースゲームBGM");
	const TCHAR* const AudMiniResult = TEXT("/Game/MiniGames/racegame/sound/resultbotton/ミニゲーム結果発表_BGM.ミニゲーム結果発表_BGM");
	const TCHAR* const AudScoreSE    = TEXT("/Game/MiniGames/PipeCleaner/sound/得点音.得点音");
	const TCHAR* const AudStartSE    = TEXT("/Game/MiniGames/racegame/sound/start/レースゲーム_開始ボタン.レースゲーム_開始ボタン");
	const TCHAR* const AudGoalSE     = TEXT("/Game/MiniGames/racegame/sound/gorl/レースゴール.レースゴール");
	// spec add-5 (SourceArt/Audio/BGM_mp3), imported to /Game/Audio/BGM/ (SC_BGM, looping)
	const TCHAR* const AudQuizBGM      = TEXT("/Game/Audio/BGM/BGM_Board_Quiz.BGM_Board_Quiz");
	const TCHAR* const AudFinalTurnBGM = TEXT("/Game/Audio/BGM/BGM_Board_FinalTurn.BGM_Board_FinalTurn");
	const TCHAR* const AudPipeBGM      = TEXT("/Game/Audio/BGM/BGM_Pipe.BGM_Pipe");
	const TCHAR* const AudBridgeBGM    = TEXT("/Game/Audio/BGM/BGM_Bridge.BGM_Bridge");
	const TCHAR* const AudQuizQuestionSE = TEXT("/Game/Audio/SE/Quiz/SE_Quiz_Question.SE_Quiz_Question");
	// 2026-09-29 board show / race countdown sounds (SC_SE)
	const TCHAR* const AudBoardBuildSE   = TEXT("/Game/Audio/SE/Board/SE_Board_Build.SE_Board_Build");
	const TCHAR* const AudBoardUpgradeSE = TEXT("/Game/Audio/SE/Board/SE_Board_Upgrade.SE_Board_Upgrade");
	const TCHAR* const AudBoardQuakeSE   = TEXT("/Game/Audio/SE/Board/SE_Board_Earthquake.SE_Board_Earthquake");
	const TCHAR* const AudBoardDefendSE  = TEXT("/Game/Audio/SE/Board/SE_Board_Defend.SE_Board_Defend");
	const TCHAR* const AudBoardPointSE   = TEXT("/Game/Audio/SE/Board/SE_Board_Point.SE_Board_Point");
	const TCHAR* const AudBoardCoinSE    = TEXT("/Game/Audio/SE/Board/SE_Board_Coin.SE_Board_Coin");
	const TCHAR* const AudRaceStartSE    = TEXT("/Game/Audio/SE/Minigame/SE_Race_Start.SE_Race_Start");
	// SourceArt/Audio/BGM_mp3/道路舗装.mp3 and Applause02-mp3.zip (Applause02-1(Long)), imported 2026-09-29 (SC_SE)
	const TCHAR* const AudRoadPavingSE   = TEXT("/Game/Audio/SE/Board/SE_Board_RoadPaving.SE_Board_RoadPaving");
	const TCHAR* const AudResultApplause = TEXT("/Game/Audio/SE/Result/SE_Result_Applause.SE_Result_Applause");
	const TCHAR* const AudRainLoop   = TEXT("/Game/ProceduralBuildingGenerator/Sound/Cue/AmbientLooping/Rain_Heavy_Ext_Cue.Rain_Heavy_Ext_Cue");

	USoundBase* AudLoad(const TCHAR* Path) { return LoadObject<USoundBase>(nullptr, Path); }

	int32 AudArrayNum(const UObject* O, FName N)
	{
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), N) : nullptr;
		if (!AP) return 0;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		return H.Num();
	}

	int32 AudIntArraySum(const UObject* O, FName N)
	{
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), N) : nullptr;
		const FIntProperty* IP = AP ? CastField<FIntProperty>(AP->Inner) : nullptr;
		if (!IP) return 0;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		int32 Sum = 0;
		for (int32 I = 0; I < H.Num(); ++I) Sum += IP->GetPropertyValue(H.GetRawPtr(I));
		return Sum;
	}
}

UDoborokuAudioDirector* UDoborokuAudioDirector::Get(const UObject* WorldContextObject)
{
	const UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
	return GI ? GI->GetSubsystem<UDoborokuAudioDirector>() : nullptr;
}

UWorld* UDoborokuAudioDirector::GetTickableGameObjectWorld() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetWorld() : nullptr;
}

void UDoborokuAudioDirector::PlaySE(const UObject* WorldContextObject, EDoborokuSE Kind)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	UWorld* W = Self ? Self->GetTickableGameObjectWorld() : nullptr;
	if (!W) return;
	const double Now = FPlatformTime::Seconds();
	double& Last = Self->LastSE.FindOrAdd(static_cast<uint8>(Kind), -100.0);
	if (Now - Last < 0.25) return;
	Last = Now;
	const TCHAR* Path = AudGoalSE;
	float Vol = Self->SEVolume;
	switch (Kind)
	{
	case EDoborokuSE::Score:        Path = AudScoreSE; break;
	case EDoborokuSE::Start:        Path = AudStartSE; break;
	case EDoborokuSE::Goal:         Path = AudGoalSE; break;
	case EDoborokuSE::BoardBuild:   Path = AudBoardBuildSE;   Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::BoardUpgrade: Path = AudBoardUpgradeSE; Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::BoardQuake:   Path = AudBoardQuakeSE;   Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::BoardDefend:  Path = AudBoardDefendSE;  Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::BoardPoint:   Path = AudBoardPointSE;   Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::BoardCoin:    Path = AudBoardCoinSE;    Vol = Self->BoardSEVolume; break;
	case EDoborokuSE::RaceStart:    Path = AudRaceStartSE;    Vol = Self->BoardSEVolume; break;
		case EDoborokuSE::RoadPaving:   Path = AudRoadPavingSE;   Vol = Self->BoardSEVolume; break;
		case EDoborokuSE::ResultApplause: Path = AudResultApplause; break;
	}
	USoundBase* S = AudLoad(Path);
	if (!S) { UE_LOG(LogTemp, Warning, TEXT("AudioDirector: SE missing %s"), Path); return; }
	if (Kind == EDoborokuSE::RoadPaving)
	{
		// the road roller's sound: kept so the show can fade it out when the roller stops
		if (IsValid(Self->PavingSE)) Self->PavingSE->Stop();
		Self->PavingSE = UGameplayStatics::CreateSound2D(W, S, Vol, 1.f, 0.f, nullptr, false, true);
		if (Self->PavingSE) Self->PavingSE->Play();
		UE_LOG(LogTemp, Log, TEXT("AudioDirector: SE %s"), Path);
		return;
	}
	if (Kind == EDoborokuSE::BoardQuake)
	{
		// long rumble: keep it so the show can fade it out when the shaking ends
		if (IsValid(Self->QuakeSE)) Self->QuakeSE->Stop();
		Self->QuakeSE = UGameplayStatics::CreateSound2D(W, S, Vol, 1.f, 0.f, nullptr, false, true);
		if (Self->QuakeSE) Self->QuakeSE->Play();
	}
	else
	{
		UGameplayStatics::PlaySound2D(W, S, Vol);
	}
	if (Kind != EDoborokuSE::Score) UE_LOG(LogTemp, Log, TEXT("AudioDirector: SE %s"), Path);
}

void UDoborokuAudioDirector::StopPavingSE(const UObject* WorldContextObject, float FadeTime)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	if (!Self || !IsValid(Self->PavingSE)) return;
	if (Self->PavingSE->IsPlaying()) Self->PavingSE->FadeOut(FMath::Max(FadeTime, 0.05f), 0.f);
	Self->PavingSE = nullptr;
	UE_LOG(LogTemp, Log, TEXT("AudioDirector: paving SE stop"));
}

void UDoborokuAudioDirector::StopQuakeSE(const UObject* WorldContextObject, float FadeTime)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	if (!Self || !IsValid(Self->QuakeSE)) return;
	if (Self->QuakeSE->IsPlaying()) Self->QuakeSE->FadeOut(FMath::Max(FadeTime, 0.05f), 0.f);
	Self->QuakeSE = nullptr;
	UE_LOG(LogTemp, Log, TEXT("AudioDirector: quake SE stop"));
}

void UDoborokuAudioDirector::SetRainAmbient(const UObject* WorldContextObject, bool bOn)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	UWorld* W = Self ? Self->GetTickableGameObjectWorld() : nullptr;
	if (!W) return;
	if (bOn)
	{
		if (IsValid(Self->Rain) && Self->Rain->IsPlaying()) { Self->Rain->AdjustVolume(1.0f, Self->RainVolume); return; }
		USoundBase* S = AudLoad(AudRainLoop);
		if (!S) return;
		Self->Rain = UGameplayStatics::CreateSound2D(W, S, 1.f, 1.f, 0.f, nullptr, false, true);
		if (Self->Rain)
		{
			// the rain cue (marketplace pack) has no sound class: follow the pause menu's sound-effect volume
			Self->Rain->SoundClassOverride = LoadObject<USoundClass>(nullptr, TEXT("/Game/Audio/SC_SE.SC_SE"));
			Self->Rain->FadeIn(1.5f, Self->RainVolume);
		}
	}
	else if (IsValid(Self->Rain))
	{
		Self->Rain->FadeOut(2.0f, 0.f);
		Self->Rain = nullptr;
	}
}

void UDoborokuAudioDirector::SwitchTrack(UWorld* World, ETrack Track)
{
	if (Track == Current) return;
	const ETrack Prev = Current;
	Current = Track;
	const bool bBoardMusic = Prev == ETrack::Board || Prev == ETrack::BoardFinalTurn;
	if (IsValid(Music) && (Track == ETrack::BoardQuiz || Track == ETrack::BoardQuizIntro) && bBoardMusic)
	{
		// the quiz lasts ~25 s: pause the board BGM instead of stopping it, so it goes on where it was afterwards
		if (IsValid(Parked)) Parked->Stop();
		Music->SetPaused(true);
		Parked = Music;
		ParkedTrack = Prev;
	}
	else if (IsValid(Music))
	{
		Music->FadeOut(Track == ETrack::MinigameResult ? 0.4f : (Prev == ETrack::BoardQuiz ? 0.6f : 1.2f), 0.f);
	}
	Music = nullptr;

	if (IsValid(Parked) && ParkedTrack == Track)
	{
		Music = Parked;
		Parked = nullptr;
		ParkedTrack = ETrack::None;
		Music->SetPaused(false);
		UE_LOG(LogTemp, Log, TEXT("AudioDirector: BGM resumed (track %d)"), (int32)Track);
		return;
	}
	if (IsValid(Parked) && Track != ETrack::BoardQuiz && Track != ETrack::BoardQuizIntro)
	{
		Parked->Stop();          // the quiz ended into another track (e.g. the final round began): drop the paused one
		Parked = nullptr;
		ParkedTrack = ETrack::None;
	}

	const TCHAR* Path = nullptr;
	switch (Track)
	{
	case ETrack::Title:          Path = AudTitleBGM; break;
	case ETrack::Board:          Path = AudBoardBGM; break;
	case ETrack::BoardQuiz:      Path = AudQuizBGM; break;
	case ETrack::BoardFinalTurn: Path = AudFinalTurnBGM; break;
	case ETrack::Minigame:       Path = AudMiniBGM; break;
	case ETrack::PipeGame:       Path = AudPipeBGM; break;
	case ETrack::BridgeGame:     Path = AudBridgeBGM; break;
	case ETrack::MinigameResult: Path = AudMiniResult; break;
	default: break;
	}
	USoundBase* S = Path ? AudLoad(Path) : nullptr;
	if (!S) return;
	Music = UGameplayStatics::CreateSound2D(World, S, 1.f, 1.f, 0.f, nullptr, false, true);
	// a UI sound keeps playing while the game is paused, so the pause menu's volume sliders can be heard (2026-09-27)
	if (Music) Music->bIsUISound = true;
	if (Music) Music->FadeIn(Track == ETrack::MinigameResult ? 0.1f : (Track == ETrack::BoardQuiz ? 0.6f : 1.5f), BGMVolume);
	UE_LOG(LogTemp, Log, TEXT("AudioDirector: BGM -> %s"), Path);
}

void UDoborokuAudioDirector::WatchMinigame(UWorld* World, const UObject* GS, bool bRace, ETrack GameTrack)
{
	if (WatchedGS.Get() != GS)
	{
		WatchedGS = GS;
		bPrevIntro = true;
		PrevFinishCount = AudArrayNum(GS, TEXT("FinishOrder"));
		PrevScoreSum = AudIntArraySum(GS, TEXT("PlayerScores"));
	}
	const bool bIntro = DoborokuRefl::GetBool(GS, bRace ? TEXT("IntroActive") : TEXT("bIntroActive"), false);
	if (bPrevIntro && !bIntro) PlaySE(World, EDoborokuSE::Start);
	bPrevIntro = bIntro;

	if (bRace)
	{
		const int32 N = AudArrayNum(GS, TEXT("FinishOrder"));
		if (N > PrevFinishCount) PlaySE(World, EDoborokuSE::Goal);
		PrevFinishCount = N;
	}
	else
	{
		const int32 Sum = AudIntArraySum(GS, TEXT("PlayerScores"));
		if (Sum > PrevScoreSum) PlaySE(World, EDoborokuSE::Score);
		PrevScoreSum = Sum;
	}

	const bool bResult = bRace ? DoborokuRefl::GetBool(GS, TEXT("ResultActive"))
	                           : DoborokuRefl::GetBool(GS, TEXT("bResultsFinalized"));
	SwitchTrack(World, bResult ? ETrack::MinigameResult : GameTrack);
}

void UDoborokuAudioDirector::Tick(float DeltaTime)
{
	UWorld* World = GetTickableGameObjectWorld();
	if (!World || World->bIsTearingDown || !World->IsGameWorld()) return;

	if (MusicWorld.Get() != World)
	{
		// the previous level's audio components died with it
		MusicWorld = World;
		Music = nullptr;
		Parked = nullptr;
		ParkedTrack = ETrack::None;
		bPrevQuiz = false;
		Rain = nullptr;
		QuakeSE = nullptr;
		PavingSE = nullptr;
		PrevCountdown = nullptr;
		Current = ETrack::None;
		WatchedGS = nullptr;
	}

	const FString Map = UGameplayStatics::GetCurrentLevelName(World, true);
	const AGameStateBase* GS = World->GetGameState();

	if (Map == TEXT("Doboroku_Main"))
	{
		const bool bInGame = AudArrayNum(GS, TEXT("ActiveTurnOrder")) > 0 || AudArrayNum(GS, TEXT("TurnOrderPlayers")) > 0;
		ETrack T = bInGame ? ETrack::Board : ETrack::Title;
		if (bInGame)
		{
			// the quiz panel is on screen (set at AddToViewport, cleared when the panel closes)
			// (the post-goal quiz panel opens with bPostGoalQuizPending and is closed by the panel itself)
			const bool bQuiz = DoborokuRefl::GetBool(GS, TEXT("bQuizWidgetVisible"), false)
			                || DoborokuRefl::GetBool(GS, TEXT("bPostGoalQuizPending"), false);
			const double NowSec = FPlatformTime::Seconds();
			if (bQuiz && !bPrevQuiz)
			{
				// question jingle first; the thinking-time BGM starts when it has finished
				float Len = 0.f;
				if (USoundBase* S = AudLoad(AudQuizQuestionSE))
				{
					UGameplayStatics::PlaySound2D(World, S, SEVolume);
					Len = S->GetDuration();
				}
				QuizBGMAt = NowSec + FMath::Clamp(Len, 0.f, 4.f);
			}
			bPrevQuiz = bQuiz;
			// 7-turn mode (E_GameModeType 0 = 体験 = 7 turns) and its last round
			const bool bSeven = DoborokuRefl::GetByte(GS, TEXT("CurrentGameMode"), 1) == 0;
			const int32 Round = DoborokuRefl::GetInt(GS, TEXT("CurrentRound"), 0);
			const int32 MaxRounds = DoborokuRefl::GetInt(GS, TEXT("MaxRounds"), 7);
			if (bQuiz) T = NowSec >= QuizBGMAt ? ETrack::BoardQuiz : ETrack::BoardQuizIntro;
			else if (bSeven && MaxRounds > 0 && Round >= MaxRounds) T = ETrack::BoardFinalTurn;
		}
		SwitchTrack(World, T);
	}
	else if (Map == TEXT("Lvl_RaceTest"))
	{
		if (GS) WatchMinigame(World, GS, true, ETrack::Minigame);
		// race countdown (BP_GM_RaceTest creates a CountdownWidget at the start of every round): 3-2-1-GO sound
		UObject* CD = DoborokuRefl::GetObj(World->GetAuthGameMode(), TEXT("CountdownWidget"));
		if (CD && CD != PrevCountdown.Get()) PlaySE(World, EDoborokuSE::RaceStart);
		PrevCountdown = CD;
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
	else
	{
		SwitchTrack(World, ETrack::None);   // L_Result plays its own BGM
	}
}
