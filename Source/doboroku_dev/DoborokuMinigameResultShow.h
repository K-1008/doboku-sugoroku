// Finish of the three minigame result screens (WBP_RaceResult, WBP_PipeCleanerResult, WBP_BridgeInspectResult): bold
// rank and score, the rows appear from the 4th to the 1st place with the score counting up, the winner's row glows with
// confetti, the board reward of each place is shown, and the trivia line gets a panel. The numbers are read from the
// screen's own Txt_RankN / Txt_ScoreN, so who wins and what is given stays decided where it was. The board picture keeps
// its 16:9 shape on other window shapes (the rest of the screen is filled with its mirrored edge). 2026-12-23
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuMinigameResultShow.generated.h"

class UCanvasPanel;
class UImage;
class UTextBlock;

UCLASS()
class DOBOROKU_DEV_API UDoborokuMinigameResultShow : public UUserWidget
{
	GENERATED_BODY()
public:
	/** Put the finish on a result screen (once). */
	static void Attach(UUserWidget* Screen, bool bRace);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;
private:
	float RowY(int32 Row) const;
	void BuildBehind();
	bool bRaceScreen = false;
	float Age = 0.f;
	UPROPERTY(Transient) TWeakObjectPtr<UUserWidget> Screen;
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Content;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> RankTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> ScoreTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> UnitTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> Rewards;
	UPROPERTY(Transient) TObjectPtr<UImage> Glow;
	bool bClosed = false;
};

/** Watches for a result screen and attaches the finish. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuMinigameResultWatcher : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
private:
	bool Tick(float DeltaTime);
	TWeakObjectPtr<UUserWidget> Done;
	FTSTicker::FDelegateHandle Handle;
};
