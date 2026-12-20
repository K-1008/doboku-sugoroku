#include "DoborokuMinigameResultBoard.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"

namespace
{
	const TCHAR* const MRDir = TEXT("/Game/Doboroku/UI/MinigameResult/");
	UTexture2D* MRTex(const FString& N) { return LoadObject<UTexture2D>(nullptr, *(FString(MRDir) + N + TEXT(".") + N)); }
	// layout in the 1920x1080 Content, measured on the design (1672x941 -> x1.148)
	const float MRRowY[4] = { 365.f, 536.f, 710.f, 883.f };
	const float MRRingX = 513.f;
	const float MRBarX = 598.f, MRBarH = 118.f, MRBarW = 118.f * 1264.f / 219.f;   // player bar art 1264x219
	const float MRBoxX0 = 835.f / 1264.f, MRBoxX1 = 1020.f / 1264.f;                // its value box
	const FLinearColor MRRankCol[4] = { FLinearColor(FColor(0xC8, 0x8A, 0x00)), FLinearColor(FColor(0x3A, 0x6E, 0xC8)),
		FLinearColor(FColor(0xC0, 0x5A, 0x22)), FLinearColor(FColor(0x22, 0x9A, 0x4A)) };

	FSlateFontInfo MRFont(int32 Size, float Outline = 0.f, const FLinearColor& OC = FLinearColor::Black)
	{
		FSlateFontInfo F;
		F.FontObject = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
		F.TypefaceFontName = TEXT("Bold");
		F.Size = Size;
		F.OutlineSettings.OutlineSize = FMath::RoundToInt(Outline);
		F.OutlineSettings.OutlineColor = OC;
		return F;
	}
	UCanvasPanelSlot* MRPlace(UCanvasPanel* C, UWidget* W, float X, float Y, float Wd, float Ht)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f));
		S->SetOffsets(FMargin(X, Y, Wd, Ht));
		return S;
	}
	UTextBlock* MRText(UWidgetTree* T, int32 Size, const FLinearColor& Col, float Outline = 0.f, const FLinearColor& OC = FLinearColor::Black)
	{
		UTextBlock* X = T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		X->SetFont(MRFont(Size, Outline, OC));
		X->SetColorAndOpacity(FSlateColor(Col));
		X->SetJustification(ETextJustify::Center);
		X->SetVisibility(ESlateVisibility::HitTestInvisible);
		return X;
	}
}

TSharedRef<SWidget> UDoborokuMinigameResultBoard::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("ResultBoardRoot"));
		WidgetTree->RootWidget = Root;
		UImage* Bg = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Img_ResultBg"));
		FSlateBrush B; B.SetResourceObject(MRTex(TEXT("T_MGResult_BG"))); B.DrawAs = ESlateBrushDrawType::Image;
		Bg->SetBrush(B);
		UCanvasPanelSlot* BS = Root->AddChildToCanvas(Bg);
		BS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f)); BS->SetOffsets(FMargin(0.f));
		USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("SizeBox_Content"));
		Box->SetWidthOverride(1920.f); Box->SetHeightOverride(1080.f);
		UCanvasPanelSlot* XS = Root->AddChildToCanvas(Box);
		XS->SetAnchors(FAnchors(0.5f, 0.5f)); XS->SetAlignment(FVector2D(0.5f, 0.5f)); XS->SetOffsets(FMargin(0.f, 0.f, 1920.f, 1080.f));
		Content = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Content"));
		Box->AddChild(Content);
		for (int32 R = 0; R < 4; ++R)
		{
			UImage* Bar = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
			Bar->SetVisibility(ESlateVisibility::Collapsed);
			MRPlace(Content, Bar, MRBarX, MRRowY[R] - MRBarH * 0.5f, MRBarW, MRBarH);
			Bars.Add(Bar);
			UTextBlock* Score = MRText(WidgetTree, 34, FLinearColor(FColor(0x3A, 0x22, 0x14)));
			MRPlace(Content, Score, MRBarX + MRBarW * MRBoxX0, MRRowY[R] - 30.f, MRBarW * (MRBoxX1 - MRBoxX0), 60.f);
			ScoreTexts.Add(Score);
			UTextBlock* Unit = MRText(WidgetTree, 26, FLinearColor::White, 3.f, FLinearColor(0.08f, 0.05f, 0.03f));
			Unit->SetJustification(ETextJustify::Left);
			MRPlace(Content, Unit, MRBarX + MRBarW * MRBoxX1 + 10.f, MRRowY[R] - 24.f, 120.f, 50.f);
			UnitTexts.Add(Unit);
			UTextBlock* Rank = MRText(WidgetTree, 40, MRRankCol[R], 3.f, FLinearColor::White);
			MRPlace(Content, Rank, MRRingX - 60.f, MRRowY[R] - 34.f, 120.f, 68.f);
			RankTexts.Add(Rank);
		}
	}
	return Super::RebuildWidget();
}

