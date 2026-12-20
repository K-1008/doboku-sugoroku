#include "DoborokuAudioDirector.h"
#include "DoborokuReflection.h"
#include "Components/AudioComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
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
	const TCHAR* Path = Kind == EDoborokuSE::Score ? AudScoreSE : (Kind == EDoborokuSE::Start ? AudStartSE : AudGoalSE);
	if (USoundBase* S = AudLoad(Path)) UGameplayStatics::PlaySound2D(W, S, Self->SEVolume);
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
	Current = Track;
	if (IsValid(Music)) Music->FadeOut(Track == ETrack::MinigameResult ? 0.4f : 1.2f, 0.f);
	Music = nullptr;

	const TCHAR* Path = nullptr;
	switch (Track)
	{
	case ETrack::Title:          Path = AudTitleBGM; break;
	case ETrack::Board:          Path = AudBoardBGM; break;
	case ETrack::Minigame:       Path = AudMiniBGM; break;
	case ETrack::MinigameResult: Path = AudMiniResult; break;
	default: break;
	}
	USoundBase* S = Path ? AudLoad(Path) : nullptr;
	if (!S) return;
	Music = UGameplayStatics::CreateSound2D(World, S, 1.f, 1.f, 0.f, nullptr, false, true);
	// a UI sound keeps playing while the game is paused, so the pause menu's volume sliders can be heard (2026-09-27)
	if (Music) Music->bIsUISound = true;
	if (Music) Music->FadeIn(Track == ETrack::MinigameResult ? 0.1f : 1.5f, BGMVolume);
	UE_LOG(LogTemp, Log, TEXT("AudioDirector: BGM -> %s"), Path);
}

void UDoborokuAudioDirector::WatchMinigame(UWorld* World, const UObject* GS, bool bRace)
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
	SwitchTrack(World, bResult ? ETrack::MinigameResult : ETrack::Minigame);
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
		Rain = nullptr;
		Current = ETrack::None;
		WatchedGS = nullptr;
	}

	const FString Map = UGameplayStatics::GetCurrentLevelName(World, true);
	const AGameStateBase* GS = World->GetGameState();

	if (Map == TEXT("Doboroku_Main"))
	{
		const bool bInGame = AudArrayNum(GS, TEXT("ActiveTurnOrder")) > 0 || AudArrayNum(GS, TEXT("TurnOrderPlayers")) > 0;
		SwitchTrack(World, bInGame ? ETrack::Board : ETrack::Title);
	}
	else if (Map == TEXT("Lvl_RaceTest"))
	{
		if (GS) WatchMinigame(World, GS, true);
	}
	else if (Map == TEXT("Lvl_PipeCleaner"))
	{
		if (GS) WatchMinigame(World, GS, false);
	}
	else
	{
		SwitchTrack(World, ETrack::None);   // L_Result plays its own BGM
	}
}
