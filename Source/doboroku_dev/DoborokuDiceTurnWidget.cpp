#include "DoborokuDiceTurnWidget.h"
#include "DoborokuGameLibrary.h"
#include "DoborokuScorePopupWidget.h"
#include "DoborokuFirstPersonSettings.h"
#include "DoborokuCPUFastMode.h"
#include "DoborokuMasuMenu.h"
#include "DoborokuConstructionMenuWidget.h"
#include "DoborokuPadMenuWidget.h"
#include "DoborokuQuizTurnWidget.h"
#include "DoborokuPauseMenu.h"
#include "UObject/UObjectIterator.h"
#include "Framework/Application/IInputProcessor.h"
#include "InputCoreTypes.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SViewport.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"

/** V (keyboard) / Y (pad top face button) toggles the first-person walk camera of the pressing user's own seat, on
 *  that seat's turn only. Only those keys are eaten. */
class FDoborokuFirstPersonKeyInput : public IInputProcessor
{
public:
	explicit FDoborokuFirstPersonKeyInput(UDoborokuDiceTurnWidget* InWidget) : Widget(InWidget) {}
	virtual void Tick(const float DeltaTime, FSlateApplication& SlateApp, TSharedRef<ICursor> Cursor) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication& SlateApp, const FKeyEvent& E) override
	{
		UDoborokuDiceTurnWidget* W = Widget.Get();
		if (!W) return false;
		const FKey K = E.GetKey();
		if (K == EKeys::V || K == EKeys::Gamepad_FaceButton_Top)
		{
			if (!E.IsRepeat()) W->ToggleFirstPersonForUser(E.GetUserIndex());
			return true;
		}
		// someone else's turn: eat the press before the pawn (keyboard / pad 1) or an open menu (registered after
		// us) can act on it — repeats too, or a held stick would still move a menu cursor
		if (IsActionKey(K) && (K.IsGamepadKey() || GameHasKeyboardFocus(E.GetUserIndex()))
			&& !W->AcceptsInputFrom(E.GetUserIndex())) return true;
		if (E.IsRepeat()) return false;
		// Space and Enter do the same everywhere (user 2026-12-23): both go through the confirm the pads use. The pawn only
		// knows Space, and a button clicked with the mouse before would swallow either of them.
		if ((K == EKeys::Enter || K == EKeys::SpaceBar) && GameHasKeyboardFocus(E.GetUserIndex()) && !UDoborokuPauseMenu::IsMenuOpen(W)
			&& W->QueuePadConfirm(E.GetUserIndex())) return true;
		// never consumed: an open menu (registered after us) still gets the same press
		if (K == EKeys::Gamepad_FaceButton_Bottom && E.GetUserIndex() > 0) W->QueuePadConfirm(E.GetUserIndex());
		// 1P's controller: BP_BoardCamera listens to it with a Debug Key node, which a Shipping build leaves out (found
		// 2026-12-24: 1P could not roll in the packaged game). Same confirm for everyone; consumed, or the editor would do it twice.
		if (K == EKeys::Gamepad_FaceButton_Bottom && E.GetUserIndex() == 0 && !UDoborokuPauseMenu::IsMenuOpen(W) && W->QueuePadConfirm(0)) return true;
		return false;
	}
	virtual bool HandleMouseButtonDownEvent(FSlateApplication& App, const FPointerEvent& E) override { return EatMouse(App, E); }
	virtual bool HandleMouseButtonDoubleClickEvent(FSlateApplication& App, const FPointerEvent& E) override { return EatMouse(App, E); }
	bool EatMouse(FSlateApplication& App, const FPointerEvent& E) const
	{
		// only clicks inside the game viewport (the editor around PIE must keep working)
		const UDoborokuDiceTurnWidget* W = Widget.Get();
		const TSharedPtr<SViewport> VP = App.GetGameViewport();
		if (!W || !VP.IsValid() || !VP->GetTickSpaceGeometry().IsUnderLocation(E.GetScreenSpacePosition())) return false;
		if (UDoborokuPauseMenu::IsMenuOpen(W)) return false;   // the pause menu is for everyone
		return !W->AcceptsMouse();
	}
	static bool GameHasKeyboardFocus(int32 UserIndex)
	{
		// keyboard typed into an editor panel during PIE is not game input
		const TSharedPtr<SViewport> VP = FSlateApplication::Get().GetGameViewport();
		return VP.IsValid() && (VP->HasUserFocus(UserIndex).IsSet() || VP->HasUserFocusedDescendants(UserIndex));
	}
	static bool IsActionKey(const FKey& K)
	{
		// Escape is left alone (it stops PIE); Tab (debug panel) too
		static const FKey Keys[] = {
			EKeys::SpaceBar, EKeys::Enter, EKeys::BackSpace,
			EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::W, EKeys::A, EKeys::S, EKeys::D,
			EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Left,
			EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right,
			EKeys::Gamepad_LeftStick_Up, EKeys::Gamepad_LeftStick_Down, EKeys::Gamepad_LeftStick_Left,
			EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_Special_Right };
		for (const FKey& X : Keys) if (K == X) return true;
		return false;
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuFirstPersonKey"); }
	TWeakObjectPtr<UDoborokuDiceTurnWidget> Widget;
};

