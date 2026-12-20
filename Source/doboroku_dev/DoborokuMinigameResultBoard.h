// Minigame final result board (2026-09-26). The race result (WBP_RaceResult) drew "P1 8点" lines over the rules image;
// this draws the designed screen instead: Docs/ミニゲーム関連/リザルト画面/リザルト画面.png as the background, one row per
// rank (gold / silver / bronze / green frames), the player's bar (共通アセット/<n>P_*_clean.png) with the score in its
// value box, and the rank in the ring. Scores are read every frame from the GameState int array ScoreArrayName
// (race: Points, pipe cleaner: PlayerScores), index = player 0..3; ties share the rank.
// Placed as the first child of the result WBP root canvas; hides the old background / title / text lines named in
// HideNames and leaves everything else (the message line) on top.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuMinigameResultBoard.generated.h"

class UImage;
class UTextBlock;
class UCanvasPanel;

UCLASS()
class DOBOROKU_DEV_API UDoborokuMinigameResultBoard : public UUserWidget
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, Category = "ResultBoard") FName ScoreArrayName = TEXT("Points");
	UPROPERTY(EditAnywhere, Category = "ResultBoard") TArray<FName> HideNames = { TEXT("BgImage"), TEXT("TxtTitle"), TEXT("TxtP1"), TEXT("TxtP2"), TEXT("TxtP3"), TEXT("TxtP4") };
	UPROPERTY(EditAnywhere, Category = "ResultBoard") FString UnitText = TEXT("てん");
	/** Optional int array with the game's own final rank per player (1-based or 0-based; pipe cleaner: FinalRanks, which
	 *  breaks score ties by time). Used only when it is a consistent ranking; otherwise equal scores share the rank. */
	UPROPERTY(EditAnywhere, Category = "ResultBoard") FName RankArrayName;
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
private:
	void Apply(const TArray<int32>& Scores, const TArray<int32>& Ranks);
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Content;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> Bars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> ScoreTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> RankTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> UnitTexts;
	TArray<int32> Shown;
};
