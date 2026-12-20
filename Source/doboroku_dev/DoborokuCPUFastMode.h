// Debug / time-saving option: CPU turns run at CPUSpeedScale (1.5x-2.0x, player-chosen) speed (2026-09-26 request).
//
// The whole world clock is sped up (global time dilation) while the shown turn belongs to a CPU, so dice, walk,
// shows and every Blueprint Delay stay in step with each other. Human decisions are never sped up: the quiz
// (answered by everyone, including humans) and the post-goal quiz run at normal speed. Applied each frame by
// UDoborokuDiceTurnWidget. The switch lives on the GameInstance, so it survives minigame trips for the session.
#pragma once

#include "CoreMinimal.h"
#include "Components/CheckBox.h"
#include "Components/Slider.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuCPUFastMode.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuCPUFastMode : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	static UDoborokuCPUFastMode* Get(const UObject* WorldContextObject);

	UPROPERTY() bool bEnabled = false;
	/** 1.5 .. 2.0, set by UDoborokuCPUFastSlider (2026-09-26: the player picks the speed). */
	UPROPERTY() float CPUSpeedScale = 1.5f;
	/** The same speed-up for the human players' turns (2026-09-28 request; pause menu only). Quiz screens stay 1x. */
	UPROPERTY() bool bHumanEnabled = false;
	UPROPERTY() float HumanSpeedScale = 1.5f;
	static constexpr float MinScale = 1.5f;
	static constexpr float MaxScale = 2.0f;
};

/** Checkbox for WBP_DebugSettings: shows and switches UDoborokuCPUFastMode (no Blueprint wiring needed). */
UCLASS()
class DOBOROKU_DEV_API UDoborokuCPUFastCheckBox : public UCheckBox
{
	GENERATED_BODY()
public:
	/** Re-read UDoborokuCPUFastMode (the pause menu changed it). */
	void SyncFromMode();
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
private:
	UFUNCTION() void HandleChanged(bool bIsChecked);
};

/** Slider for WBP_DebugSettings: picks UDoborokuCPUFastMode::CPUSpeedScale (1.5 .. 2.0 in 0.1 steps) and writes the
 *  value into the sibling TextBlock named ValueTextName ("Value_CPUFast"). No Blueprint wiring needed. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuCPUFastSlider : public USlider
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, Category = "CPUFast") FName ValueTextName = TEXT("Value_CPUFast");
	/** Re-read UDoborokuCPUFastMode (the pause menu changed it). */
	void SyncFromMode();
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
private:
	UFUNCTION() void HandleChanged(float NewValue);
	void ShowValue(float Scale);
};
