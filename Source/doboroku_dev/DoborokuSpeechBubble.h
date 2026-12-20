// A speech bubble drawn in the viewport next to a world actor (cars near the bridge, resident NPCs of facilities).
// The look comes from up to three textures (before / completed / damaged, see Docs/マップ/建設マス/*).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Styling/SlateBrush.h"
#include "DoborokuSpeechBubble.generated.h"

class UTexture2D;

UENUM()
enum class EBubbleKind : uint8
{
	Before,     // 建設前
	Completed,  // 建設済み
	Damaged     // 災害後
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuSpeechBubble : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Completed / Damaged may be null (Before is used instead). Each brush keeps its own texture's aspect ratio.
	 *  InTail = where the tail tip sits inside the image (0..1), i.e. the point that should touch the speaker. */
	void Setup(UTexture2D* Before, UTexture2D* Completed, UTexture2D* Damaged, float InWidth, FVector2D InTail = FVector2D(0.03, 0.53));
	void SetKind(EBubbleKind K) { Kind = K; }
	FVector2D TailAlignment() const { return Tail; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	const FSlateBrush* CurrentBrush() const;

	FSlateBrush Brushes[3];
	EBubbleKind Kind = EBubbleKind::Before;
	float Width = 520.f;
	FVector2D Tail = FVector2D(0.03, 0.53);
};
