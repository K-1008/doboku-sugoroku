// Several human players answer the same quiz AT THE SAME TIME on one screen (2026-09-22).
//
// The quiz awards coins by answer order, so letting humans answer one after another (the first version of this
// widget) punished whoever went later. Now every human has a cursor — their own coloured player badge — sitting on
// one of the four choices. Each moves it with their own controller (D-pad / left stick) and locks the answer in with
// the confirm button (A / ×); whoever confirms first answers first. Placed inside WBP_Quiz and WBP_PostGoalQuiz2.
//
// Controllers: Slate user index N = the N-th human player (by seat number).
// Keyboard (for testing): 1P = arrows + Enter, 2P = W/A/S/D + E, 3P = I/J/K/L + O, 4P = numpad 8/4/2/6 + numpad 5.
// Mouse clicks still work as before: they answer for the first human who has not answered (the parent's
// HumanPlayerRef is kept pointing at that player).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuQuizTurnWidget.generated.h"

class UImage;
class UTextBlock;
class UCanvasPanel;
class UTexture2D;
class UFont;
class FDoborokuQuizPadInput;

UCLASS()
class DOBOROKU_DEV_API UDoborokuQuizTurnWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Called by the input processor; returns true when the key was used by the quiz. */
	bool HandleQuizKey(int32 UserIndex, const FKey& Key);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	struct FCursor
	{
		TObjectPtr<UImage> Badge;
		TObjectPtr<UTextBlock> Label;
		int32 Choice = -1;    // -1 nothing picked yet, then 0 A, 1 B, 2 C, 3 D (2x2: A B / C D)
		float Bump = 0.f;     // short pop when moved
	};

	UUserWidget* FindOwner() const;
	bool IsPostGoal(const UUserWidget* Owner) const;
	bool IsAnswerable(UObject*& OutGS, bool& bPostGoal) const;
	TArray<UObject*> GetHumans(UObject* GS, bool bPostGoal) const;
	void Move(int32 HumanIdx, int32 DX, int32 DY);
	void Confirm(int32 HumanIdx);

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> BadgeTex;
	UPROPERTY(Transient) TObjectPtr<UFont> JPFont;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> BadgeImages;     // keeps the cursor widgets referenced
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> BadgeLabels;

	TMap<int32, FCursor> Cursors;   // by seat (PlayerNumber 1..4)
	TSharedPtr<FDoborokuQuizPadInput> Input;
	float Pulse = 0.f;
};
