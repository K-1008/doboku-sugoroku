// Ruby (furigana) decorator for RichTextBlock.
//
// Markup: <ruby text="はし">橋</> renders "はし" as small kana stacked above "橋", inline with
// the surrounding text, the same way image/hyperlink decorators plug into UE's rich text markup
// (see Engine/Source/Runtime/UMG/.../RichTextBlockImageDecorator for the pattern this follows).
//
// Used by the quiz widgets (WBP_Quiz, WBP_PostGoalQuiz2) so 4th-grade-and-up kanji in quiz
// questions/choices can carry readings without dropping the kanji itself.
#pragma once

#include "CoreMinimal.h"
#include "Components/RichTextBlockDecorator.h"
#include "DoborokuRubyTextDecorator.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuRubyTextDecorator : public URichTextBlockDecorator
{
	GENERATED_BODY()

public:
	UDoborokuRubyTextDecorator(const FObjectInitializer& ObjectInitializer);

	virtual TSharedPtr<class ITextDecorator> CreateDecorator(URichTextBlock* InOwner) override;

	// Furigana font size as a fraction of the surrounding text's font size.
	UPROPERTY(EditAnywhere, Category = "Ruby")
	float RubyScale = 0.46f;

	// Extra horizontal breathing room on each side of a ruby unit, in slate units.
	UPROPERTY(EditAnywhere, Category = "Ruby")
	float SidePadding = 1.f;
};
