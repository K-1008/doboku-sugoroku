#include "DoborokuConstructionMenuWidget.h"
#include "DoborokuReflection.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/PanelWidget.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "InputCoreTypes.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"

using namespace DoborokuRefl;

class FDoborokuMenuPadInput : public IInputProcessor
{
public:
	explicit FDoborokuMenuPadInput(UDoborokuConstructionMenuWidget* W) : Widget(W) {}
	virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { UDoborokuConstructionMenuWidget* W = Widget.Get(); return W && W->HandleMenuKey(E.GetKey()); }
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuConstructionMenu"); }
	TWeakObjectPtr<UDoborokuConstructionMenuWidget> Widget;
};

namespace
{
	const TCHAR* const CM2Dir = TEXT("/Game/Doboroku/UI/ConstructionV2/");
	const TCHAR* const CM2Fac[5] = { TEXT("Road"), TEXT("Levee"), TEXT("Bridge"), TEXT("Sewage"), TEXT("Dam") };
	const TCHAR* const CM2State[4] = { TEXT("Normal"), TEXT("Selected"), TEXT("Done"), TEXT("Short") };
	const TCHAR* const CM2Act[4] = { TEXT("Decide"), TEXT("Quit"), TEXT("Back"), TEXT("Nothing") };

	// The art's real pixel sizes. Reading them from the texture is unsafe: while a texture is still compiling in the
	// editor GetSizeX/Y return a small placeholder and the whole menu came out tiny (2026-09-22).
	const float CM2CardW[2][4] = { { 362, 374, 363, 358 }, { 364, 374, 365, 359 } };
	const float CM2CardH[2][5] = { { 112, 111, 110, 116, 113 }, { 123, 122, 121, 129, 121 } };
	const FVector2D CM2ActSize[2][4] = { { {243, 83}, {225, 83}, {218, 84}, {356, 84} }, { {254, 77}, {218, 77}, {203, 77}, {345, 77} } };
	const FVector2D CM2Header[2] = { {794, 137}, {714, 126} };
	const FVector2D CM2Icon[2] = { {147, 148}, {146, 150} };
	const FVector2D CM2Status[2] = { {683, 64}, {627, 65} };
	// the three empty boxes baked into each status bar: x from, x to
	const FVector2D CM2Boxes[2][3] = { { {100, 170}, {317, 387}, {552, 622} }, { {89, 148}, {279, 347}, {503, 572} } };

	// card grid (column, row): left 道路舗装 / 堤防 / 橋, right 下水処理場 / ダム, bottom row やめる / 何もしない
	const FIntPoint CM2Grid[7] = { {0, 0}, {0, 1}, {0, 2}, {1, 0}, {1, 1}, {1, 3}, {0, 3} };