namespace
{
	const TCHAR* const DTTexDir = TEXT("/Game/Doboroku/UI/DiceTurn/");
	constexpr float TopPad = 56.f;   // room above the panel for the effect
	// The delivered panel PNGs (480x120 = 4:1) were squashed vertically when they were cut out of the source atlas
	// (99_Source_Atlas: the turn panel is ~2.55:1 with its sparks, its frame 88.5% of that height; the CPU / result
	// panels ~3.45:1). Only the box a texture is drawn into decides its proportions (2026-09-25).
	// User choice 2026-09-25: every panel has the SAME frame, 401 x 128, so switching "your turn" -> "rolling" ->
	// "result" never changes the size. That costs a small distortion: the turn panel -8% tall, the others +10%.
	constexpr float PanelW = 401.f;
	constexpr float FrameH = 128.f;
	constexpr float TurnH = FrameH / 0.885f;          // 145 with the sparks above the frame
	constexpr float OtherH = FrameH;
	constexpr float UiScale = PanelW / 480.f;        // the overlay sizes below were tuned on a 480-wide panel
	constexpr float PanelH = TurnH;

	UTexture2D* LoadTex(const FString& Name)
	{
		return LoadObject<UTexture2D>(nullptr, *(FString(DTTexDir) + Name + TEXT(".") + Name));
	}
	bool GetBool(const UObject* O, FName N, bool& Out)
	{
		if (!O) return false;
		if (const FBoolProperty* P = FindFProperty<FBoolProperty>(O->GetClass(), N)) { Out = P->GetPropertyValue_InContainer(O); return true; }
		return false;
	}
	int32 GetInt(const UObject* O, FName N, int32 Def = 0)
	{
		if (!O) return Def;
		if (const FIntProperty* P = FindFProperty<FIntProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		return Def;
	}
	UObject* GetObj(const UObject* O, FName N)
	{
		if (!O) return nullptr;
		if (const FObjectPropertyBase* P = FindFProperty<FObjectPropertyBase>(O->GetClass(), N)) return P->GetObjectPropertyValue_InContainer(O);
		return nullptr;
	}
	/** Calls a Blueprint function without inputs; returns its first bool output (false if none). */
	bool CallBP(UObject* O, FName Func)
	{
		if (!O) return false;
		UFunction* F = O->FindFunction(Func);
		if (!F) return false;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		O->ProcessEvent(F, Buf);
		bool bOut = false;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (It->HasAnyPropertyFlags(CPF_OutParm))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { bOut = B->GetPropertyValue_InContainer(Buf); break; }
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return bOut;
	}
	FSlateBrush Brush(UTexture2D* T, const FLinearColor& Tint = FLinearColor::White)
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(PanelW, PanelH);
		B.DrawAs = ESlateBrushDrawType::Image;
		B.TintColor = FSlateColor(Tint);
		return B;
	}
	UCanvasPanelSlot* Place(UCanvasPanel* C, UWidget* W, float X, float Y, float Wd, float Ht)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f));
		S->SetOffsets(FMargin(X, Y, Wd, Ht));
		return S;
	}
	FLinearColor PlayerColor(int32 P)
	{
		switch (P)
		{
		case 1: return FLinearColor(0.85f, 0.05f, 0.04f);
		case 2: return FLinearColor(0.03f, 0.25f, 0.85f);
		case 3: return FLinearColor(0.95f, 0.60f, 0.0f);
		default: return FLinearColor(0.03f, 0.50f, 0.16f);
		}
	}
}

TSharedRef<SWidget> UDoborokuDiceTurnWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget) BuildTree();
	return Super::RebuildWidget();
}

void UDoborokuDiceTurnWidget::LoadTextures()
{
	if (TurnTex.Num() == 4) return;
	for (int32 P = 1; P <= 4; ++P)
	{
		TurnTex.Add(LoadTex(FString::Printf(TEXT("T_DT_Turn_%d"), P)));
		CPUTex.Add(LoadTex(FString::Printf(TEXT("T_DT_CPU_%d"), P)));
		ResultTex.Add(LoadTex(FString::Printf(TEXT("T_DT_Result_%d"), P)));
	}
	for (int32 D = 1; D <= 6; ++D) DiceTex.Add(LoadTex(FString::Printf(TEXT("T_DT_Dice_%d"), D)));
	EffectTurnTex = LoadTex(TEXT("T_DT_Effect_Turn"));
	EffectRollTex = LoadTex(TEXT("T_DT_Effect_Roll"));
}

