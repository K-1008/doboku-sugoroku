#include "DoborokuAutoPlay.h"
#include "DoborokuMasuMenu.h"
#include "DoborokuReflection.h"
#include "DoborokuDebugLibrary.h"
#include "DoborokuPauseMenu.h"

#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "InputCoreTypes.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RHIGlobals.h"
#include "UnrealClient.h"
#include "UObject/UObjectIterator.h"

namespace
{
	constexpr double StallSeconds = 120.0;
	constexpr double GiveUpSeconds = 900.0;   // a stall this long ends the run (the log says so)

	bool SetBool(UObject* O, FName N, bool V)
	{
		if (O) if (const FBoolProperty* P = FindFProperty<FBoolProperty>(O->GetClass(), N)) { P->SetPropertyValue_InContainer(O, V); return true; }
		return false;
	}
	float GetFloat(const UObject* O, FName N)
	{
		if (!O) return 0.f;
		if (const FFloatProperty* P = FindFProperty<FFloatProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		if (const FDoubleProperty* P = FindFProperty<FDoubleProperty>(O->GetClass(), N)) return (float)P->GetPropertyValue_InContainer(O);
		return 0.f;
	}
	bool InViewport(UObject* O)
	{
		const UUserWidget* U = Cast<UUserWidget>(O);
		return U && U->IsInViewport();
	}
}

bool UDoborokuAutoPlay::ShouldCreateSubsystem(UObject* Outer) const
{
	return FParse::Param(FCommandLine::Get(), TEXT("DoborokuAutoPlay")) || FCString::Strifind(FCommandLine::Get(), TEXT("DoborokuAutoPlay=")) != nullptr
		|| FParse::Param(FCommandLine::Get(), TEXT("DoborokuBench"));
}

void UDoborokuAutoPlay::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FParse::Value(FCommandLine::Get(), TEXT("DoborokuAutoPlay="), GamesWanted);
	GamesWanted = FMath::Max(1, GamesWanted);
	FString ModeList = TEXT("seven,normal");
	FParse::Value(FCommandLine::Get(), TEXT("DoborokuAutoPlayModes="), ModeList, false);
	ModeList.ParseIntoArray(Modes, TEXT(","), true);
	if (Modes.Num() == 0) Modes.Add(TEXT("seven"));
	FParse::Value(FCommandLine::Get(), TEXT("DoborokuAutoPlayHumans="), HumansWanted);
	FParse::Value(FCommandLine::Get(), TEXT("DoborokuMenuHold="), MenuHold);
	bKeyboard1P = FParse::Param(FCommandLine::Get(), TEXT("DoborokuP1Keyboard"));
	if (bKeyboard1P) UDoborokuPauseMenu::bP1KeyboardForced = true;
	bBench = FParse::Param(FCommandLine::Get(), TEXT("DoborokuBench"));
	FParse::Value(FCommandLine::Get(), TEXT("DoborokuMotionShots="), MotionPrefix);

	LogPath = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("AutoPlay/autoplay.log"));
	IFileManager::Get().MakeDirectory(*FPaths::GetPath(LogPath), true);
	FFileHelper::SaveStringToFile(FString(), *LogPath);   // start a fresh log
	T0 = FPlatformTime::Seconds();
	Log(FString::Printf(TEXT("AUTOPLAY START games=%d modes=%s GPU=\"%s\" integrated=%d cmd=%s"), GamesWanted,
		*FString::Join(Modes, TEXT(",")), *GRHIAdapterName, GRHIDeviceIsIntegrated ? 1 : 0, FCommandLine::Get()));
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuAutoPlay::Tick));
}

void UDoborokuAutoPlay::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	FlushLevelStats();
	Log(bQuitting ? TEXT("AUTOPLAY DONE") : TEXT("AUTOPLAY STOPPED (game closed before the last game ended)"));
	Super::Deinitialize();
}

