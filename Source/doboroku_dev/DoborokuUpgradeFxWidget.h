// Screen effects for the grade-up show (建設・グレードアップUI手順書 §18): a yellow-white flash and the up-arrow
// grade-up icon popping in, then fading. Created by ADoborokuBuiltSwitch, removes itself after Life seconds.
// UDoborokuWorldIconWidget is the small icon (a shield) a WidgetComponent keeps above an upgraded facility.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DoborokuUpgradeFxWidget.generated.h"

class UImage;
class UTexture2D;

UCLASS()
class DOBOROKU_DEV_API UDoborokuUpgradeFxWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "UpgradeFx") float Life = 2.8f;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UPROPERTY(Transient) TObjectPtr<UImage> Flash;
	UPROPERTY(Transient) TObjectPtr<UImage> Arrow;
	float Age = 0.f;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuWorldIconWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetIcon(UTexture2D* Tex);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UPROPERTY(Transient) TObjectPtr<UImage> Icon;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> PendingTex;
	float Age = 0.f;
};
