#include "DoborokuPerfBench.h"
#include "DoborokuAutoPlay.h"
#include "DoborokuFrameGovernor.h"
#include "DoborokuPauseMenu.h"
#include "DoborokuReflection.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Blueprint/UserWidget.h"
#include "DynamicResolutionState.h"
#include "DynamicRHI.h"
#include "RenderTimer.h"
#include "RHIGlobals.h"
#include "RHIStats.h"
#include "UnrealClient.h"
#include "UObject/UObjectIterator.h"

int32 UDoborokuPerfBench::ForcedHumans = 0;

bool UDoborokuPerfBench::IsRequested()
{
	static const bool bOn = FCString::Strifind(FCommandLine::Get(), TEXT("-DoborokuPerf=")) != nullptr;
	return bOn;
}

bool UDoborokuPerfBench::ShouldCreateSubsystem(UObject* Outer) const { return IsRequested(); }

void UDoborokuPerfBench::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	const TCHAR* Cmd = FCommandLine::Get();
	FString List, File;
	FParse::Value(Cmd, TEXT("DoborokuPerf="), List, false);
	List.ParseIntoArray(Scenes, TEXT(","), true);
	FParse::Value(Cmd, TEXT("DoborokuPerfWarm="), Warm);
	FParse::Value(Cmd, TEXT("DoborokuPerfSecs="), Secs);
	FParse::Value(Cmd, TEXT("DoborokuPerfShots="), ShotPrefix);
	bPause = FParse::Param(Cmd, TEXT("DoborokuPerfPause"));
	if (FParse::Value(Cmd, TEXT("DoborokuBenchFile="), File))
	{
		TArray<FString> Lines;
		FFileHelper::LoadFileToStringArray(Lines, *File);
		for (const FString& L : Lines)
		{
			FString A, B;
			if (L.TrimStartAndEnd().IsEmpty() || L.StartsWith(TEXT("#"))) continue;
			if (!L.Split(TEXT("|"), &A, &B)) { A = L; B.Reset(); }
			Cases.Add({ A.TrimStartAndEnd(), B.TrimStartAndEnd() });
		}
	}
	if (Cases.Num() == 0) Cases.Add({ TEXT("as is"), FString() });
	LogPath = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("AutoPlay/perf.log"));
	IFileManager::Get().MakeDirectory(*FPaths::GetPath(LogPath), true);
	FFileHelper::SaveStringToFile(FString(), *LogPath);
	T0 = FPlatformTime::Seconds();
	Log(FString::Printf(TEXT("PERF START GPU=\"%s\" integrated=%d scenes=%d cases=%d pause=%d"), *GRHIAdapterName, GRHIDeviceIsIntegrated ? 1 : 0, Scenes.Num(), Cases.Num(), bPause ? 1 : 0));
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuPerfBench::Tick));
}

void UDoborokuPerfBench::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	ForcedHumans = 0;
	Log(bQuitting ? TEXT("PERF DONE") : TEXT("PERF STOPPED EARLY"));
	Super::Deinitialize();
}

