#include "DoborokuPauseMenu.h"
#include "DoborokuDiceTurnWidget.h"   // UDoborokuNoFocusButton
#include "DoborokuCPUFastMode.h"
#include "DoborokuFrameGovernor.h"
#include "GameFramework/GameUserSettings.h"
#include "UObject/UObjectIterator.h"
#include "HAL/IConsoleManager.h"
#include "RHIGlobals.h"
#include "Scalability.h"

#include "AudioDevice.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/BorderSlot.h"
#include "Components/Button.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/Slider.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetSwitcher.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameModeBase.h"
#include "DoborokuHidGamepad.h"
#include "DoborokuReflection.h"
#include "DoborokuTownFinale.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundMix.h"
#include "Widgets/SViewport.h"

/** Runs before every board widget's processor (PreGame). Opens the menu with + / P, and while it is open hands every
 *  key to it and eats it, so the dice HUD, build menus, quiz and the pawn underneath never see it. */
class FDoborokuPauseInput : public IInputProcessor
{
public:
	explicit FDoborokuPauseInput(UDoborokuPauseMenu* InMenu) : Menu(InMenu) {}
	virtual void Tick(const float DeltaTime, FSlateApplication& SlateApp, TSharedRef<ICursor> Cursor) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication& SlateApp, const FKeyEvent& E) override
	{
		UDoborokuPauseMenu* M = Menu.Get();
		return M && M->HandleKeyDown(E);
	}
	virtual bool HandleKeyUpEvent(FSlateApplication& SlateApp, const FKeyEvent& E) override
	{
		UDoborokuPauseMenu* M = Menu.Get();
		return M && M->EatsInput() && !(GIsEditor && E.GetKey() == EKeys::Escape);
	}
	virtual bool HandleAnalogInputEvent(FSlateApplication& SlateApp, const FAnalogInputEvent& E) override
	{
		UDoborokuPauseMenu* M = Menu.Get();
		return M && M->EatsInput();
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuPauseMenu"); }
	TWeakObjectPtr<UDoborokuPauseMenu> Menu;
};

namespace
{
	const TCHAR* const PauseFontPath = TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB");
	const TCHAR* const PauseClickSE = TEXT("/Game/Audio/SE/Board/SE_UI_Button.SE_UI_Button");
	const FLinearColor InkColor(0.10f, 0.08f, 0.06f);

	int32 PauseArrayNum(const UObject* O, FName N)
	{
		if (!O) return 0;
		const FArrayProperty* P = FindFProperty<FArrayProperty>(O->GetClass(), N);
		if (!P) return 0;
		FScriptArrayHelper H(P, P->ContainerPtrToValuePtr<void>(O));
		return H.Num();
	}
	bool GameHasKeyboardFocus(int32 UserIndex)
	{
		// P typed into an editor panel during PIE is not game input
		const TSharedPtr<SViewport> VP = FSlateApplication::Get().GetGameViewport();
		return VP.IsValid() && (VP->HasUserFocus(UserIndex).IsSet() || VP->HasUserFocusedDescendants(UserIndex));
	}
	FSlateFontInfo PauseFont(int32 Size)
	{
		FSlateFontInfo F;
		if (UFont* Jp = LoadObject<UFont>(nullptr, PauseFontPath)) { F.FontObject = Jp; F.TypefaceFontName = TEXT("Bold"); }
		F.Size = Size;
		return F;
	}
	FSlateBrush Rounded(const FLinearColor& Fill, const FLinearColor& Line, float LineWidth, float Radius)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(Radius, Radius, Radius, Radius), FSlateColor(Line), LineWidth);
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		return B;
	}
	FButtonStyle PauseButtonStyle(bool bSelected)
	{
		const FLinearColor Fill = bSelected ? FLinearColor(1.f, 0.80f, 0.16f) : FLinearColor(0.96f, 0.96f, 0.95f);
		const FLinearColor Line = bSelected ? FLinearColor(0.62f, 0.30f, 0.f) : FLinearColor(0.45f, 0.45f, 0.45f);
		const float W = bSelected ? 6.f : 3.f;
		FButtonStyle S;
		S.SetNormal(Rounded(Fill, Line, W, 26.f));
		S.SetHovered(Rounded(Fill * 1.04f, Line, W, 26.f));
		S.SetPressed(Rounded(Fill * 0.85f, Line, W, 26.f));
		S.SetDisabled(Rounded(Fill, Line, W, 26.f));
		S.NormalPadding = FMargin(8.f, 4.f);
		S.PressedPadding = FMargin(8.f, 6.f, 8.f, 2.f);
		return S;
	}
	bool IsUp(const FKey& K)    { return K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up; }
	bool IsDown(const FKey& K)  { return K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down; }
	bool IsLeft(const FKey& K)  { return K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left; }
	bool IsRight(const FKey& K) { return K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right; }
	bool IsConfirm(const FKey& K) { return K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom; }
	bool IsBackKey(const FKey& K) { return K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right || (!GIsEditor && K == EKeys::Escape); }
	bool IsPauseKey(const FKey& K) { return K == EKeys::Gamepad_Special_Right || K == EKeys::P; }
}

// ---------------------------------------------------------------------------------------------------------------
// UDoborokuPauseMenu

UDoborokuPauseMenu* UDoborokuPauseMenu::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UDoborokuPauseMenu>() : nullptr;
}

bool UDoborokuPauseMenu::IsMenuOpen(const UObject* WorldContextObject)
{
	const UDoborokuPauseMenu* M = Get(WorldContextObject);
	return M && M->IsOpen();
}

void UDoborokuPauseMenu::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Collection.InitializeDependency<UDoborokuCPUFastMode>();
	Collection.InitializeDependency<UDoborokuFrameGovernor>();
	Settings = Cast<UDoborokuSettingsSave>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
	if (!Settings) Settings = NewObject<UDoborokuSettingsSave>(this);
	if (UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>())
	{
		F->bEnabled = Settings->bCPUFast;
		F->CPUSpeedScale = FMath::Clamp(Settings->CPUFastScale, UDoborokuCPUFastMode::MinScale, UDoborokuCPUFastMode::MaxScale);
		F->bHumanEnabled = Settings->bHumanFast;
		F->HumanSpeedScale = FMath::Clamp(Settings->HumanFastScale, UDoborokuCPUFastMode::MinScale, UDoborokuCPUFastMode::MaxScale);
	}
	if (const UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr)
	{
		WindowModeValue = U->GetFullscreenMode() == EWindowMode::Windowed ? 0 : 1;
		VSyncValue = U->IsVSyncEnabled() ? 1 : 0;
		FrameCapValue = Settings->FrameCap;
		if (UDoborokuFrameGovernor* Gov = GetGameInstance()->GetSubsystem<UDoborokuFrameGovernor>()) Gov->SetUserCap(FrameCapValue);
		if (Settings->QualityTierVersion < 1)
		{
			if (Settings->QualityTier >= 0) Settings->QualityTier += 1;   // 4-tier save: shift past the new "very light"
			Settings->QualityTierVersion = 1;
			if (!GIsEditor) UGameplayStatics::SaveGameToSlot(Settings, SlotName, 0);   // migrate once, not every launch
		}
		// A tier saved by an earlier version is kept: it does not say whether the player or the old measurement chose it,
		// and the player's choice must never change by itself. (The dynamic resolution helps there too.)
		if (Settings->QualityTier >= 0 && Settings->QualityTier < NumQualityTiers)
		{
			QualityValue = Settings->QualityTier;
		}
		else
		{
			// first launch: start from a guess by GPU kind, then measure the real title screen and step down until it
			// runs smoothly (TickCalibration saves the result, so a player's later choice is never overridden)
			QualityValue = DetectQualityTier(U);
			bCalibrating = !GIsEditor;
			CalibStartTier = QualityValue;
		}
		// test switch: -DoborokuQuality=0..4 forces a tier for this run (not saved, no calibration)
		int32 Forced = -1;
		if (FParse::Value(FCommandLine::Get(), TEXT("DoborokuQuality="), Forced) && Forced >= 0 && Forced < NumQualityTiers)
		{
			QualityValue = Forced;
			bCalibrating = false;
		}
		UE_LOG(LogTemp, Log, TEXT("Doboroku graphics: GPU \"%s\" integrated=%d -> tier %d%s"), *GRHIAdapterName,
			GRHIDeviceIsIntegrated ? 1 : 0, QualityValue, GIsEditor ? TEXT(" (editor: not applied)") : TEXT(""));
		// the light tier's extra cvars are not in GameUserSettings.ini, so apply the tier on every launch
		ApplyQuality();
	}
	BGMClass = LoadObject<USoundClass>(nullptr, TEXT("/Game/Audio/SC_BGM.SC_BGM"));
	SEClass = LoadObject<USoundClass>(nullptr, TEXT("/Game/Audio/SC_SE.SC_SE"));
	UIClass = LoadObject<USoundClass>(nullptr, TEXT("/Game/Audio/SC_UI.SC_UI"));
	Mix = NewObject<USoundMix>(this, TEXT("DoborokuVolumeMix"));
	WorldHandle = FWorldDelegates::OnWorldInitializedActors.AddUObject(this, &UDoborokuPauseMenu::OnWorldActorsInitialized);
	if (FSlateApplication::IsInitialized())
	{
		Input = MakeShared<FDoborokuPauseInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Input, EInputPreProcessorType::PreGame);
	}
	if (UWorld* W = GameWorld()) ApplyAudio(W);
	TitleHintTicker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuPauseMenu::TickTitleHint), 0.5f);
}

