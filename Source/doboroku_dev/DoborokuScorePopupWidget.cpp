#include "DoborokuScorePopupWidget.h"
#include "DoborokuReflection.h"
#include "DoborokuAudioDirector.h"

#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/GameModeBase.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"

using namespace DoborokuRefl;

namespace
{
	// the board's popup widget, and the last values it saw — kept across the level trip of a minigame so the reward
	// the minigame adds on return shows up as "+3 ポイント" instead of being taken as the new baseline (2026-09-27)
	TWeakObjectPtr<UDoborokuScorePopupWidget> GScorePopup;
	TMap<int32, int32> GCarriedPoints, GCarriedCoins;
	TMap<int32, FIntPoint> GCarriedQueued;

	TArray<int32> ReadIntArray(const UObject* O, FName N)
	{
		TArray<int32> Out;
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), N) : nullptr;
		const FIntProperty* IP = AP ? CastField<FIntProperty>(AP->Inner) : nullptr;
		if (!IP) return Out;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		for (int32 I = 0; I < H.Num(); ++I) Out.Add(IP->GetPropertyValue(H.GetRawPtr(I)));
		return Out;
	}
}

bool UDoborokuScorePopupWidget::IsBusy(const UWorld* World)
{
	const UDoborokuScorePopupWidget* W = GScorePopup.Get();
	if (!W || W->GetWorld() != World) return false;
	return W->Queued.Num() > 0 || W->LeadLeft >= 0.f || W->bBlocking;
}

void UDoborokuScorePopupWidget::StartIfReady(const UWorld* World)
{
	UDoborokuScorePopupWidget* W = GScorePopup.Get();
	if (!W || W->GetWorld() != World) return;
	if (W->Queued.Num() > 0 && W->LeadLeft < 0.f && !W->IsTurnBusy()) { W->LeadLeft = W->LeadPause; W->SetBlocking(true); W->bBlocking = true; }
}

TSharedRef<SWidget> UDoborokuScorePopupWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("PopupRoot"));
		WidgetTree->RootWidget = RootCanvas;
	}
	if (!JPFont) JPFont = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

UWidget* UDoborokuScorePopupWidget::FindCard(int32 Seat) const
{
	for (UObject* O = GetOuter(); O; O = O->GetOuter())
		if (const UUserWidget* W = Cast<UUserWidget>(O))
			if (W != this) return W->GetWidgetFromName(*FString::Printf(TEXT("Img_Card%d"), Seat - 1));
	return nullptr;
}

void UDoborokuScorePopupWidget::WriteHUD(int32 Seat, int32 Points, int32 Coins) const
{
	for (UObject* O = GetOuter(); O; O = O->GetOuter())
		if (const UUserWidget* W = Cast<UUserWidget>(O))
			if (W != this)
			{
				// only touch the text when it shows something else: SetText invalidates the layout every time.
				// Compare with what is on screen (not a cache) because the HUD's own Blueprint also writes these texts.
				auto Write = [W, Seat](const TCHAR* Prefix, int32 Value)
				{
					if (UTextBlock* T = Cast<UTextBlock>(W->GetWidgetFromName(*FString::Printf(TEXT("%s%d"), Prefix, Seat - 1))))
					{
						const FString Want = FString::FromInt(Value);
						if (!T->GetText().ToString().Equals(Want)) T->SetText(FText::FromString(Want));
					}
				};
				Write(TEXT("TXT_Points"), Points);
				Write(TEXT("TXT_Coins"), Coins);
				return;
			}
}

bool UDoborokuScorePopupWidget::IsTurnBusy() const
{
	// IsTurnInputBlocked with our own flag cleared
	UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!GS) return true;
	FBoolProperty* P = FindFProperty<FBoolProperty>(GS->GetClass(), TEXT("bScorePopupBlocking"));
	const bool bSaved = P ? P->GetPropertyValue_InContainer(GS) : false;
	if (P) P->SetPropertyValue_InContainer(GS, false);
	// The post-goal quiz waits with bPostGoalQuizQueued until the popups of the last turns have been shown, so that flag must
	// not hold the popups back (the quiz used to open first, before the players' coins / points showed up, 2026-09-29).
	FBoolProperty* Q = FindFProperty<FBoolProperty>(GS->GetClass(), TEXT("bPostGoalQuizQueued"));
	const bool bQSaved = Q ? Q->GetPropertyValue_InContainer(GS) : false;
	if (Q) Q->SetPropertyValue_InContainer(GS, false);
	bool bBlocked = true;
	Call(GS, TEXT("IsTurnInputBlocked"), {}, {}, &bBlocked);
	if (P) P->SetPropertyValue_InContainer(GS, bSaved);
	if (Q) Q->SetPropertyValue_InContainer(GS, bQSaved);
	return bBlocked;
}

