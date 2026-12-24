#include "DoborokuQuizTurnWidget.h"
#include "DoborokuPadSeat.h"
#include "DoborokuReflection.h"

#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameStateBase.h"
#include "InputCoreTypes.h"

using namespace DoborokuRefl;

/** Sees every key / pad button before the rest of Slate and hands the quiz keys to the widget. */
class FDoborokuQuizPadInput : public IInputProcessor
{
public:
	explicit FDoborokuQuizPadInput(UDoborokuQuizTurnWidget* InWidget) : Widget(InWidget) {}
	virtual void Tick(const float DeltaTime, FSlateApplication& SlateApp, TSharedRef<ICursor> Cursor) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication& SlateApp, const FKeyEvent& E) override
	{
		UDoborokuQuizTurnWidget* W = Widget.Get();
		if (!W) return false;
		return W->HandleQuizKey(E.GetUserIndex(), E.GetKey());   // key repeats move the cursor too (held stick)
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuQuizPad"); }
	TWeakObjectPtr<UDoborokuQuizTurnWidget> Widget;
};

namespace
{
	enum class EQuizKey : uint8 { None, Up, Down, Left, Right, Confirm };

	EQuizKey QuizPadKey(const FKey& K)
	{
		if (K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) return EQuizKey::Up;
		if (K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) return EQuizKey::Down;
		if (K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left) return EQuizKey::Left;
		if (K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right) return EQuizKey::Right;
		if (K == EKeys::Gamepad_FaceButton_Bottom) return EQuizKey::Confirm;
		return EQuizKey::None;
	}

	/** Keyboard stand-ins for four controllers (testing without pads). Returns the human index or -1. */
	int32 QuizKeyboardKey(const FKey& K, EQuizKey& Out)
	{
		static const FKey Map[4][5] = {
			{ EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::Enter },
			{ EKeys::W, EKeys::S, EKeys::A, EKeys::D, EKeys::E },
			{ EKeys::I, EKeys::K, EKeys::J, EKeys::L, EKeys::O },
			{ EKeys::NumPadEight, EKeys::NumPadTwo, EKeys::NumPadFour, EKeys::NumPadSix, EKeys::NumPadFive },
		};
		for (int32 H = 0; H < 4; ++H)
			for (int32 A = 0; A < 5; ++A)
				if (Map[H][A] == K) { Out = static_cast<EQuizKey>(A + 1); return H; }
		Out = EQuizKey::None;
		return -1;
	}

	const TCHAR* const QuizButtonNames[4] = { TEXT("Btn_A"), TEXT("Btn_B"), TEXT("Btn_C"), TEXT("Btn_D") };

	/** The "who is still choosing" cursor sits INSIDE its answer button: centred on the top edge it used to
	 *  overlap the question panel above the A/B row. Half of it (plus the pulse) has to clear that edge. */
	constexpr float CursorSize = 68.f;
	constexpr float CursorInset = 38.f;
}

TSharedRef<SWidget> UDoborokuQuizTurnWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("QuizCursorRoot"));
		WidgetTree->RootWidget = Root;
	}
	if (BadgeTex.Num() == 0)
	{
		const TCHAR* Names[4] = { TEXT("Red"), TEXT("Blue"), TEXT("Yellow"), TEXT("Green") };
		for (const TCHAR* N : Names)
			BadgeTex.Add(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Doboroku/UI/Textures/T_Badge_%s.T_Badge_%s"), N, N)));
	}
	if (!JPFont) JPFont = LoadObject<UFont>(nullptr, TEXT("/Game/MiniGames/PipeCleaner/UI/F_PipeCleanerJP.F_PipeCleanerJP"));
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

void UDoborokuQuizTurnWidget::NativeConstruct()
{
	Super::NativeConstruct();
	if (!Input.IsValid() && FSlateApplication::IsInitialized())
	{
		Input = MakeShared<FDoborokuQuizPadInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Input);
	}
}

