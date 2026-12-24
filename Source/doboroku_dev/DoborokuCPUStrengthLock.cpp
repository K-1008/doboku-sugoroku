#include "DoborokuCPUStrengthLock.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/Image.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"

namespace
{
	// the CPU card of WBP_PlayerSetup (everything but its background Card2BG, which stays as it is)
	const TCHAR* const CSLDimmed[] = { TEXT("IMG_CPUHeader"), TEXT("TXT_CPUDesc"), TEXT("CPUValueDepth"), TEXT("CPUValueBG"),
		TEXT("TXT_CPUValue"), TEXT("TXT_CPUCaption"), TEXT("Btn_CPULeft"), TEXT("Btn_CPURight"), TEXT("Btn_CPUEasy2"),
		TEXT("Btn_CPUNormal2"), TEXT("Btn_CPUHard2") };
	const TCHAR* const CSLButtons[] = { TEXT("Btn_CPULeft"), TEXT("Btn_CPURight"), TEXT("Btn_CPUEasy2"), TEXT("Btn_CPUNormal2"),
		TEXT("Btn_CPUHard2") };
}

TSharedRef<SWidget> UDoborokuCPUStrengthLock::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* C = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("LockRoot"));
		WidgetTree->RootWidget = C;
		NoteBox = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("NoteBox"));
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(FLinearColor(0.02f, 0.03f, 0.06f, 0.82f));
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(18, 18, 18, 18), FSlateColor(FLinearColor(1.f, 0.85f, 0.3f, 1.f)), 3.f);
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		NoteBox->SetBrush(B);
		NoteBox->SetPadding(FMargin(28.f, 18.f));
		NoteBox->SetHorizontalAlignment(HAlign_Center);
		NoteBox->SetVerticalAlignment(VAlign_Center);
		UCanvasPanelSlot* S = C->AddChildToCanvas(NoteBox);
		// centre of the CPU card (Card2BG spans x 0.515..0.98, y 0.35..0.86 of the screen)
		S->SetAnchors(FAnchors(0.7475f, 0.615f));
		S->SetAlignment(FVector2D(0.5f, 0.5f));
		S->SetAutoSize(true);
		NoteText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("NoteText"));
		FSlateFontInfo F;
		F.FontObject = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
		F.TypefaceFontName = TEXT("Bold");
		F.Size = 26;
		NoteText->SetFont(F);
		NoteText->SetJustification(ETextJustify::Center);
		NoteText->SetColorAndOpacity(FSlateColor(FLinearColor::White));
		NoteText->SetText(FText::FromString(TEXT("4人で あそぶときは\nCPUは いません")));
		NoteBox->SetContent(NoteText);
		NoteBox->SetVisibility(ESlateVisibility::Collapsed);
	}
	return Super::RebuildWidget();
}

void UDoborokuCPUStrengthLock::NativeConstruct()
{
	Super::NativeConstruct();
	bSlotSet = false;   // the slot layout is set on the first tick: during construct the Slate slot does not exist yet (ensure)
	SetVisibility(ESlateVisibility::HitTestInvisible);   // never takes a click away from the screen
	Applied = -1;
}

void UDoborokuCPUStrengthLock::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!bSlotSet)
	{
		bSlotSet = true;
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Slot))
		{
			S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
			S->SetOffsets(FMargin(0.f));
			S->SetZOrder(50);
		}
	}
	const UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	if (!Owner) return;
	const FIntProperty* P = FindFProperty<FIntProperty>(Owner->GetClass(), TEXT("SelectedHumanCount"));
	if (!P) return;
	if (HeadButtons.Num() == 0) MakeHeadButtons();
	const int32 Heads = P->GetPropertyValue_InContainer(Owner);
	if (Heads != ShownHeads)
	{
		ShownHeads = Heads;
		for (int32 I = 0; I < HeadButtons.Num(); ++I) if (HeadButtons[I]) HeadButtons[I]->SetRenderOpacity(I + 1 == Heads ? 1.f : 0.62f);
	}
	const bool bLocked = Heads >= LockAtHumans;
	if (Applied != int32(bLocked)) Apply(bLocked);
}

