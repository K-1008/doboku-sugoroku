#include "DoborokuUIFit.h"

#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/ContentWidget.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Engine/FontFace.h"
#include "Fonts/FontCache.h"
#include "Framework/Application/SlateApplication.h"

void UDoborokuUIFit::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	// M PLUS Rounded has a line of 1.40 em, the font before it had 1.00 em: words sat 0.2 em too low in boxes made for the old one.
	// 0.90 above, 0.19 below the baseline (1 = 64 of the 1000 units of the face). Before the first word is drawn.
	if (UFontFace* Face = LoadObject<UFontFace>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/FF_MPlusRounded1c_Bold.FF_MPlusRounded1c_Bold")))
	{
		Face->bIsAscendOverridden = Face->bIsDescendOverridden = true;
		Face->AscendOverriddenValue = 14; Face->DescendOverriddenValue = -3;
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().GetRenderer()->GetFontCache()->RequestFlushCache(TEXT("height of the words"));
	}
	Handle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuUIFit::Tick));
}

void UDoborokuUIFit::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Handle);
	Super::Deinitialize();
}

bool UDoborokuUIFit::Tick(float DeltaTime)
{
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || !W->GetGameViewport()) return true;
	const float Scale = UWidgetLayoutLibrary::GetViewportScale(W);
	const FVector2D Size = UWidgetLayoutLibrary::GetViewportSize(W) / FMath::Max(Scale, 0.01f);
	FVector2D Extra(FMath::Max(0.0, Size.X - 1920.0), FMath::Max(0.0, Size.Y - 1080.0));
	if (Extra.X < 8.0) Extra.X = 0.0;
	if (Extra.Y < 8.0) Extra.Y = 0.0;
	const bool bResized = !Extra.Equals(LastExtra, 1.0);
	if (Extra.IsZero() && !bResized) return true;   // 16:9: nothing to do, nothing to undo
	Wait -= DeltaTime;
	if (!bResized && Wait > 0.f) return true;
	Wait = 0.05f;
	LastExtra = Extra;
	for (auto It = Original.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent();
	TArray<UUserWidget*> All;
	UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, All, UUserWidget::StaticClass(), true);
	for (UUserWidget* U : All)
	{
		// our own full screen widgets; a split screen player's widgets have their own, smaller screen
		if (!U || !U->IsInViewport() || U->GetClass()->IsNative()) continue;
		const FString Path = U->GetClass()->GetPathName();
		const bool bMini = Path.StartsWith(TEXT("/Game/MiniGames/")) && (Path.Contains(TEXT("Intro")) || Path.Contains(TEXT("Result")));
		if (Path.StartsWith(TEXT("/Game/Doboroku/")) || bMini || Path.StartsWith(TEXT("/Game/UI/WBP_RaceResult."))) FitWidget(U, Extra);
	}
	return true;
}

void UDoborokuUIFit::FitWidget(UUserWidget* U, const FVector2D& Extra)
{
	if (U->WidgetTree && U->WidgetTree->RootWidget) Fit(U->WidgetTree->RootWidget, Extra);
}

void UDoborokuUIFit::Fit(UWidget* W, const FVector2D& Extra)
{
	if (UCanvasPanel* C = Cast<UCanvasPanel>(W))
	{
		const FVector2D Now = C->GetCachedGeometry().GetLocalSize();
		if (Now.X < 100.0 || Now.Y < 100.0) return;   // not laid out yet
		const FVector2D K((Now.X - Extra.X) / Now.X, (Now.Y - Extra.Y) / Now.Y);
		auto Map = [](double& Min, double& Max, double Scale)
		{
			const bool bPoint = FMath::IsNearlyEqual(Min, Max);
			if (bPoint ? (Min <= 0.0 || Min >= 1.0) : (Min <= 0.0 && Max >= 1.0)) return;   // pinned to an edge / full width
			Min = 0.5 + (Min - 0.5) * Scale;
			Max = 0.5 + (Max - 0.5) * Scale;
		};
		for (UPanelSlot* PS : C->GetSlots())
		{
			UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(PS);
			if (!S || !S->Content) continue;
			const FAnchors& Base = Original.FindOrAdd(S, S->GetAnchors());
			if (Base.Minimum.IsNearlyZero() && Base.Maximum.Equals(FVector2D(1.0, 1.0), 0.001)) { Fit(S->Content, Extra); continue; }
			// a band across the whole width (or height): it keeps that side, its own children are fitted along it
			auto Across = [](double Min, double Max) { return Min <= 0.001 && Max >= 0.999; };
			const FVector2D Inner(Across(Base.Minimum.X, Base.Maximum.X) ? Extra.X : 0.0, Across(Base.Minimum.Y, Base.Maximum.Y) ? Extra.Y : 0.0);
			if (!Inner.IsZero()) Fit(S->Content, Inner);
			FAnchors A = Base;
			Map(A.Minimum.X, A.Maximum.X, K.X);
			Map(A.Minimum.Y, A.Maximum.Y, K.Y);
			const FAnchors Cur = S->GetAnchors();
			if (!Cur.Minimum.Equals(A.Minimum, 0.0005) || !Cur.Maximum.Equals(A.Maximum, 0.0005)) S->SetAnchors(A);
		}
	}
	else if (UUserWidget* U = Cast<UUserWidget>(W)) FitWidget(U, Extra);
	else if (UContentWidget* CW = Cast<UContentWidget>(W)) { if (CW->GetContent()) Fit(CW->GetContent(), Extra); }
}
