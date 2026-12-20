#include "DoborokuResultPanelExtras.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"

namespace
{
	FSlateFontInfo RPFont(int32 Size, float Outline, const FLinearColor& OutlineCol)
	{
		FSlateFontInfo F;
		F.FontObject = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
		F.TypefaceFontName = TEXT("Bold");
		F.Size = Size;
		F.OutlineSettings.OutlineSize = FMath::RoundToInt(Outline);
		F.OutlineSettings.OutlineColor = OutlineCol;
		return F;
	}
	void RPAnchor(UCanvasPanel* C, UWidget* W, float X0, float Y0, float X1, float Y1)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(X0, Y0, X1, Y1));
		S->SetOffsets(FMargin(0.f));
	}
	int32 RPInt(const UTextBlock* T)
	{
		if (!T) return 0;
		FString S = T->GetText().ToString().Replace(TEXT(","), TEXT("")).Replace(TEXT("+"), TEXT(""));
		return FCString::Atoi(*S);
	}
	// light row colour of each player's panel art (sampled from T_ResultPanel_1P..4P)
	const FColor RPRow[4] = { FColor(253, 235, 234), FColor(225, 239, 253), FColor(253, 247, 225), FColor(229, 251, 238) };
}

TSharedRef<SWidget> UDoborokuResultPanelExtras::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* C = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("ExtrasRoot"));
		WidgetTree->RootWidget = C;
		CoinCover = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("CoinLabelCover"));
		FSlateBrush B; B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(6, 6, 6, 6));
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		CoinCover->SetBrush(B);
		RPAnchor(C, CoinCover, 0.245f, 0.688f, 0.605f, 0.766f);
		CoinLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("CoinLabel"));
		CoinLabel->SetFont(RPFont(14, 0.f, FLinearColor::Black));
		CoinLabel->SetColorAndOpacity(FSlateColor(FLinearColor(FColor(0x2A, 0x1F, 0x16))));
		CoinLabel->SetText(FText::FromString(TEXT("のこりコイン")));
		RPAnchor(C, CoinLabel, 0.26f, 0.70f, 0.62f, 0.76f);
		CoinValue = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("CoinBonusValue"));
		CoinValue->SetJustification(ETextJustify::Center);
		RPAnchor(C, CoinValue, 0.6411f, 0.6807f, 0.9069f, 0.7605f);
		// the 「じゅんい +N」 header was removed with the goal / progress rank bonus itself (user decision 2026-09-27)
		for (UWidget* W : { (UWidget*)CoinCover, (UWidget*)CoinLabel, (UWidget*)CoinValue }) W->SetVisibility(ESlateVisibility::Collapsed);
	}
	return Super::RebuildWidget();
}

UTextBlock* UDoborokuResultPanelExtras::Sibling(FName Name) const
{
	const UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	return Owner ? Cast<UTextBlock>(Owner->GetWidgetFromName(Name)) : nullptr;
}

void UDoborokuResultPanelExtras::NativeConstruct()
{
	Super::NativeConstruct();
	if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Slot)) { S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f)); S->SetOffsets(FMargin(0.f)); }
	SetVisibility(ESlateVisibility::HitTestInvisible);
	LastSeen.Reset();
}

void UDoborokuResultPanelExtras::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	UTextBlock* Coins = Sibling(TEXT("TXT_Coins"));
	UTextBlock* Total = Sibling(TEXT("TXT_Total"));
	if (!Coins || !Total) return;
	const TCHAR* Rows[5] = { TEXT("TXT_Safety"), TEXT("TXT_Convenience"), TEXT("TXT_Development"), TEXT("TXT_Knowledge"), TEXT("TXT_Minigame") };
	FString Seen;
	for (const TCHAR* R : Rows) { UTextBlock* T = Sibling(R); Seen += (T ? T->GetText().ToString() : FString()) + TEXT("|"); }
	Seen += Total->GetText().ToString() + TEXT("|") + Coins->GetText().ToString();
	if (Seen == LastSeen) return;
	LastSeen = Seen;
	// TXT_Coins holds the raw coin count (SetResult); show the coin bonus in points in its place
	const int32 RawCoins = RPInt(Coins);
	const int32 CoinBonus = FMath::Min(3, RawCoins / 3);
	CoinValue->SetFont(Coins->GetFont());
	CoinValue->SetColorAndOpacity(Coins->GetColorAndOpacity());
	CoinValue->SetText(FText::AsNumber(CoinBonus));
	Coins->SetVisibility(ESlateVisibility::Hidden);
	// player colour from the panel art (T_ResultPanel_<n>P)
	int32 Seat = 0;
	if (const UUserWidget* Owner = GetTypedOuter<UUserWidget>())
		if (const UImage* Panel = Cast<UImage>(Owner->GetWidgetFromName(TEXT("IMG_Panel"))))
			if (const UObject* Res = Panel->GetBrush().GetResourceObject())
			{
				const FString N = Res->GetName();
				for (int32 I = 1; I <= 4; ++I) if (N.EndsWith(FString::Printf(TEXT("_%dP"), I))) Seat = I - 1;
			}
	CoinCover->SetColorAndOpacity(FLinearColor(RPRow[Seat]));
	for (UWidget* W : { (UWidget*)CoinCover, (UWidget*)CoinLabel, (UWidget*)CoinValue }) W->SetVisibility(ESlateVisibility::HitTestInvisible);
}
