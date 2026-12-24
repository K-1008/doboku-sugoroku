#include "DoborokuMinigameResultShow.h"

#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/ScaleBox.h"
#include "Components/ScaleBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace DoborokuResultShow
{
	// seconds after the screen appears: the 4th place first, the winner last, then what everybody gets
	const float RowAt[4] = { 1.95f, 1.25f, 0.8f, 0.35f };
	constexpr float PopTime = 0.28f, CountTime = 0.5f, WinnerAt = 2.35f, RewardAt = 2.7f, ConfettiTime = 6.f;
	constexpr float RaceCloseAt = 8.f;   // = ReturnDelay of the pipe and the bridge game: all three go back to the board by themselves
	const FColor RankCol[4] = { FColor(0xE8, 0x9A, 0x00), FColor(0x6B, 0x7C, 0x93), FColor(0xC8, 0x5A, 0x24), FColor(0x1E, 0xA0, 0x3C) };
	const TCHAR* const RewardText[4] = { TEXT("ポイント +3\nコイン +2"), TEXT("ポイント +2\nコイン +1"), TEXT("ポイント +1"), nullptr };

	/** 0 -> 1.12 -> 1 */
	float Pop(float T)
	{
		if (T <= 0.f) return 0.f;
		const float A = FMath::Min(T / PopTime, 1.f);
		return A < 0.65f ? 1.12f * FMath::Sin(A / 0.65f * HALF_PI) : FMath::Lerp(1.12f, 1.f, (A - 0.65f) / 0.35f);
	}
	FSlateFontInfo Font(int32 Size, int32 Outline = 0, FLinearColor OC = FLinearColor::White)
	{
		FSlateFontInfo F;
		F.FontObject = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
		F.TypefaceFontName = TEXT("Bold");
		F.Size = Size;
		F.OutlineSettings.OutlineSize = Outline;
		F.OutlineSettings.OutlineColor = OC;
		return F;
	}
	UTextBlock* Text(UWidgetTree* T, const FString& S, int32 Size, FLinearColor Col, ETextJustify::Type J, int32 Outline = 0, FLinearColor OC = FLinearColor::White)
	{
		UTextBlock* X = T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		X->SetText(FText::FromString(S));
		X->SetFont(Font(Size, Outline, OC));
		X->SetColorAndOpacity(FSlateColor(Col));
		X->SetJustification(J);
		return X;
	}
	UCanvasPanelSlot* Put(UCanvasPanel* C, UWidget* W, FAnchors A, FMargin Off, FVector2D Align = FVector2D::ZeroVector, int32 Z = 0)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(A); S->SetAlignment(Align); S->SetOffsets(Off); S->SetZOrder(Z);
		W->SetVisibility(ESlateVisibility::HitTestInvisible);
		return S;
	}
	void Scale(UWidget* W, float S) { if (W) W->SetRenderScale(FVector2D(S, S)); }
}
using namespace DoborokuResultShow;

float UDoborokuMinigameResultShow::RowY(int32 Row) const
{
	return 1080.f * (bRaceScreen ? 0.3390f + 0.1623f * Row : 0.3185f + 0.1527f * Row);
}

void UDoborokuMinigameResultShow::Attach(UUserWidget* InScreen, bool bRace)
{
	UCanvasPanel* Root = InScreen && InScreen->WidgetTree ? Cast<UCanvasPanel>(InScreen->WidgetTree->RootWidget) : nullptr;
	if (!Root) return;
	UDoborokuMinigameResultShow* S = CreateWidget<UDoborokuMinigameResultShow>(InScreen, StaticClass());
	if (!S) return;
	S->Screen = InScreen;
	S->bRaceScreen = bRace;
	S->BuildBehind();
	Put(Root, S, FAnchors(0.f, 0.f, 1.f, 1.f), FMargin(0.f), FVector2D::ZeroVector, 40);
	S->NativeTick(FGeometry(), 0.f);   // hide the rows before the first frame is drawn
}