void UDoborokuAutoPlay::Log(const FString& Line)
{
	const FString S = FString::Printf(TEXT("%8.1fs %s\n"), FPlatformTime::Seconds() - T0, *Line);
	FFileHelper::SaveStringToFile(S, *LogPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	UE_LOG(LogTemp, Log, TEXT("[AutoPlay] %s"), *Line);
}

bool UDoborokuAutoPlay::Once(const FString& Key, double Delay)
{
	const double Now = FPlatformTime::Seconds();
	const double First = FirstSeen.FindOrAdd(Key, Now);
	if (Now - First >= Delay && !Done.Contains(Key)) { Done.Add(Key); return true; }
	return false;
}

void UDoborokuAutoPlay::PressPadA()
{
	if (!FSlateApplication::IsInitialized()) return;
	FSlateApplication& Slate = FSlateApplication::Get();
	Slate.SetAllUserFocusToGameViewport();
	FKeyEvent Down(EKeys::Gamepad_FaceButton_Bottom, FModifierKeysState(), 0, false, 0, 0);
	Slate.ProcessKeyDownEvent(Down);
	FKeyEvent Up(EKeys::Gamepad_FaceButton_Bottom, FModifierKeysState(), 0, false, 0, 0);
	Slate.ProcessKeyUpEvent(Up);
}

void UDoborokuAutoPlay::HoldKey(int32 Seat, const FKey& Key, bool bDown)
{
	TSet<FKey>& H = Held.FindOrAdd(Seat);
	if (H.Contains(Key) == bDown) return;
	if (bDown) H.Add(Key); else H.Remove(Key);
	const int32 Pad = bKeyboard1P ? FMath::Max(Seat - 2, 0) : Seat - 1;   // the n-th controller, 0 = first
	UDoborokuDebugLibrary::SimulateUserKeyState(Pad, Key.GetFName(), bDown);
}

void UDoborokuAutoPlay::PlayHumans(UWorld* W)
{
	const double Now = FPlatformTime::Seconds();
	if (HumansWanted <= 0 || !bConfigured || Now < NextHuman || !FSlateApplication::IsInitialized()) return;
	NextHuman = Now + 0.15;
	const bool bBoard = Level == TEXT("Doboroku_Main");
	if ((!bBoard && !Level.StartsWith(TEXT("Lvl_"))) || Level == TEXT("Lvl_TunnelDig")) return;   // the tunnel presses its keys by itself
	FSlateApplication::Get().SetAllUserFocusToGameViewport();
	const bool bRace = Level.StartsWith(TEXT("Lvl_Race"));
	const bool bPipe = Level.StartsWith(TEXT("Lvl_PipeCleaner"));
	if (bBoard && MenuHold > 0.f)
	{
		// for the recordings: a menu stays open for a moment before anybody presses anything
		bool bMenu = false;
		for (TObjectIterator<UUserWidget> It; It && !bMenu; ++It) bMenu = It->GetWorld() == W && It->IsInViewport() && It->IsVisible() && (It->IsA<UDoborokuMasuMenu>() || It->GetClass()->GetName().Contains(TEXT("Choice")));
		if (!bMenu) MenuSince = 0.0;
		else if (MenuSince == 0.0) MenuSince = Now;
		if (bMenu && Now - MenuSince < MenuHold) return;
	}
	for (int32 Seat = 1; Seat <= HumansWanted; ++Seat)
	{
		const bool bKeys = bKeyboard1P && Seat == 1;
		const FKey Dir[4] = { bKeys ? EKeys::Up : EKeys::Gamepad_DPad_Up, bKeys ? EKeys::Down : EKeys::Gamepad_DPad_Down,
			bKeys ? EKeys::Left : EKeys::Gamepad_DPad_Left, bKeys ? EKeys::Right : EKeys::Gamepad_DPad_Right };
		const FKey Confirm = bKeys ? EKeys::SpaceBar : EKeys::Gamepad_FaceButton_Bottom;
		const float R = FMath::FRand();
		if (bBoard)
		{
			// one short press at a time
			for (const FKey& K : Held.FindOrAdd(Seat).Array()) HoldKey(Seat, K, false);
			if (R < 0.25f) HoldKey(Seat, Confirm, true);
			else if (R < 0.5f) HoldKey(Seat, Dir[FMath::RandRange(0, 3)], true);
			continue;
		}
		if (bRace)
		{
			HoldKey(Seat, bKeys ? Dir[0] : Confirm, FMath::FRand() > 0.05f);   // keep driving; pressed anew now and then (the intro takes the first press)
			HoldKey(Seat, Dir[2], R < 0.12f);
			HoldKey(Seat, Dir[3], R > 0.88f);
			HoldKey(Seat, bKeys ? EKeys::E : EKeys::Gamepad_RightShoulder, R > 0.48f && R < 0.5f);
			continue;
		}
		if (R < 0.2f)
		{
			const int32 Way = FMath::RandRange(0, 3);
			for (int32 I = 0; I < 4; ++I) HoldKey(Seat, Dir[I], I == Way);
		}
		if (bPipe) HoldKey(Seat, Confirm, FMath::FRand() < 0.95f);   // cleaning is a long press
		// bridge: a wrong press stops the magnifier for 3 s, so look around first
		else HoldKey(Seat, Confirm, FMath::FRand() < 0.06f);
	}
}

bool UDoborokuAutoPlay::ClickButton(UWorld* W, const TCHAR* WidgetClassPrefix, FName ButtonName)
{
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		UUserWidget* U = *It;
		if (U->GetWorld() != W || !U->IsInViewport() || !U->GetClass()->GetName().StartsWith(WidgetClassPrefix) || !U->WidgetTree) continue;
		if (UButton* B = Cast<UButton>(U->WidgetTree->FindWidget(ButtonName)))
		{
			B->OnClicked.Broadcast();
			return true;
		}
	}
	return false;
}

