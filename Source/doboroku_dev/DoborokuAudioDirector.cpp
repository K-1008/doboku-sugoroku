#include "DoborokuAudioDirector.h"

#include "DoborokuLoadingScreen.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuReflection.h"
#include "Components/AudioComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Components/SkyLightComponent.h"
#include "Engine/SkyLight.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuTownFinale.h"
#include "EngineUtils.h"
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
	// 2026-12-24: the tunnel music is the user's ("2_Low"), the other two are made by Tools/Audio/make_bgm.py
	const TCHAR* const AudTunnelBGM    = TEXT("/Game/Audio/BGM/BGM_Tunnel.BGM_Tunnel");
	const TCHAR* const AudDisasterBGM  = TEXT("/Game/Audio/BGM/BGM_Board_Disaster.BGM_Board_Disaster");
	const TCHAR* const AudFinaleBGM    = TEXT("/Game/Audio/BGM/BGM_Town_Finale.BGM_Town_Finale");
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

/** 16:10 and 4:3 screens: fill the bars above and below the stage with more of the picture (the cards stay over their podiums, the width does not change). */
static void DoborokuFitResultCamera(UWorld* World)
{
	FVector2D V(0, 0);
	if (UGameViewportClient* C = World->GetGameViewport()) C->GetViewportSize(V);
	if (V.X < 1.0 || V.Y < 1.0) return;
	const float Want = FMath::Clamp(static_cast<float>(V.X / V.Y), 1.6f, 16.f / 9.f);   // the backdrop covers 16:10 to 16:9
	for (TActorIterator<ACameraActor> It(World); It; ++It)
	{
		UCameraComponent* Cam = It->GetCameraComponent();
		if (Cam && Cam->bConstrainAspectRatio && !FMath::IsNearlyEqual(Cam->AspectRatio, Want, 0.002f)) Cam->SetAspectRatio(Want);
	}
}

/** The sky light takes its picture of the sky once, while the map opens; the sky texture is not there yet and the shade stayed black (race, 2026-12-24).
 *  Take it again while the how-to screen covers the game. */
static void DoborokuRetakeSky(UWorld* World)
{
	static TWeakObjectPtr<UWorld> Seen;
	static int32 Shots = 0;
	if (Seen.Get() != World) { Seen = World; Shots = 0; }
	static const double At[] = { 0.7, 2.0, 4.0 };
	if (Shots >= UE_ARRAY_COUNT(At) || World->GetRealTimeSeconds() < At[Shots]) return;
	++Shots;
	for (TActorIterator<ASkyLight> It(World); It; ++It) if (USkyLightComponent* C = It->GetLightComponent()) C->RecaptureSky();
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
		if (DoborokuShows::IsAnyPlaying(W)) { Self->bDisaster = true; Self->DisasterFree = 0.f; }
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

void UDoborokuAudioDirector::PlayVariant(const UObject* WorldContextObject, const TCHAR* Name, int32 Count, float Volume, float Pitch)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (!W || Count < 1) return;
	static TMap<FName, int32> Last;
	int32& Old = Last.FindOrAdd(FName(Name), -1);
	int32 I = FMath::RandHelper(Count);
	if (I == Old) I = (I + 1) % Count;
	Old = I;
	const FString Asset = FString::Printf(TEXT("%s_%02d"), Name, I + 1);
	if (USoundBase* S = AudLoad(*FString::Printf(TEXT("/Game/Audio/SE/%s.%s"), *Asset, *FPaths::GetCleanFilename(Asset)))) UGameplayStatics::PlaySound2D(W, S, Volume, Pitch);
	else UE_LOG(LogTemp, Warning, TEXT("AudioDirector: SE missing %s"), *Asset);
}