void UDoborokuMinigameResultShow::BuildBehind()
{
	UUserWidget* U = Screen.Get();
	UCanvasPanel* Root = Cast<UCanvasPanel>(U->WidgetTree->RootWidget);
	UTexture2D* Tex = LoadObject<UTexture2D>(nullptr, TEXT("/Game/UI/T_MinigameResultBG.T_MinigameResultBG"));
	if (!Tex) return;
	for (const TCHAR* N : { TEXT("Img_ResultBG"), TEXT("Img_BGBottom") })
		if (UWidget* W = U->GetWidgetFromName(N)) W->SetRenderOpacity(0.f);
	const FAnchors Mid(0.5f, 0.5f);
	const float H = bRaceScreen ? 1080.f : 1015.f;   // the pipe and bridge screens keep 65 units below for the trivia
	auto Picture = [&](float X, float Y, float W, float Ht, FVector2D Flip, int32 Z)
	{
		UImage* I = U->WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
		I->SetBrushFromTexture(Tex);
		Put(Root, I, Mid, FMargin(X, Y, W, Ht), FVector2D::ZeroVector, Z);
		I->SetRenderScale(Flip);
		return I;
	};
	Picture(-960.f, -540.f + H, 1920.f, H, FVector2D(1.f, -1.f), -30);      // the ground goes on below
	Picture(-2880.f, -540.f + H, 1920.f, H, FVector2D(-1.f, -1.f), -30);
	Picture(960.f, -540.f + H, 1920.f, H, FVector2D(-1.f, -1.f), -30);
	Picture(-2880.f, -540.f, 1920.f, H, FVector2D(-1.f, 1.f), -29);         // ultrawide: left and right
	Picture(960.f, -540.f, 1920.f, H, FVector2D(-1.f, 1.f), -29);
	UImage* Sky = Picture(-960.f, -840.f, 1920.f, 301.f, FVector2D(1.f, 1.f), -29);   // 16:10: the sky and the ropes above
	FSlateBrush SB = Sky->GetBrush(); SB.SetUVRegion(FBox2f(FVector2f(0.f, 0.f), FVector2f(1.f, 0.004f))); Sky->SetBrush(SB);
	Picture(-960.f, -540.f, 1920.f, H, FVector2D(1.f, 1.f), -28);

	// trivia panel (behind the text, which stays the screen's own ruby text)
	UWidget* Trivia = U->GetWidgetFromName(bRaceScreen ? TEXT("TxtMsg") : TEXT("Txt_Trivia"));
	if (!Trivia) return;
	const float Y = bRaceScreen ? 984.f : 917.f, Ht = bRaceScreen ? 88.f : 150.f;
	UImage* Panel = U->WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	Panel->SetBrush(FSlateRoundedBoxBrush(FLinearColor(1.f, 1.f, 1.f, 0.93f), 24.f, FLinearColor(FColor(0xF2, 0xA5, 0x1E)), 5.f));
	Put(Root, Panel, Mid, FMargin(-790.f, Y - 540.f, 1580.f, Ht), FVector2D::ZeroVector, -5);
	// the text is scaled into the panel: at a fixed scale two lines with furigana hung over its lower edge (user 2026-12-23)
	Trivia->RemoveFromParent();
	Trivia->SetRenderTransform(FWidgetTransform());
	USizeBox* Line = U->WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Line->SetWidthOverride(1330.f);   // the lines break here
	Line->AddChild(Trivia);
	UScaleBox* FitBox = U->WidgetTree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass());
	FitBox->SetStretch(EStretch::ScaleToFit);
	FitBox->SetStretchDirection(EStretchDirection::Both);
	if (UScaleBoxSlot* LS = Cast<UScaleBoxSlot>(FitBox->AddChild(Line))) { LS->SetHorizontalAlignment(HAlign_Center); LS->SetVerticalAlignment(VAlign_Center); }
	const float Top = bRaceScreen ? 8.f : 18.f, Low = bRaceScreen ? 8.f : 14.f;
	Put(Root, FitBox, Mid, FMargin(-760.f, Y - 540.f + Top, 1520.f, Ht - Top - Low), FVector2D::ZeroVector, -4);
	UBorder* Tag = U->WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	Tag->SetBrush(FSlateRoundedBoxBrush(FLinearColor(FColor(0xF2, 0x8A, 0x0A)), 20.f));
	Tag->SetHorizontalAlignment(HAlign_Center); Tag->SetVerticalAlignment(VAlign_Center); Tag->SetPadding(FMargin(0.f));
	Tag->SetContent(Text(U->WidgetTree, TEXT("まめちしき"), 22, FLinearColor::White, ETextJustify::Center));
	Put(Root, Tag, Mid, FMargin(-815.f, Y - 540.f - 24.f, 200.f, 44.f), FVector2D::ZeroVector, 5);
}