bool UDoborokuAutoPlay::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	// frame rate (real time, not time-dilated)
	const float Dt = LastTick > 0.0 ? (float)(Now - LastTick) : 0.f;
	LastTick = Now;
	if (Dt > 0.f)
	{
		LevelFrames.Add(Dt);
		++WinFrames;
		WinWorst = FMath::Max(WinWorst, Dt);
	}
	if (Now - WinStart >= 10.0 && WinFrames > 0)
	{
		if (WinStart > 0.0)
		{
			const UDoborokuPauseMenu* PM = GetGameInstance()->GetSubsystem<UDoborokuPauseMenu>();
			Log(FString::Printf(TEXT("fps %5.1f  worst %4.0f ms  [%s]  tier %d%s"), WinFrames / (Now - WinStart), WinWorst * 1000.f, *Level,
				PM ? PM->GetQualityTier() : -1, PM && PM->IsCalibratingQuality() ? TEXT(" (calibrating)") : TEXT("")));
		}
		WinStart = Now; WinFrames = 0; WinWorst = 0.f;
	}

	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || bQuitting) return true;
	const FString N = UGameplayStatics::GetCurrentLevelName(W, true);
	if (N != Level) OnLevelChanged(N);

	if (!MotionPrefix.IsEmpty()) MotionShots(W, Dt);
	if (bBench) { if (N == TEXT("Doboroku_Main")) Bench(W); return true; }
	if (N == TEXT("Doboroku_Main")) Board(W);
	else if (N == TEXT("Lvl_RaceSwap") || N == TEXT("Lvl_RaceTest")) Race(W);
	else if (N == TEXT("Lvl_PipeCleaner_Next") || N == TEXT("Lvl_PipeCleaner") || N == TEXT("Lvl_BridgeInspection_Next") || N == TEXT("Lvl_BridgeInspection") || N == TEXT("Lvl_TunnelDig")) Pipe(W);   // same flags on both
	else if (N == TEXT("L_Result")) Result(W);
	PlayHumans(W);

	const FString Sig = Signature(W);
	if (Sig != LastSig) { LastSig = Sig; SigTime = Now; bStallReported = false; }
	else if (!bStallReported && Now - SigTime > StallSeconds)
	{
		bStallReported = true;
		Log(FString::Printf(TEXT("STALL nothing moved for %.0f s: %s"), StallSeconds, *Sig));
	}
	else if (Now - SigTime > GiveUpSeconds)
	{
		Log(TEXT("GIVE UP: stalled too long, quitting"));
		bQuitting = true;
		UKismetSystemLibrary::QuitGame(W, nullptr, EQuitPreference::Quit, false);
	}
	return true;
}

