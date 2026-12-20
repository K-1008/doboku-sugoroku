#include "DoborokuSpeechBubble.h"
#include "Engine/Texture2D.h"
#include "Widgets/Images/SImage.h"

void UDoborokuSpeechBubble::Setup(UTexture2D* Before, UTexture2D* Completed, UTexture2D* Damaged, float InWidth, FVector2D InTail)
{
	Width = InWidth;
	Tail = InTail;
	UTexture2D* Tex[3] = { Before, Completed ? Completed : Before, Damaged ? Damaged : Before };
	for (int32 i = 0; i < 3; ++i)
	{
		const float Aspect = (Tex[i] && Tex[i]->GetSizeX() > 0) ? float(Tex[i]->GetSizeY()) / float(Tex[i]->GetSizeX()) : 0.5f;
		Brushes[i] = FSlateBrush();
		Brushes[i].DrawAs = ESlateBrushDrawType::Image;
		Brushes[i].SetResourceObject(Tex[i]);
		Brushes[i].ImageSize = FVector2D(Width, Width * Aspect);
	}
}

const FSlateBrush* UDoborokuSpeechBubble::CurrentBrush() const
{
	return &Brushes[static_cast<int32>(Kind)];
}

TSharedRef<SWidget> UDoborokuSpeechBubble::RebuildWidget()
{
	return SNew(SImage).Image(TAttribute<const FSlateBrush*>::CreateWeakLambda(this, [this]() { return CurrentBrush(); }));
}