TSharedRef<SWidget> UDoborokuMinigameResultShow::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass());
		WidgetTree->RootWidget = Root;
		USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Put(Root, Box, FAnchors(0.5f, 0.5f), FMargin(0.f, 0.f, 1920.f, 1080.f), FVector2D(0.5f, 0.5f));
		Content = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass());
		Box->AddChild(Content);
		const FAnchors TL(0.f, 0.f);
		const FLinearColor Ink(FColor(0x3A, 0x22, 0x14));
		Glow = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
		Glow->SetBrush(FSlateRoundedBoxBrush(FLinearColor(1.f, 0.85f, 0.2f, 0.10f), 84.f, FLinearColor(1.f, 0.62f, 0.02f, 1.f), 12.f));
		Put(Content, Glow, TL, FMargin(416.f, RowY(0) - 84.f, 1090.f, 168.f));
		Glow->SetRenderOpacity(0.f);
		for (int32 R = 0; R < 4; ++R)
		{
			const float Y = RowY(R);
			UTextBlock* Rank = Text(WidgetTree, FString(), 60, FLinearColor(RankCol[R]), ETextJustify::Center, 4, FLinearColor(RankCol[R]))   /* outline in its own colour: heavier digits */;
			Put(Content, Rank, TL, FMargin(432.f, Y - 45.f, 160.f, 90.f)); RankTexts.Add(Rank);
			UTextBlock* Score = Text(WidgetTree, FString(), 54, Ink, ETextJustify::Right, 3, Ink);
			Put(Content, Score, TL, FMargin(1160.f, Y - 42.f, 206.f, 84.f)); ScoreTexts.Add(Score);
			UTextBlock* Unit = Text(WidgetTree, FString(), 28, Ink, ETextJustify::Left, 1, Ink);
			Put(Content, Unit, TL, FMargin(1374.f, Y - 14.f, 110.f, 50.f)); UnitTexts.Add(Unit);
			if (!RewardText[R]) continue;
			UBorder* B = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			B->SetBrush(FSlateRoundedBoxBrush(FLinearColor(1.f, 1.f, 1.f, 0.96f), 20.f, FLinearColor(RankCol[R]), 5.f));
			B->SetHorizontalAlignment(HAlign_Center); B->SetVerticalAlignment(VAlign_Center); B->SetPadding(FMargin(0.f));
			B->SetContent(Text(WidgetTree, RewardText[R], 24, Ink, ETextJustify::Center));
			const float Ht = R == 2 ? 60.f : 96.f;
			Put(Content, B, TL, FMargin(1528.f, Y - Ht * 0.5f, 250.f, Ht)); Rewards.Add(B);
		}
		UBorder* Head = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		Head->SetBrush(FSlateRoundedBoxBrush(FLinearColor(FColor(0xF2, 0x8A, 0x0A)), 22.f));
		Head->SetHorizontalAlignment(HAlign_Center); Head->SetVerticalAlignment(VAlign_Center); Head->SetPadding(FMargin(0.f));
		Head->SetContent(Text(WidgetTree, TEXT("ごほうび"), 26, FLinearColor::White, ETextJustify::Center));
		Put(Content, Head, TL, FMargin(1553.f, RowY(0) - 108.f, 200.f, 50.f)); Rewards.Add(Head);
	}
	return Super::RebuildWidget();
}

