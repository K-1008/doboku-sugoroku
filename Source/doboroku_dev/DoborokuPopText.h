// A text block that shows the painted sign for its words when there is one ("3", "2", "1", "おわり！" ...),
// in the look of T_Race_Start. Blueprints keep using it as a TextBlock; words without a sign stay text.
#pragma once

#include "CoreMinimal.h"
#include "Components/TextBlock.h"
#include "DoborokuPopText.generated.h"

class UTexture2D;

UCLASS(meta = (DisplayName = "Doboroku Pop Text"))
class DOBOROKU_DEV_API UDoborokuPopText : public UTextBlock
{
	GENERATED_BODY()
public:
	/** Size of the sign, 1 = one texture pixel per design pixel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Doboroku")
	float ArtScale = 1.f;

	virtual void SetText(FText InText) override;
	virtual void SynchronizeProperties() override;
	virtual void ReleaseSlateResources(bool bReleaseChildren) override;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	void ApplyArt(const FString& Words);

	UPROPERTY(Transient) TObjectPtr<UTexture2D> Art;
	FSlateBrush ArtBrush;
	TSharedPtr<class SImage> ArtImage;
};