void UDoborokuDiceTurnWidget::BuildTree()
{
	LoadTextures();
	RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("DiceTurnRoot"));
	WidgetTree->RootWidget = RootCanvas;

	// a mouse click must not move keyboard focus onto this button: Space/Enter would then hit the button
	// instead of the game (keyboard play "stopped working" after clicking the panel once)
	PanelButton = WidgetTree->ConstructWidget<UButton>(UDoborokuNoFocusButton::StaticClass(), TEXT("PanelButton"));
	Place(RootCanvas, PanelButton, 0.f, TopPad, PanelW, TurnH);
	PanelButton->OnClicked.AddDynamic(this, &UDoborokuDiceTurnWidget::OnPanelClicked);
	PanelButton->SetClickMethod(EButtonClickMethod::MouseDown);

	// the dice square and the number sit where the result art had them baked in
	DiceImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("DiceImage"));
	Place(RootCanvas, DiceImage, 188.f, TopPad, 90.f, 90.f);
	DiceImage->SetVisibility(ESlateVisibility::HitTestInvisible);

	NumberText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("NumberText"));
	Place(RootCanvas, NumberText, 290.f, TopPad, 64.f, 78.f);
	FSlateFontInfo Font = NumberText->GetFont();
	if (UFont* Roboto = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"))) Font.FontObject = Roboto;
	Font.TypefaceFontName = TEXT("Bold");
	Font.Size = 46;
	Font.OutlineSettings.OutlineSize = 3;
	Font.OutlineSettings.OutlineColor = FLinearColor::White;
	NumberText->SetFont(Font);
	NumberText->SetJustification(ETextJustify::Center);
	NumberText->SetVisibility(ESlateVisibility::HitTestInvisible);

	EffectImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("EffectImage"));
	Place(RootCanvas, EffectImage, PanelW - 150.f, 0.f, 120.f, 72.f);
	EffectImage->SetVisibility(ESlateVisibility::Collapsed);

	// first-person walk camera switch, in the free room above the panel's left half
	FPButton = WidgetTree->ConstructWidget<UButton>(UDoborokuNoFocusButton::StaticClass(), TEXT("FirstPersonButton"));
	Place(RootCanvas, FPButton, 4.f, 1.f, 262.f, 53.f);   // two lines (state / key hint) at 14 pt; ends above the panel (TopPad 56)
	FPButton->OnClicked.AddDynamic(this, &UDoborokuDiceTurnWidget::ToggleFirstPerson);
	FPButton->SetClickMethod(EButtonClickMethod::MouseDown);
	FPText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("FirstPersonText"));
	FPButton->SetContent(FPText);
	FSlateFontInfo FPFont = FPText->GetFont();
	if (UFont* Jp = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"))) { FPFont.FontObject = Jp; FPFont.TypefaceFontName = TEXT("Bold"); }
	FPFont.Size = 14;
	FPText->SetFont(FPFont);
	FPText->SetJustification(ETextJustify::Center);
	FPButton->SetVisibility(ESlateVisibility::Collapsed);
	LayoutPanel(EDiceTurnState::WaitingForRoll);
}

void UDoborokuDiceTurnWidget::LayoutPanel(EDiceTurnState S)
{
	// the bottom edge stays put; a taller panel grows upward
	const bool bTurn = S == EDiceTurnState::WaitingForRoll;
	const float H = bTurn ? TurnH : OtherH;
	const float W = PanelW;
	const float Top = TopPad + (TurnH - H);
	auto Set = [](UWidget* Wd, float X, float Y, float SW, float SH)
	{
		if (UCanvasPanelSlot* CS = Wd ? Cast<UCanvasPanelSlot>(Wd->Slot) : nullptr) CS->SetOffsets(FMargin(X, Y, SW, SH));
	};
	Set(PanelButton, 0.f, Top, W, H);
	// where the result art has its dice and number baked in (atlas: dice x 0.39 y 0.155, number x 0.60),
	// stretched with the art so the overlay covers the baked-in dice exactly
	Set(DiceImage, W * 0.392f, Top + H * 0.155f, W * 0.1875f, H * 0.647f);
	Set(NumberText, W * 0.604f, Top + H * 0.045f, W * 0.133f, H * 0.56f);
	Set(EffectImage, W * 0.6875f, Top - TopPad * UiScale, 120.f * UiScale, 72.f * UiScale);
}

void UDoborokuDiceTurnWidget::NativeConstruct()
{
	Super::NativeConstruct();
	LoadTextures();
	State = EDiceTurnState::Hidden;
	SetRenderOpacity(0.f);
	// never Collapsed: a collapsed widget stops ticking and could not come back; hidden = transparent + not clickable
	SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	if (PanelButton) PanelButton->SetVisibility(ESlateVisibility::HitTestInvisible);
	FPShownPlayer = FPShownOn = -1;
	if (!FPInput.IsValid() && FSlateApplication::IsInitialized())
	{
		FPInput = MakeShared<FDoborokuFirstPersonKeyInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(FPInput);
	}
	if (!PauseHint && GetOwningPlayer())
	{
		PauseHint = CreateWidget<UDoborokuPauseHintWidget>(GetOwningPlayer(), UDoborokuPauseHintWidget::StaticClass());
		if (PauseHint) PauseHint->AddToViewport(-1);   // below every board screen (explanations etc. use 0+)
	}
}

void UDoborokuDiceTurnWidget::NativeDestruct()
{
	if (AppliedCPUDilation > 0.f) { UGameplayStatics::SetGlobalTimeDilation(this, 1.f); AppliedCPUDilation = 0.f; }
	if (PauseHint) { PauseHint->RemoveFromParent(); PauseHint = nullptr; }
	if (FPInput.IsValid())
	{
		FPInput->Widget.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(FPInput);
		FPInput.Reset();
	}
	Super::NativeDestruct();
}

int32 UDoborokuDiceTurnWidget::FirstPersonTogglePlayer() const
{
	// the player whose turn is shown, if human; 0 = nobody to toggle (CPU turn, no game running)
	const UObject* P = GetObj(GetGS(), TEXT("DisplayedTurnPlayer"));
	if (!P) return 0;
	bool bCPU = false;
	GetBool(P, TEXT("IsCPUPlayer"), bCPU);
	return bCPU ? 0 : FMath::Clamp(GetInt(P, TEXT("PlayerNumber"), 1), 1, 4);
}

