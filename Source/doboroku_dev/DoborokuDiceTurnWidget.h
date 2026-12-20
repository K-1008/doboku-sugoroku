// 画面左下のコンパクトなターン操作UI (Docs/サイコロを振る/doboroku_dice_ui_implementation_spec.md).
// Replaces the black "いまのばん / でため / サイコロを振る" box of WBP_TurnHUD.
//
// Like the map presentations it only READS the Blueprint GameState (DisplayedTurnPlayer, bDiceStopPending,
// bMoveConfirmPending, bPieceMoveStartPending, LastDiceValue, IsTurnInputBlocked, CanHumanRoll) and calls the
// existing request functions (RequestHumanRoll / RequestStopDice / RequestConfirmMove) — the rules stay in Blueprint.
// States: Hidden (piece walking, cell screens, cut-ins) / WaitingForRoll (human: the panel is the roll button) /
// CPUWaiting / Rolling (dice faces cycle; a human click stops the dice as before) / Result (real dice value; a human
// click confirms the move). The widget tree is built in code, so no Widget Blueprint is needed.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "DoborokuDiceTurnWidget.generated.h"

/** A button that never takes keyboard focus: clicking it with the mouse must leave Space/Enter to the game. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuNoFocusButton : public UButton
{
	GENERATED_BODY()
public:
	UDoborokuNoFocusButton() { InitIsFocusable(false); }
};

class UButton;
class UImage;
class UTextBlock;
class UCanvasPanel;
class UTexture2D;
class FDoborokuFirstPersonKeyInput;

UENUM()
enum class EDiceTurnState : uint8
{
	Hidden,
	WaitingForRoll,
	CPUWaiting,
	Rolling,
	Result
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuDiceTurnWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Seconds a click is ignored after another click (double-click guard, spec §18). */
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float ClickCooldown = 0.35f;
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float FadeTime = 0.2f;
	/** A visible panel only hides after the game has asked for it this long (the flags drop for a frame between walk legs). */
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float HideDelay = 0.35f;
	/** Other pieces closer than this (2D, to their visible mesh) to the first-person walk camera are hidden. */
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float FirstPersonHideRadius = 650.f;
	/** How fast the faces change while rolling. */
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float RollFaceInterval = 0.07f;
	/** On a CPU's turn the tile explanation closes by itself after this many seconds (a player can still press
	 *  the button earlier). <= 0 disables it. */
	UPROPERTY(EditAnywhere, Category = "DiceTurn") float CPUTileExplanationTime = 3.5f;

	UPROPERTY(VisibleInstanceOnly, Category = "DiceTurn") EDiceTurnState State = EDiceTurnState::Hidden;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

public:
	/** HUD button (mouse = Slate user 0 = seat 1): toggles the first-person walk camera of the player whose turn is
	 *  shown, only if that is the clicking user's own seat. */
	UFUNCTION() void ToggleFirstPerson();
	/** V / pad Y from Slate user N: toggles seat N+1's switch, and only on seat N+1's own (human) turn — nobody can
	 *  flip another player's first-person setting (2026-09-27). Returns true if it toggled. */
	bool ToggleFirstPersonForUser(int32 UserIndex);

	/** Pads of players 2..4 are separate Slate users (the quiz tells them apart), but the board has only ONE local
	 *  player, so their buttons never reached BP_BoardCamera's confirm key (roll / stop / confirm move / explanation
	 *  screens). A confirm press from user N (seat N+1) is queued here and replayed through the pawn's own SpaceBar
	 *  handler on the next tick, when it is that seat's turn (or the game start explanation is up). 2026-09-27 */
	bool QueuePadConfirm(int32 UserIndex);

	/** Board input ownership (2026-09-27): on a human's turn only that seat's own input (Slate user = seat - 1;
	 *  keyboard + mouse = user 0 = seat 1) may act — roll / stop / confirm, tile explanation, build menus. On a CPU's
	 *  turn anyone may advance the tile explanation. Open for everybody: game start explanation, quizzes, no game. */
	bool AcceptsInputFrom(int32 UserIndex) const;
	/** Mouse = user 0, except that the Tab debug panel stays clickable. */
	bool AcceptsMouse() const;

private:
	void BuildTree();
	void UpdateFirstPersonToggle();
	int32 FirstPersonTogglePlayer() const;
	UPROPERTY(Transient) TObjectPtr<UButton> FPButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> FPText;
	int32 FPShownPlayer = -1;
	int32 FPShownOn = -1;
	TSharedPtr<FDoborokuFirstPersonKeyInput> FPInput;
	bool bPadConfirmQueued = false;
	int32 PadConfirmPlayer = -1;   // DisplayedTurnPlayer number when the press was queued (-1 = explanation screen,
	                               // -2 = tile explanation on a CPU's turn)
	bool IsPadMenuOpen() const;
	bool IsQuizOnScreen() const;
	void ReplayPadConfirm();
	void LayoutPanel(EDiceTurnState S);
	void LoadTextures();
	UFUNCTION() void OnPanelClicked();
	EDiceTurnState ComputeState(int32& OutPlayer, bool& bOutCPU, int32& OutDice) const;
	void ApplyState(EDiceTurnState NewState, int32 Player, bool bCPU, int32 Dice);
	void SetPanelTexture(UTexture2D* Tex);
	void SetDiceFace(int32 Value);
	UObject* GetGS() const;

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;
	/** "＋ボタン（Pキー）：メニュー" at the bottom-right (UDoborokuPauseHintWidget), alive as long as this HUD. */
	UPROPERTY(Transient) TObjectPtr<UUserWidget> PauseHint;
	UPROPERTY(Transient) TObjectPtr<UButton> PanelButton;
	UPROPERTY(Transient) TObjectPtr<UImage> DiceImage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NumberText;
	UPROPERTY(Transient) TObjectPtr<UImage> EffectImage;

	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> TurnTex;     // 1P..4P
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> CPUTex;
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> ResultTex;
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> DiceTex;     // 1..6
	UPROPERTY(Transient) TObjectPtr<UTexture2D> EffectTurnTex;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> EffectRollTex;

	bool IsPlayerPieceMoving(UObject* Player) const;
	bool bShownMoving = false;
	mutable bool bMovingNow = false;
	int32 ShownPlayer = 0;
	bool bShownCPU = false;
	int32 ShownDice = 0;
	float StateTime = 0.f;
	/** How long ComputeState has been asking to hide while we are still showing (debounce against 1-frame gaps). */
	float HideRequestTime = 0.f;
	/** Pieces this widget hid because the first-person walk camera was inside them. */
	TSet<TWeakObjectPtr<AActor>> FirstPersonHidden;
	void UpdateFirstPersonHiding();
	float CooldownLeft = 0.f;
	float FaceTimer = 0.f;
	int32 RollingFace = 1;
	float TileAutoTime = 0.f;
	void UpdateCPUTileExplanation(float Dt);
	/** CPU 1.5x mode (UDoborokuCPUFastMode): the time dilation this widget applied, 0 = none. */
	float AppliedCPUDilation = 0.f;
	void UpdateCPUFastMode();
	/** Safety net for the final-round minigame stall (see .cpp). */
	void UpdateRoundEndRescue(float Dt);
	float RoundEndStuckTime = 0.f;
};