void UDoborokuMinigameResultShow::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	UUserWidget* U = Screen.Get();
	if (!U) return;
	Age += FMath::Min(InDeltaTime, 0.05f);   // a hitch when the screen opens does not eat the show
	// taller than 16:9 (16:10 notebooks): stand on the lower edge, the extra room goes to the sky; in the middle, the
	// mirrored ground below showed the green row upside down (2026-12-24)
	if (UWidget* Root = U->WidgetTree->RootWidget; Root && MyGeometry.GetLocalSize().Y > 100.f)
		Root->SetRenderTranslation(FVector2D(0.f, FMath::Max(0.f, (MyGeometry.GetLocalSize().Y - 1080.f) * 0.5f)));
	for (int32 R = 0; R < 4; ++R)
	{
		const float T = Age - RowAt[R], S = Pop(T);
		for (const TCHAR* N : { TEXT("Img_Name%d"), TEXT("Img_CPU%d") }) Scale(U->GetWidgetFromName(*FString(N).Replace(TEXT("%d"), *FString::FromInt(R))), S);
		Scale(U->GetWidgetFromName(*FString::Printf(TEXT("Img_Lot%d"), R)), Pop(T - 0.45f));
		UTextBlock* RankSrc = Cast<UTextBlock>(U->GetWidgetFromName(*FString::Printf(TEXT("Txt_Rank%d"), R)));
		UTextBlock* ScoreSrc = Cast<UTextBlock>(U->GetWidgetFromName(*FString::Printf(TEXT("Txt_Score%d"), R)));
		if (RankSrc) RankSrc->SetRenderOpacity(0.f);
		if (ScoreSrc) ScoreSrc->SetRenderOpacity(0.f);
		if (!RankTexts.IsValidIndex(R)) continue;   // not built yet
		Scale(RankTexts[R], S); Scale(ScoreTexts[R], S); Scale(UnitTexts[R], S);
		if (RankSrc) RankTexts[R]->SetText(RankSrc->GetText());
		if (ScoreSrc)
		{
			const FString Full = ScoreSrc->GetText().ToString();
			int32 Digits = 0;
			while (Digits < Full.Len() && (FChar::IsDigit(Full[Digits]) || Full[Digits] == TEXT(',') || Full[Digits] == TEXT('-'))) ++Digits;
			const int32 Score = FCString::Atoi(*Full.Left(Digits).Replace(TEXT(","), TEXT("")));
			const float A = FMath::Clamp((T - 0.1f) / CountTime, 0.f, 1.f);
			ScoreTexts[R]->SetText(FText::FromString(FString::FromInt(FMath::RoundToInt(Score * (1.f - FMath::Square(1.f - A))))));
			UnitTexts[R]->SetText(FText::FromString(Full.Mid(Digits)));
		}
	}
	for (int32 I = 0; I < Rewards.Num(); ++I) Scale(Rewards[I], Pop(Age - RewardAt - (I == 3 ? 0.f : 0.12f * (3 - I))));
	if (bRaceScreen)
	{
		// The race alone waited for a button here (user 2026-12-23). Now it closes by itself like the other two, and the
		// seats' input rests all the time: a child mashing the button used to close the result at once.
		UWorld* W = GetWorld();
		if (W && InDeltaTime == 0.f)
			for (FConstPlayerControllerIterator It = W->GetPlayerControllerIterator(); It; ++It)
				if (APlayerController* PC = It->Get()) PC->DisableInput(PC);
		if (W && Age >= RaceCloseAt && !bClosed)
		{
			bClosed = true;
			AGameStateBase* GS = W->GetGameState();
			if (const FBoolProperty* P = GS ? FindFProperty<FBoolProperty>(GS->GetClass(), TEXT("FinishRequested")) : nullptr)
				P->SetPropertyValue_InContainer(GS, true);   // read by BP_GM_RaceTest, which opens the board
		}
	}
	if (Glow) Glow->SetRenderOpacity(Age < WinnerAt ? 0.f : 0.8f + 0.2f * FMath::Cos((Age - WinnerAt) * 4.f));
}