void UDoborokuPauseMenu::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TitleHintTicker);
	FWorldDelegates::OnWorldInitializedActors.Remove(WorldHandle);
	if (Input.IsValid())
	{
		Input->Menu.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Input);
		Input.Reset();
	}
	// the transient primary volume lives on the audio device, which may outlive this game instance (PIE)
	if (UWorld* W = MixWorld.Get())
		if (FAudioDeviceHandle D = W->GetAudioDevice()) D->SetTransientPrimaryVolume(1.f);
	Super::Deinitialize();
}

UWorld* UDoborokuPauseMenu::GameWorld() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetWorld() : nullptr;
}

void UDoborokuPauseMenu::OnWorldActorsInitialized(const FActorsInitializedParams& Params)
{
	if (Params.World && Params.World->GetGameInstance() == GetGameInstance()) ApplyAudio(Params.World);
}

void UDoborokuPauseMenu::ApplyAudio(UWorld* World)
{
	if (!World || !World->IsGameWorld() || !Settings) return;
	if (FAudioDeviceHandle D = World->GetAudioDevice()) D->SetTransientPrimaryVolume(Settings->MasterVolume);
	if (!Mix) return;
	// SE_UI_Button / SE_Board_GameStart use SC_UI; the other board / quiz effects SC_SE; the BGMs SC_BGM
	if (BGMClass) UGameplayStatics::SetSoundMixClassOverride(World, Mix, BGMClass, Settings->BGMVolume, 1.f, 0.f, true);
	if (SEClass) UGameplayStatics::SetSoundMixClassOverride(World, Mix, SEClass, Settings->SEVolume, 1.f, 0.f, true);
	if (UIClass) UGameplayStatics::SetSoundMixClassOverride(World, Mix, UIClass, Settings->SEVolume, 1.f, 0.f, true);
	if (MixWorld.Get() != World)
	{
		// exactly one push per audio device (a level change may keep the same device)
		UGameplayStatics::ClearSoundMixModifiers(World);
		UGameplayStatics::PushSoundMixModifier(World, Mix);
		MixWorld = World;
	}
}

void UDoborokuPauseMenu::SliderRange(EPauseSetting S, float& OutMin, float& OutMax)
{
	if (S == EPauseSetting::CPUSpeed || S == EPauseSetting::HumanSpeed) { OutMin = UDoborokuCPUFastMode::MinScale; OutMax = UDoborokuCPUFastMode::MaxScale; }
	else { OutMin = 0.f; OutMax = 1.f; }
}

bool UDoborokuPauseMenu::IsHumanFastOn() const
{
	const UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>();
	return F && F->bHumanEnabled;
}

bool UDoborokuPauseMenu::IsCPUFastOn() const
{
	const UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>();
	return F && F->bEnabled;
}

float UDoborokuPauseMenu::GetSliderValue(EPauseSetting S) const
{
	if (!Settings) return 1.f;
	switch (S)
	{
	case EPauseSetting::Master: return Settings->MasterVolume;
	case EPauseSetting::BGM:    return Settings->BGMVolume;
	case EPauseSetting::SE:     return Settings->SEVolume;
	case EPauseSetting::CPUSpeed:
		if (const UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>()) return F->CPUSpeedScale;
		return UDoborokuCPUFastMode::MinScale;
	case EPauseSetting::HumanSpeed:
		if (const UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>()) return F->HumanSpeedScale;
		return UDoborokuCPUFastMode::MinScale;
	default: return 0.f;
	}
}

void UDoborokuPauseMenu::SetSliderValue(EPauseSetting S, float Value)
{
	if (!Settings || !IsSlider(S)) return;
	float Min, Max;
	SliderRange(S, Min, Max);
	Value = FMath::Clamp(Value, Min, Max);
	switch (S)
	{
	case EPauseSetting::Master: Settings->MasterVolume = Value; break;
	case EPauseSetting::BGM:    Settings->BGMVolume = Value; break;
	case EPauseSetting::SE:     Settings->SEVolume = Value; break;
	case EPauseSetting::CPUSpeed:
		if (UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>())
		{
			F->CPUSpeedScale = FMath::RoundToFloat(Value * 10.f) / 10.f;   // 0.1x steps, like the Tab panel slider
			SyncDebugPanel();
		}
		return;
	case EPauseSetting::HumanSpeed:
		if (UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>())
			F->HumanSpeedScale = FMath::RoundToFloat(Value * 10.f) / 10.f;
		return;
	default: return;
	}
	ApplyAudio(GameWorld());
}

void UDoborokuPauseMenu::StepSetting(EPauseSetting S, int32 Dir)
{
	Dir = Dir < 0 ? -1 : 1;
	if (IsSlider(S))
	{
		// snap to the step grid, so pad steps land on round numbers after a mouse drag
		const float Step = 0.1f;
		const float V = GetSliderValue(S);
		SetSliderValue(S, FMath::RoundToFloat((V + Dir * Step) / Step) * Step);
		return;
	}
	switch (S)
	{
	case EPauseSetting::CPUFast:
		if (UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>()) { F->bEnabled = !F->bEnabled; SyncDebugPanel(); }
		break;
	case EPauseSetting::HumanFast:
		if (UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>()) F->bHumanEnabled = !F->bHumanEnabled;
		break;
	case EPauseSetting::P1Device:
		if (Settings) Settings->bP1Keyboard = !Settings->bP1Keyboard;   // saved with the rest when the page closes
		break;
	case EPauseSetting::WindowMode:
		WindowModeValue = 1 - WindowModeValue;
		ApplyScreen();
		break;
	case EPauseSetting::Quality:
		QualityValue = (QualityValue + Dir + NumQualityTiers) % NumQualityTiers;
		if (Settings) Settings->QualityTier = QualityValue;   // saved with the rest when the page closes
		bCalibrating = false;   // the player's choice wins over the first-launch measurement
		SyncMeasuring();
		ApplyQuality();
		break;
	case EPauseSetting::FrameCap:
	{
		static const int32 Caps[] = { 30, 60, 0 };
		int32 I = 1;
		for (int32 K = 0; K < UE_ARRAY_COUNT(Caps); ++K) if (Caps[K] == FrameCapValue) I = K;
		FrameCapValue = Caps[(I + Dir + UE_ARRAY_COUNT(Caps)) % UE_ARRAY_COUNT(Caps)];
		if (Settings) Settings->FrameCap = FrameCapValue;   // saved with the rest when the page closes
		if (UDoborokuFrameGovernor* Gov = GetGameInstance()->GetSubsystem<UDoborokuFrameGovernor>()) Gov->SetUserCap(FrameCapValue);
		break;
	}
	case EPauseSetting::VSync:
		VSyncValue = 1 - VSyncValue;
		if (UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr; U && !GIsEditor)
		{
			U->SetVSyncEnabled(VSyncValue != 0);
			ApplyQuality();   // sets r.VSync, saves, and puts the light tiers' own values back on top
		}
		break;
	default: break;
	}
}