void UDoborokuDiceTurnWidget::ToggleFirstPerson()
{
	ToggleFirstPersonForUser(0);   // mouse clicks come from Slate user 0 (seat 1)
}

bool UDoborokuDiceTurnWidget::ToggleFirstPersonForUser(int32 UserIndex)
{
	// seat = Slate user + 1 (same mapping as QueuePadConfirm): only the shown player's own input may flip it
	const int32 P = FirstPersonTogglePlayer();
	UDoborokuFirstPersonSettings* S = UDoborokuFirstPersonSettings::Get(this);
	if (!P || !S || P != UserIndex + 1) return false;
	S->SetEnabled(P, !S->IsEnabled(P));
	UpdateFirstPersonToggle();
	return true;
}

void UDoborokuDiceTurnWidget::UpdateFirstPersonToggle()
{
	if (!FPButton || !FPText) return;
	const int32 P = FirstPersonTogglePlayer();
	const UDoborokuFirstPersonSettings* S = UDoborokuFirstPersonSettings::Get(this);
	const int32 On = (P && S && S->IsEnabled(P)) ? 1 : 0;
	// shown with the panel on a human's turn (the whole widget fades with the panel)
	const bool bShow = P && State != EDiceTurnState::Hidden;
	FPButton->SetVisibility(bShow ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	if (P == FPShownPlayer && On == FPShownOn) return;
	FPShownPlayer = P;
	FPShownOn = On;
	auto Rounded = [](const FLinearColor& Fill, const FLinearColor& Line)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(14.f, 14.f, 14.f, 14.f), FSlateColor(Line), 2.f);
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		return B;
	};
	const FLinearColor Fill = On ? FLinearColor(0.90f, 0.36f, 0.02f, 0.95f) : FLinearColor(0.010f, 0.020f, 0.055f, 0.82f);   // the plate of the key guide
	const FLinearColor Line(1.f, 1.f, 1.f, 0.92f);
	FButtonStyle St = FPButton->GetStyle();
	St.SetNormal(Rounded(Fill, Line));
	St.SetHovered(Rounded(Fill * 1.08f, Line));
	St.SetPressed(Rounded(Fill * 0.85f, Line));
	St.NormalPadding = FMargin(4.f, 2.f);
	St.PressedPadding = FMargin(4.f, 3.f, 4.f, 1.f);
	FPButton->SetStyle(St);
	FPText->SetColorAndOpacity(FSlateColor(FLinearColor::White));
	// same "pad button (keyboard key)" wording as the pause hint; printed Y on the Pro Controller = FaceButton_Top
	FPText->SetText(FText::FromString(On ? TEXT("目線カメラ：オン\nYボタン（Vキー）") : TEXT("目線カメラ：オフ\nYボタン（Vキー）")));
}

UObject* UDoborokuDiceTurnWidget::GetGS() const
{
	const UWorld* W = GetWorld();
	return W ? W->GetGameState() : nullptr;
}

bool UDoborokuDiceTurnWidget::IsPlayerPieceMoving(UObject* Player) const
{
	static TWeakObjectPtr<UClass> PieceClass;
	if (!PieceClass.IsValid()) PieceClass = LoadObject<UClass>(nullptr, TEXT("/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C"));
	if (!PieceClass.IsValid() || !Player) return false;
	TArray<AActor*> Pieces;
	UGameplayStatics::GetAllActorsOfClass(this, PieceClass.Get(), Pieces);
	for (AActor* A : Pieces)
		if (GetObj(A, TEXT("OwningPlayer")) == Player) { bool b = false; GetBool(A, TEXT("bIsMoving"), b); return b; }
	return false;
}

EDiceTurnState UDoborokuDiceTurnWidget::ComputeState(int32& OutPlayer, bool& bOutCPU, int32& OutDice) const
{
	UObject* GS = GetGS();
	UObject* P = GetObj(GS, TEXT("DisplayedTurnPlayer"));
	if (!GS || !P) return EDiceTurnState::Hidden;
	OutPlayer = FMath::Clamp(GetInt(P, TEXT("PlayerNumber"), 1), 1, 4);
	bOutCPU = false;
	GetBool(P, TEXT("IsCPUPlayer"), bOutCPU);
	OutDice = FMath::Clamp(GetInt(GS, TEXT("LastDiceValue"), 1), 1, 6);

	bool bDice = false, bConfirm = false, bStart = false;
	GetBool(GS, TEXT("bDiceStopPending"), bDice);
	GetBool(GS, TEXT("bMoveConfirmPending"), bConfirm);
	GetBool(GS, TEXT("bPieceMoveStartPending"), bStart);
	bMovingNow = false;
	if (bDice) return EDiceTurnState::Rolling;
	if (bConfirm || bStart) return EDiceTurnState::Result;
	// keep the rolled number on screen while the piece walks it (2026-09-22 request)
	if (IsPlayerPieceMoving(P)) { bMovingNow = true; return EDiceTurnState::Result; }

	UObject* MutableGS = GS;
	if (CallBP(MutableGS, TEXT("IsTurnInputBlocked"))) return EDiceTurnState::Hidden;   // walking, cell screens, cut-ins
	// the previous turn's "+2 ポイント / -3 コイン" still has to pop up: the rules unblock the turn a moment before the
	// popups take their own hold, so without this the next player's panel flashed in and out (2026-09-27 request)
	if (UDoborokuScorePopupWidget::IsBusy(GetWorld())) return EDiceTurnState::Hidden;
	if (bOutCPU) return EDiceTurnState::CPUWaiting;
	return CallBP(MutableGS, TEXT("CanHumanRoll")) ? EDiceTurnState::WaitingForRoll : EDiceTurnState::Hidden;
}