int32 UDoborokuMinigameResultShow::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull,
	FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& Style, bool bParentEnabled) const
{
	const float T = Age - WinnerAt;
	if (T > 0.f && T < ConfettiTime)
	{
		static const FLinearColor Cols[6] = { FLinearColor(FColor(0xFF, 0x4B, 0x5C)), FLinearColor(FColor(0xFF, 0xC9, 0x1F)), FLinearColor(FColor(0x35, 0xB8, 0x4B)),
			FLinearColor(FColor(0x2E, 0x8B, 0xF0)), FLinearColor(FColor(0xFF, 0x8A, 0x1E)), FLinearColor(FColor(0xB0, 0x5C, 0xE6)) };
		const FSlateBrush* White = FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
		const FVector2D Size = G.GetLocalSize();
		for (int32 I = 0; I < 80; ++I)
		{
			FRandomStream Rnd(I * 7919 + 13);
			const float Delay = Rnd.FRandRange(0.f, 2.2f), Speed = Rnd.FRandRange(300.f, 520.f), X0 = Rnd.FRand() * Size.X, Phase = Rnd.FRand() * 6.28f;
			const float L = T - Delay;
			const float Y = -30.f + Speed * L;
			if (L <= 0.f || Y > Size.Y) continue;
			const FVector2D Box(Rnd.FRandRange(12.f, 20.f), Rnd.FRandRange(18.f, 28.f) * FMath::Max(0.15f, FMath::Abs(FMath::Cos(L * 5.f + Phase))));
			const FVector2D Pos(X0 + 40.f * FMath::Sin(L * 2.2f + Phase), Y);
			FLinearColor C = Cols[I % 6]; C.A = FMath::Clamp((ConfettiTime - T) / 0.8f, 0.f, 1.f);
			FSlateDrawElement::MakeRotatedBox(Out, LayerId, G.ToPaintGeometry(Box, FSlateLayoutTransform(Pos)), White, ESlateDrawEffect::None, L * 3.f + Phase, TOptional<FVector2D>(), FSlateDrawElement::RelativeToElement, C);
		}
	}
	return Super::NativePaint(Args, G, Cull, Out, LayerId + 1, Style, bParentEnabled);
}

void UDoborokuMinigameResultWatcher::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Handle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuMinigameResultWatcher::Tick));
}

void UDoborokuMinigameResultWatcher::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Handle);
	Super::Deinitialize();
}

bool UDoborokuMinigameResultWatcher::Tick(float DeltaTime)
{
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || !W->GetGameViewport()) return true;
	const FString Map = W->GetName();
	const bool bRace = Map.StartsWith(TEXT("Lvl_Race"));
	if (!bRace && !Map.StartsWith(TEXT("Lvl_Pipe")) && !Map.StartsWith(TEXT("Lvl_Bridge"))) return true;
	TArray<UUserWidget*> All;
	UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, All, UUserWidget::StaticClass(), true);
	for (UUserWidget* U : All)
	{
		if (!U || U == Done.Get() || !U->IsInViewport() || !U->IsVisible()) continue;
		const FString N = U->GetClass()->GetName();
		if (N != TEXT("WBP_RaceResult_C") && N != TEXT("WBP_PipeCleanerResult_C") && N != TEXT("WBP_BridgeInspectResult_C")) continue;
		Done = U;
		UDoborokuMinigameResultShow::Attach(U, N == TEXT("WBP_RaceResult_C"));
	}
	return true;
}