FString UDoborokuPauseMenu::GetSettingText(EPauseSetting S) const
{
	switch (S)
	{
	case EPauseSetting::Master:
	case EPauseSetting::BGM:
	case EPauseSetting::SE:         return FString::FromInt(FMath::RoundToInt(GetSliderValue(S) * 100.f));
	case EPauseSetting::CPUSpeed:
	case EPauseSetting::HumanSpeed: return FString::Printf(TEXT("%.1fばい"), GetSliderValue(S));
	case EPauseSetting::HumanFast:  return IsHumanFastOn() ? TEXT("オン") : TEXT("オフ");
	case EPauseSetting::CPUFast:    return IsCPUFastOn() ? TEXT("オン") : TEXT("オフ");
	case EPauseSetting::P1Device:   return IsP1OnKeyboard() ? TEXT("キーボード") : TEXT("コントローラー");
	case EPauseSetting::WindowMode: return WindowModeValue ? TEXT("フルスクリーン") : TEXT("ウィンドウ");
	case EPauseSetting::Quality:
	{
		static const TCHAR* Names[NumQualityTiers] = { TEXT("とてもかるい"), TEXT("かるい（ノートPC）"), TEXT("ひくい"), TEXT("ふつう"), TEXT("たかい") };
		return Names[FMath::Clamp(QualityValue, 0, NumQualityTiers - 1)];
	}
	case EPauseSetting::FrameCap:   return FrameCapValue > 0 ? FString::Printf(TEXT("1びょうに %d まい"), FrameCapValue) : TEXT("せいげんなし");
	case EPauseSetting::VSync:      return VSyncValue ? TEXT("オン") : TEXT("オフ");
	default:                        return FString();
	}
}

void UDoborokuPauseMenu::ApplyScreen()
{
	// In the editor these would resize the editor / change its viewport quality: keep the choice, apply it only in a
	// packaged game (where GameUserSettings.ini remembers it across launches).
	UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!U || GIsEditor) return;
	const FIntPoint Desk = U->GetDesktopResolution();
	if (WindowModeValue)
	{
		U->SetFullscreenMode(EWindowMode::WindowedFullscreen);   // borderless: no display mode switch
		U->SetScreenResolution(Desk);
	}
	else
	{
		U->SetFullscreenMode(EWindowMode::Windowed);
		U->SetScreenResolution(FIntPoint(Desk.X * 4 / 5, Desk.Y * 4 / 5));
	}
	U->ApplyResolutionSettings(false);
	U->SaveSettings();
}

int32 UDoborokuPauseMenu::DetectQualityTier(const UGameUserSettings*)
{
	// Only the starting guess: TickCalibration then measures the title screen. Intel Iris Xe / UHD and AMD APUs report
	// themselves as integrated -> "very light", and go up once if that leaves plenty to spare: starting at "light" made
	// the first minute after the first launch the slowest one on a laptop (user 2026-12-23). A discrete GPU starts at "medium": on the 2026-12-12 test PC an RTX 4060 Ti
	// ran the title at 28 fps on "high", 39 on "medium", 51 on "low", so "high" is only reached by measuring.
	// (The engine's RunHardwareBenchmark is NOT used: it caused a GPU crash on the Intel iGPU.)
	return GRHIDeviceIsIntegrated ? 0 : 3;
}

void UDoborokuPauseMenu::SyncMeasuring()
{
	UDoborokuFrameGovernor* Gov = GetGameInstance() ? GetGameInstance()->GetSubsystem<UDoborokuFrameGovernor>() : nullptr;
	if (!Gov) return;
	const UWorld* W = GameWorld();
	Gov->SetMeasuring(bCalibrating && W && IsOnTitleScreens() && !IsOpen() && !W->IsPaused());
}

void UDoborokuPauseMenu::TickCalibration()
{
	SyncMeasuring();
	if (!bCalibrating) return;
	const double Now = FPlatformTime::Seconds();
	// measure only the title screens, unpaused, menu closed; anything else restarts the current measurement
	UWorld* W = GameWorld();
	if (!W || !IsOnTitleScreens() || IsOpen() || W->IsPaused())
	{
		if (IsGameRunning())
		{
			if (bCalibTriedUp) { QualityValue -= 1; ApplyQuality(); }   // the higher tier was not measured yet: play on the one that was
			FinishCalibration(TEXT("game started"));
		}
		CalibPhaseStart = 0.0;
		return;
	}
	if (CalibPhaseStart == 0.0)
	{
		CalibPhaseStart = Now;
		CalibFrames = GFrameCounter;
		bCalibMeasuring = false;
		return;
	}
	const double Elapsed = Now - CalibPhaseStart;
	if (!bCalibMeasuring)
	{
		if (Elapsed < CalibWarmup) return;   // let shaders / streaming settle after a tier change
		bCalibMeasuring = true;
		CalibPhaseStart = Now;
		CalibFrames = GFrameCounter;
		return;
	}
	if (Elapsed < CalibMeasure) return;
	const float Fps = static_cast<float>((GFrameCounter - CalibFrames) / Elapsed);
	bCalibMeasuredOnce = true;
	UE_LOG(LogTemp, Log, TEXT("Doboroku graphics calibration: tier %d -> %.1f fps"), QualityValue, Fps);
	CalibPhaseStart = 0.0;
	if (Fps < CalibTargetFps && QualityValue > 0)
	{
		// the higher tier was only a try: below the target it always goes back to the one that was fine
		if (bCalibTriedUp) { QualityValue -= 1; ApplyQuality(); FinishCalibration(TEXT("back down")); return; }
		QualityValue -= 1;
		bCalibWentDown = true;
		ApplyQuality();
		return;
	}
	// smooth with plenty to spare on the first step, never stepped down: try one tier higher once
	if (!bCalibWentDown && !bCalibTriedUp && Fps >= CalibUpFps && QualityValue < NumQualityTiers - 1)
	{
		bCalibTriedUp = true;
		QualityValue += 1;
		ApplyQuality();
		return;
	}
	FinishCalibration(TEXT("done"));
}

void UDoborokuPauseMenu::FinishCalibration(const TCHAR* Why)
{
	bCalibrating = false;
	SyncMeasuring();
	UE_LOG(LogTemp, Log, TEXT("Doboroku graphics calibration %s: tier %d (started at %d)"), Why, QualityValue, CalibStartTier);
	// started before anything was measured: keep the guess for this game only and measure at the next launch
	if (Settings && !GIsEditor && bCalibMeasuredOnce)
	{
		Settings->QualityTier = QualityValue;
		UGameplayStatics::SaveGameToSlot(Settings, SlotName, 0);
	}
}

void UDoborokuPauseMenu::ApplyQuality()
{
	UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!U || GIsEditor) return;   // the editor keeps its own viewport quality (use doboroku.Quality to test)
	ApplyQualityTier(QualityValue, U);
	U->SaveSettings();
}