void UDoborokuPerfBench::Log(const FString& Line)
{
	const FString S = FString::Printf(TEXT("%7.1fs %s\n"), FPlatformTime::Seconds() - T0, *Line);
	FFileHelper::SaveStringToFile(S, *LogPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	UE_LOG(LogTemp, Log, TEXT("[Perf] %s"), *Line);
}

void UDoborokuPerfBench::StartScene(int32 I)
{
	UWorld* W = GetGameInstance()->GetWorld();
	Scene = I;
	Case = 0;
	Phase = 0;
	ReadyAt = 0.0;
	bStartedGame = false;
	SceneStart = PhaseStart = FPlatformTime::Seconds();
	if (I >= Scenes.Num())
	{
		bQuitting = true;
		UKismetSystemLibrary::QuitGame(W, nullptr, EQuitPreference::Quit, false);
		return;
	}
	const FString& S = Scenes[I];
	const TCHAR* Map = TEXT("/Game/Maps/Doboroku_Main");
	if (S.StartsWith(TEXT("raceN"))) Map = TEXT("/Game/Prototype/RaceSwap/Lvl_RaceSwap");
	else if (S.StartsWith(TEXT("race"))) Map = TEXT("/Game/Maps/Lvl_RaceTest");
	else if (S.StartsWith(TEXT("pipeN"))) Map = TEXT("/Game/MiniGames/PipeCleaner/Next/Lvl_PipeCleaner_Next");
	else if (S.StartsWith(TEXT("pipe"))) Map = TEXT("/Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner");
	else if (S.StartsWith(TEXT("tunnel"))) Map = TEXT("/Game/Prototype/TunnelDig/Lvl_TunnelDig");
	else if (S.StartsWith(TEXT("bridgeN"))) Map = TEXT("/Game/MiniGames/BridgeInspection/Next/Lvl_BridgeInspection_Next");
	else if (S.StartsWith(TEXT("bridge"))) Map = TEXT("/Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection");
	ForcedHumans = S.IsNumeric() ? 0 : FMath::Clamp(FCString::Atoi(*S.Right(1)), 0, 4);
	// players created by the scene before
	for (int32 P = GetGameInstance()->GetNumLocalPlayers() - 1; P > 0; --P)
		GetGameInstance()->RemoveLocalPlayer(GetGameInstance()->GetLocalPlayerByIndex(P));
	OldWorld = W;
	UGameplayStatics::SetGamePaused(W, false);
	UGameplayStatics::OpenLevel(W, FName(Map));
}

/** Drives the scene to the state worth measuring. True once it is there. */
bool UDoborokuPerfBench::PrepareScene(UWorld* W)
{
	const double Now = FPlatformTime::Seconds();
	if (Now - LastAct < 1.0) return false;
	LastAct = Now;
	AGameStateBase* GS = W->GetGameState();
	AGameModeBase* GM = W->GetAuthGameMode();
	if (!GS || !GM || Now - PhaseStart < 4.0) return false;
	const FString& S = Scenes[Scene];
	if (S == TEXT("title")) return Now - PhaseStart > 12.0;
	if (S == TEXT("board"))
	{
		if (!bStartedGame)
		{
			// four humans: the game then waits for the dice, so the picture stays the same while measuring
			UDoborokuAutoPlay::ClickButton(W, TEXT("WBP_TitleScreen"), TEXT("Btn_Start"));
			UDoborokuAutoPlay::ClickButton(W, TEXT("WBP_TitleScreen"), TEXT("Btn_ModeSevenTurn"));
			for (TObjectIterator<UUserWidget> It; It; ++It)
				if (It->GetWorld() == W && It->IsInViewport() && It->GetClass()->GetName().StartsWith(TEXT("WBP_PlayerSetup")))
					if (const FIntProperty* P = FindFProperty<FIntProperty>(It->GetClass(), TEXT("SelectedHumanCount"))) P->SetPropertyValue_InContainer(*It, 4);
			bStartedGame = UDoborokuAutoPlay::ClickButton(W, TEXT("WBP_PlayerSetup"), TEXT("Btn_ConfirmStart"));
			return false;
		}
		if (DoborokuRefl::GetBool(GS, TEXT("bGameStartExplanationActive")) && DoborokuRefl::GetObj(GM, TEXT("GameStartExplanationWidgetRef")))
		{
			DoborokuRefl::Call(GM, TEXT("OnGameStartExplanationConfirmed"));
			ReadyAt = Now + 10.0;
		}
		return ReadyAt > 0.0 && Now > ReadyAt;
	}
	if (S.StartsWith(TEXT("race")))
	{
		if (DoborokuRefl::GetBool(GS, TEXT("IntroActive"))) { DoborokuRefl::Call(GS, TEXT("CloseIntro")); return false; }
		if (DoborokuRefl::GetBool(GS, TEXT("DraftActive"))) { DoborokuRefl::Call(GS, TEXT("AutoPickForCurrent")); return false; }
		return DoborokuRefl::GetBool(GM, TEXT("RaceStarted"));
	}
	if (DoborokuRefl::GetBool(GS, TEXT("bIntroActive"))) { DoborokuRefl::Call(GS, TEXT("CloseIntro")); return false; }
	return DoborokuRefl::GetBool(GS, TEXT("bGameActive"));
}

void UDoborokuPerfBench::ApplyCase(int32 I)
{
	TArray<FString> Parts;
	Cases[I].Cmds.ParseIntoArray(Parts, TEXT(";"), true);
	for (const FString& P : Parts)
	{
		FString K, V;
		if (!P.TrimStartAndEnd().Split(TEXT(" "), &K, &V)) continue;
		if (K == TEXT("quality")) { UDoborokuPauseMenu::ApplyQualityTier(FCString::Atoi(*V), nullptr); continue; }
		if (K == TEXT("lamps"))   // "lamps 0/1": merged or not
		{
			if (UDoborokuFrameGovernor* G = UDoborokuFrameGovernor::GetActive()) G->SetMergeLamps(FCString::Atoi(*V) != 0);
			continue;
		}
		if (K == TEXT("trees"))   // "trees <amount> <wind 0/1>", simple tree mesh when the wind is off; stays until the next one
		{
			FString A, B;
			if (V.Split(TEXT(" "), &A, &B))
				if (UDoborokuFrameGovernor* G = UDoborokuFrameGovernor::GetActive()) G->SetFoliage(FCString::Atof(*A), FCString::Atoi(*B) != 0, FCString::Atoi(*B) == 0);
			continue;
		}
		if (K == TEXT("busy")) { BusyMs = FCString::Atof(*V); continue; }
		if (K == TEXT("press"))   // "press P Down Right": keys through Slate, one after the other
		{
			TArray<FString> Keys;
			V.ParseIntoArray(Keys, TEXT(" "), true);
			for (const FString& Name : Keys)
			{
				const FKeyEvent E(FKey(*Name), FModifierKeysState(), 0, false, 0, 0);
				FSlateApplication::Get().ProcessKeyDownEvent(E);
				FSlateApplication::Get().ProcessKeyUpEvent(E);
			}
			continue;
		}
		if (K == TEXT("exec")) { GEngine->Exec(GetGameInstance()->GetWorld(), *V); continue; }
		if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*K))
		{
			if (!SavedCVars.Contains(K)) SavedCVars.Add(K, C->GetString());
			C->Set(*V, ECVF_SetByConsole);
		}
		else Log(FString::Printf(TEXT("no cvar %s"), *K));
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("DoborokuPerfLive"))) return;   // cap, sync and resolution as the player gets them
	for (const TCHAR* Off : { TEXT("t.MaxFPS"), TEXT("r.VSync") })
		if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(Off)) C->Set(0, ECVF_SetByConsole);
}