void UDoborokuDiceTurnWidget::SetPanelTexture(UTexture2D* Tex)
{
	if (!PanelButton) return;
	FButtonStyle S = PanelButton->GetStyle();
	S.SetNormal(Brush(Tex));
	S.SetHovered(Brush(Tex, FLinearColor(1.12f, 1.12f, 1.12f)));
	S.SetPressed(Brush(Tex, FLinearColor(0.85f, 0.85f, 0.85f)));
	S.SetDisabled(Brush(Tex));
	S.NormalPadding = FMargin(0.f);
	S.PressedPadding = FMargin(0.f);
	PanelButton->SetStyle(S);
}

void UDoborokuDiceTurnWidget::SetDiceFace(int32 Value)
{
	if (DiceImage && DiceTex.IsValidIndex(Value - 1) && DiceTex[Value - 1]) DiceImage->SetBrushFromTexture(DiceTex[Value - 1]);
	if (NumberText) NumberText->SetText(FText::AsNumber(Value));
}

void UDoborokuDiceTurnWidget::ApplyState(EDiceTurnState NewState, int32 Player, bool bCPU, int32 Dice)
{
	const bool bWasHidden = State == EDiceTurnState::Hidden;
	State = NewState;
	ShownPlayer = Player;
	bShownCPU = bCPU;
	ShownDice = Dice;
	StateTime = 0.f;
	if (NewState == EDiceTurnState::Hidden) { PanelButton->SetVisibility(ESlateVisibility::HitTestInvisible); return; }   // faded out in NativeTick

	SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	if (bWasHidden) SetRenderOpacity(0.f);
	const int32 I = Player - 1;
	const bool bResultArt = NewState == EDiceTurnState::Rolling || NewState == EDiceTurnState::Result;
	LayoutPanel(NewState);
	SetPanelTexture(NewState == EDiceTurnState::WaitingForRoll ? TurnTex[I].Get()
		: NewState == EDiceTurnState::CPUWaiting ? CPUTex[I].Get() : ResultTex[I].Get());
	DiceImage->SetVisibility(bResultArt ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	NumberText->SetVisibility(bResultArt ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	NumberText->SetColorAndOpacity(FSlateColor(PlayerColor(Player)));
	if (NewState == EDiceTurnState::Result) SetDiceFace(Dice);

	// only a human can press it: roll, stop the dice, or confirm the move
	bShownMoving = bMovingNow;
	const bool bClickable = !bCPU && !bMovingNow && (NewState == EDiceTurnState::WaitingForRoll || NewState == EDiceTurnState::Rolling || NewState == EDiceTurnState::Result);
	PanelButton->SetVisibility(bClickable ? ESlateVisibility::Visible : ESlateVisibility::HitTestInvisible);

	UTexture2D* Fx = NewState == EDiceTurnState::WaitingForRoll ? EffectTurnTex.Get() : NewState == EDiceTurnState::Rolling ? EffectRollTex.Get() : nullptr;
	if (Fx) EffectImage->SetBrushFromTexture(Fx);
	EffectImage->SetVisibility(Fx ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
}

void UDoborokuDiceTurnWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	// paused (pause menu): nothing may advance the game — no replayed pad press, no CPU auto-close timer
	const UWorld* PW = GetWorld();
	const bool bPaused = PW && PW->IsPaused();
	if (bPadConfirmQueued) { bPadConfirmQueued = false; if (!bPaused) ReplayPadConfirm(); }
	if (!PanelButton) return;
	// This HUD lives for the whole board game: if a closed screen took the keyboard focus with it, give the
	// focus back to the game viewport so keyboard input reaches the player's pawn again.
	if (FSlateApplication::IsInitialized() && !FSlateApplication::Get().GetUserFocusedWidget(0).IsValid())
	{
		FSlateApplication::Get().SetAllUserFocusToGameViewport();
	}
	CooldownLeft = FMath::Max(0.f, CooldownLeft - InDeltaTime);
	StateTime += InDeltaTime;

	UpdateFirstPersonHiding();
	UpdateCPUFastMode();
	if (!bPaused) UpdateRoundEndRescue(InDeltaTime);
	if (!bPaused) UDoborokuGameLibrary::WatchTurnCutin(GetWorld());
	// widget time is real time: follow the sped-up world so the CPU tile explanation closes in step
	if (!bPaused) UpdateCPUTileExplanation(InDeltaTime * (AppliedCPUDilation > 0.f ? AppliedCPUDilation : 1.f));
	UpdateFirstPersonToggle();

	int32 Player = 1, Dice = 1;
	bool bCPU = false;
	const EDiceTurnState S = ComputeState(Player, bCPU, Dice);
	// Debounce hiding: the game flags drop for a frame between walk legs, which made the panel blink and re-pop.
	// Leaving the result (or hiding) must persist for HideDelay before it is shown; rolling always wins at once.
	const bool bSettling = S != State && S != EDiceTurnState::Rolling
		&& (S == EDiceTurnState::Hidden || State == EDiceTurnState::Result);
	HideRequestTime = bSettling ? HideRequestTime + InDeltaTime : 0.f;
	if (!bSettling || HideRequestTime >= HideDelay)
	{
		if (S != State || (S != EDiceTurnState::Hidden && (Player != ShownPlayer || bCPU != bShownCPU)) || (S == EDiceTurnState::Result && Dice != ShownDice))
		{
			ApplyState(S, Player, bCPU, Dice);
		}
		else if (S == EDiceTurnState::Result && bMovingNow != bShownMoving)
		{
			// only the clickability changes when the piece starts/stops walking: no re-pop, no texture reset
			bShownMoving = bMovingNow;
			const bool bClickable = !bShownCPU && !bMovingNow;
			PanelButton->SetVisibility(bClickable ? ESlateVisibility::Visible : ESlateVisibility::HitTestInvisible);
		}
	}

	// fade in 0->1 with a small scale-up; fade out when hidden (spec §20)
	const float Target = State == EDiceTurnState::Hidden ? 0.f : 1.f;
	const float Step = FadeTime > 0.f ? InDeltaTime / FadeTime : 1.f;
	// FInterpConstantTo stops exactly at the target. The old "Target > Op ? +Step : -Step" stepped down whenever
	// Op == Target, so a fully shown panel pulsed 1.0 -> 0.93 -> 1.0 every other frame (with the scale below): the HUD shook.
	const float Op = FMath::Clamp(FMath::FInterpConstantTo(GetRenderOpacity(), Target, 1.f, Step), 0.f, 1.f);
	SetRenderOpacity(Op);
	float Scale = FMath::Lerp(0.95f, 1.f, Op);
	if (State == EDiceTurnState::Result && StateTime < 0.3f) Scale *= 1.f + 0.08f * FMath::Sin(PI * StateTime / 0.3f);   // small pop on the result
	SetRenderScale(FVector2D(Scale));
	SetRenderTransformPivot(FVector2D(0.f, 1.f));

	if (State == EDiceTurnState::Rolling)
	{
		FaceTimer -= InDeltaTime;
		if (FaceTimer <= 0.f)
		{
			FaceTimer = RollFaceInterval;
			RollingFace = (RollingFace + FMath::RandRange(1, 4)) % 6 + 1;
			SetDiceFace(RollingFace);
		}
	}
	// no wobble: the dice icon used to swing +-12 deg at ~5 Hz while rolling, which read as the HUD shaking
	if (DiceImage) DiceImage->SetRenderTransformAngle(0.f);

	if (EffectImage && EffectImage->GetVisibility() != ESlateVisibility::Collapsed)
	{
		EffectImage->SetRenderOpacity(0.8f + 0.2f * FMath::Sin(StateTime * 2.5f));   // slow glow, not a flicker
	}
}

void UDoborokuDiceTurnWidget::UpdateCPUTileExplanation(float Dt)
{
	// CPU turns advance on their own (2026-09-25): the tile explanation is shown for CPUTileExplanationTime, then
	// closed through the same GameMode function its button calls. Human turns still wait for the button.
	UObject* GS = GetGS();
	bool bOpen = false, bCPU = false;
	GetBool(GS, TEXT("bTileExplanationWidgetOpen"), bOpen);
	GetBool(GetObj(GS, TEXT("DisplayedTurnPlayer")), TEXT("IsCPUPlayer"), bCPU);
	if (!bOpen || !bCPU || CPUTileExplanationTime <= 0.f) { TileAutoTime = 0.f; return; }
	TileAutoTime += Dt;
	if (TileAutoTime >= CPUTileExplanationTime && TileAutoTime - Dt < CPUTileExplanationTime)
	{
		CallBP(UGameplayStatics::GetGameMode(this), TEXT("OnTileExplanationConfirmed"));
	}
}

void UDoborokuDiceTurnWidget::UpdateFirstPersonHiding()
{
	// During the 1P walk POV the camera sits inside the walking piece. Pieces share a cell 450 apart but are
	// ~840 wide, so leaving a cell the camera passes THROUGH the neighbours: their inside faces flicker and
	// change colour. Hide any other piece the POV camera is inside (or nearly), and show it again afterwards.
	static TWeakObjectPtr<UClass> PieceClass;
	if (!PieceClass.IsValid()) PieceClass = LoadObject<UClass>(nullptr, TEXT("/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C"));
	APlayerController* PC = GetOwningPlayer();
	AActor* ViewTarget = PC ? PC->GetViewTarget() : nullptr;
	const bool bPOV = ViewTarget && PieceClass.IsValid() && ViewTarget->IsA(PieceClass.Get());
	const FVector CamLoc = (PC && PC->PlayerCameraManager) ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	if (!bPOV && FirstPersonHidden.Num() == 0) return;   // nothing to hide or to show again: skip the actor search

	TArray<AActor*> Pieces;
	if (PieceClass.IsValid()) UGameplayStatics::GetAllActorsOfClass(this, PieceClass.Get(), Pieces);
	for (AActor* A : Pieces)
	{
		bool bWant = false;
		if (bPOV && A != ViewTarget)
		{
			// the visible mesh is offset inside the actor (2x2 slots), so measure from the idle mesh
			FVector At = A->GetActorLocation();
			if (const USceneComponent* Mesh = Cast<USceneComponent>(GetObj(A, TEXT("PieceIdleSkeletalMesh")))) At = Mesh->GetComponentLocation();
			bWant = FVector::Dist2D(At, CamLoc) < FirstPersonHideRadius;
		}
		const bool bHiddenByUs = FirstPersonHidden.Contains(A);
		if (bWant && !bHiddenByUs) { A->SetActorHiddenInGame(true); FirstPersonHidden.Add(A); }
		else if (!bWant && bHiddenByUs) { A->SetActorHiddenInGame(false); FirstPersonHidden.Remove(A); }
	}
	for (auto It = FirstPersonHidden.CreateIterator(); It; ++It) if (!It->IsValid()) It.RemoveCurrent();
}

bool UDoborokuDiceTurnWidget::QueuePadConfirm(int32 UserIndex)
{
	UObject* GS = GetGS();
	if (!GS) return false;
	bool bExplain = false;
	GetBool(GS, TEXT("bGameStartExplanationActive"), bExplain);
	const UObject* P = GetObj(GS, TEXT("DisplayedTurnPlayer"));
	bool bCPU = true;
	GetBool(P, TEXT("IsCPUPlayer"), bCPU);
	const bool bOwnTurn = P && !bCPU && GetInt(P, TEXT("PlayerNumber")) == UserIndex + 1;
	// on a CPU's turn any human may skip its tile explanation (and nothing else)
	bool bTile = false;
	GetBool(GS, TEXT("bTileExplanationPending"), bTile);
	const bool bCPUTile = P && bCPU && bTile;
	if (!bOwnTurn && !bExplain && !bCPUTile) return false;
	// a menu / quiz on screen takes this press itself (its input processor runs after ours); player 1's pad never
	// reaches the pawn then either, so neither may the replay
	if (IsPadMenuOpen()) return false;
	bPadConfirmQueued = true;
	PadConfirmPlayer = bExplain ? -1 : (bOwnTurn ? UserIndex + 1 : -2);
	return true;
}

bool UDoborokuDiceTurnWidget::IsQuizOnScreen() const
{
	for (TObjectIterator<UDoborokuQuizTurnWidget> It; It; ++It)
	{
		const UDoborokuQuizTurnWidget* Q = *It;
		if (Q->GetWorld() != GetWorld() || !Q->GetCachedWidget().IsValid()) continue;
		for (UObject* O = Q->GetOuter(); O; O = O->GetOuter())
			if (const UUserWidget* Owner = Cast<UUserWidget>(O)) { if (Owner->IsInViewport() && Owner->IsVisible()) return true; break; }
	}
	return false;
}

bool UDoborokuDiceTurnWidget::AcceptsInputFrom(int32 UserIndex) const
{
	const UObject* GS = GetGS();
	if (!GS) return true;
	bool bExplain = false;
	GetBool(GS, TEXT("bGameStartExplanationActive"), bExplain);
	if (bExplain) return true;
	const UObject* P = GetObj(GS, TEXT("DisplayedTurnPlayer"));
	if (!P) return true;                 // title / setup screens, before the first turn
	bool bCPU = false;
	GetBool(P, TEXT("IsCPUPlayer"), bCPU);
	if (bCPU) return true;               // only the tile explanation takes input then (the rest is gated by CanHumanRoll)
	if (GetInt(P, TEXT("PlayerNumber")) == UserIndex + 1) return true;
	return IsQuizOnScreen();             // everybody answers the quiz with their own pad
}

bool UDoborokuDiceTurnWidget::AcceptsMouse() const
{
	if (AcceptsInputFrom(0)) return true;
	bool bSettings = false;
	GetBool(GetOwningPlayerPawn(), TEXT("bSettingsVisible"), bSettings);
	return bSettings;
}

bool UDoborokuDiceTurnWidget::IsPadMenuOpen() const
{
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		const UUserWidget* W = *It;
		if (W->GetWorld() != GetWorld() || !W->GetCachedWidget().IsValid()) continue;
		if (W->IsA<UDoborokuMasuMenu>() || W->IsA<UDoborokuConstructionMenuWidget>() || W->IsA<UDoborokuPadMenuWidget>()
			|| W->IsA<UDoborokuQuizTurnWidget>()) return true;
	}
	return false;
}

void UDoborokuDiceTurnWidget::ReplayPadConfirm()
{
	// the same handler player 1's SpaceBar / pad A runs, so every step of the confirm chain behaves identically
	APawn* Pawn = GetOwningPlayerPawn();
	if (!Pawn) return;
	// still the same situation as when the button was pressed (the turn may have moved on in between)
	UObject* GS = GetGS();
	bool bExplain = false;
	GetBool(GS, TEXT("bGameStartExplanationActive"), bExplain);
	const UObject* Shown = GetObj(GS, TEXT("DisplayedTurnPlayer"));
	if (PadConfirmPlayer == -1 && !bExplain) return;
	if (PadConfirmPlayer == -2)
	{
		bool bCPU = false, bTile = false;
		GetBool(Shown, TEXT("IsCPUPlayer"), bCPU);
		GetBool(GS, TEXT("bTileExplanationPending"), bTile);
		if (!Shown || !bCPU || !bTile) return;
	}
	if (PadConfirmPlayer > 0 && (!Shown || GetInt(Shown, TEXT("PlayerNumber")) != PadConfirmPlayer)) return;
	for (TFieldIterator<UFunction> It(Pawn->GetClass()); It; ++It)
	{
		UFunction* F = *It;
		if (!F->GetName().StartsWith(TEXT("InpActEvt_SpaceBar_"))) continue;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> P(F); P && P->HasAnyPropertyFlags(CPF_Parm); ++P)
		{
			P->InitializeValue_InContainer(Buf);
			if (const FStructProperty* S = CastField<FStructProperty>(*P))
				if (S->Struct == FKey::StaticStruct()) *S->ContainerPtrToValuePtr<FKey>(Buf) = EKeys::SpaceBar;
		}
		Pawn->ProcessEvent(F, Buf);
		for (TFieldIterator<FProperty> P(F); P && P->HasAnyPropertyFlags(CPF_Parm); ++P) P->DestroyValue_InContainer(Buf);
		return;
	}
}