void UDoborokuPauseMenu::ApplyQualityTier(int32 Tier, UGameUserSettings* U)
{
	Tier = FMath::Clamp(Tier, 0, NumQualityTiers - 1);
	// tier 2..4 = engine Medium / High / Epic. Tier 1 ("light", for Intel Iris Xe class laptops) = engine Low for the
	// expensive GPU groups (Lumen GI + reflections off, cheap post process / anti-aliasing) and Medium for the rest,
	// Virtual Shadow Maps off (plain cascaded shadows), TAA, 67% render resolution (720p inside a 1080p window).
	// Tier 0 ("very light") = the same at 50% resolution, a fallback for laptops slower than the test PC (added after
	// the 2026-12-12 Intel test landed at 46-49 fps: the 40-50 band's agreed action).
	const bool bLight = Tier <= 1;
	Scalability::FQualityLevels Q;
	if (!bLight)
	{
		Q.SetFromSingleQualityLevel(Tier - 1);
	}
	else
	{
		Q.SetFromSingleQualityLevel(1);
		Q.GlobalIlluminationQuality = 0;
		Q.ReflectionQuality = 0;
		Q.PostProcessQuality = 0;
		Q.AntiAliasingQuality = 0;
		Q.ResolutionQuality = Tier == 0 ? 50.f : 67.f;
	}
	// Virtual Shadow Maps are a project setting (on, ECVF_SetByProjectSetting); SetByGameSetting ranks BELOW that and
	// would be ignored, so use the game-override priority (both ways, so switching back up turns them on again)
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable")))
	{
		V->Set(bLight ? 0 : 1, ECVF_SetByGameOverride);
	}
	// Anti-aliasing: TSR (4, the project default) costs ~20% on an Intel iGPU; TAA (2) measured +22% fps there and
	// looks almost the same at 67% resolution. Game-override priority both ways, like the shadows above.
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.AntiAliasingMethod")))
	{
		V->Set(bLight ? 2 : 4, ECVF_SetByGameOverride);
	}
	if (U)
	{
		U->ScalabilityQuality = Q;
		U->ApplyNonResolutionSettings();
	}
	// ApplyNonResolutionSettings skips the scalability levels while GEngine is not initialized yet - which is the case
	// when this runs from the subsystem's Initialize at startup (first packaged run on an Intel GPU stayed on Lumen).
	// Apply them directly as well.
	Scalability::SetQualityLevels(Q);
	if (bLight)
	{
		// Fix-ups for this map without Lumen / VSM (checked against "high" in the editor, 2026-12-12). Set at the
		// scalability priority AFTER the levels were applied, so picking another tier simply overwrites them again.
		//  - plain shadows end at 200 m (x0.7); the board camera is higher than that -> no shadows at all
		//  - the sky light (intensity 20) was tuned with Lumen occluding it; unoccluded it washes everything blue-white
		// Measured on the Intel GPU (title screen, 1080p window, 2026-12-12): shadow distance x5 / 2 cascades cost ~9%;
		// x2.5 / 1 cascade looks the same from the board camera.
		static const TPair<const TCHAR*, float> Fix[] = {
			{ TEXT("r.Shadow.DistanceScale"), 2.5f },
			{ TEXT("r.Shadow.CSM.MaxCascades"), 1.f },
			{ TEXT("r.Shadow.MaxCSMResolution"), 2048.f },
			{ TEXT("r.SkylightIntensityMultiplier"), 0.45f },
		};
		for (const auto& F : Fix)
		{
			if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(F.Key)) V->Set(F.Value, ECVF_SetByScalability);
		}
	}
	// Cvars that no scalability group resets: put on for the light tiers, taken off again (Unset) for the others.
	// Effect of each one: Saved/ChatRoles/log_perf.md (2026-12-23, Intel Graphics).
	static const TPair<const TCHAR*, float> LightOnly[] = {
		//  - no shadow maps for lamps (the sun keeps its shadow): the sewer has 14+ lamps on screen, -6 ms in 4 player split
		{ TEXT("r.Shadow.MinResolution"), 4096.f },
		{ TEXT("r.Shadow.FadeResolution"), 4096.f },
		//  - clouds marched in fewer steps (half the cost, same picture)
		{ TEXT("r.VolumetricCloud.ViewRaySampleMaxCount"), 32.f },
		//  - not in use on an Intel iGPU at all; this is for a light tier chosen by hand on an RTX card
		{ TEXT("r.RayTracing.Enable"), 0.f },
	};
	for (const auto& F : LightOnly)
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(F.Key))
		{
			if (bLight) V->Set(F.Value, ECVF_SetByGameOverride);
			else V->Unset(ECVF_SetByGameOverride);
		}
	}
	// No motion blur on any tier: the board camera swings around a lot and it made the whole picture smear.
	// (r.DefaultFeature.MotionBlur=False in DefaultEngine.ini does the same for the editor and PIE.)
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MotionBlurQuality"))) V->Set(0, ECVF_SetByGameOverride);

	if (UDoborokuFrameGovernor* Gov = UDoborokuFrameGovernor::GetActive())
	{
		// how far the render resolution may drop while playing: never below half (the limit of TAA upsampling), and the
		// top is the tier's own value. "very light" is at the bottom already.
		static const float MinPercent[NumQualityTiers] = { 50.f, 50.f, 50.f, 60.f, 67.f };
		static const float Trees[NumQualityTiers] = { 0.35f, 0.5f, 1.f, 1.f, 1.f };
		const IConsoleVariable* SP = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
		const float Own = bLight ? Q.ResolutionQuality : (SP && SP->GetFloat() > 0.f ? SP->GetFloat() : 100.f);
		Gov->SetTier(Tier);
		Gov->SetTierRange(FMath::Min(MinPercent[Tier], Own), Own);
		Gov->SetFoliage(Trees[Tier], !bLight, bLight);
		Gov->SetMergeLamps(bLight);
	}
}

static FAutoConsoleCommand GDoborokuP1KeyboardCmd(
	TEXT("doboroku.P1Keyboard"), TEXT("doboroku.P1Keyboard <0/1>: 1P on the keyboard, controllers from 2P on (test only, not saved)"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A) { UDoborokuPauseMenu::bP1KeyboardForced = A.Num() > 0 && FCString::Atoi(*A[0]) != 0; }));

static FAutoConsoleCommand GDoborokuQualityCmd(
	TEXT("doboroku.Quality"),
	TEXT("doboroku.Quality <0-4>: graphics tier 0 very light (50%) / 1 light (integrated GPU) / 2 low / 3 medium / 4 high. Applies at once, also in the editor (test only, not saved)."),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		const int32 Tier = Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 0;
		UDoborokuPauseMenu::ApplyQualityTier(Tier, nullptr);
		UE_LOG(LogTemp, Log, TEXT("doboroku.Quality %d applied (GPU \"%s\", integrated=%d)"), Tier, *GRHIAdapterName, GRHIDeviceIsIntegrated ? 1 : 0);
	}));

void UDoborokuPauseMenu::SyncDebugPanel()
{
	// the Tab debug panel reads the CPU fast mode only when it is built: show the new values there too
	const UWorld* W = GameWorld();
	for (TObjectIterator<UDoborokuCPUFastCheckBox> It; It; ++It) if (It->GetWorld() == W) It->SyncFromMode();
	for (TObjectIterator<UDoborokuCPUFastSlider> It; It; ++It) if (It->GetWorld() == W) It->SyncFromMode();
}

void UDoborokuPauseMenu::SaveSettings()
{
	if (!Settings) return;
	// the Tab panel may have changed the CPU fast mode since
	if (const UDoborokuCPUFastMode* F = GetGameInstance()->GetSubsystem<UDoborokuCPUFastMode>())
	{
		Settings->bCPUFast = F->bEnabled;
		Settings->CPUFastScale = F->CPUSpeedScale;
		Settings->bHumanFast = F->bHumanEnabled;
		Settings->HumanFastScale = F->HumanSpeedScale;
	}
	UGameplayStatics::SaveGameToSlot(Settings, SlotName, 0);
}

