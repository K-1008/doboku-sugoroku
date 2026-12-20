#include "DoborokuRubyTextDecorator.h"
#include "Components/RichTextBlock.h"
#include "Framework/Text/ITextDecorator.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBox.h"

class FDoborokuRubyDecorator : public FRichTextDecorator
{
public:
	FDoborokuRubyDecorator(URichTextBlock* InOwner, float InRubyScale, float InSidePadding)
		: FRichTextDecorator(InOwner)
		, RubyScale(InRubyScale)
		, SidePadding(InSidePadding)
	{
	}

	virtual bool Supports(const FTextRunParseResults& RunParseResult, const FString& Text) const override
	{
		return RunParseResult.Name == TEXT("ruby");
	}

protected:
	virtual TSharedPtr<SWidget> CreateDecoratorWidget(const FTextRunInfo& RunInfo, const FTextBlockStyle& DefaultTextStyle) const override
	{
		FString Furigana;
		if (const FString* Found = RunInfo.MetaData.Find(TEXT("text")))
		{
			Furigana = *Found;
		}

		FTextBlockStyle RubyStyle = DefaultTextStyle;
		RubyStyle.Font.Size = FMath::Max(6, FMath::RoundToInt(DefaultTextStyle.Font.Size * RubyScale));
		// Shadow and outline sized for the base text smear small furigana into a blur; scale them with the text.
		RubyStyle.ShadowOffset = FVector2D(DefaultTextStyle.ShadowOffset) * RubyScale;
		RubyStyle.Font.OutlineSettings.OutlineSize = FMath::RoundToInt(DefaultTextStyle.Font.OutlineSettings.OutlineSize * RubyScale);

		return SNew(SBox)
			.Padding(FMargin(SidePadding, 0.f, SidePadding, 0.f))
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot()
				.AutoHeight()
				.HAlign(HAlign_Center)
				[
					SNew(STextBlock)
					.Text(FText::FromString(Furigana))
					.TextStyle(&RubyStyle)
				]
				+ SVerticalBox::Slot()
				.AutoHeight()
				.HAlign(HAlign_Center)
				[
					SNew(STextBlock)
					.Text(RunInfo.Content)
					.TextStyle(&DefaultTextStyle)
				]
			];
	}

private:
	float RubyScale;
	float SidePadding;
};

UDoborokuRubyTextDecorator::UDoborokuRubyTextDecorator(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

TSharedPtr<ITextDecorator> UDoborokuRubyTextDecorator::CreateDecorator(URichTextBlock* InOwner)
{
	return MakeShared<FDoborokuRubyDecorator>(InOwner, RubyScale, SidePadding);
}