void UDoborokuQuizTurnWidget::NativeDestruct()
{
	if (Input.IsValid())
	{
		Input->Widget.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Input);
		Input.Reset();
	}
	Super::NativeDestruct();
}

UUserWidget* UDoborokuQuizTurnWidget::FindOwner() const
{
	for (UObject* O = GetOuter(); O; O = O->GetOuter())
		if (UUserWidget* W = Cast<UUserWidget>(O)) if (W != this) return W;
	return nullptr;
}

bool UDoborokuQuizTurnWidget::IsPostGoal(const UUserWidget* Owner) const
{
	return Owner && Owner->GetClass()->GetName().Contains(TEXT("PostGoal"));
}

bool UDoborokuQuizTurnWidget::IsAnswerable(UObject*& OutGS, bool& bPostGoal) const
{
	const UUserWidget* Owner = FindOwner();
	OutGS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!Owner || !OutGS || !Owner->IsInViewport() || !Owner->IsVisible()) return false;
	bPostGoal = IsPostGoal(Owner);
	return !GetBool(OutGS, bPostGoal ? TEXT("bPostGoalQuizResolved") : TEXT("bQuizResolved"));
}

TArray<UObject*> UDoborokuQuizTurnWidget::GetHumans(UObject* GS, bool bPostGoal) const
{
	TArray<UObject*> Humans;
	for (UObject* P : GetObjArray(GS, bPostGoal ? TEXT("PostGoalQuizParticipants") : TEXT("QuizParticipants")))
		if (P && !GetBool(P, TEXT("IsCPUPlayer"))) Humans.Add(P);
	Humans.Sort([](const UObject& A, const UObject& B) { return GetInt(&A, TEXT("PlayerNumber")) < GetInt(&B, TEXT("PlayerNumber")); });
	return Humans;
}

bool UDoborokuQuizTurnWidget::HandleQuizKey(int32 UserIndex, const FKey& Key)
{
	UObject* GS = nullptr;
	bool bPostGoal = false;
	if (!IsAnswerable(GS, bPostGoal)) return false;

	// pad N (Slate user N-1) and keyboard block N belong to SEAT N, not to the N-th answerer: the post-goal quiz is
	// answered by the goaled players only, so with only 2P answering, 1P's pad used to drive 2P and 2P's pad did
	// nothing (2026-09-29 report). The regular quiz skips goaled players the same way.
	EQuizKey Action = QuizPadKey(Key);
	int32 SeatIdx = UserIndex;
	if (Action == EQuizKey::None)
	{
		SeatIdx = QuizKeyboardKey(Key, Action);
		// Space decides like Enter does. With one person playing, every keyboard block is theirs (WASD + Space / E too).
		if (Key == EKeys::SpaceBar) { Action = EQuizKey::Confirm; SeatIdx = 0; }
		// controllers from 2P on: the whole keyboard is 1P's
		if (SeatIdx > 0 && UDoborokuPadSeat::IsShifted(this)) SeatIdx = 0;
		if (SeatIdx > 0)
		{
			int32 HumansInGame = 0;
			for (UObject* P : GetObjArray(GS, TEXT("TurnOrderPlayers"))) if (P && !GetBool(P, TEXT("IsCPUPlayer"))) ++HumansInGame;
			if (HumansInGame == 1) SeatIdx = 0;
		}
	}
	if (Action == EQuizKey::None || SeatIdx < 0) return false;

	const TArray<UObject*> Humans = GetHumans(GS, bPostGoal);
	const int32 HumanIdx = Humans.IndexOfByPredicate([SeatIdx](const UObject* P) { return GetInt(P, TEXT("PlayerNumber")) == SeatIdx + 1; });
	if (HumanIdx == INDEX_NONE) return Key.IsGamepadKey();   // a pad whose player is not answering: swallow it
	switch (Action)
	{
	case EQuizKey::Up:      Move(HumanIdx, 0, -1); break;
	case EQuizKey::Down:    Move(HumanIdx, 0, 1); break;
	case EQuizKey::Left:    Move(HumanIdx, -1, 0); break;
	case EQuizKey::Right:   Move(HumanIdx, 1, 0); break;
	case EQuizKey::Confirm: Confirm(HumanIdx); break;
	default: break;
	}
	return true;
}