void UDoborokuPauseMenu::PlayClick()
{
	UWorld* W = GameWorld();
	if (USoundBase* S = W ? LoadObject<USoundBase>(nullptr, PauseClickSE) : nullptr)
		UGameplayStatics::PlaySound2D(W, S, 1.f, 1.f, 0.f, nullptr, nullptr, /*bIsUISound*/ true);   // audible while paused
}

bool UDoborokuPauseMenu::IsOpen() const
{
	return Widget && Widget->IsInViewport();
}

bool UDoborokuPauseMenu::CanOpen() const
{
	UWorld* W = GameWorld();
	if (!W || !W->IsGameWorld() || W->bIsTearingDown) return false;
	if (UGameplayStatics::GetCurrentLevelName(W, true) != TEXT("Doboroku_Main")) return false;   // board only, not minigames / result
	if (!W->GetFirstPlayerController()) return false;
	// the title / mode / player setup screens run on the same map before the game is set up: there the menu opens
	// straight on the settings page (2026-12-12: a slow laptop must be able to lower the graphics before playing)
	if (!IsGameRunning() && !IsOnTitleScreens()) return false;
	return IsOpen() || !W->IsPaused();
}

bool UDoborokuPauseMenu::IsGameRunning() const
{
	const UWorld* W = GameWorld();
	const AGameStateBase* GS = W ? W->GetGameState() : nullptr;
	return GS && (PauseArrayNum(GS, TEXT("ActiveTurnOrder")) > 0 || PauseArrayNum(GS, TEXT("TurnOrderPlayers")) > 0);
}

bool UDoborokuPauseMenu::IsOnTitleScreens() const
{
	UWorld* W = GameWorld();
	if (!W || IsGameRunning() || UGameplayStatics::GetCurrentLevelName(W, true) != TEXT("Doboroku_Main")) return false;
	const AGameModeBase* GM = W->GetAuthGameMode();
	if (!GM) return false;
	for (const TCHAR* Ref : { TEXT("TitleScreenWidgetRef"), TEXT("PlayerSetupWidgetRef") })
	{
		if (const FObjectPropertyBase* P = FindFProperty<FObjectPropertyBase>(GM->GetClass(), Ref))
			if (const UUserWidget* U = Cast<UUserWidget>(P->GetObjectPropertyValue_InContainer(GM)))
				if (U->IsInViewport()) return true;
	}
	return false;
}

bool UDoborokuPauseMenu::TickTitleHint(float)
{
	TickCalibration();
	// the board HUD creates the in-game hint; on the title screens nobody does, so keep one there
	UWorld* W = GameWorld();
	if (W && IsOnTitleScreens() && (!TitleHint.IsValid() || TitleHint->GetWorld() != W || !TitleHint->IsInViewport()))
	{
		if (APlayerController* PC = W->GetFirstPlayerController())
		{
			UDoborokuPauseHintWidget* H = CreateWidget<UDoborokuPauseHintWidget>(PC, UDoborokuPauseHintWidget::StaticClass());
			if (H)
			{
				H->HintText = TEXT("＋ボタン（Pキー）：せってい（そうさ・がしつ）");
				H->bTitleOnly = true;
				H->AddToViewport(900);
				TitleHint = H;
			}
		}
	}
	return true;
}

bool UDoborokuPauseMenu::OpenMenu()
{
	if (IsOpen()) return true;
	if (!CanOpen()) return false;
	UWorld* W = GameWorld();
	APlayerController* PC = W->GetFirstPlayerController();
	if (!Widget || Widget->GetWorld() != W)
	{
		Widget = CreateWidget<UDoborokuPauseMenuWidget>(PC, UDoborokuPauseMenuWidget::StaticClass());
		if (!Widget) return false;
		Widget->Menu = this;
	}
	Widget->bSettingsOnly = !IsGameRunning();   // title screens: settings page only, no "back to title"
	Widget->ShowPage(Widget->bSettingsOnly ? EPausePage::Settings : EPausePage::Main);
	Widget->AddToViewport(1000);   // above every board screen (cut-ins use 50)
	bWePaused = UGameplayStatics::SetGamePaused(W, true);
	PlayClick();
	UE_LOG(LogTemp, Log, TEXT("PauseMenu: open (paused=%d)"), W->IsPaused() ? 1 : 0);
	return true;
}

void UDoborokuPauseMenu::CloseMenu()
{
	if (Widget) Widget->RemoveFromParent();
	if (bWePaused)
	{
		if (UWorld* W = GameWorld()) UGameplayStatics::SetGamePaused(W, false);
		bWePaused = false;
	}
	SaveSettings();
	if (FSlateApplication::IsInitialized()) FSlateApplication::Get().SetAllUserFocusToGameViewport();
}

void UDoborokuPauseMenu::ReturnToTitle()
{
	UWorld* W = GameWorld();
	CloseMenu();
	if (!W) return;
	// the board map shows the title screen when it is opened without a saved game (minigame trips set it)
	if (UGameInstance* GI = GetGameInstance())
		if (FBoolProperty* P = FindFProperty<FBoolProperty>(GI->GetClass(), TEXT("bHasSavedGame")))
			P->SetPropertyValue_InContainer(GI, false);
	UGameplayStatics::OpenLevel(W, FName(TEXT("Doboroku_Main")));
}

bool UDoborokuPauseMenu::HandleKeyDown(const FKeyEvent& E)
{
	const FKey K = E.GetKey();
	if (IsOpen())
	{
		if (GIsEditor && K == EKeys::Escape) return false;   // Escape stops PIE
		Widget->HandleKey(K, E.IsRepeat());
		return true;
	}
	if (E.IsRepeat()) return false;
	const bool bOpenKey = K == EKeys::Gamepad_Special_Right
		|| ((K == EKeys::P || (!GIsEditor && K == EKeys::Escape)) && GameHasKeyboardFocus(E.GetUserIndex()));
	return bOpenKey && OpenMenu();
}

// ---------------------------------------------------------------------------------------------------------------
// UDoborokuPauseMenuWidget

TSharedRef<SWidget> UDoborokuPauseMenuWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget) BuildTree();
	return Super::RebuildWidget();
}

