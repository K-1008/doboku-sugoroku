// Pause menu for the board game (2026-09-27 request: "a pause screen for the packaged game, opened with the Pro
// Controller's + button, darkened background, a settings button and a back-to-title button in the middle").
//
// UDoborokuPauseMenu (GameInstanceSubsystem) owns everything:
//   - a Slate input pre-processor registered at PreGame priority, i.e. before every board widget's processor
//     (dice HUD, build menus, quiz). + (Gamepad_Special_Right) / P (and Escape in a packaged build) opens the menu
//     while a board game is running; while it is open it eats every key so nothing underneath can act.
//   - the game is paused (UGameplayStatics::SetGamePaused), so Blueprint Delays, the quiz timer, walks and shows
//     all stop; UMG keeps ticking.
//   - the settings, saved to the "DoborokuSettings" save slot:
//       sound  : master (audio device transient primary volume) / BGM (SC_BGM) / effects (SC_SE + SC_UI, sound mix)
//       game   : CPU fast mode on/off + speed (UDoborokuCPUFastMode, the same switch as the Tab debug panel)
//       screen : window / fullscreen, graphics quality (UGameUserSettings; only applied in a packaged game)
// UDoborokuPauseMenuWidget is built in code (no Widget Blueprint): main page, settings page, "really go back?" page.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuPauseMenu.generated.h"

class UBorder;
class UButton;
class USlider;
class USoundClass;
class USoundMix;
class UTextBlock;
class UWidgetSwitcher;
class UDoborokuPauseMenuWidget;
class UGameUserSettings;
class FDoborokuPauseInput;
struct FKeyEvent;

UCLASS()
class DOBOROKU_DEV_API UDoborokuSettingsSave : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY() float MasterVolume = 1.f;
	UPROPERTY() float BGMVolume = 1.f;
	UPROPERTY() float SEVolume = 1.f;
	UPROPERTY() bool bCPUFast = false;
	UPROPERTY() float CPUFastScale = 1.5f;
	UPROPERTY() bool bHumanFast = false;
	UPROPERTY() float HumanFastScale = 1.5f;
	/** Graphics tier, 0 very light / 1 light (laptops with integrated graphics) / 2 low / 3 medium / 4 high.
	 *  -1 = never chosen: the first packaged launch picks it from the GPU (integrated -> light). */
	UPROPERTY() int32 QualityTier = -1;
	/** 0 = saved by the 4-tier build (0 light .. 3 high), 1 = 5 tiers. */
	UPROPERTY() int32 QualityTierVersion = 0;
	/** Frame rate cap: 30 / 60 / 0 = none. (Vertical sync is kept in GameUserSettings.ini, like the window mode.) */
	UPROPERTY() int32 FrameCap = 60;
	/** 1P plays on the keyboard, the controllers start at 2P (UDoborokuPadSeat). */
	UPROPERTY() bool bP1Keyboard = false;
};

/** One row of the settings page, top to bottom. */
UENUM()
enum class EPauseSetting : uint8 { Master, BGM, SE, CPUFast, CPUSpeed, HumanFast, HumanSpeed, P1Device, WindowMode, Quality, FrameCap, VSync, Count };