void UDoborokuDiceTurnWidget::OnPanelClicked()
{
	if (CooldownLeft > 0.f || bShownCPU || bShownMoving) return;
	CooldownLeft = ClickCooldown;
	UObject* GS = GetGS();
	switch (State)
	{
	case EDiceTurnState::WaitingForRoll: CallBP(GS, TEXT("RequestHumanRoll")); break;
	case EDiceTurnState::Rolling:        CallBP(GS, TEXT("RequestStopDice")); break;
	case EDiceTurnState::Result:         CallBP(GS, TEXT("RequestConfirmMove")); break;
	default: break;
	}
}

void UDoborokuDiceTurnWidget::UpdateRoundEndRescue(float Dt)
{
	// 7-turn mode: when the last player of the final round lands on a minigame, TakeTurn has already decided the
	// game end (RunRoundEndSequence -> OnGameEnd) but the minigame level trip wins, and after the return the turn
	// index sits past the end of ActiveTurnOrder with nothing left to call the game end: the board just stops
	// (autoplay 2026-09-29). If every turn of the round is used up, nothing blocks the turn and the game has not
	// ended, run the round end again (it ends the game or starts the next round).
	UObject* GS = GetGS();
	bool bEnded = true, bEndPending = false;
	GetBool(GS, TEXT("TurnResultGameEnded"), bEnded);
	GetBool(GS, TEXT("bGameEndPending"), bEndPending);
	int32 Active = 0;
	if (GS)
		if (const FArrayProperty* AP = FindFProperty<FArrayProperty>(GS->GetClass(), TEXT("ActiveTurnOrder")))
			Active = FScriptArrayHelper(AP, AP->ContainerPtrToValuePtr<void>(GS)).Num();
	const bool bStuck = GS && !bEnded && !bEndPending && Active > 0 && GetInt(GS, TEXT("CurrentTurnIndex")) >= Active
		&& !CallBP(GS, TEXT("IsTurnInputBlocked"));
	RoundEndStuckTime = bStuck ? RoundEndStuckTime + Dt : 0.f;
	if (RoundEndStuckTime < 1.5f) return;
	RoundEndStuckTime = 0.f;
	UE_LOG(LogTemp, Warning, TEXT("DiceTurn: turn index past the round's end with no game end -> RunRoundEndSequence"));
	CallBP(GS, TEXT("RunRoundEndSequence"));
}