	UTexture2D* CM2Tex(const FString& N) { return LoadObject<UTexture2D>(nullptr, *(FString(CM2Dir) + N + TEXT(".") + N)); }
	FSlateBrush CM2Brush(UTexture2D* T, const FVector2D& Size, const FLinearColor& Tint = FLinearColor::White)
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = Size;
		B.DrawAs = ESlateBrushDrawType::Image;
		B.TintColor = FSlateColor(Tint);
		return B;
	}
	UCanvasPanelSlot* CM2Place(UCanvasPanel* C, UWidget* W, float X, float Y, float Wd, float Ht)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.5f, 0.5f));   // positioned from the screen centre
		S->SetOffsets(FMargin(X, Y, Wd, Ht));
		return S;
	}
	void CM2Move(UWidget* W, float X, float Y, float Wd, float Ht)
	{
		if (UCanvasPanelSlot* S = W ? Cast<UCanvasPanelSlot>(W->Slot) : nullptr) S->SetOffsets(FMargin(X, Y, Wd, Ht));
	}
	void CM2SetButton(UButton* B, UTexture2D* T, const FVector2D& Size)
	{
		FButtonStyle S = B->GetStyle();
		S.SetNormal(CM2Brush(T, Size));
		S.SetHovered(CM2Brush(T, Size, FLinearColor(1.08f, 1.08f, 1.08f)));
		S.SetPressed(CM2Brush(T, Size, FLinearColor(0.85f, 0.85f, 0.85f)));
		S.SetDisabled(CM2Brush(T, Size));
		S.NormalPadding = FMargin(0.f);
		S.PressedPadding = FMargin(0.f);
		B->SetStyle(S);
	}
	FLinearColor CM2SeatColor(int32 P)
	{
		switch (P)
		{
		case 1: return FLinearColor(0.85f, 0.05f, 0.04f);
		case 2: return FLinearColor(0.03f, 0.25f, 0.85f);
		case 3: return FLinearColor(0.85f, 0.50f, 0.0f);
		default: return FLinearColor(0.03f, 0.45f, 0.15f);
		}
	}
	UTextBlock* CM2Text(UWidgetTree* Tree, FName Name, int32 Size)
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
		FSlateFontInfo F = T->GetFont();
		if (UFont* R = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"))) F.FontObject = R;
		F.TypefaceFontName = TEXT("Bold");
		F.Size = Size;
		T->SetFont(F);
		T->SetJustification(ETextJustify::Center);
		T->SetColorAndOpacity(FSlateColor(FLinearColor(0.25f, 0.13f, 0.05f)));
		T->SetVisibility(ESlateVisibility::HitTestInvisible);
		return T;
	}

	// layout (pixels from the screen centre, 1920x1080 reference)
	const float CM2IconX = -660.f, CM2IconY = -352.f, CM2HeadX = -525.f, CM2HeadY = -338.f;
	const float CM2StatX = -420.f, CM2StatY = -190.f;
	const float CM2RowY0 = -108.f, CM2RowStep = 156.f, CM2ColGap = 30.f;
	const float CM2ActY = 402.f, CM2ActGap = 40.f;
}

TSharedRef<SWidget> UDoborokuConstructionMenuWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget) BuildTree();
	return Super::RebuildWidget();
}

void UDoborokuConstructionMenuWidget::LoadTextures()
{
	if (CardTex.Num() == 40) return;
	CardTex.Reset();
	ActionTex.Reset();
	const TCHAR* Pre[2] = { TEXT("T_CM2_"), TEXT("T_UG_") };
	for (int32 M = 0; M < 2; ++M)
		for (int32 F = 0; F < 5; ++F)
			for (int32 S = 0; S < 4; ++S) CardTex.Add(CM2Tex(FString::Printf(TEXT("%s%s_%s"), Pre[M], CM2Fac[F], CM2State[S])));
	for (int32 M = 0; M < 2; ++M)
		for (int32 A = 0; A < 4; ++A) ActionTex.Add(CM2Tex(FString::Printf(TEXT("%sBtn_%s"), Pre[M], CM2Act[A])));
	HeadTex = { CM2Tex(TEXT("T_CM2_Header")), CM2Tex(TEXT("T_UG_Header")), CM2Tex(TEXT("T_CM2_Icon")), CM2Tex(TEXT("T_UG_Icon")),
		CM2Tex(TEXT("T_CM2_Status")), CM2Tex(TEXT("T_UG_Status")) };
}