void UDoborokuMinigameResultBoard::NativeConstruct()
{
	Super::NativeConstruct();
	if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Slot)) { S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f)); S->SetOffsets(FMargin(0.f)); }
	if (const UUserWidget* Owner = GetTypedOuter<UUserWidget>())
		for (const FName& N : HideNames)
			if (UWidget* W = Owner->GetWidgetFromName(N)) W->SetVisibility(ESlateVisibility::Collapsed);
	SetVisibility(ESlateVisibility::HitTestInvisible);
	Shown.Reset();
}

void UDoborokuMinigameResultBoard::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const UWorld* W = GetWorld();
	const AGameStateBase* GS = W ? W->GetGameState() : nullptr;
	const FArrayProperty* AP = GS ? FindFProperty<FArrayProperty>(GS->GetClass(), ScoreArrayName) : nullptr;
	const FIntProperty* IP = AP ? CastField<FIntProperty>(AP->Inner) : nullptr;
	if (!IP) return;
	FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(GS));
	TArray<int32> Scores;
	for (int32 I = 0; I < H.Num() && I < 4; ++I) Scores.Add(IP->GetPropertyValue(H.GetRawPtr(I)));
	TArray<int32> Ranks;
	if (!RankArrayName.IsNone())
		if (const FArrayProperty* RP = FindFProperty<FArrayProperty>(GS->GetClass(), RankArrayName))
			if (const FIntProperty* RI = CastField<FIntProperty>(RP->Inner))
			{
				FScriptArrayHelper RH(RP, RP->ContainerPtrToValuePtr<void>(GS));
				for (int32 I = 0; I < RH.Num() && I < 4; ++I) Ranks.Add(RI->GetPropertyValue(RH.GetRawPtr(I)));
			}
	TArray<int32> Key = Scores; Key.Append(Ranks);
	if (Key != Shown) { Shown = Key; Apply(Scores, Ranks); }
}

void UDoborokuMinigameResultBoard::Apply(const TArray<int32>& Scores, const TArray<int32>& InRanks)
{
	// the game's own ranks are used when they are a real ranking (one per player, all > 0 after 1-basing, and never
	// ranking a lower score above a higher one)
	TArray<int32> Ranks = InRanks;
	bool bUseRanks = Ranks.Num() == Scores.Num() && Scores.Num() > 0;
	if (bUseRanks)
	{
		int32 Min = MAX_int32; for (int32 R : Ranks) Min = FMath::Min(Min, R);
		if (Min == 0) for (int32& R : Ranks) ++R;
		for (int32 A = 0; A < Scores.Num() && bUseRanks; ++A)
			for (int32 B = 0; B < Scores.Num(); ++B)
				if (Ranks[A] < 1 || (Scores[A] > Scores[B] && Ranks[A] > Ranks[B])) { bUseRanks = false; break; }
	}
	TArray<int32> Order;
	for (int32 I = 0; I < Scores.Num(); ++I) Order.Add(I);
	if (bUseRanks) Order.StableSort([&](int32 A, int32 B) { return Ranks[A] < Ranks[B]; });
	else Order.StableSort([&](int32 A, int32 B) { return Scores[A] > Scores[B]; });
	for (int32 R = 0; R < 4; ++R)
	{
		const bool bUsed = Order.IsValidIndex(R);
		const ESlateVisibility V = bUsed ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed;
		Bars[R]->SetVisibility(V); ScoreTexts[R]->SetVisibility(V); RankTexts[R]->SetVisibility(V); UnitTexts[R]->SetVisibility(V);
		if (!bUsed) continue;
		const int32 P = Order[R];
		int32 Rank = 1;
		if (bUseRanks) Rank = Ranks[P];
		else for (int32 J = 0; J < Scores.Num(); ++J) if (Scores[J] > Scores[P]) ++Rank;   // ties share the rank
		FSlateBrush B; B.SetResourceObject(MRTex(FString::Printf(TEXT("T_MGResult_Bar_%dP"), P + 1))); B.DrawAs = ESlateBrushDrawType::Image;
		B.ImageSize = FVector2D(MRBarW, MRBarH);
		Bars[R]->SetBrush(B);
		ScoreTexts[R]->SetText(FText::AsNumber(Scores[P]));
		UnitTexts[R]->SetText(FText::FromString(UnitText));
		RankTexts[R]->SetText(FText::FromString(FString::Printf(TEXT("%dい"), Rank)));
		RankTexts[R]->SetColorAndOpacity(FSlateColor(MRRankCol[FMath::Clamp(Rank - 1, 0, 3)]));
	}
}