UCLASS()
class DOBOROKU_DEV_API UDoborokuPauseMenu : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	static UDoborokuPauseMenu* Get(const UObject* WorldContextObject);
	/** True while the pause menu is on screen (the board HUD lets the mouse through then). */
	static bool IsMenuOpen(const UObject* WorldContextObject);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Opens the menu if a board game is running. Returns true if it is open afterwards. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") bool OpenMenu();
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") void CloseMenu();
	/** Ends the running game and opens the title screen (Doboroku_Main without a saved game). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") void ReturnToTitle();
	UFUNCTION(BlueprintPure, Category = "Doboroku|Pause") bool IsOpen() const;
	/** A board game is running (setup done, not on the title / setup screens) in the current world. */
	UFUNCTION(BlueprintPure, Category = "Doboroku|Pause") bool CanOpen() const;
	/** A board game is set up (turn order exists). */
	bool IsGameRunning() const;
	/** The title / mode / player setup screens are up (the menu then opens on the settings page only). */
	bool IsOnTitleScreens() const;

	// --- settings (one row each on the settings page)
	static bool IsSlider(EPauseSetting S) { return S == EPauseSetting::Master || S == EPauseSetting::BGM || S == EPauseSetting::SE || S == EPauseSetting::CPUSpeed || S == EPauseSetting::HumanSpeed; }
	static void SliderRange(EPauseSetting S, float& OutMin, float& OutMax);
	UFUNCTION(BlueprintPure, Category = "Doboroku|Pause") float GetSliderValue(EPauseSetting S) const;
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") void SetSliderValue(EPauseSetting S, float Value);
	/** Pad left (-1) / right (+1): a slider moves one step (10% / 0.1x), a choice cycles. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") void StepSetting(EPauseSetting S, int32 Dir);
	/** What the row shows on its right ("80", "オン", "1.5ばい", "フルスクリーン"...). */
	FString GetSettingText(EPauseSetting S) const;
	bool IsCPUFastOn() const;
	bool IsHumanFastOn() const;
	bool IsP1OnKeyboard() const { return bP1KeyboardForced || (Settings && Settings->bP1Keyboard); }
	/** Test switch (doboroku.P1Keyboard): not saved. */
	static inline bool bP1KeyboardForced = false;
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Pause") void SaveSettings();
	/** Button click sound (SC_UI), audible while paused. */
	void PlayClick();

	bool HandleKeyDown(const FKeyEvent& E);
	bool EatsInput() const { return IsOpen(); }

	static constexpr const TCHAR* SlotName = TEXT("DoborokuSettings");

private:
	void OnWorldActorsInitialized(const FActorsInitializedParams& Params);
	void ApplyAudio(UWorld* World);
	/** Window mode through UGameUserSettings (not in the editor: it would change the editor). */
	void ApplyScreen();
	/** Graphics tier through UGameUserSettings + the extra cvars of the light tier (packaged game only). */
	void ApplyQuality();
public:
	static constexpr int32 NumQualityTiers = 5;
	/** Sets the scalability groups and the light tier's extra cvars for Tier (0..3). Works in the editor too, which is
	 *  what the doboroku.Quality console command uses for testing; U == null skips the GameUserSettings part. */
	static void ApplyQualityTier(int32 Tier, UGameUserSettings* U);
	/** First-launch guess: integrated GPU (Intel Iris Xe / UHD, AMD APU) -> 0 light, else from the saved engine level. */
	static int32 DetectQualityTier(const UGameUserSettings* U);
	/** First launch only: measuring the title screen to pick the tier. */
	bool IsCalibratingQuality() const { return bCalibrating; }
	int32 GetQualityTier() const { return QualityValue; }
private:
	void SyncDebugPanel();
	UWorld* GameWorld() const;

	UPROPERTY(Transient) TObjectPtr<UDoborokuSettingsSave> Settings;
	UPROPERTY(Transient) TObjectPtr<USoundMix> Mix;
	UPROPERTY(Transient) TObjectPtr<USoundClass> BGMClass;
	UPROPERTY(Transient) TObjectPtr<USoundClass> SEClass;
	UPROPERTY(Transient) TObjectPtr<USoundClass> UIClass;
	UPROPERTY(Transient) TObjectPtr<UDoborokuPauseMenuWidget> Widget;
	TWeakObjectPtr<UWorld> MixWorld;
	TSharedPtr<FDoborokuPauseInput> Input;
	FDelegateHandle WorldHandle;
	bool TickTitleHint(float DeltaTime);
	// first-launch quality calibration (see TickCalibration)
	void TickCalibration();
	void FinishCalibration(const TCHAR* Why);
	bool bCalibrating = false;
	bool bCalibMeasuredOnce = false;
	bool bCalibMeasuring = false;
	bool bCalibWentDown = false;
	bool bCalibTriedUp = false;
	/** Switches the frame cap / vertical sync / dynamic resolution off exactly while a measurement can run. Called on
	 *  every tick and from every way out of the calibration, so they always come back. */
	void SyncMeasuring();
	int32 CalibStartTier = -1;
	double CalibPhaseStart = 0.0;
	uint64 CalibFrames = 0;
	static constexpr double CalibWarmup = 6.0;
	static constexpr double CalibMeasure = 4.0;
	// A tier is kept only if the title screen (the heaviest view) reaches this without cap and vertical sync.
	static constexpr float CalibTargetFps = 50.f;
	// enough to spare to try the next tier (each one costs 1.3 - 2x); it is taken back if it misses the target
	static constexpr float CalibUpFps = 75.f;
	FTSTicker::FDelegateHandle TitleHintTicker;
	TWeakObjectPtr<class UDoborokuPauseHintWidget> TitleHint;
	bool bWePaused = false;
	int32 WindowModeValue = 1;   // 0 window, 1 fullscreen (borderless)
	int32 QualityValue = 3;      // 0 very light, 1 light (integrated GPU), 2 low, 3 medium, 4 high
	int32 FrameCapValue = 60;    // 30 / 60 / 0 = none
	int32 VSyncValue = 0;
};

