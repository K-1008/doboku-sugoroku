#include "DoborokuPadMenuWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Components/PanelWidget.h"
#include "Components/SizeBox.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"

/** Sees every key / pad button before the rest of Slate and hands them to the menu widget. */
class FDoborokuPadMenuNavInput : public IInputProcessor
{
public:
	explicit FDoborokuPadMenuNavInput(UDoborokuPadMenuWidget* InWidget) : Widget(InWidget) {}
	virtual void Tick(const float DeltaTime, FSlateApplication& SlateApp, TSharedRef<ICursor> Cursor) override {}
	virtual bool HandleKeyDownEvent(FSlateApplication& SlateApp, const FKeyEvent& E) override
	{
		UDoborokuPadMenuWidget* W = Widget.Get();
		return W && W->HandlePadMenuKey(E.GetKey());
	}
	virtual const TCHAR* GetDebugName() const override { return TEXT("DoborokuPadMenuNav"); }
	TWeakObjectPtr<UDoborokuPadMenuWidget> Widget;
};

namespace
{
	enum class ENavKey : uint8 { None, Up, Down, Left, Right, Confirm, Back };

	ENavKey MapKey(const FKey& K)
	{
		if (K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) return ENavKey::Up;
		if (K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) return ENavKey::Down;
		if (K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left) return ENavKey::Left;
		if (K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right) return ENavKey::Right;
		if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) return ENavKey::Confirm;
		if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) return ENavKey::Back;
		return ENavKey::None;
	}
}

TSharedRef<SWidget> UDoborokuPadMenuWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		WidgetTree->RootWidget = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("PadMenuNavRoot"));
	}
	return Super::RebuildWidget();
}

void UDoborokuPadMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetVisibility(ESlateVisibility::HitTestInvisible);
	if (!Input.IsValid() && FSlateApplication::IsInitialized())
	{
		Input = MakeShared<FDoborokuPadMenuNavInput>(this);
		FSlateApplication::Get().RegisterInputPreProcessor(Input);
	}
}

void UDoborokuPadMenuWidget::NativeDestruct()
{
	if (Input.IsValid())
	{
		Input->Widget.Reset();
		if (FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Input);
		Input.Reset();
	}
	// hand keyboard focus back to the game when the menu screen goes away
	if (FSlateApplication::IsInitialized()) FSlateApplication::Get().SetAllUserFocusToGameViewport();
	Super::NativeDestruct();
}

UUserWidget* UDoborokuPadMenuWidget::FindOwner() const
{
	for (UObject* O = GetOuter(); O; O = O->GetOuter())
		if (UUserWidget* W = Cast<UUserWidget>(O)) if (W != this) return W;
	return nullptr;
}

void UDoborokuPadMenuWidget::CollectButtonsRecursive(UWidget* W, TArray<UButton*>& Out) const
{
	if (!W) return;
	if (UButton* Btn = Cast<UButton>(W))
	{
		if (Btn->IsVisible() && Btn->GetIsEnabled()) Out.Add(Btn);
	}
	if (UPanelWidget* Panel = Cast<UPanelWidget>(W))
	{
		for (int32 i = 0; i < Panel->GetChildrenCount(); ++i)
			CollectButtonsRecursive(Panel->GetChildAt(i), Out);
	}
}

void UDoborokuPadMenuWidget::CollectButtons(TArray<UButton*>& Out) const
{
	Out.Reset();
	UUserWidget* Owner = FindOwner();
	if (!Owner || !Owner->IsInViewport() || !Owner->IsVisible()) return;
	CollectButtonsRecursive(Owner->GetRootWidget(), Out);
}

UButton* UDoborokuPadMenuWidget::FindBackButton(const TArray<UButton*>& Buttons) const
{
	for (UButton* B : Buttons)
	{
		const FString Name = B->GetName();
		if (Name.Contains(TEXT("Back")) || Name.Contains(TEXT("Close"))) return B;
	}
	return nullptr;
}

void UDoborokuPadMenuWidget::Move(int32 DX, int32 DY)
{
	TArray<UButton*> Buttons;
	CollectButtons(Buttons);
	if (Buttons.Num() == 0) { Selected.Reset(); return; }

	UButton* Cur = Selected.Get();
	if (!Cur || !Buttons.Contains(Cur)) { Selected = Buttons[0]; return; }

	const FGeometry& CurGeo = Cur->GetCachedGeometry();
	const FVector2D CurCenter = CurGeo.GetAbsolutePosition() + CurGeo.GetAbsoluteSize() * 0.5f;
	const FVector2D Dir(static_cast<float>(DX), static_cast<float>(DY));

	UButton* Best = nullptr;
	float BestScore = TNumericLimits<float>::Max();
	for (UButton* B : Buttons)
	{
		if (B == Cur) continue;
		const FGeometry& G = B->GetCachedGeometry();
		const FVector2D Center = G.GetAbsolutePosition() + G.GetAbsoluteSize() * 0.5f;
		const FVector2D Delta = Center - CurCenter;
		const float Along = FVector2D::DotProduct(Delta, Dir);
		if (Along <= 1.f) continue;   // must actually sit in the pressed direction
		const float Perp = FMath::Abs(Delta.X * Dir.Y - Delta.Y * Dir.X);
		const float Score = Along + Perp * 2.f;   // prefer closely aligned candidates over merely close ones
		if (Score < BestScore) { BestScore = Score; Best = B; }
	}
	if (Best) Selected = Best;
}

void UDoborokuPadMenuWidget::Confirm()
{
	if (UButton* B = Selected.Get())
	{
		B->OnClicked.Broadcast();
	}
}

void UDoborokuPadMenuWidget::Back()
{
	TArray<UButton*> Buttons;
	CollectButtons(Buttons);
	if (UButton* B = FindBackButton(Buttons))
	{
		B->OnClicked.Broadcast();
	}
}

bool UDoborokuPadMenuWidget::HandlePadMenuKey(const FKey& Key)
{
	UUserWidget* Owner = FindOwner();
	if (!Owner || !Owner->IsInViewport() || !Owner->IsVisible()) return false;
	// Only swallow the key when this menu really has something to press; otherwise Space / Enter / WASD
	// must reach the game (keyboard play stopped working while a button-less screen stayed in the viewport).
	TArray<UButton*> Buttons;
	CollectButtons(Buttons);
	if (Buttons.Num() == 0) return false;

	switch (MapKey(Key))
	{
	case ENavKey::Up:      Move(0, -1); return true;
	case ENavKey::Down:    Move(0, 1); return true;
	case ENavKey::Left:    Move(-1, 0); return true;
	case ENavKey::Right:   Move(1, 0); return true;
	case ENavKey::Confirm: Confirm(); return true;
	case ENavKey::Back:    Back(); return true;
	default: return false;
	}
}

void UDoborokuPadMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	TArray<UButton*> Buttons;
	CollectButtons(Buttons);

	UButton* Cur = Selected.Get();
	if (Buttons.Num() == 0) { Selected.Reset(); return; }
	if (!Cur || !Buttons.Contains(Cur))
	{
		// no SetKeyboardFocus here: a focused button kept the focus after its screen closed, so the game
		// viewport stopped receiving keyboard input (and Enter clicked the button twice)
		Cur = Buttons[0];
		Selected = Cur;
	}

	Pulse += InDeltaTime;
	const float Scale = 1.f + 0.06f * FMath::Sin(Pulse * 6.f);
	for (UButton* B : Buttons)
	{
		if (B == Cur)
		{
			B->SetRenderScale(FVector2D(Scale));
			B->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		}
		else
		{
			B->SetRenderScale(FVector2D(1.f));
		}
	}
}