void UDoborokuAudioDirector::WorkSite(const UObject* WorldContextObject, int32 Facility, int32 Beat)
{
	UDoborokuAudioDirector* Self = Get(WorldContextObject);
	UWorld* W = Self ? Self->GetTickableGameObjectWorld() : nullptr;
	if (!W) return;
	// first = after the hammer, second = after that; the loop runs under all of it
	struct FSite { const TCHAR* First; float FirstVol; const TCHAR* Second; float SecondVol; const TCHAR* Loop; float LoopVol; };
	// volumes: about as loud as the hammer that was there before (max momentary -18.5 LUFS, the machines underneath -27)
	static const FSite Sites[] = {
		{ TEXT("GravelDump"),  0.42f,  TEXT("GravelDump"),  0.42f,  TEXT("EngineHeavy_Loop"), 0.10f },   // 0 road paving (graded up without the roller)
		{ TEXT("GravelDump"),  0.42f,  TEXT("WoodHammer"),  0.56f,  TEXT("EngineHeavy_Loop"), 0.10f },   // 1 levee: earth is heaped up
		{ TEXT("MetalHammer"), 0.42f,  TEXT("Ratchet"),     0.34f,  TEXT("Machine_Loop"),     0.16f },   // 2 bridge: steel and bolts
		{ TEXT("Ratchet"),     0.34f,  TEXT("MetalDrop"),   0.20f,  TEXT("Pump_Loop"),        0.10f },   // 3 sewage plant: pipes and pumps
		{ TEXT("GravelDump"),  0.42f,  TEXT("Anvil"),       0.17f, TEXT("Drill_Loop"),       0.09f },   // 4 dam: rock is drilled
		{ TEXT("Anvil"),       0.17f, TEXT("Ratchet"),     0.34f,  TEXT("Machine_Loop"),     0.16f },   // 5 floodgate
		{ TEXT("GravelDump"),  0.42f,  TEXT("MetalDrop"),   0.20f,  TEXT("Engine_Loop"),      0.09f },   // 6 retaining wall
		{ TEXT("WoodHammer"),  0.56f,  TEXT("Ratchet"),     0.34f,  TEXT("Saw_Loop"),         0.16f },   // 7 houses
		{ TEXT("MetalHammer"), 0.42f,  TEXT("Ratchet"),     0.34f,  TEXT("Machine_Loop"),     0.16f },   // 8 bridge, strengthened
	};
	const FSite& P = Sites[FMath::Clamp(Facility, 0, (int32)UE_ARRAY_COUNT(Sites) - 1)];
	auto Load = [](const TCHAR* N) { return AudLoad(*FString::Printf(TEXT("/Game/Audio/SE/Construction/SE_Const_%s.SE_Const_%s"), N, N)); };
	if (Beat % 3 == 0) PlaySE(WorldContextObject, EDoborokuSE::BoardBuild);
	else
	{
		const bool bFirst = Beat % 3 == 1;
		if (USoundBase* S = Load(bFirst ? P.First : P.Second)) UGameplayStatics::PlaySound2D(W, S, (bFirst ? P.FirstVol : P.SecondVol) * Self->BoardSEVolume);
		UE_LOG(LogTemp, Log, TEXT("AudioDirector: work site %d %s"), Facility, bFirst ? P.First : P.Second);
	}
	Self->WorkLoopUntil = FPlatformTime::Seconds() + 1.4;   // one beat (1.3 s) and a little
	if (!IsValid(Self->WorkLoop))
		if (USoundBase* S = Load(P.Loop))
		{
			Self->WorkLoop = UGameplayStatics::CreateSound2D(W, S, 1.f, 1.f, 0.f, nullptr, false, true);
			if (Self->WorkLoop) Self->WorkLoop->FadeIn(0.4f, P.LoopVol * Self->BoardSEVolume);
		}
}