UENUM()
enum class EPausePage : uint8 { Main, Settings, Confirm };

UCLASS()
class DOBOROKU_DEV_API UDoborokuPauseMenuWidget : public UUserWidget
{
	GENERATED_BODY()
public:
	TWeakObjectPtr<UDoborokuPauseMenu> Menu;
	/** Opened on the title screens: only the settings page; back / B closes the menu. */
	bool bSettingsOnly = false;
	/** Keyboard / pad from the pause input processor (every key is eaten while the menu is open). */
	void HandleKey(const FKey& Key, bool bRepeat);
	void ShowPage(EPausePage Page);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	void BuildTree();
	int32 ItemCount() const;
	void MoveSel(int32 Delta);
	void Activate();
	void Back();
	void StepRow(int32 Row, int32 Dir);
	void RefreshValues();
	void RefreshHighlight();

	UFUNCTION() void OnSettingsClicked();
	UFUNCTION() void OnTitleClicked();
	UFUNCTION() void OnSettingsBackClicked();
	UFUNCTION() void OnYesClicked();
	UFUNCTION() void OnNoClicked();
	UFUNCTION() void OnAnySliderChanged(float V);
	UFUNCTION() void OnSliderReleased();
	UFUNCTION() void OnArrowClicked();

	UPROPERTY(Transient) TObjectPtr<UWidgetSwitcher> Pages;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> FooterText;
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> MainButtons;      // settings, title
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> ConfirmButtons;   // yes, no
	UPROPERTY(Transient) TObjectPtr<UButton> SettingsBack;
	// settings rows, indexed by EPauseSetting (RowSliders[i] is null for a choice row)
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> RowBorders;
	UPROPERTY(Transient) TArray<TObjectPtr<USlider>> RowSliders;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> RowValues;
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> Arrows;          // choice rows' < and >
	TArray<int32> ArrowRow;
	TArray<int32> ArrowDir;

	EPausePage Page = EPausePage::Main;
	int32 Sel = 0;
	int32 ShownSel = -1;
	EPausePage ShownPage = EPausePage::Confirm;
	float Pulse = 0.f;
	bool bRefreshingSliders = false;
	int32 LastDragged = -1;
	FVector2D LastCursor = FVector2D::ZeroVector;
	bool bHaveCursor = false;
};

/** Small hint at the bottom-right of the board screen: "＋ボタン（Pキー）：メニュー" (2026-09-28 request).
 *  Created by UDoborokuDiceTurnWidget (the board HUD) and shown while the pause menu can be opened and is closed. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuPauseHintWidget : public UUserWidget
{
	GENERATED_BODY()
public:
	/** The hint text; keep it in step with the menu's title. */
	UPROPERTY(EditAnywhere, Category = "Doboroku|Pause") FString HintText = TEXT("＋ボタン（Pキー）：メニュー");
	/** The title screens' hint (created by UDoborokuPauseMenu): hidden once a game is running. */
	bool bTitleOnly = false;
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
private:
	UPROPERTY(Transient) TObjectPtr<class UBorder> Box;
	float Shown = 0.f;
};