void UDoborokuAutoPlay::MotionShots(UWorld* W, float Dt)
{
	const APlayerController* PC = W->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager || Dt <= 0.f) return;
	if (Level.StartsWith(TEXT("Lvl_Race")) && FMath::FloorToInt(FPlatformTime::Seconds()) != MotionSecond)   // nobody drives 1P: watch the fastest machine instead
	{
		MotionSecond = FMath::FloorToInt(FPlatformTime::Seconds());
		APawn* Fastest = nullptr;
		for (TActorIterator<APawn> It(W); It; ++It)
			if (!Fastest || It->GetVelocity().SizeSquared() > Fastest->GetVelocity().SizeSquared()) Fastest = *It;
		APlayerController* Viewer = W->GetFirstPlayerController();
		if (Fastest && Fastest->GetVelocity().Size() > 300.f && Viewer->GetViewTarget()->GetVelocity().Size() < 300.f) Viewer->SetViewTarget(Fastest);
	}
	const FVector Loc = PC->PlayerCameraManager->GetCameraLocation();
	const FRotator Rot = PC->PlayerCameraManager->GetCameraRotation();
	const float Speed = FVector::Dist(Loc, MotionLoc) / Dt;
	const float Turn = FMath::RadiansToDegrees(Rot.Quaternion().AngularDistance(MotionRot.Quaternion())) / Dt;
	MotionLoc = Loc;
	MotionRot = Rot;
	static const TCHAR* Blur[] = { TEXT("r.MotionBlurQuality"), TEXT("r.DefaultFeature.MotionBlur") };
	auto Shot = [this](const TCHAR* Kind)
	{
		FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s_%s_%d_%s.png"), *MotionPrefix, *Level, MotionIndex, Kind), true, false);
	};
	if (MotionStep == 0)
	{
		const double Now = FPlatformTime::Seconds();
		const bool bBoard = Level == TEXT("Doboroku_Main");
		const bool bMoving = Speed * Dt < 3000.f && (Speed > (bBoard ? 900.f : 100.f) || Turn > 25.f);
		MotionFrames = bMoving ? MotionFrames + 1 : 0;   // several frames in a row, so a camera cut does not count
		const bool bAnyway = !bBoard && Now > LevelStart + 25.0;   // fixed camera: the machines still move
		if (Now < NextMotion || MotionInLevel >= 4 || (MotionFrames < 6 && !bAnyway)) return;
		Log(FString::Printf(TEXT("motion shot %d [%s] camera %.0f cm/s, %.0f deg/s"), MotionIndex, *Level, Speed, Turn));
		Shot(TEXT("off"));
		NextMotion = Now + 6.0;
	}
	else if (MotionStep == 2)
	{
		for (const TCHAR* Name : Blur) if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) V->Set(4, ECVF_SetByConsole);
	}
	else if (MotionStep == 6) Shot(TEXT("on"));
	else if (MotionStep == 9)
	{
		for (const TCHAR* Name : Blur) if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) V->Unset(ECVF_SetByConsole);
		MotionStep = 0;
		++MotionIndex;
		++MotionInLevel;
		return;
	}
	++MotionStep;
}

void UDoborokuAutoPlay::OnLevelChanged(const FString& NewLevel)
{
	FlushLevelStats();
	if (Level == TEXT("L_Result")) { bStarted = false; bConfigured = false; }   // back to the title: next game
	for (int32 Seat = 1; Seat <= HumansWanted; ++Seat) for (const FKey& K : Held.FindOrAdd(Seat).Array()) HoldKey(Seat, K, false);
	Level = NewLevel;
	FirstSeen.Reset();
	Done.Reset();
	LevelStart = FPlatformTime::Seconds();
	MotionInLevel = 0;
	NextMotion = LevelStart + 5.0;
	auto CV = [](const TCHAR* Name) { const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name); return V ? V->GetFloat() : -1.f; };
	Log(FString::Printf(TEXT("level %s (game %d/%d)  gfx: screen%%=%.0f VSM=%.0f LumenGI=%.0f"), *NewLevel, GamesDone + 1, GamesWanted,
		CV(TEXT("r.ScreenPercentage")), CV(TEXT("r.Shadow.Virtual.Enable")), CV(TEXT("r.Lumen.DiffuseIndirect.Allow"))));
}

void UDoborokuAutoPlay::FlushLevelStats()
{
	if (LevelFrames.Num() < 30) { LevelFrames.Reset(); return; }
	TArray<float> F = LevelFrames;
	F.Sort([](float A, float B) { return A > B; });   // slowest first
	double Sum = 0.0; int32 Over50 = 0, Over100 = 0;
	for (float X : F) { Sum += X; Over50 += X > 0.05f; Over100 += X > 0.1f; }
	const int32 N1 = FMath::Max(1, F.Num() / 100);
	double Low = 0.0; for (int32 I = 0; I < N1; ++I) Low += F[I];
	Log(FString::Printf(TEXT("SUMMARY [%s] %.0f s  avg %.1f fps  1%% low %.1f fps  worst %.0f ms  frames>50ms %d  >100ms %d"),
		*Level, Sum, F.Num() / Sum, N1 / Low, F[0] * 1000.f, Over50, Over100));
	LevelFrames.Reset();
}