void UDoborokuConstructionMenuWidget::BuildTree()
{
	LoadTextures();
	RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("ConstructionRoot"));
	WidgetTree->RootWidget = RootCanvas;

	// dims the board behind the menu (also swallows clicks meant for the board)
	UImage* Dim = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("DimBackground"));
	UCanvasPanelSlot* DS = RootCanvas->AddChildToCanvas(Dim);
	DS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	DS->SetOffsets(FMargin(0.f));
	Dim->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr, TEXT("/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture")));
	Dim->SetColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, DimOpacity));

	HeaderImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("HeaderImage"));
	CM2Place(RootCanvas, HeaderImage, CM2HeadX, CM2HeadY, 794.f, 137.f);
	IconImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("ConstructionIcon"));
	CM2Place(RootCanvas, IconImage, CM2IconX, CM2IconY, 150.f, 150.f);
	StatusImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("StatusBar"));
	CM2Place(RootCanvas, StatusImage, CM2StatX, CM2StatY, 683.f, 64.f);
	PlayerText = CM2Text(WidgetTree, TEXT("PlayerText"), 24);
	CM2Place(RootCanvas, PlayerText, 0.f, 0.f, 10.f, 10.f);
	PointText = CM2Text(WidgetTree, TEXT("PointText"), 24);
	CM2Place(RootCanvas, PointText, 0.f, 0.f, 10.f, 10.f);
	CoinText = CM2Text(WidgetTree, TEXT("CoinText"), 24);
	CM2Place(RootCanvas, CoinText, 0.f, 0.f, 10.f, 10.f);

	Cards.Reset();
	for (int32 I = 0; I < 5; ++I)
	{
		UButton* B = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), *FString::Printf(TEXT("FacilityRow%d"), I));
		CM2Place(RootCanvas, B, 0.f, 0.f, 10.f, 10.f);
		B->OnClicked.AddDynamic(this, &UDoborokuConstructionMenuWidget::OnAnyClicked);
		Cards.Add(B);
	}
	Actions.Reset();
	const TCHAR* ActNames[4] = { TEXT("ConfirmButton"), TEXT("CancelButton"), TEXT("BackButton"), TEXT("DoNothingButton") };
	for (int32 A = 0; A < 4; ++A)
	{
		UButton* B = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), ActNames[A]);
		CM2Place(RootCanvas, B, 0.f, 0.f, 10.f, 10.f);
		B->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		B->OnClicked.AddDynamic(this, &UDoborokuConstructionMenuWidget::OnAnyClicked);
		Actions.Add(B);
	}
	ShownState.Init(-1, 5);
}

UObject* UDoborokuConstructionMenuWidget::GetGS() const
{
	const UWorld* W = GetWorld();
	return W ? W->GetGameState() : nullptr;
}

void UDoborokuConstructionMenuWidget::ApplyMode()
{
	const int32 M = bUpgrade ? 1 : 0;
	HeaderImage->SetBrush(CM2Brush(HeadTex[M], CM2Header[M]));
	CM2Move(HeaderImage, CM2HeadX, CM2HeadY + (137.f - CM2Header[M].Y) * 0.5f, CM2Header[M].X, CM2Header[M].Y);
	IconImage->SetBrush(CM2Brush(HeadTex[2 + M], CM2Icon[M]));
	// the build header art already has the crane icon drawn in; only the grade-up title needs the separate icon
	IconImage->SetVisibility(bUpgrade ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	CM2Move(HeaderImage, bUpgrade ? CM2HeadX : CM2HeadX - 110.f, CM2HeadY + (137.f - CM2Header[M].Y) * 0.5f, CM2Header[M].X, CM2Header[M].Y);
	StatusImage->SetBrush(CM2Brush(HeadTex[4 + M], CM2Status[M]));
	CM2Move(StatusImage, CM2StatX, CM2StatY, CM2Status[M].X, CM2Status[M].Y);
	UTextBlock* Texts[3] = { PlayerText, PointText, CoinText };
	for (int32 I = 0; I < 3; ++I)
		CM2Move(Texts[I], CM2StatX + CM2Boxes[M][I].X, CM2StatY + 12.f, CM2Boxes[M][I].Y - CM2Boxes[M][I].X, 40.f);

	float X = 0.f;
	for (int32 A = 0; A < 4; ++A) X += CM2ActSize[M][A].X;
	X = -(X + CM2ActGap * 3.f) * 0.5f;
	for (int32 A = 0; A < 4; ++A)
	{
		CM2SetButton(Actions[A], ActionTex[M * 4 + A], CM2ActSize[M][A]);
		CM2Move(Actions[A], X, CM2ActY, CM2ActSize[M][A].X, CM2ActSize[M][A].Y);
		X += CM2ActSize[M][A].X + CM2ActGap;
	}
	ShownState.Init(-1, 5);
}

void UDoborokuConstructionMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();
	LoadTextures();
	UObject* GS = GetGS();
	bActive = GS != nullptr;
	if (!bActive) { SetVisibility(ESlateVisibility::Collapsed); return; }
	bUpgrade = GetBool(GS, TEXT("bConstructionUpgradeMode"));
	// hide the old panel's own contents (everything else inside the owning WBP_ConstructionChoice)
	if (UPanelWidget* P = Cast<UPanelWidget>(GetParent()))
		for (int32 I = 0; I < P->GetChildrenCount(); ++I)
			if (P->GetChildAt(I) != this) P->GetChildAt(I)->SetVisibility(ESlateVisibility::Collapsed);
	SetVisibility(ESlateVisibility::Visible);
	ApplyMode();
	SelectedIndex = 5;
	for (int32 I = 0; I < 5; ++I) if (IsSelectable(I)) { SelectedIndex = I; break; }
	SetIsFocusable(true);
	SetKeyboardFocus();
	Refresh();
	if (!Input.IsValid() && FSlateApplication::IsInitialized())
	{
		Input = MakeShared<FDoborokuMenuPadInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Input);
	}
}

