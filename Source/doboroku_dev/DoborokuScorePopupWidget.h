// 「だれに なんポイント・なんコイン入ったか」 popups under the player cards of WBP_PlayerHUD (2026-09-22 request).
//
// Watches every player's town points (GameState.GetTotalTownPoints) and coins. Changes are made by the rules the
// moment the dice is rolled — before the piece walks — so they are queued and shown only once the turn is free again
// (piece arrived, tile explanation / quiz / choice screens closed, map shows done: IsTurnInputBlocked is false).
// After a short pause "+2 ポイント" / "-3 コイン" rises under that player's card; meanwhile GameState.bScorePopupBlocking
// holds the next turn so the board stays still while the numbers are read.
// Placed inside WBP_PlayerHUD (full-screen child); the cards are found by name (Img_Card0..3 = 1P..4P).
// The HUD numbers (TXT_Points0..3 / TXT_Coins0..3) are written HERE, not by WBP_PlayerHUD's Tick: they show the
// value minus whatever is still waiting to pop up, so the HUD changes together with the popup — not the instant
// the dice is rolled (2026-09-22 request).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuScorePopupWidget.generated.h"

class UCanvasPanel;
class UTextBlock;
class UFont;

UCLASS()
class DOBOROKU_DEV_API UDoborokuScorePopupWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "ScorePopup") float PopupTime = 2.4f;
	UPROPERTY(EditAnywhere, Category = "ScorePopup") float RiseDistance = 36.f;
	UPROPERTY(EditAnywhere, Category = "ScorePopup") int32 FontSize = 30;
	/** Pause after the screens close before the popups appear, and extra hold after they fade. */
	UPROPERTY(EditAnywhere, Category = "ScorePopup") float LeadPause = 0.6f;
	UPROPERTY(EditAnywhere, Category = "ScorePopup") float TailHold = 0.3f;
	/** Popup life of the minigame reward batch shown after returning to the board (it has an extra "rank" line). */
	UPROPERTY(EditAnywhere, Category = "ScorePopup") float MinigamePopupTime = 4.0f;

	/** True while score changes are waiting to pop up or are on screen (the dice HUD waits for them, 2026-09-27). */
	static bool IsBusy(const UWorld* World);
	/** Starts showing queued popups (and raises bScorePopupBlocking) right now if nothing else holds the turn.
	 *  Called by a map show the moment it releases the turn: the widget's own Tick only comes in the Slate tick,
	 *  after the world tick in which the GameState already saw a free turn and handed it to the next player. */
	static void StartIfReady(const UWorld* World);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	struct FPending { int32 Seat; int32 Points; int32 Coins; };
	struct FLive { TObjectPtr<UTextBlock> Text; int32 Seat; int32 Line; float Age; float Duration; };

	void Spawn(int32 Seat, int32 Line, const FString& Str, const FLinearColor& Color, float Duration, int32 Size = 0);
	void AdoptBaseline(UObject* GS);
	bool IsTurnBusy() const;
	void SetBlocking(bool bOn) const;
	UWidget* FindCard(int32 Seat) const;
	void WriteHUD(int32 Seat, int32 Points, int32 Coins) const;

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;
	UPROPERTY(Transient) TObjectPtr<UFont> JPFont;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> LiveTexts;   // keeps the live ones referenced

	TMap<int32, int32> LastPoints, LastCoins;   // by seat (PlayerNumber)
	TMap<int32, FIntPoint> Queued;               // seat -> (points delta, coins delta) waiting for the piece to stop
	TMap<int32, FString> QueuedReason;           // seat -> headline shown above the deltas (minigame rank)
	bool bBaselineDecided = false;               // false until the first players of this game state were seen
	bool bRestoring = false;                     // this game state came back from a minigame
	TArray<FLive> Live;
	TWeakObjectPtr<UObject> LastGS;
	float LeadLeft = -1.f;   // >=0 while waiting to show the queue
	float HoldLeft = 0.f;
	bool bBlocking = false;
};