void UDoborokuPerfBench::RevertCase()
{
	for (const auto& KV : SavedCVars)
		if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*KV.Key))
		{
			C->Set(*KV.Value, ECVF_SetByConsole);
			C->Unset(ECVF_SetByConsole);   // later tier changes must win again
		}
	SavedCVars.Reset();
}

void UDoborokuPerfBench::Report()
{
	if (Frames.Num() < 2) return;
	TArray<float> F = Frames;
	F.Sort([](float A, float B) { return A > B; });
	double Sum = 0.0;
	for (float X : F) Sum += X;
	const int32 N1 = FMath::Max(1, F.Num() / 100);
	double Low = 0.0;
	for (int32 I = 0; I < N1; ++I) Low += F[I];
	const double N = Frames.Num();
	FDynamicResolutionStateInfos Dyn;
	GEngine->GetDynamicResolutionCurrentStateInfos(Dyn);
	Log(FString::Printf(TEXT("engine dynamic resolution: status %d, %.0f%%"), static_cast<int32>(Dyn.Status), Dyn.ResolutionFractionApproximations[GDynamicPrimaryResolutionFraction] * 100.f));
	Log(FString::Printf(TEXT("RESULT %-9s | %-34s | fps %6.1f | low %6.1f | gpu %6.2f | game %5.2f | render %5.2f | rhi %5.2f | draws %5.0f | views %d | res %.0f cap %.0f vsync %d"),
		*Scenes[Scene], *Cases[Case].Name, N / Sum, N1 / Low, SumGPU / N, SumGT / N, SumRT / N, SumRHI / N, SumDraws / N, GetGameInstance()->GetNumLocalPlayers(),
		IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))->GetFloat(), IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS"))->GetFloat(),
		IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync"))->GetInt()));
}

bool UDoborokuPerfBench::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	const float Dt = LastTick > 0.0 ? static_cast<float>(Now - LastTick) : 0.f;
	LastTick = Now;
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || bQuitting) return true;
	if (BusyMs > 0.f) while (FPlatformTime::Seconds() < Now + BusyMs * 0.001) {}
	if (Scene < 0)
	{
		if (Now - T0 > 5.0) StartScene(0);
		return true;
	}
	if (Now - SceneStart > 180.0 && Phase < 2)
	{
		Log(FString::Printf(TEXT("SKIP %s: not ready after 180 s"), *Scenes[Scene]));
		StartScene(Scene + 1);
		return true;
	}
	switch (Phase)
	{
	case 0:
		if (W != OldWorld.Get() && W->HasBegunPlay()) { Phase = 1; PhaseStart = Now; LastAct = 0.0; }
		break;
	case 1:
		if (!PrepareScene(W)) break;
		if (bPause) UGameplayStatics::SetGamePaused(W, true);
		ApplyCase(0);
		Phase = 2;
		PhaseStart = Now;
		break;
	case 2:
		if (Now - PhaseStart < Warm) break;
		Phase = 3;
		PhaseStart = Now;
		Frames.Reset();
		SumGPU = SumGT = SumRT = SumRHI = SumDraws = 0.0;
		bShotTaken = false;
		break;
	default:
		Frames.Add(Dt);
		SumGPU += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0));
		SumGT += FPlatformTime::ToMilliseconds(GGameThreadTime);
		SumRT += FPlatformTime::ToMilliseconds(GRenderThreadTime);
		SumRHI += FPlatformTime::ToMilliseconds(GRHIThreadTime);
		SumDraws += GNumDrawCallsRHI[0];
		if (Now - PhaseStart < Secs) break;
		if (!bShotTaken)
		{
			Report();
			bShotTaken = true;
			if (!ShotPrefix.IsEmpty())
			{
				FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s_%s_%s.png"), *ShotPrefix, *Scenes[Scene], *Cases[Case].Name.Replace(TEXT(" "), TEXT("-"))), true, false);
				break;   // written at the end of this frame
			}
		}
		if (!ShotPrefix.IsEmpty() && Now - PhaseStart < Secs + 1.0) break;
		RevertCase();
		if (++Case >= Cases.Num()) { StartScene(Scene + 1); break; }
		ApplyCase(Case);
		Phase = 2;
		PhaseStart = Now;
		break;
	}
	return true;
}