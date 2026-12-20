// 建設マスUI / グレードアップUI (Docs/マップ/建設マス/UI/どぼろく_建設・グレードアップUI_MCP実装手順書_完成版.md).
//
// One widget for both menus and all four players: header + icon, a status bar with PlayerText / PointText / CoinText,
// five facility cards (通常・選択中・建設済み(強化済み)・コイン不足 art from /Game/Doboroku/UI/ConstructionV2) and the
// action row けってい / やめる / もどる / 何もしない. Build or grade-up mode follows GameState.bConstructionUpgradeMode.
//
// It lives inside WBP_ConstructionChoice (added as a child) so GameMode's open/close flow is untouched; it hides the
// old panel's contents. The rules are not duplicated: card states come from GetConstructionOptionInfo(i) and
// MajorConstructionStates[i].IsBuilt / IsUpgraded, and every choice goes through SubmitConstructionChoice(i)
// (-1 = 何もしない / やめる, which both end the construction cell) exactly like the old buttons.
//
// Cursor (SelectedIndex): 0 道路舗装 1 堤防 2 橋 3 下水処理場 4 ダム 5 何もしない 6 やめる. Done / coin-short cards
// are skipped. A / Enter = けってい, B / Backspace = もどる (cursor back to the first card). Mouse: click a card to
// select it (click again, or けってい, to decide).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuConstructionMenuWidget.generated.h"

class UButton;
class UImage;
class UTextBlock;
class UCanvasPanel;
class UTexture2D;
class FDoborokuMenuPadInput;

UCLASS()
class DOBOROKU_DEV_API UDoborokuConstructionMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Called by the input processor (keys reach the menu wherever the keyboard focus is). */
	bool HandleMenuKey(const FKey& Key);

	UPROPERTY(EditAnywhere, Category = "ConstructionMenu") float RowScale = 1.2f;
	UPROPERTY(EditAnywhere, Category = "ConstructionMenu") float DimOpacity = 0.5f;
	UPROPERTY(VisibleInstanceOnly, Category = "ConstructionMenu") int32 SelectedIndex = 0;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

private:
	void BuildTree();
	void LoadTextures();
	void ApplyMode();
	void Refresh();
	int32 CardState(int32 Index) const;   // 0 normal 1 selected 2 done 3 short
	bool IsSelectable(int32 Index) const;
	void Move(int32 DCol, int32 DRow);
	void Decide(int32 Index);
	void Back();
	UObject* GetGS() const;
	UFUNCTION() void OnAnyClicked();

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;
	UPROPERTY(Transient) TObjectPtr<UImage> HeaderImage;
	UPROPERTY(Transient) TObjectPtr<UImage> IconImage;
	UPROPERTY(Transient) TObjectPtr<UImage> StatusImage;
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> Cards;     // 0..4
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> Actions;   // 0 けってい 1 やめる 2 もどる 3 何もしない
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PlayerText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PointText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CoinText;
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> CardTex;   // [mode*20 + facility*4 + state]
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> ActionTex; // [mode*4 + action]
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> HeadTex;   // header C, header U, icon C, icon U, status C, status U

	bool bActive = false;
	bool bDecided = false;
	bool bUpgrade = false;
	float Pulse = 0.f;
	TArray<int32> ShownState;
	TSharedPtr<FDoborokuMenuPadInput> Input;
};