void UDoborokuAudioDirector::WatchRaceHits(UWorld* World)
{
	// the obstacle sounds of a person's machine (the Blueprint played one footstep sample for everything)
	static const bool bAll = FParse::Param(FCommandLine::Get(), TEXT("RaceHitAll"));   // test: the CPU machines too
	bool bPerson = false; TArray<FVector, TInlineAllocator<4>> People;
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		APawn* M = *It;
		if (!M->GetClass()->FindPropertyByName(TEXT("CpuIgn")) || (!bAll && DoborokuRefl::GetBool(M, TEXT("bIsCPU"), true))) continue;
		bPerson = true; People.Add(M->GetActorLocation());
		const FVector2f Now((float)DoborokuRefl::GetNumber(M, TEXT("HitT")), (float)DoborokuRefl::GetNumber(M, TEXT("Slow"), 1.0));
		FVector2f& Was = RaceSeen.FindOrAdd(M, FVector2f(0.f, 1.f));
		const UObject* Ob = DoborokuRefl::GetObj(M, TEXT("Ob"));
		if (Ob && Now.X > Was.X + 0.05f)
		{
			const int32 Kind = DoborokuRefl::GetInt(Ob, TEXT("Kd"), -1);
			switch (Kind)
			{
			case 0:  PlayVariant(World, TEXT("Minigame/SE_Obstacle_Break"), 2, 0.5f); PlayVariant(World, TEXT("Minigame/SE_Machine_Crash"), 2, 0.28f); break;        // rolling rock
			case 1:  PlayVariant(World, TEXT("Minigame/SE_Sludge_Hit"), 3, 0.32f, 1.25f); PlayVariant(World, TEXT("Minigame/SE_Obstacle_Hit"), 3, 0.28f, 0.8f); break;  // snowball
			case 3: case 8: PlayVariant(World, TEXT("Minigame/SE_Machine_Crash"), 3, 0.5f); break;                                                             // dump truck
			case 5:  PlayVariant(World, TEXT("Minigame/SE_Obstacle_Hit"), 3, 0.55f, 1.2f); break;                                                               // cone
			default: PlayVariant(World, TEXT("Minigame/SE_Obstacle_Hit"), 3, 0.4f); PlayVariant(World, TEXT("Minigame/SE_Machine_Crash"), 2, 0.4f); break;      // gate, pipe
			}
			UE_LOG(LogTemp, Log, TEXT("AudioDirector: race hit kind %d"), Kind);
		}
		else if (Ob && Now.X <= 0.f && Now.Y < 0.9f && Was.Y >= 0.9f)
		{
			PlayVariant(World, TEXT("Minigame/SE_Sludge_Hit"), 3, 0.2f, 1.1f);      // into the puddle
			UE_LOG(LogTemp, Log, TEXT("AudioDirector: race puddle"));
		}
		Was = Now;
	}
	if (!bPerson) return;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		// the pile that only the right machine clears
		if (!It->GetClass()->FindPropertyByName(TEXT("bCleared"))) continue;
		const float Now = DoborokuRefl::GetBool(*It, TEXT("bCleared")) ? 1.f : 0.f;
		FVector2f& Was = RaceSeen.FindOrAdd(*It, FVector2f(Now, 0.f));
		if (Now > Was.X)
		{
			bool bNear = false;
			for (const FVector& P : People) bNear |= FVector::Dist2D(P, It->GetActorLocation()) < 2500.f;
			if (bNear) { PlayVariant(World, TEXT("Minigame/SE_Obstacle_Break"), 2, 0.45f, 0.9f); UE_LOG(LogTemp, Log, TEXT("AudioDirector: race pile cleared")); }
		}
		Was.X = Now;
	}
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
		if (DoborokuShows::IsAnyPlaying(W)) { Self->bDisaster = true; Self->DisasterFree = 0.f; }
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
	if (IsValid(Music) && (Track == ETrack::BoardQuiz || Track == ETrack::BoardQuizIntro || Track == ETrack::BoardDisaster) && bBoardMusic)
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
	if (IsValid(Parked) && Track != ETrack::BoardQuiz && Track != ETrack::BoardQuizIntro && Track != ETrack::BoardDisaster)
	{
		Parked->Stop();          // the quiz ended into another track (e.g. the final round began): drop the paused one
		Parked = nullptr;
		ParkedTrack = ETrack::None;
	}

	const TCHAR* Path = nullptr;
	// The files differ by up to 8.6 LUFS (board -17.5, bridge -9.4): the sewer and bridge music was 2.5 times as loud as
	// the board's. Gain brings each to about -16 LUFS, the quiz a little under it, the last turn and the result a little over.
	float Gain = 1.f;
	switch (Track)
	{
	case ETrack::Title:          Path = AudTitleBGM; Gain = 0.66f; break;
	case ETrack::Board:          Path = AudBoardBGM; Gain = 1.20f; break;
	case ETrack::BoardQuiz:      Path = AudQuizBGM; Gain = 1.15f; break;
	case ETrack::BoardFinalTurn: Path = AudFinalTurnBGM; Gain = 0.62f; break;
	case ETrack::Minigame:       Path = AudMiniBGM; Gain = 0.85f; break;
	case ETrack::PipeGame:       Path = AudPipeBGM; Gain = 0.50f; break;
	case ETrack::BridgeGame:     Path = AudBridgeBGM; Gain = 0.49f; break;
	case ETrack::MinigameResult: Path = AudMiniResult; Gain = 0.58f; break;
	case ETrack::TunnelGame:     Path = AudTunnelBGM; Gain = 0.80f; break;
	case ETrack::BoardDisaster:  Path = AudDisasterBGM; Gain = 0.90f; break;
	case ETrack::TownFinale:     Path = AudFinaleBGM; Gain = 1.05f; break;
	default: break;
	}
	USoundBase* S = Path ? AudLoad(Path) : nullptr;
	if (!S) return;
	Music = UGameplayStatics::CreateSound2D(World, S, 1.f, 1.f, 0.f, nullptr, false, true);
	// a UI sound keeps playing while the game is paused, so the pause menu's volume sliders can be heard (2026-09-27)
	if (Music) Music->bIsUISound = true;
	if (Music) Music->FadeIn(Track == ETrack::MinigameResult ? 0.1f : (Track == ETrack::BoardQuiz || Track == ETrack::BoardDisaster || Track == ETrack::TunnelGame ? 0.6f : 1.5f), BGMVolume * Gain);
	UE_LOG(LogTemp, Log, TEXT("AudioDirector: BGM -> %s (gain %.2f)"), Path, Gain);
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
		WorkLoop = nullptr;
		bDisaster = false;
		RaceSeen.Reset();
		PrevCountdown = nullptr;
		Current = ETrack::None;
		WatchedGS = nullptr;
	}

	if (IsValid(WorkLoop) && FPlatformTime::Seconds() > WorkLoopUntil) { WorkLoop->FadeOut(0.5f, 0.f); WorkLoop = nullptr; }

	// the music of the next scene starts with its picture, not behind "じゅんびちゅう" (user 2026-12-23)
	const UDoborokuLoadingScreen* Loading = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UDoborokuLoadingScreen>() : nullptr;
	if (Loading && Loading->IsCovering()) return;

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
			const int32 Round = UDoborokuGameLibrary::GetShownRound(World);   // CurrentRound is one ahead while the last player walks
			const int32 MaxRounds = DoborokuRefl::GetInt(GS, TEXT("MaxRounds"), 7);
			if (bQuiz) T = NowSec >= QuizBGMAt ? ETrack::BoardQuiz : ETrack::BoardQuizIntro;
			else if (bSeven && MaxRounds > 0 && Round >= MaxRounds) T = ETrack::BoardFinalTurn;
			// a disaster has its own music while its shows run (two shows in a row count as one)
			if (bDisaster)
			{
				DisasterFree = DoborokuShows::IsAnyPlaying(World) ? 0.f : DisasterFree + DeltaTime;
				if (DisasterFree > 0.5f) bDisaster = false;
				else if (!bQuiz) T = ETrack::BoardDisaster;
			}
			// the look back at the town, and on until the curtain falls
			if (Current == ETrack::TownFinale || ADoborokuTownFinale::IsPlaying(World)) T = ETrack::TownFinale;
		}
		SwitchTrack(World, T);
	}
	else if (Map == TEXT("Lvl_RaceSwap") || Map == TEXT("Lvl_RaceTest"))
	{
		if (GS) WatchMinigame(World, GS, true, ETrack::Minigame);
		WatchRaceHits(World);
		DoborokuRetakeSky(World);
		// race countdown (BP_GM_RaceTest creates a CountdownWidget at the start of every round): 3-2-1-GO sound
		UObject* CD = DoborokuRefl::GetObj(World->GetAuthGameMode(), TEXT("CountdownWidget"));
		if (CD && CD != PrevCountdown.Get()) PlaySE(World, EDoborokuSE::RaceStart);
		PrevCountdown = CD;
	}
	else if (Map == TEXT("Lvl_PipeCleaner_Next") || Map == TEXT("Lvl_PipeCleaner"))
	{
		if (GS) WatchMinigame(World, GS, false, ETrack::PipeGame);
	}
	else if (Map == TEXT("Lvl_BridgeInspection_Next") || Map == TEXT("Lvl_BridgeInspection"))
	{
		// the bridge inspection GameState has the pipe cleaner's flags (bIntroActive, PlayerScores, bResultsFinalized)
		if (GS) WatchMinigame(World, GS, false, ETrack::BridgeGame);
	}
	else if (Map == TEXT("Lvl_TunnelDig"))
	{
		// it plays its own sounds
		SwitchTrack(World, DoborokuRefl::GetBool(GS, TEXT("bResultsFinalized")) ? ETrack::MinigameResult : ETrack::TunnelGame);
	}
	else
	{
		SwitchTrack(World, ETrack::None);   // L_Result plays its own BGM
		if (Map == TEXT("L_Result")) DoborokuFitResultCamera(World);
	}
}
