// Player setup screen (WBP_PlayerSetup): with 4 human players there is no CPU, so the CPU strength card is dimmed and
// its buttons disabled (2026-09-28 user request ①). This widget sits in the screen's canvas, reads the owner's
// SelectedHumanCount every frame and switches the CPU card; the pad menu (PadNav) skips disabled buttons by itself.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuCPUStrengthLock.generated.h"

class UTextBlock;
class UBorder;

UCLASS()
class DOBOROKU_DEV_API UDoborokuCPUStrengthLock : public UUserWidget
{
	GENERATED_BODY()
public:
	/** Human count at or above which the CPU card is locked. */
	UPROPERTY(EditAnywhere, Category = "Doboroku") int32 LockAtHumans = 4;
	/** Opacity of the CPU card while locked. */
	UPROPERTY(EditAnywhere, Category = "Doboroku") float LockedOpacity = 0.3f;
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
private:
	void Apply(bool bLocked);
	UPROPERTY(Transient) TObjectPtr<UBorder> NoteBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NoteText;
	int32 Applied = -1;   // -1 unknown, 0 unlocked, 1 locked
	bool bSlotSet = false;
};
