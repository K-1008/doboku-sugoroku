#include "DoborokuCPUFastMode.h"

#include "Blueprint/UserWidget.h"
#include "Components/TextBlock.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"

UDoborokuCPUFastMode* UDoborokuCPUFastMode::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UDoborokuCPUFastMode>() : nullptr;
}

TSharedRef<SWidget> UDoborokuCPUFastCheckBox::RebuildWidget()
{
	OnCheckStateChanged.AddUniqueDynamic(this, &UDoborokuCPUFastCheckBox::HandleChanged);
	if (const UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this))   // null in the widget designer
	{
		SetCheckedState(M->bEnabled ? ECheckBoxState::Checked : ECheckBoxState::Unchecked);
	}
	return Super::RebuildWidget();
}

void UDoborokuCPUFastCheckBox::SyncFromMode()
{
	if (const UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this))
		SetCheckedState(M->bEnabled ? ECheckBoxState::Checked : ECheckBoxState::Unchecked);
}

void UDoborokuCPUFastCheckBox::HandleChanged(bool bIsChecked)
{
	if (UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this)) M->bEnabled = bIsChecked;
}

TSharedRef<SWidget> UDoborokuCPUFastSlider::RebuildWidget()
{
	SetMinValue(UDoborokuCPUFastMode::MinScale);
	SetMaxValue(UDoborokuCPUFastMode::MaxScale);
	SetStepSize(0.1f);
	OnValueChanged.AddUniqueDynamic(this, &UDoborokuCPUFastSlider::HandleChanged);
	const UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this);   // null in the widget designer
	const float Scale = M ? M->CPUSpeedScale : UDoborokuCPUFastMode::MinScale;
	SetValue(Scale);
	TSharedRef<SWidget> W = Super::RebuildWidget();
	ShowValue(Scale);
	return W;
}

void UDoborokuCPUFastSlider::SyncFromMode()
{
	if (const UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this)) { SetValue(M->CPUSpeedScale); ShowValue(M->CPUSpeedScale); }
}

void UDoborokuCPUFastSlider::HandleChanged(float NewValue)
{
	const float Scale = FMath::Clamp(FMath::RoundToFloat(NewValue * 10.f) / 10.f, UDoborokuCPUFastMode::MinScale, UDoborokuCPUFastMode::MaxScale);
	if (UDoborokuCPUFastMode* M = UDoborokuCPUFastMode::Get(this)) M->CPUSpeedScale = Scale;
	ShowValue(Scale);
}

void UDoborokuCPUFastSlider::ShowValue(float Scale)
{
	const UUserWidget* Owner = GetTypedOuter<UUserWidget>();
	if (UTextBlock* T = Owner ? Cast<UTextBlock>(Owner->GetWidgetFromName(ValueTextName)) : nullptr)
	{
		T->SetText(FText::FromString(FString::Printf(TEXT("%.1f"), Scale)));
	}
}