void UDoborokuQuizTurnWidget::Move(int32 HumanIdx, int32 DX, int32 DY)
{
	UObject* GS = nullptr;
	bool bPostGoal = false;
	if (!IsAnswerable(GS, bPostGoal)) return;
	const TArray<UObject*> Humans = GetHumans(GS, bPostGoal);
	if (!Humans.IsValidIndex(HumanIdx) || GetInt(Humans[HumanIdx], TEXT("CurrentQuizAnswerIndex"), 0) != -1) return;
	FCursor* C = Cursors.Find(GetInt(Humans[HumanIdx], TEXT("PlayerNumber")));
	if (!C) return;
	if (C->Choice < 0)   // the first press only takes hold of A, so nothing is pre-selected
	{
		C->Choice = 0;
		C->Bump = 1.f;
		return;
	}
	int32 X = C->Choice % 2, Y = C->Choice / 2;
	X = FMath::Clamp(X + DX, 0, 1);
	Y = FMath::Clamp(Y + DY, 0, 1);
	const int32 New = Y * 2 + X;
	if (New != C->Choice) { C->Choice = New; C->Bump = 1.f; }
}

void UDoborokuQuizTurnWidget::Confirm(int32 HumanIdx)
{
	UObject* GS = nullptr;
	bool bPostGoal = false;
	if (!IsAnswerable(GS, bPostGoal)) return;
	const TArray<UObject*> Humans = GetHumans(GS, bPostGoal);
	if (!Humans.IsValidIndex(HumanIdx)) return;
	UObject* P = Humans[HumanIdx];
	if (GetInt(P, TEXT("CurrentQuizAnswerIndex"), 0) != -1) return;
	const FCursor* C = Cursors.Find(GetInt(P, TEXT("PlayerNumber")));
	if (!C || C->Choice < 0) return;   // confirming before anything was picked must not answer A
	const int32 Ints[] = { C->Choice };
	UObject* const Objs[] = { P };
	bool bAccepted = false;
	Call(GS, bPostGoal ? TEXT("SubmitPostGoalQuizAnswer") : TEXT("SubmitQuizAnswer"), Ints, Objs, &bAccepted);
}

void UDoborokuQuizTurnWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	UUserWidget* Owner = FindOwner();
	UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!Owner || !GS || !Root) return;

	bool bPostGoal = false;
	UObject* Dummy = nullptr;
	const bool bAnswerable = IsAnswerable(Dummy, bPostGoal);
	bPostGoal = IsPostGoal(Owner);
	const TArray<UObject*> Humans = GetHumans(GS, bPostGoal);

	// mouse clicks answer for the first human still thinking
	for (UObject* P : Humans)
		if (GetInt(P, TEXT("CurrentQuizAnswerIndex"), 0) == -1)
		{
			if (FObjectPropertyBase* Prop = FindFProperty<FObjectPropertyBase>(Owner->GetClass(), TEXT("HumanPlayerRef")))
				Prop->SetObjectPropertyValue_InContainer(Owner, P);
			break;
		}

	Pulse += InDeltaTime;
	TSet<int32> Seen;
	for (UObject* P : Humans)
	{
		const int32 Seat = GetInt(P, TEXT("PlayerNumber"));
		if (Seat < 1 || Seat > 4) continue;
		Seen.Add(Seat);
		FCursor* C = Cursors.Find(Seat);
		if (!C)
		{
			FCursor N;
			N.Badge = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
			if (BadgeTex.IsValidIndex(Seat - 1) && BadgeTex[Seat - 1]) N.Badge->SetBrushFromTexture(BadgeTex[Seat - 1]);
			UCanvasPanelSlot* S = Root->AddChildToCanvas(N.Badge);
			S->SetSize(FVector2D(CursorSize, CursorSize));
			S->SetAlignment(FVector2D(0.5f, 0.5f));
			N.Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
			FSlateFontInfo F = N.Label->GetFont();
			if (JPFont) F.FontObject = JPFont;
			F.Size = 23;
			F.OutlineSettings.OutlineSize = 3;
			F.OutlineSettings.OutlineColor = FLinearColor(0.1f, 0.06f, 0.02f);
			N.Label->SetFont(F);
			N.Label->SetText(FText::FromString(FString::Printf(TEXT("%dP"), Seat)));
			N.Label->SetColorAndOpacity(FSlateColor(FLinearColor::White));
			UCanvasPanelSlot* LS = Root->AddChildToCanvas(N.Label);
			LS->SetAutoSize(true);
			LS->SetAlignment(FVector2D(0.5f, 0.5f));
			BadgeImages.Add(N.Badge);
			BadgeLabels.Add(N.Label);
			C = &Cursors.Add(Seat, N);
		}

		const bool bShow = bAnswerable && GetInt(P, TEXT("CurrentQuizAnswerIndex"), 0) == -1;
		const ESlateVisibility Vis = bShow ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden;
		C->Badge->SetVisibility(Vis);
		C->Label->SetVisibility(Vis);
		if (!bShow) continue;

		// Nothing picked yet: wait beside the answer grid, clear of every button, so no choice looks
		// pre-selected. Once picked: sit inside the chosen answer, each player in their own slot.
		FVector2D Pos;
		if (C->Choice < 0)
		{
			UWidget* Grid = Owner->GetWidgetFromName(TEXT("AnswerGrid"));
			if (!Grid) continue;
			const FGeometry& GG = Grid->GetCachedGeometry();
			const FVector2D GTL = MyGeometry.AbsoluteToLocal(GG.LocalToAbsolute(FVector2D::ZeroVector));
			const FVector2D GBR = MyGeometry.AbsoluteToLocal(GG.LocalToAbsolute(GG.GetLocalSize()));
			Pos = FVector2D(GTL.X - CursorSize * 0.45f,
			                FMath::Lerp(GTL.Y, GBR.Y, 0.14f + 0.24f * (Seat - 1)));
		}
		else
		{
			UWidget* Btn = Owner->GetWidgetFromName(QuizButtonNames[FMath::Clamp(C->Choice, 0, 3)]);
			if (!Btn) continue;
			const FGeometry& G = Btn->GetCachedGeometry();
			const FVector2D TL = MyGeometry.AbsoluteToLocal(G.LocalToAbsolute(FVector2D::ZeroVector));
			const FVector2D BR = MyGeometry.AbsoluteToLocal(G.LocalToAbsolute(G.GetLocalSize()));
			Pos = FVector2D(FMath::Lerp(TL.X, BR.X, 0.2f + 0.2f * (Seat - 1)),
			                FMath::Min(TL.Y + CursorInset, FMath::Lerp(TL.Y, BR.Y, 0.5f)));
		}
		C->Bump = FMath::Max(0.f, C->Bump - InDeltaTime * 5.f);
		const float Scale = 1.f + 0.07f * FMath::Sin(Pulse * 6.f + Seat) + 0.25f * C->Bump;
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(C->Badge->Slot)) S->SetPosition(Pos);
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(C->Label->Slot)) S->SetPosition(Pos);
		C->Badge->SetRenderScale(FVector2D(Scale));
		C->Label->SetRenderScale(FVector2D(Scale));
	}
	for (TPair<int32, FCursor>& KV : Cursors)
		if (!Seen.Contains(KV.Key))
		{
			KV.Value.Badge->SetVisibility(ESlateVisibility::Hidden);
			KV.Value.Label->SetVisibility(ESlateVisibility::Hidden);
		}
}