void UDoborokuPauseMenuWidget::BuildTree()
{
	auto Text = [this](const TCHAR* S, int32 Size, const FLinearColor& Color = InkColor)
	{
		UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetText(FText::FromString(S));
		T->SetFont(PauseFont(Size));
		T->SetColorAndOpacity(FSlateColor(Color));
		T->SetJustification(ETextJustify::Center);
		return T;
	};
	auto Sized = [this](UWidget* Child, float W, float H)
	{
		USizeBox* B = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		if (W > 0.f) B->SetWidthOverride(W);
		if (H > 0.f) B->SetHeightOverride(H);
		B->AddChild(Child);
		return B;
	};
	auto MakeButton = [&](const TCHAR* Label, int32 Size) -> UButton*
	{
		UButton* B = WidgetTree->ConstructWidget<UButton>(UDoborokuNoFocusButton::StaticClass());
		B->SetStyle(PauseButtonStyle(false));
		B->SetClickMethod(EButtonClickMethod::MouseDown);
		B->SetContent(Text(Label, Size));
		B->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		return B;
	};
	auto AddV = [](UVerticalBox* Box, UWidget* W, const FMargin& Pad, EHorizontalAlignment H = HAlign_Fill)
	{
		UVerticalBoxSlot* S = Box->AddChildToVerticalBox(W);
		S->SetPadding(Pad);
		S->SetHorizontalAlignment(H);
		return S;
	};

	UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("PauseRoot"));
	WidgetTree->RootWidget = Root;

	// darkened background over the whole screen; it also takes the mouse clicks meant for the board underneath
	UBorder* Dim = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Dim"));
	FSlateBrush DimBrush = Rounded(FLinearColor(0.f, 0.f, 0.f, 0.55f), FLinearColor::Transparent, 0.f, 0.f);
	Dim->SetBrush(DimBrush);
	Dim->SetVisibility(ESlateVisibility::Visible);
	if (UOverlaySlot* S = Root->AddChildToOverlay(Dim)) { S->SetHorizontalAlignment(HAlign_Fill); S->SetVerticalAlignment(VAlign_Fill); }

	UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Panel"));
	Panel->SetBrush(Rounded(FLinearColor(0.98f, 0.96f, 0.90f), FLinearColor(0.30f, 0.20f, 0.08f), 5.f, 30.f));
	Panel->SetPadding(FMargin(48.f, 30.f, 48.f, 26.f));
	if (UOverlaySlot* S = Root->AddChildToOverlay(Sized(Panel, 780.f, 0.f))) { S->SetHorizontalAlignment(HAlign_Center); S->SetVerticalAlignment(VAlign_Center); }

	UVerticalBox* Col = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Panel->SetContent(Col);
	TitleText = Text(TEXT("ポーズ"), 40);
	AddV(Col, TitleText, FMargin(0.f, 0.f, 0.f, 18.f), HAlign_Center);

	Pages = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass(), TEXT("Pages"));
	AddV(Col, Pages, FMargin(0.f));

	// --- main page: settings / back to title
	UVerticalBox* Main = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("MainPage"));
	Pages->AddChild(Main);
	MainButtons.Add(MakeButton(TEXT("せってい"), 32));
	MainButtons.Add(MakeButton(TEXT("タイトルへ もどる"), 32));
	MainButtons[0]->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnSettingsClicked);
	MainButtons[1]->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnTitleClicked);
	for (UButton* B : MainButtons) AddV(Main, Sized(B, 460.f, 88.f), FMargin(0.f, 10.f), HAlign_Center);

	// --- settings page: sound / game / screen rows + back
	UVerticalBox* Set = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("SettingsPage"));
	Pages->AddChild(Set);
	struct FRowDef { const TCHAR* Section; const TCHAR* Label; };
	const FRowDef Defs[] = {
		{ TEXT("おと"),   TEXT("ぜんたい") },
		{ nullptr,        TEXT("BGM") },
		{ nullptr,        TEXT("こうかおん") },
		{ TEXT("ゲーム"), TEXT("CPU ばいそく") },
		{ nullptr,        TEXT("CPU のはやさ") },
		{ nullptr,        TEXT("ひと ばいそく") },
		{ nullptr,        TEXT("ひと のはやさ") },
		{ nullptr,        TEXT("1P の そうさ") },
		{ TEXT("がめん"), TEXT("がめん") },
		{ nullptr,        TEXT("がしつ") },
		{ nullptr,        TEXT("なめらかさ") },
		{ nullptr,        TEXT("ずれを ふせぐ") },
	};
	static_assert(UE_ARRAY_COUNT(Defs) == static_cast<int32>(EPauseSetting::Count), "one row per setting");
	FSliderStyle SliderStyle;
	SliderStyle.SetNormalBarImage(Rounded(FLinearColor(0.55f, 0.55f, 0.55f), FLinearColor::Transparent, 0.f, 6.f));
	SliderStyle.SetHoveredBarImage(SliderStyle.NormalBarImage);
	SliderStyle.SetDisabledBarImage(SliderStyle.NormalBarImage);
	FSlateBrush Thumb = Rounded(FLinearColor(1.f, 0.55f, 0.05f), FLinearColor(0.45f, 0.2f, 0.f), 3.f, 15.f);
	Thumb.ImageSize = FVector2D(30.f, 30.f);
	SliderStyle.SetNormalThumbImage(Thumb);
	SliderStyle.SetHoveredThumbImage(Thumb);
	SliderStyle.SetDisabledThumbImage(Thumb);
	SliderStyle.SetBarThickness(12.f);
	for (int32 i = 0; i < UE_ARRAY_COUNT(Defs); ++i)
	{
		const EPauseSetting S = static_cast<EPauseSetting>(i);
		if (Defs[i].Section)
			AddV(Set, Text(Defs[i].Section, 20, FLinearColor(0.45f, 0.35f, 0.22f)), FMargin(8.f, i ? 8.f : 0.f, 0.f, 2.f), HAlign_Left);
		UBorder* Row = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		Row->SetPadding(FMargin(20.f, 4.f));
		UHorizontalBox* H = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		Row->SetContent(H);
		UTextBlock* L = Text(Defs[i].Label, 24);
		L->SetJustification(ETextJustify::Left);
		if (UHorizontalBoxSlot* HS = H->AddChildToHorizontalBox(Sized(L, 240.f, 0.f))) HS->SetVerticalAlignment(VAlign_Center);
		USlider* Sl = nullptr;
		UTextBlock* V = nullptr;
		if (UDoborokuPauseMenu::IsSlider(S))
		{
			float Min, Max;
			UDoborokuPauseMenu::SliderRange(S, Min, Max);
			Sl = WidgetTree->ConstructWidget<USlider>(USlider::StaticClass());
			Sl->SetMinValue(Min);
			Sl->SetMaxValue(Max);
			Sl->SetStepSize(0.01f);
			Sl->SetWidgetStyle(SliderStyle);
			Sl->SetSliderBarColor(FLinearColor::White);
			Sl->SetSliderHandleColor(FLinearColor::White);
			Sl->OnValueChanged.AddDynamic(this, &UDoborokuPauseMenuWidget::OnAnySliderChanged);
			Sl->OnMouseCaptureEnd.AddDynamic(this, &UDoborokuPauseMenuWidget::OnSliderReleased);
			if (UHorizontalBoxSlot* HS = H->AddChildToHorizontalBox(Sl)) { HS->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); HS->SetVerticalAlignment(VAlign_Center); }
			V = Text(TEXT("100"), 24);
			V->SetJustification(ETextJustify::Right);
			if (UHorizontalBoxSlot* HS = H->AddChildToHorizontalBox(Sized(V, 124.f, 0.f))) { HS->SetVerticalAlignment(VAlign_Center); HS->SetPadding(FMargin(14.f, 0.f, 0.f, 0.f)); }
		}
		else
		{
			// < value >  (the arrows are for the mouse; the pad uses left / right on the row)
			for (int32 Dir = -1; Dir <= 1; Dir += 2)
			{
				if (Dir > 0)
				{
					V = Text(TEXT("-"), 24);
					if (UHorizontalBoxSlot* HS = H->AddChildToHorizontalBox(V)) { HS->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); HS->SetVerticalAlignment(VAlign_Center); }
				}
				UButton* A = MakeButton(Dir < 0 ? TEXT("◀") : TEXT("▶"), 18);
				A->SetStyle(PauseButtonStyle(false));
				A->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnArrowClicked);
				if (UHorizontalBoxSlot* HS = H->AddChildToHorizontalBox(Sized(A, 52.f, 42.f))) HS->SetVerticalAlignment(VAlign_Center);
				Arrows.Add(A);
				ArrowRow.Add(i);
				ArrowDir.Add(Dir);
			}
		}
		RowBorders.Add(Row);
		RowSliders.Add(Sl);
		RowValues.Add(V);
		AddV(Set, Sized(Row, 0.f, 50.f), FMargin(0.f, 2.f));   // 12 rows must fit 1080p
	}
	SettingsBack = MakeButton(TEXT("もどる"), 28);
	SettingsBack->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnSettingsBackClicked);
	AddV(Set, Sized(SettingsBack, 280.f, 70.f), FMargin(0.f, 14.f, 0.f, 2.f), HAlign_Center);

	// --- confirm page: going back to the title ends the game
	UVerticalBox* Conf = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("ConfirmPage"));
	Pages->AddChild(Conf);
	UTextBlock* Msg = Text(TEXT("タイトルに もどると、\nいまの ゲームは おわりになります。\nもどりますか？"), 26);
	AddV(Conf, Msg, FMargin(0.f, 4.f, 0.f, 20.f), HAlign_Center);
	UHorizontalBox* YesNo = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AddV(Conf, YesNo, FMargin(0.f, 0.f, 0.f, 6.f), HAlign_Center);
	ConfirmButtons.Add(MakeButton(TEXT("はい"), 30));
	ConfirmButtons.Add(MakeButton(TEXT("いいえ"), 30));
	ConfirmButtons[0]->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnYesClicked);
	ConfirmButtons[1]->OnClicked.AddDynamic(this, &UDoborokuPauseMenuWidget::OnNoClicked);
	for (UButton* B : ConfirmButtons)
		if (UHorizontalBoxSlot* S = YesNo->AddChildToHorizontalBox(Sized(B, 220.f, 80.f))) S->SetPadding(FMargin(14.f, 0.f));

	FooterText = Text(TEXT("＋（Ｐキー）：ゲームに もどる\nＡ（スペース・エンター）：けってい　　Ｂ（バックスペース）：もどる"), 15, FLinearColor(0.38f, 0.33f, 0.27f));
	AddV(Col, FooterText, FMargin(0.f, 20.f, 0.f, 0.f), HAlign_Center);
}

void UDoborokuPauseMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetVisibility(ESlateVisibility::Visible);
	// the first OpenMenu picks the page before the tree exists: show it now (title screens open on settings)
	ShowPage(Page);
}

void UDoborokuPauseMenuWidget::ShowPage(EPausePage NewPage)
{
	Page = NewPage;
	// the confirm page starts on "no", so a double press of A never ends the game by accident
	Sel = NewPage == EPausePage::Confirm ? 1 : 0;
	bHaveCursor = false;   // a mouse moved while the menu was closed must not pick an item on the first frame
	if (FooterText)
		FooterText->SetText(FText::FromString(bSettingsOnly ? TEXT("＋（Ｐキー）：とじる　　Ａ（スペース・エンター）：けってい")
			: TEXT("＋（Ｐキー）：ゲームに もどる\nＡ（スペース・エンター）：けってい　　Ｂ（バックスペース）：もどる")));
	if (Pages) Pages->SetActiveWidgetIndex(static_cast<int32>(NewPage));
	if (TitleText)
		TitleText->SetText(FText::FromString(NewPage == EPausePage::Main ? TEXT("ポーズ")
			: NewPage == EPausePage::Settings ? TEXT("せってい") : TEXT("タイトルへ もどる？")));
	RefreshValues();
	ShownSel = -1;
	RefreshHighlight();
}

int32 UDoborokuPauseMenuWidget::ItemCount() const
{
	switch (Page)
	{
	case EPausePage::Main:     return MainButtons.Num();
	case EPausePage::Settings: return RowBorders.Num() + 1;   // + back
	default:                   return ConfirmButtons.Num();
	}
}

void UDoborokuPauseMenuWidget::MoveSel(int32 Delta)
{
	const int32 N = ItemCount();
	if (N <= 0) return;
	Sel = (Sel + Delta + N) % N;
	RefreshHighlight();
}

void UDoborokuPauseMenuWidget::HandleKey(const FKey& K, bool bRepeat)
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (!M) return;
	if (!bRepeat && (IsPauseKey(K) || (!GIsEditor && K == EKeys::Escape && (Page == EPausePage::Main || bSettingsOnly))))
	{
		M->PlayClick();
		M->CloseMenu();
		return;
	}
	const bool bSideways = Page == EPausePage::Confirm;   // yes / no sit side by side
	if (bSideways ? IsLeft(K) : IsUp(K)) { MoveSel(-1); return; }
	if (bSideways ? IsRight(K) : IsDown(K)) { MoveSel(1); return; }
	if (Page == EPausePage::Settings && Sel < RowBorders.Num() && (IsLeft(K) || IsRight(K)))
	{
		// a held stick repeats a slider, but a choice only changes once per press
		if (!bRepeat || UDoborokuPauseMenu::IsSlider(static_cast<EPauseSetting>(Sel))) StepRow(Sel, IsLeft(K) ? -1 : 1);
		return;
	}
	if (bRepeat) return;
	if (IsConfirm(K)) Activate();
	else if (IsBackKey(K)) Back();
}

void UDoborokuPauseMenuWidget::Activate()
{
	switch (Page)
	{
	case EPausePage::Main:     if (Sel == 0) OnSettingsClicked(); else OnTitleClicked(); break;
	case EPausePage::Settings:
		if (Sel == RowBorders.Num()) OnSettingsBackClicked();
		else if (!UDoborokuPauseMenu::IsSlider(static_cast<EPauseSetting>(Sel))) StepRow(Sel, 1);   // A switches a choice
		break;
	default:                   if (Sel == 0) OnYesClicked(); else OnNoClicked(); break;
	}
}

void UDoborokuPauseMenuWidget::Back()
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (!M) return;
	M->PlayClick();
	if (Page == EPausePage::Main || (bSettingsOnly && Page == EPausePage::Settings)) M->CloseMenu();
	else
	{
		if (Page == EPausePage::Settings) M->SaveSettings();
		const int32 Return = Page == EPausePage::Settings ? 0 : 1;
		ShowPage(EPausePage::Main);
		Sel = Return;   // back on the button that opened the page
		RefreshHighlight();
	}
}

void UDoborokuPauseMenuWidget::OnSettingsClicked()
{
	if (UDoborokuPauseMenu* M = Menu.Get()) M->PlayClick();
	ShowPage(EPausePage::Settings);
}

void UDoborokuPauseMenuWidget::OnTitleClicked()
{
	if (UDoborokuPauseMenu* M = Menu.Get()) M->PlayClick();
	ShowPage(EPausePage::Confirm);
}

void UDoborokuPauseMenuWidget::OnSettingsBackClicked()
{
	if (Page != EPausePage::Settings) return;
	Back();
}

void UDoborokuPauseMenuWidget::OnYesClicked()
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (!M || Page != EPausePage::Confirm) return;
	M->PlayClick();
	M->ReturnToTitle();
}

void UDoborokuPauseMenuWidget::OnNoClicked()
{
	if (Page != EPausePage::Confirm) return;
	Back();
}

void UDoborokuPauseMenuWidget::StepRow(int32 Row, int32 Dir)
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (!M || !RowBorders.IsValidIndex(Row)) return;
	const EPauseSetting S = static_cast<EPauseSetting>(Row);
	M->StepSetting(S, Dir);
	Sel = Row;
	RefreshValues();
	RefreshHighlight();
	if (S != EPauseSetting::BGM) M->PlayClick();   // also lets the player hear the new level (the BGM plays itself)
}

void UDoborokuPauseMenuWidget::OnAnySliderChanged(float)
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (bRefreshingSliders || !M) return;
	// one handler for every slider: push whichever one differs from the setting
	for (int32 i = 0; i < RowSliders.Num(); ++i)
	{
		USlider* Sl = RowSliders[i];
		const EPauseSetting S = static_cast<EPauseSetting>(i);
		if (!Sl || FMath::IsNearlyEqual(Sl->GetValue(), M->GetSliderValue(S), 0.004f)) continue;
		M->SetSliderValue(S, Sl->GetValue());
		LastDragged = i;
		Sel = i;
	}
	RefreshValues();
}

void UDoborokuPauseMenuWidget::OnSliderReleased()
{
	UDoborokuPauseMenu* M = Menu.Get();
	if (M && LastDragged != static_cast<int32>(EPauseSetting::BGM)) M->PlayClick();
	RefreshValues();   // CPU speed snaps to 0.1 steps: move the thumb there
}

void UDoborokuPauseMenuWidget::OnArrowClicked()
{
	// all arrows share this handler; the clicked one is under the mouse (click method = mouse down)
	for (int32 i = 0; i < Arrows.Num(); ++i)
		if (Arrows[i] && Arrows[i]->IsHovered()) { StepRow(ArrowRow[i], ArrowDir[i]); return; }
}

