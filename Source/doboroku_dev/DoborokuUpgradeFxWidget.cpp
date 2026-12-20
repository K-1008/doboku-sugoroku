#include "DoborokuUpgradeFxWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Engine/Texture2D.h"

TSharedRef<SWidget> UDoborokuUpgradeFxWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("UpgradeFxRoot"));
		WidgetTree->RootWidget = Root;
		Flash = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("UpgradeFlash"));
		UCanvasPanelSlot* FS = Root->AddChildToCanvas(Flash);
		FS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		FS->SetOffsets(FMargin(0.f));
		Flash->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr, TEXT("/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture")));
		Flash->SetColorAndOpacity(FLinearColor(1.f, 0.95f, 0.6f, 0.f));
		Arrow = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("UpgradeArrow"));
		UCanvasPanelSlot* AS = Root->AddChildToCanvas(Arrow);
		AS->SetAnchors(FAnchors(0.5f, 0.5f));
		AS->SetAlignment(FVector2D(0.5f, 0.5f));
		AS->SetOffsets(FMargin(0.f, 170.f, 220.f, 226.f));   // below the message, above the facility
		Arrow->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr, TEXT("/Game/Doboroku/UI/ConstructionV2/T_UG_Icon.T_UG_Icon")));
		Arrow->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		Arrow->SetRenderOpacity(0.f);
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

void UDoborokuUpgradeFxWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Age += InDeltaTime;
	if (Flash)
	{
		const float A = Age < 0.15f ? Age / 0.15f : FMath::Max(0.f, 1.f - (Age - 0.15f) / 0.7f);
		Flash->SetColorAndOpacity(FLinearColor(1.f, 0.95f, 0.6f, 0.55f * A));
	}
	if (Arrow)
	{
		const float T = FMath::Clamp(Age / 0.35f, 0.f, 1.f);
		const float Pop = T < 1.f ? FMath::Lerp(0.2f, 1.25f, T) : FMath::Lerp(1.25f, 1.f, FMath::Clamp((Age - 0.35f) / 0.2f, 0.f, 1.f));
		Arrow->SetRenderScale(FVector2D(Pop));
		Arrow->SetRenderTranslation(FVector2D(0.f, -40.f * FMath::Clamp(Age / Life, 0.f, 1.f) + 6.f * FMath::Sin(Age * 6.f)));
		Arrow->SetRenderOpacity(FMath::Min(1.f, Age / 0.15f) * FMath::Clamp((Life - Age) / 0.4f, 0.f, 1.f));
	}
	if (Age >= Life) RemoveFromParent();
}

TSharedRef<SWidget> UDoborokuWorldIconWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("WorldIconRoot"));
		WidgetTree->RootWidget = Root;
		Icon = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("WorldIcon"));
		UCanvasPanelSlot* S = Root->AddChildToCanvas(Icon);
		S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		S->SetOffsets(FMargin(0.f));
		Icon->SetRenderTransformPivot(FVector2D(0.5f, 1.f));
		if (PendingTex) Icon->SetBrushFromTexture(PendingTex);
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

void UDoborokuWorldIconWidget::SetIcon(UTexture2D* Tex)
{
	PendingTex = Tex;
	if (Icon && Tex) Icon->SetBrushFromTexture(Tex);
}

void UDoborokuWorldIconWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Age += InDeltaTime;
	if (Icon) Icon->SetRenderTranslation(FVector2D(0.f, 4.f * FMath::Sin(Age * 2.5f)));   // gentle bob
}