FString UDoborokuAutoPlay::Signature(UWorld* W) const
{
	AGameStateBase* GS = W->GetGameState();
	FString S = Level;
	if (Level == TEXT("Doboroku_Main") && GS)
	{
		S += FString::Printf(TEXT(" round=%d turn=%d quiz=%d"), DoborokuRefl::GetInt(GS, TEXT("CurrentRound")),
			DoborokuRefl::GetInt(GS, TEXT("CurrentTurnIndex")), DoborokuRefl::GetInt(GS, TEXT("QuizSerial")));
		int32 Pts = 0;
		for (UObject* P : DoborokuRefl::GetObjArray(GS, TEXT("TurnOrderPlayers")))
			Pts += DoborokuRefl::GetInt(P, TEXT("Coins")) * 1000 + DoborokuRefl::GetInt(P, TEXT("BoardPosition")) * 7 + DoborokuRefl::GetInt(P, TEXT("KnowledgePoints"));
		S += FString::Printf(TEXT(" pts=%d"), Pts);
	}
	else if (GS)
	{
		S += FString::Printf(TEXT(" intro=%d/%d result=%d/%d t=%d/%d"), DoborokuRefl::GetBool(GS, TEXT("IntroActive")), DoborokuRefl::GetBool(GS, TEXT("bIntroActive")),
			DoborokuRefl::GetBool(GS, TEXT("ResultActive")), DoborokuRefl::GetBool(GS, TEXT("bResultsFinalized")),
			FMath::RoundToInt(GetFloat(GS, TEXT("RaceTimeRemaining"))), FMath::RoundToInt(GetFloat(GS, TEXT("RemainingTime"))));
	}
	return S;
}

void UDoborokuAutoPlay::Board(UWorld* W)
{
	AGameModeBase* GM = W->GetAuthGameMode();
	AGameStateBase* GS = W->GetGameState();
	if (!GM || !GS) return;
	UGameplayStatics::SetGlobalTimeDilation(W, 2.f);   // the board at 2x (CPU turns are long); minigames run at 1x
	if (!bStarted)
	{
		const bool bHeld = SetupUntil > 0.0 && FPlatformTime::Seconds() > SetupUntil;
		if (bHeld || (InViewport(DoborokuRefl::GetObj(GM, TEXT("TitleScreenWidgetRef"))) && Once(TEXT("title"), 3.0)))
		{
			const FString Mode = Modes[GamesDone % Modes.Num()];
			const bool bSeven = Mode.Contains(TEXT("seven"));
			if (!bHeld)
			{
				ClickButton(W, TEXT("WBP_TitleScreen"), TEXT("Btn_Start"));
				ClickButton(W, TEXT("WBP_TitleScreen"), bSeven ? TEXT("Btn_ModeSevenTurn") : TEXT("Btn_ModeNormal"));
				if (MenuHold > 0.f) { SetupUntil = FPlatformTime::Seconds() + MenuHold; return; }
			}
			SetupUntil = 0.0;
			// "normal_hard" / "seven_mid": the CPU strength (the setup starts at easy)
			if (Mode.Contains(TEXT("_hard"))) ClickButton(W, TEXT("WBP_PlayerSetup"), TEXT("Btn_CPUHard2"));
			else if (Mode.Contains(TEXT("_mid"))) ClickButton(W, TEXT("WBP_PlayerSetup"), TEXT("Btn_CPUNormal2"));
			const int32 Strength = DoborokuRefl::GetInt(GS, TEXT("CPUStrengthLevel"), -1);
			const bool bOk = ClickButton(W, TEXT("WBP_PlayerSetup"), TEXT("Btn_ConfirmStart"));
			Log(FString::Printf(TEXT("CPU strength %d -> %d"), Strength, DoborokuRefl::GetInt(GS, TEXT("CPUStrengthLevel"), -1)));
			bStarted = true;
			Log(FString::Printf(TEXT("GAME %d START mode=%s (setup confirm %s)"), GamesDone + 1, bSeven ? TEXT("7-turn") : TEXT("normal"), bOk ? TEXT("ok") : TEXT("NOT FOUND")));
		}
		return;
	}
	if (!bConfigured)
	{
		const TArray<UObject*> Players = DoborokuRefl::GetObjArray(GS, TEXT("TurnOrderPlayers"));
		if (Players.Num() > 0)
		{
			for (UObject* P : Players) SetBool(P, TEXT("IsCPUPlayer"), DoborokuRefl::GetInt(P, TEXT("PlayerNumber")) > HumansWanted);
			SetBool(GS, TEXT("bDebugSkipMinigame"), false);
			bConfigured = true;
			Log(FString::Printf(TEXT("configured %d players, %d people%s"), Players.Num(), HumansWanted, bKeyboard1P ? TEXT(" (1P on the keyboard)") : TEXT("")));
		}
	}
	if (DoborokuRefl::GetBool(GS, TEXT("bGameStartExplanationActive")) && DoborokuRefl::GetObj(GM, TEXT("GameStartExplanationWidgetRef"))
		&& Once(TEXT("expl"), 2.0))
	{
		DoborokuRefl::Call(GM, TEXT("OnGameStartExplanationConfirmed"));
		Log(TEXT("start explanation confirmed"));
	}
}

