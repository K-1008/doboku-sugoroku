// Keeps the 16:9 screens in shape on other window shapes (16:10 notebooks, ultrawide, a window with a title bar).
// The UMG screens place their pictures by percent of the screen, so on 1920x1200 every logo, button and panel was 11%
// taller, and on 21:9 33% wider. Together with UIScaleRule=ScaleToFit (DefaultEngine.ini: the UI is always at least
// 1920x1080 units) this moves the percent anchors into the centred 16:9 part. Anchors that touch a screen edge stay
// (full screen dimmers, corner notes). On 16:9 nothing is changed. 2026-12-23
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Widgets/Layout/Anchors.h"
#include "DoborokuUIFit.generated.h"

class UCanvasPanelSlot;
class UUserWidget;
class UWidget;

UCLASS()
class DOBOROKU_DEV_API UDoborokuUIFit : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
private:
	bool Tick(float DeltaTime);
	/** Extra = how much larger the screen is than the 1920x1080 design, in UI units. */
	void Fit(UWidget* W, const FVector2D& Extra);
	void FitWidget(UUserWidget* U, const FVector2D& Extra);
	TMap<TWeakObjectPtr<UCanvasPanelSlot>, FAnchors> Original;
	FVector2D LastExtra = FVector2D::ZeroVector;
	FTSTicker::FDelegateHandle Handle;
	float Wait = 0.f;
};