void UDoborokuScorePopupWidget::SetBlocking(bool bOn) const
{
	UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (FBoolProperty* P = GS ? FindFProperty<FBoolProperty>(GS->GetClass(), TEXT("bScorePopupBlocking")) : nullptr) P->SetPropertyValue_InContainer(GS, bOn);
}

void UDoborokuScorePopupWidget::Spawn(int32 Seat, int32 Line, const FString& Str, const FLinearColor& Color, float Duration, int32 Size)
{
	if (!RootCanvas) return;
	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	FSlateFontInfo F = T->GetFont();
	if (JPFont) F.FontObject = JPFont;
	F.Size = Size > 0 ? Size : FontSize;
	F.TypefaceFontName = TEXT("Bold");
	F.OutlineSettings.OutlineSize = 4;
	F.OutlineSettings.OutlineColor = FLinearColor(0.035f, 0.005f, 0.002f);   // the dark rim of the "start" and "goal" signs
	T->SetFont(F);
	T->SetText(FText::FromString(Str));
	T->SetColorAndOpacity(FSlateColor(Color));
	T->SetJustification(ETextJustify::Center);
	T->SetRenderOpacity(0.f);
	UCanvasPanelSlot* S = RootCanvas->AddChildToCanvas(T);
	S->SetAutoSize(true);
	S->SetAlignment(FVector2D(0.5f, 0.f));
	Live.Add({ T, Seat, Line, 0.f, Duration });
	LiveTexts.Add(T);
}

void UDoborokuScorePopupWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	UWorld* World = GetWorld();
	UObject* GS = World ? World->GetGameState() : nullptr;
	if (!GS) return;
	GScorePopup = this;
	if (LastGS.Get() != GS)   // new game / level
	{
		LastGS = GS; LastPoints.Reset(); LastCoins.Reset(); Queued.Reset(); QueuedReason.Reset();
		bBaselineDecided = false; bRestoring = false;
	}

	// collect changes (the first sight of a player only sets the baseline — except after a minigame, see AdoptBaseline)
	const TArray<UObject*> Players = GetObjArray(GS, TEXT("TurnOrderPlayers"));
	if (!bBaselineDecided && Players.Num() > 0) AdoptBaseline(GS);
	for (UObject* P : Players)
	{
		if (!P) continue;
		const int32 Seat = GetInt(P, TEXT("PlayerNumber"));
		if (Seat < 1 || Seat > 4) continue;
		int32 Points = 0;
		Call(GS, TEXT("GetTotalTownPoints"), {}, { P }, nullptr, &Points);
		const int32 Coins = GetInt(P, TEXT("Coins"));
		if (const int32* LP = LastPoints.Find(Seat))
		{
			const int32 DP = Points - *LP, DC = Coins - LastCoins.FindRef(Seat);
			if (DP != 0 || DC != 0) { FIntPoint& Q = Queued.FindOrAdd(Seat); Q.X += DP; Q.Y += DC; }
		}
		LastPoints.Add(Seat, Points);
		LastCoins.Add(Seat, Coins);
	}
	if (bBaselineDecided && LastPoints.Num() > 0) { GCarriedPoints = LastPoints; GCarriedCoins = LastCoins; GCarriedQueued = Queued; }

	// wait until every screen / show of this turn is over, pause a moment, then show the queue while holding the turn
	if (Queued.Num() > 0 && LeadLeft < 0.f && !IsTurnBusy()) { LeadLeft = LeadPause; SetBlocking(true); bBlocking = true; }
	if (LeadLeft >= 0.f)
	{
		LeadLeft -= InDeltaTime;
		if (LeadLeft < 0.f)
		{
			// point gain -> point sound; coins only -> coin sound (points win when both go up, 2026-09-29)
			bool bPointGain = false, bCoinGain = false;
			for (const TPair<int32, FIntPoint>& Q : Queued) { bPointGain |= Q.Value.X > 0; bCoinGain |= Q.Value.Y > 0; }
			if (bPointGain) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardPoint);
			else if (bCoinGain) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardCoin);
			for (const TPair<int32, FIntPoint>& Q : Queued)
			{
				int32 Line = 0;
				for (const FLive& L : Live) if (L.Seat == Q.Key) Line = FMath::Max(Line, L.Line + 1);
				const FString* Reason = QueuedReason.Find(Q.Key);
				const float Dur = Reason ? MinigamePopupTime : PopupTime;
				if (Reason) Spawn(Q.Key, Line++, *Reason, FLinearColor::White, Dur, FMath::RoundToInt(FontSize * 0.75f));
				if (Q.Value.X != 0) Spawn(Q.Key, Line++, FString::Printf(TEXT("%+d ポイント"), Q.Value.X), Q.Value.X > 0 ? FLinearColor(1.f, 0.78f, 0.1f) : FLinearColor(0.7f, 0.7f, 0.75f), Dur);
				if (Q.Value.Y != 0) Spawn(Q.Key, Line++, FString::Printf(TEXT("%+d コイン"), Q.Value.Y), Q.Value.Y > 0 ? FLinearColor(1.f, 0.92f, 0.35f) : FLinearColor(1.f, 0.35f, 0.3f), Dur);
			}
			Queued.Reset();
			QueuedReason.Reset();
			HoldLeft = TailHold;
		}
	}
	if (bBlocking && LeadLeft < 0.f && Live.Num() == 0)
	{
		HoldLeft -= InDeltaTime;
		if (HoldLeft <= 0.f) { SetBlocking(false); bBlocking = false; }
	}

	// HUD numbers: the live value minus what has not popped up yet
	for (const TPair<int32, int32>& LP : LastPoints)
	{
		const FIntPoint* Q = Queued.Find(LP.Key);
		WriteHUD(LP.Key, LP.Value - (Q ? Q->X : 0), LastCoins.FindRef(LP.Key) - (Q ? Q->Y : 0));
	}

	// animate: fade in, rise, fade out, remove
	for (int32 I = Live.Num() - 1; I >= 0; --I)
	{
		FLive& L = Live[I];
		L.Age += InDeltaTime;
		if (!L.Text || L.Age >= L.Duration)
		{
			if (L.Text) { L.Text->RemoveFromParent(); LiveTexts.Remove(L.Text); }
			Live.RemoveAt(I);
			continue;
		}
		const float A = L.Age / L.Duration;
		L.Text->SetRenderOpacity(FMath::Min(1.f, L.Age / 0.15f) * FMath::Clamp((1.f - A) / 0.25f, 0.f, 1.f));
		FVector2D Pos(0.f, 0.f);
		if (UWidget* Card = FindCard(L.Seat))
		{
			const FGeometry& G = Card->GetCachedGeometry();
			Pos = MyGeometry.AbsoluteToLocal(G.LocalToAbsolute(FVector2D(G.GetLocalSize().X * 0.5f, G.GetLocalSize().Y)));
		}
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(L.Text->Slot))
			S->SetPosition(Pos + FVector2D(0.f, 8.f + RiseDistance + L.Line * (FontSize + 14.f) - RiseDistance * FMath::Sqrt(A)));
	}
}

void UDoborokuScorePopupWidget::AdoptBaseline(UObject* GS)
{
	bBaselineDecided = true;
	bool bWasRestoring = false;
	if (UWorld* World = GetWorld()) bWasRestoring = GetBool(World->GetAuthGameMode(), TEXT("bWasRestoringGame"));
	if (!bWasRestoring || GCarriedPoints.Num() == 0)
	{
		GCarriedPoints.Reset(); GCarriedCoins.Reset(); GCarriedQueued.Reset();   // a new game: first sight = baseline
		return;
	}
	// back from a minigame: the values from before the trip are the baseline, so the reward pops up
	bRestoring = true;
	LastPoints = GCarriedPoints;
	LastCoins = GCarriedCoins;
	Queued = GCarriedQueued;
	const TArray<int32> Order = ReadIntArray(GetWorld()->GetGameInstance(), TEXT("MinigameFinalOrder"));
	for (int32 R = 0; R < Order.Num(); ++R)
		if (Order[R] >= 1 && Order[R] <= 4)
		{
			QueuedReason.Add(Order[R], FString::Printf(TEXT("ミニゲーム%d位"), R + 1));
			Queued.FindOrAdd(Order[R]);
		}
}