void UDoborokuConstructionMenuWidget::NativeDestruct()
{
	if (Input.IsValid())
	{
		Input->Widget.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Input);
		Input.Reset();
	}
	Super::NativeDestruct();
}

int32 UDoborokuConstructionMenuWidget::CardState(int32 Index) const
{
	UObject* GS = GetGS();
	const bool bDone = bUpgrade ? GetStructArrayBool(GS, TEXT("MajorConstructionStates"), Index, TEXT("IsUpgraded"))
		: GetStructArrayBool(GS, TEXT("MajorConstructionStates"), Index, TEXT("IsBuilt"));
	if (bDone) return 2;   // 建設済み / 強化済み wins
	bool bSelectable = false;
	Call(GS, TEXT("GetConstructionOptionInfo"), { Index }, {}, &bSelectable);
	if (!bSelectable) return 3;   // コイン不足
	return SelectedIndex == Index ? 1 : 0;
}

bool UDoborokuConstructionMenuWidget::IsSelectable(int32 Index) const
{
	if (Index >= 5) return true;
	const int32 S = CardState(Index);
	return S == 0 || S == 1;
}

void UDoborokuConstructionMenuWidget::Refresh()
{
	UObject* GS = GetGS();
	UObject* P = GetObj(GS, TEXT("ConstructionChoicePlayer"));
	const int32 Seat = GetInt(P, TEXT("PlayerNumber"), 1);
	int32 Points = 0;
	Call(GS, TEXT("GetTotalTownPoints"), {}, { P }, nullptr, &Points);
	PlayerText->SetText(FText::FromString(FString::Printf(TEXT("%dP"), Seat)));
	PlayerText->SetColorAndOpacity(FSlateColor(CM2SeatColor(Seat)));
	PointText->SetText(FText::AsNumber(Points));
	CoinText->SetText(FText::AsNumber(GetInt(P, TEXT("Coins"))));

	const int32 M = bUpgrade ? 1 : 0;
	for (int32 I = 0; I < 5; ++I)
	{
		const int32 St = CardState(I);
		if (ShownState[I] == St) continue;
		ShownState[I] = St;
		const FVector2D Sz(CM2CardW[M][St] * RowScale, CM2CardH[M][I] * RowScale);
		CM2SetButton(Cards[I], CardTex[M * 20 + I * 4 + St], Sz);
		// all states share the card's right edge (the 選択中 art is wider: its arrow sticks out on the left)
		const FIntPoint G = CM2Grid[I];
		const float Right = G.X == 0 ? -CM2ColGap : CM2ColGap + 374.f * RowScale;
		CM2Move(Cards[I], Right - Sz.X, CM2RowY0 + G.Y * CM2RowStep, Sz.X, Sz.Y);
	}
	// the cursor on やめる / 何もしない: that button grows a little and pulses (no separate "selected" art)
	for (int32 A = 0; A < 4; ++A)
	{
		const bool bSel = (A == 1 && SelectedIndex == 6) || (A == 3 && SelectedIndex == 5);
		Actions[A]->SetRenderScale(FVector2D(bSel ? 1.1f + 0.03f * FMath::Sin(Pulse * 6.f) : 1.f));
		Actions[A]->SetColorAndOpacity(bSel ? FLinearColor(1.15f, 1.15f, 0.9f) : FLinearColor::White);
	}
}

void UDoborokuConstructionMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!bActive || bDecided) return;
	Pulse += InDeltaTime;
	for (int32 I = 0; I < Cards.Num(); ++I)
		if (Cards[I] && Cards[I]->IsHovered() && IsSelectable(I)) SelectedIndex = I;   // the mouse moves the cursor too
	if (Actions[1]->IsHovered()) SelectedIndex = 6;
	if (Actions[3]->IsHovered()) SelectedIndex = 5;
	Refresh();
}

void UDoborokuConstructionMenuWidget::Move(int32 DCol, int32 DRow)
{
	const FIntPoint C = CM2Grid[FMath::Clamp(SelectedIndex, 0, 6)];
	if (DCol != 0)
	{
		// the other column: the selectable item nearest to the current row (done / coin-short are skipped)
		const int32 TX = (C.X + DCol + 2) % 2;
		int32 Best = -1, BestD = 99;
		for (int32 I = 0; I < 7; ++I)
			if (CM2Grid[I].X == TX && IsSelectable(I) && FMath::Abs(CM2Grid[I].Y - C.Y) < BestD) { Best = I; BestD = FMath::Abs(CM2Grid[I].Y - C.Y); }
		if (Best >= 0) { SelectedIndex = Best; Refresh(); }
		return;
	}
	for (int32 Step = 1; Step <= 4; ++Step)
	{
		const FIntPoint T(C.X, (C.Y + DRow * Step + 8) % 4);
		for (int32 I = 0; I < 7; ++I)
			if (CM2Grid[I] == T && IsSelectable(I)) { SelectedIndex = I; Refresh(); return; }
	}
}

void UDoborokuConstructionMenuWidget::Back()
{
	for (int32 I = 0; I < 5; ++I) if (IsSelectable(I)) { SelectedIndex = I; Refresh(); return; }
}

void UDoborokuConstructionMenuWidget::Decide(int32 Index)
{
	if (bDecided || !IsSelectable(Index)) return;
	bDecided = true;
	Call(GetGS(), TEXT("SubmitConstructionChoice"), { Index >= 5 ? -1 : Index });
	// close the owning WBP_ConstructionChoice exactly like its own buttons did
	for (UObject* O = GetOuter(); O; O = O->GetOuter())
		if (UUserWidget* W = Cast<UUserWidget>(O)) { if (W != this) { W->RemoveFromParent(); return; } }
	RemoveFromParent();
}

void UDoborokuConstructionMenuWidget::OnAnyClicked()
{
	for (int32 I = 0; I < Cards.Num(); ++I)
		if (Cards[I] && Cards[I]->IsHovered())
		{
			if (!IsSelectable(I)) return;
			if (SelectedIndex == I) Decide(I); else { SelectedIndex = I; Refresh(); }
			return;
		}
	if (Actions[0]->IsHovered()) { Decide(SelectedIndex); return; }
	if (Actions[1]->IsHovered()) { Decide(6); return; }
	if (Actions[2]->IsHovered()) { Back(); return; }
	if (Actions[3]->IsHovered()) { Decide(5); return; }
	Decide(SelectedIndex);   // a focused button activated from the keyboard / gamepad
}

bool UDoborokuConstructionMenuWidget::HandleMenuKey(const FKey& K)
{
	if (!bActive || bDecided || !IsVisible()) return false;
	if (K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) { Move(0, -1); return true; }
	if (K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) { Move(0, 1); return true; }
	if (K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left) { Move(-1, 0); return true; }
	if (K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right) { Move(1, 0); return true; }
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Decide(SelectedIndex); return true; }
	if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { Back(); return true; }
	return false;
}

FReply UDoborokuConstructionMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	return HandleMenuKey(InKeyEvent.GetKey()) ? FReply::Handled() : Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}
