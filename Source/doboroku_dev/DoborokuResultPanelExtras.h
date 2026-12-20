// Final result panel: show the breakdown the game spec asks for (§12.3: 安全・便利・発展・知識・ミニゲーム・余りコイン; the 順位 bonus was removed 2026-09-27)
// on WBP_PlayerResultPanel, whose art has six baked rows (… ミニゲーム / 獲得コイン). 2026-09-26: the 獲得コイン row showed
// the raw coin count and the rank bonus was nowhere, so the rows did not add up to 合計.
// This widget sits on top of the panel (child of its Root canvas, full size). When SetResult has written the numbers,
// it relabels the coin row 「のこりコイン」 and shows the coin bonus in points (3 coins = 1, max 3) in place of the raw
// count (TXT_Coins is hidden, not rewritten: SetResult may run again). No texture is modified.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuResultPanelExtras.generated.h"

class UTextBlock;
class UImage;
class UCanvasPanel;

UCLASS()
class DOBOROKU_DEV_API UDoborokuResultPanelExtras : public UUserWidget
{
	GENERATED_BODY()
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
private:
	UTextBlock* Sibling(FName Name) const;
	UPROPERTY(Transient) TObjectPtr<UImage> CoinCover;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CoinLabel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CoinValue;
	FString LastSeen;     // texts the panel showed last time we looked
};