void UDoborokuDiceTurnWidget::UpdateCPUFastMode()
{
	const UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this);
	UObject* GS = GetGS();
	bool bCPU = false;
	UObject* Shown = GetObj(GS, TEXT("DisplayedTurnPlayer"));
	GetBool(Shown, TEXT("IsCPUPlayer"), bCPU);
	// humans answer the quiz / post-goal quiz even on a CPU's turn: keep those at normal speed (the quiz timer
	// and the CPU answers start when the quiz screen appears, so the walk to a quiz cell may still be sped up)
	// bPostGoalQuizQueued is NOT a reason: it is raised when the round's last player rolls, so it covered that
	// player's whole walk + cell event and the last CPU of every late-game round ran at normal speed (2026-09-28)
	bool bQuizVis = false, bPostPending = false;
	GetBool(GS, TEXT("bQuizWidgetVisible"), bQuizVis);
	GetBool(GS, TEXT("bPostGoalQuizPending"), bPostPending);
	// the human players' turns have their own switch and speed (pause menu, 2026-09-28)
	const bool bNoQuiz = !bQuizVis && !bPostPending;
	const bool bCPUWant = M && M->bEnabled && bCPU && bNoQuiz;
	const bool bHumanWant = M && M->bHumanEnabled && Shown && !bCPU && bNoQuiz;
	const bool bWant = bCPUWant || bHumanWant;
	const float Want = bCPUWant ? M->CPUSpeedScale : (bHumanWant ? M->HumanSpeedScale : 0.f);
	if (FMath::IsNearlyEqual(Want, AppliedCPUDilation)) return;
	UGameplayStatics::SetGlobalTimeDilation(this, bWant ? Want : 1.f);
	AppliedCPUDilation = Want;
}