void UDoborokuAutoPlay::Bench(UWorld* W)
{
	struct FCase { FString Name; FString Cmds; };   // Cmds: "cvar value;cvar value"
	static TArray<FCase> Cases;
	// -DoborokuBenchFile=<path>: one case per line, "name|cvar value;cvar value" (no rebuild needed for new cases)
	FString CaseFile;
	if (Cases.Num() == 0 && FParse::Value(FCommandLine::Get(), TEXT("DoborokuBenchFile="), CaseFile))
	{
		TArray<FString> Lines;
		FFileHelper::LoadFileToStringArray(Lines, *CaseFile);
		for (const FString& L : Lines)
		{
			FString A, B;
			if (L.TrimStartAndEnd().IsEmpty() || L.StartsWith(TEXT("#"))) continue;
			if (!L.Split(TEXT("|"), &A, &B)) { A = L; B.Reset(); }
			Cases.Add({ A.TrimStartAndEnd(), B.TrimStartAndEnd() });
		}
		Log(FString::Printf(TEXT("bench: %d cases from %s"), Cases.Num(), *CaseFile));
	}
	static const struct { const TCHAR* Name; const TCHAR* Cmds; } Builtin[] = {
		{ TEXT("baseline"),                 TEXT("") },
		{ TEXT("screen 50%"),               TEXT("r.ScreenPercentage 50") },
		{ TEXT("clouds off"),               TEXT("r.VolumetricCloud 0") },
		{ TEXT("shadows off"),              TEXT("r.ShadowQuality 0") },
		{ TEXT("shadow distance x1"),       TEXT("r.Shadow.DistanceScale 1;r.Shadow.CSM.MaxCascades 1") },
		{ TEXT("FXAA instead of TSR"),      TEXT("r.AntiAliasingMethod 1") },
		{ TEXT("fog off"),                  TEXT("r.Fog 0") },
		{ TEXT("nanite coarser"),           TEXT("r.Nanite.MaxPixelsPerEdge 4") },
		{ TEXT("view distance 0.5"),        TEXT("r.ViewDistanceScale 0.5") },
		{ TEXT("sky atmosphere off"),       TEXT("r.SkyAtmosphere 0") },
		{ TEXT("translucency lighting off"), TEXT("r.TranslucentLightingVolume 0;r.SeparateTranslucency 0") },
		{ TEXT("clouds off + shadow x1 + FXAA"), TEXT("r.VolumetricCloud 0;r.Shadow.DistanceScale 1;r.Shadow.CSM.MaxCascades 1;r.AntiAliasingMethod 1") },
		{ TEXT("baseline again"),           TEXT("") },
	};
	if (Cases.Num() == 0) for (const auto& C : Builtin) Cases.Add({ C.Name, C.Cmds });
	const double Now = FPlatformTime::Seconds();
	auto ForEachCmd = [](const FString& Cmds, TFunctionRef<void(const FString&, const FString&)> Fn)
	{
		TArray<FString> Parts; Cmds.ParseIntoArray(Parts, TEXT(";"), true);
		for (const FString& P : Parts) { FString K, V; if (P.Split(TEXT(" "), &K, &V)) Fn(K, V); }
	};
	auto Apply = [&](int32 I)
	{
		ForEachCmd(Cases[I].Cmds, [&](const FString& K, const FString& V)
		{
			if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*K))
			{
				BenchSaved.Add(K, C->GetString());
				C->Set(*V, ECVF_SetByCode);
			}
			else Log(FString::Printf(TEXT("bench: no cvar %s"), *K));
		});
	};
	auto Revert = [&]()
	{
		for (const auto& KV : BenchSaved)
			if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*KV.Key)) C->Set(*KV.Value, ECVF_SetByCode);
		BenchSaved.Reset();
	};
	if (BenchStep < 0)
	{
		if (BenchStepStart == 0.0) { BenchStepStart = Now; Log(TEXT("BENCH warm-up on the title screen")); }
		if (Now - BenchStepStart < 20.0) return;
		BenchStep = 0; BenchStepStart = Now; bBenchMeasuring = false;
		Apply(0);
		return;
	}
	if (!bBenchMeasuring && Now - BenchStepStart >= 3.0) { bBenchMeasuring = true; BenchStepStart = Now; BenchFrames = 0; return; }
	if (bBenchMeasuring)
	{
		++BenchFrames;
		if (Now - BenchStepStart >= 8.0)
		{
			Log(FString::Printf(TEXT("BENCH %-40s %5.1f fps"), *Cases[BenchStep].Name, BenchFrames / (Now - BenchStepStart)));
			Revert();
			++BenchStep;
			if (BenchStep >= Cases.Num())
			{
				Log(TEXT("bench done, quitting"));
				bQuitting = true;
				UKismetSystemLibrary::QuitGame(W, nullptr, EQuitPreference::Quit, false);
				return;
			}
			Apply(BenchStep);
			BenchStepStart = Now; bBenchMeasuring = false;
		}
	}
}

