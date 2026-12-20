// Generic gamepad/keyboard navigation for a plain click-only UMG menu screen (2026-09-24, controller support).
//
// Titled/mode-select/player-setup/tile-explanation/disaster-prevention/result-screen menus were all built as
// ordinary UButton grids meant for mouse clicks only. Rather than hand-writing a bespoke cursor for each one
// (the way UDoborokuConstructionMenuWidget / UDoborokuQuizTurnWidget do for their own bespoke layouts), this
// widget is embedded once as an invisible child of the SAME screen and auto-discovers every currently visible,
// enabled UButton in that screen's own widget tree — so it keeps working across visibility changes (e.g. the
// title screen swapping its main panel for its mode-select panel) with no per-screen wiring at all.
//
// D-pad / left stick moves a highlighted selection to the nearest button in that screen direction (by on-screen
// geometry); A / Enter / SpaceBar "clicks" the selected button by broadcasting its own OnClicked, so it runs the
// exact same Blueprint handler a mouse click would — nothing is duplicated or bypassed. B / Escape / Backspace
// clicks whichever visible button's own widget name contains "Back" or "Close" (Btn_ModeBack, Btn_BackSetup,
// Btn_Close, Btn_TitleBack, ...), if one exists, regardless of the current selection.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuPadMenuWidget.generated.h"

class UButton;
class UPanelWidget;
class FDoborokuPadMenuNavInput;

UCLASS()
class DOBOROKU_DEV_API UDoborokuPadMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Called by the input processor; returns true when the key was used for navigation. */
	bool HandlePadMenuKey(const FKey& Key);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UUserWidget* FindOwner() const;
	void CollectButtons(TArray<UButton*>& Out) const;
	void CollectButtonsRecursive(UWidget* W, TArray<UButton*>& Out) const;
	UButton* FindBackButton(const TArray<UButton*>& Buttons) const;
	void Move(int32 DX, int32 DY);
	void Confirm();
	void Back();

	TWeakObjectPtr<UButton> Selected;
	float Pulse = 0.f;
	TSharedPtr<FDoborokuPadMenuNavInput> Input;
};