void UDoborokuCPUStrengthLock::Apply(bool bLocked)
{
	Applied = int32(bLocked);
	UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	if (!Owner) return;
	for (const TCHAR* N : CSLDimmed)
	{
		if (UWidget* W = Owner->GetWidgetFromName(N)) W->SetRenderOpacity(bLocked ? LockedOpacity : 1.f);
	}
	for (const TCHAR* N : CSLButtons)
	{
		if (UWidget* W = Owner->GetWidgetFromName(N)) W->SetIsEnabled(!bLocked);
	}
	if (NoteBox) NoteBox->SetVisibility(bLocked ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
}

void UDoborokuCPUStrengthLock::MakeHeadButtons()
{
	UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	UCanvasPanel* Canvas = Cast<UCanvasPanel>(GetParent());
	if (!Owner || !Owner->WidgetTree || !Canvas) return;
	static const FLinearColor Col[4] = { FLinearColor(0.60f, 0.02f, 0.03f), FLinearColor(0.01f, 0.16f, 0.68f), FLinearColor(0.72f, 0.36f, 0.0f), FLinearColor(0.02f, 0.27f, 0.07f) };
	for (int32 I = 0; I < 4; ++I)
	{
		UImage* Icon = Cast<UImage>(Owner->GetWidgetFromName(*FString::Printf(TEXT("IMG_PIcon%d"), I)));
		const UCanvasPanelSlot* From = Icon ? Cast<UCanvasPanelSlot>(Icon->Slot) : nullptr;
		if (!From) { HeadButtons.Add(nullptr); continue; }
		UButton* B = Owner->WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), *FString::Printf(TEXT("Btn_Heads%d"), I + 1));
		FButtonStyle S = B->GetStyle();
		auto Box = [I](float K) { return FSlateRoundedBoxBrush(FLinearColor(Col[I].R * K, Col[I].G * K, Col[I].B * K, 1.f), 12.f, FLinearColor::White, 3.f); };
		S.SetNormal(Box(1.f)); S.SetHovered(Box(1.35f)); S.SetPressed(Box(0.7f)); S.SetDisabled(Box(0.6f));
		S.NormalPadding = FMargin(0.f); S.PressedPadding = FMargin(0.f);
		B->SetStyle(S);
		const FAnchors A = From->GetAnchors();
		const float Mid = (A.Minimum.X + A.Maximum.X) * 0.5f;
		UCanvasPanelSlot* To = Canvas->AddChildToCanvas(B);
		To->SetAnchors(FAnchors(Mid - 0.043f, 0.69f, Mid + 0.043f, 0.811f));   // as high as the CPU strength buttons
		To->SetOffsets(FMargin(0.f));
		To->SetZOrder(From->GetZOrder());
		UCanvasPanelSlot* IconSlot = Cast<UCanvasPanelSlot>(Icon->Slot);
		IconSlot->SetZOrder(From->GetZOrder() + 1);
		Icon->SetVisibility(ESlateVisibility::HitTestInvisible);   // the button below gets the click
		HeadButtons.Add(B);
	}
	if (HeadButtons[0]) HeadButtons[0]->OnClicked.AddDynamic(this, &UDoborokuCPUStrengthLock::Pick1);
	if (HeadButtons[1]) HeadButtons[1]->OnClicked.AddDynamic(this, &UDoborokuCPUStrengthLock::Pick2);
	if (HeadButtons[2]) HeadButtons[2]->OnClicked.AddDynamic(this, &UDoborokuCPUStrengthLock::Pick3);
	if (HeadButtons[3]) HeadButtons[3]->OnClicked.AddDynamic(this, &UDoborokuCPUStrengthLock::Pick4);
	ShownHeads = 0;
}

void UDoborokuCPUStrengthLock::PickHeads(int32 N)
{
	// step the screen's own arrow once from the neighbour, so its text, colour and sound stay in one place
	UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	const FIntProperty* P = Owner ? FindFProperty<FIntProperty>(Owner->GetClass(), TEXT("SelectedHumanCount")) : nullptr;
	UButton* Arrow = Owner ? Cast<UButton>(Owner->GetWidgetFromName(N == 1 ? TEXT("Btn_PCountLeft") : TEXT("Btn_PCountRight"))) : nullptr;
	if (!P || !Arrow) return;
	P->SetPropertyValue_InContainer(Owner, N == 1 ? 2 : N - 1);
	Arrow->OnClicked.Broadcast();
}