void UDoborokuAutoPlay::Race(UWorld* W)
{
	UGameplayStatics::SetGlobalTimeDilation(W, 1.f);
	AGameStateBase* GS = W->GetGameState();
	if (!GS) return;
	if (DoborokuRefl::GetBool(GS, TEXT("IntroActive")) && Once(TEXT("raceintro"), 2.0))
	{
		DoborokuRefl::Call(GS, TEXT("CloseIntro"));
		Log(TEXT("race intro closed"));
	}
	if (DoborokuRefl::GetBool(GS, TEXT("ResultActive")) && Once(TEXT("raceresult"), 4.0))
	{
		PressPadA();
		Log(TEXT("race result confirmed, order ") + UDoborokuDebugLibrary::GetPropertyByName(GS, TEXT("FinishOrder")));
	}
}

void UDoborokuAutoPlay::Pipe(UWorld* W)
{
	UGameplayStatics::SetGlobalTimeDilation(W, 1.f);
	AGameStateBase* GS = W->GetGameState();
	if (!GS) return;
	if (DoborokuRefl::GetBool(GS, TEXT("bIntroActive")) && Once(TEXT("pipeintro"), 2.0))
	{
		PressPadA();
		Log(TEXT("minigame intro closed"));
	}
	if (DoborokuRefl::GetBool(GS, TEXT("bResultsFinalized")) && Once(TEXT("piperesult"), 8.0))
	{
		PressPadA();
		Log(TEXT("minigame result confirmed, scores ") + UDoborokuDebugLibrary::GetPropertyByName(GS, TEXT("PlayerScores")));
	}
}

void UDoborokuAutoPlay::Result(UWorld* W)
{
	if (!Once(TEXT("result"), 20.0)) return;
	++GamesDone;
	Log(FString::Printf(TEXT("GAME %d FINISHED (result screen reached)"), GamesDone));
	if (GamesDone >= GamesWanted)
	{
		FlushLevelStats();
		Log(TEXT("all games played, quitting"));
		bQuitting = true;
		UKismetSystemLibrary::QuitGame(W, nullptr, EQuitPreference::Quit, false);
		return;
	}
	const bool bOk = ClickButton(W, TEXT("WBP_Result"), TEXT("Btn_TitleBack"));
	Log(FString::Printf(TEXT("back to title (%s)"), bOk ? TEXT("ok") : TEXT("Btn_TitleBack NOT FOUND")));
	if (!bOk) { --GamesDone; FirstSeen.Remove(TEXT("result")); Done.Remove(TEXT("result")); }   // retry after 20 s
}