void UDoborokuPauseMenuWidget::RefreshValues()
{
	const UDoborokuPauseMenu* M = Menu.Get();
	if (!M) return;
	bRefreshingSliders = true;
	for (int32 i = 0; i < RowBorders.Num(); ++i)
	{
		const EPauseSetting S = static_cast<EPauseSetting>(i);
		if (USlider* Sl = RowSliders.IsValidIndex(i) ? RowSliders[i].Get() : nullptr)
		{
			const float V = M->GetSliderValue(S);
			// never move the thumb under a dragging mouse (the CPU speed snaps to 0.1 steps while dragging)
			if (!Sl->HasMouseCapture() && !FMath::IsNearlyEqual(Sl->GetValue(), V, 0.004f)) Sl->SetValue(V);
		}
		if (UTextBlock* T = RowValues.IsValidIndex(i) ? RowValues[i].Get() : nullptr) T->SetText(FText::FromString(M->GetSettingText(S)));
	}
	// the speed only matters while the fast mode is on
	const int32 Speed = static_cast<int32>(EPauseSetting::CPUSpeed);
	if (RowBorders.IsValidIndex(Speed) && RowBorders[Speed]) RowBorders[Speed]->SetRenderOpacity(M->IsCPUFastOn() ? 1.f : 0.45f);
	const int32 HSpeed = static_cast<int32>(EPauseSetting::HumanSpeed);
	if (RowBorders.IsValidIndex(HSpeed) && RowBorders[HSpeed]) RowBorders[HSpeed]->SetRenderOpacity(M->IsHumanFastOn() ? 1.f : 0.45f);
	bRefreshingSliders = false;
}

void UDoborokuPauseMenuWidget::RefreshHighlight()
{
	if (Sel == ShownSel && Page == ShownPage) return;
	ShownSel = Sel;
	ShownPage = Page;
	auto StyleButtons = [this](const TArray<TObjectPtr<UButton>>& Buttons, bool bActivePage)
	{
		for (int32 i = 0; i < Buttons.Num(); ++i)
			if (UButton* B = Buttons[i]) B->SetStyle(PauseButtonStyle(bActivePage && Sel == i));
	};
	StyleButtons(MainButtons, Page == EPausePage::Main);
	StyleButtons(ConfirmButtons, Page == EPausePage::Confirm);
	if (SettingsBack) SettingsBack->SetStyle(PauseButtonStyle(Page == EPausePage::Settings && Sel == RowBorders.Num()));
	for (int32 i = 0; i < RowBorders.Num(); ++i)
	{
		const bool bSel = Page == EPausePage::Settings && Sel == i;
		if (RowBorders[i])
			RowBorders[i]->SetBrush(bSel ? Rounded(FLinearColor(1.f, 0.90f, 0.52f), FLinearColor(0.62f, 0.30f, 0.f), 5.f, 20.f)
			                             : Rounded(FLinearColor(0.93f, 0.92f, 0.89f), FLinearColor(0.70f, 0.68f, 0.64f), 2.f, 20.f));
	}
}

void UDoborokuPauseMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Pulse += InDeltaTime;
	// The mouse selects what it points at, but only when it actually MOVES: the cursor stays visible during the
	// board game and usually rests over the panel, and following a parked cursor every frame pulled the pad / keyboard
	// selection straight back to the row under it (up / down "did nothing", left / right changed the wrong row).
	const FVector2D CursorNow = FSlateApplication::IsInitialized() ? FSlateApplication::Get().GetCursorPos() : FVector2D::ZeroVector;
	const bool bMouseMoved = bHaveCursor && FVector2D::DistSquared(CursorNow, LastCursor) > 1.f;
	LastCursor = CursorNow;
	bHaveCursor = true;
	if (bMouseMoved)
	{
		auto Hover = [this](UWidget* W, int32 Index) { if (W && W->IsHovered() && Sel != Index) Sel = Index; };
		switch (Page)
		{
		case EPausePage::Main:     for (int32 i = 0; i < MainButtons.Num(); ++i) Hover(MainButtons[i], i); break;
		case EPausePage::Settings: for (int32 i = 0; i < RowBorders.Num(); ++i) Hover(RowBorders[i], i); Hover(SettingsBack, RowBorders.Num()); break;
		default:                   for (int32 i = 0; i < ConfirmButtons.Num(); ++i) Hover(ConfirmButtons[i], i); break;
		}
	}
	RefreshHighlight();
	// the Tab debug panel can change the CPU fast mode too
	if (Page == EPausePage::Settings) RefreshValues();

	// the selected button breathes a little
	auto Scale = [this](UWidget* W, bool bSel)
	{
		if (W) W->SetRenderScale(FVector2D(bSel ? 1.04f + 0.015f * FMath::Sin(Pulse * 5.f) : 1.f));
	};
	for (int32 i = 0; i < MainButtons.Num(); ++i) Scale(MainButtons[i], Page == EPausePage::Main && Sel == i);
	for (int32 i = 0; i < ConfirmButtons.Num(); ++i) Scale(ConfirmButtons[i], Page == EPausePage::Confirm && Sel == i);
	Scale(SettingsBack, Page == EPausePage::Settings && Sel == RowBorders.Num());
}

// ------------------------------------------------------------------------------------------ UDoborokuPauseHintWidget

TSharedRef<SWidget> UDoborokuPauseHintWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("HintRoot"));
		WidgetTree->RootWidget = Root;
		Box = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("HintBox"));
		Box->SetBrush(Rounded(FLinearColor(0.010f, 0.020f, 0.055f, 0.82f), FLinearColor(1.f, 1.f, 1.f, 0.92f), 2.f, 13.f));   // the plate of the key guide
		Box->SetPadding(FMargin(16.f, 6.f));
		UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("HintText"));
		FSlateFontInfo F = T->GetFont();
		if (UFont* Jp = LoadObject<UFont>(nullptr, PauseFontPath)) { F.FontObject = Jp; F.TypefaceFontName = TEXT("Bold"); }
		F.Size = 17;
		T->SetFont(F);
		T->SetColorAndOpacity(FSlateColor(FLinearColor::White));
		T->SetText(FText::FromString(HintText));
		Box->SetContent(T);
		if (UCanvasPanelSlot* S = Root->AddChildToCanvas(Box))
		{
			// title screens: top right (the bottom right holds the sound credit there)
			const float Y = bTitleOnly ? 0.f : 1.f;
			S->SetAnchors(FAnchors(1.f, Y));
			S->SetAlignment(FVector2D(1.f, Y));
			S->SetAutoSize(true);
			S->SetPosition(FVector2D(-16.f, bTitleOnly ? 14.f : -14.f));
		}
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);   // never Collapsed: it must keep ticking to come back
	return Super::RebuildWidget();
}

void UDoborokuPauseHintWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const UDoborokuPauseMenu* M = UDoborokuPauseMenu::Get(this);
	// it lay under the "next" button of the tile explanation (user 2026-12-23)
	const UWorld* W = GetWorld();
	const bool bNext = W && (ADoborokuTownFinale::IsPlaying(W) || DoborokuRefl::GetBool(W->GetGameState(), TEXT("bTileExplanationWidgetOpen")));
	const bool bWant = M && M->CanOpen() && !M->IsOpen() && !bNext && (!bTitleOnly || M->IsOnTitleScreens());
	if (UTextBlock* T = Box ? Cast<UTextBlock>(Box->GetContent()) : nullptr)
	{
		const FString Now = DoborokuHidGamepad::IsXboxStyle() ? HintText.Replace(TEXT("＋ボタン"), TEXT("≡ボタン")) : HintText;
		if (T->GetText().ToString() != Now) T->SetText(FText::FromString(Now));
	}
	Shown = FMath::FInterpConstantTo(Shown, bWant ? 1.f : 0.f, InDeltaTime, 4.f);
	if (!Box) return;
	Box->SetRenderOpacity(Shown);
	// the outline of a rounded box ignores the opacity: an empty frame stayed on the screen
	const ESlateVisibility V = Shown > 0.02f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden;
	if (Box->GetVisibility() != V) Box->SetVisibility(V);
}
