#include "DoborokuCPUStrengthLock.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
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
		// centre of the CPU card (Card2BG spans x 0.515..0.98, y 0.44..0.87 of the screen)
		S->SetAnchors(FAnchors(0.7475f, 0.70f));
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
	const bool bLocked = P->GetPropertyValue_InContainer(Owner) >= LockAtHumans;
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
