#include "DoborokuMinigameSettings.h"

#include "DoborokuReflection.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Image.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameStateBase.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UObject/UObjectIterator.h"

namespace
{
	/** Sets a number of a Blueprint, whatever its type; an array: all of its numbers. */
	void Put(UObject* O, const TCHAR* Name, double V)
	{
		auto One = [V](const FProperty* P, void* At)
		{
			if (const FNumericProperty* N = CastField<FNumericProperty>(P))
			{
				if (N->IsFloatingPoint()) N->SetFloatingPointPropertyValue(At, V);
				else N->SetIntPropertyValue(At, static_cast<int64>(FMath::RoundToInt(V)));
			}
		};
		const FProperty* P = O ? O->GetClass()->FindPropertyByName(Name) : nullptr;
		if (!P) { UE_LOG(LogTemp, Warning, TEXT("Minigame settings: %s has no %s"), *GetNameSafe(O), Name); return; }
		if (const FArrayProperty* A = CastField<FArrayProperty>(P))
		{
			FScriptArrayHelper H(A, A->ContainerPtrToValuePtr<void>(O));
			for (int32 I = 0; I < H.Num(); ++I) One(A->Inner, H.GetRawPtr(I));
		}
		else One(P, P->ContainerPtrToValuePtr<void>(O));
	}

	AActor* FindByName(UWorld& W, const TCHAR* ClassName)
	{
		for (TActorIterator<AActor> It(&W); It; ++It) if (It->GetClass()->GetName() == ClassName) return *It;
		return nullptr;
	}
}

void DoborokuMinigameSetup::Race(UWorld& World)
{
	const UDoborokuRaceSettings& S = *GetDefault<UDoborokuRaceSettings>();
	UObject* GS = World.GetGameState();
	Put(GS, TEXT("RaceTimeLimit"), S.PlaySeconds);
	Put(GS, TEXT("RaceTimeLimits"), S.PlaySeconds);
	Put(GS, TEXT("GraceSeconds"), S.SecondsAfterThird);
	if (AActor* Plan = FindByName(World, TEXT("BP_RaceObstacles_C")))
	{
		// 2.6 = always two and a third one in 60 % of the sections
		auto Half = [Plan](float Want, const TCHAR* Base, const TCHAR* More)
		{
			const int32 B = FMath::Max(0, FMath::CeilToInt(Want - 0.001f) - 1);
			Put(Plan, Base, B);
			Put(Plan, More, FMath::RoundToInt((Want - B) * 100.f));
		};
		Half(S.ObstaclesFirstHalf, TEXT("Base1"), TEXT("More1"));
		Half(S.ObstaclesSecondHalf, TEXT("Base2"), TEXT("More2"));
		FTimerHandle Later;
		World.GetTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(Plan, [Plan]()
		{
			for (TFieldIterator<FArrayProperty> It(Plan->GetClass(), EFieldIteratorFlags::ExcludeSuper); It; ++It)
				UE_LOG(LogTemp, Log, TEXT("Race obstacles: %s %d"), *It->GetName(), FScriptArrayHelper(*It, It->ContainerPtrToValuePtr<void>(Plan)).Num());
		}), 6.f, false);
	}
	UE_LOG(LogTemp, Log, TEXT("Minigame settings: race %.0f s, obstacles %.1f / %.1f a section, wrong machine %.2f"), S.PlaySeconds, S.ObstaclesFirstHalf, S.ObstaclesSecondHalf, S.WrongMachineSpeed);
}

void DoborokuMinigameSetup::Sewer(UWorld& World)
{
	const UDoborokuSewerSettings& S = *GetDefault<UDoborokuSewerSettings>();
	Put(World.GetGameState(), TEXT("RemainingTime"), S.PlaySeconds);

	// the level has 36 pieces: 6 in each of the 6 parts of the main pipe; a part has 8 places
	constexpr int32 Parts = 6, Places = 8;
	TArray<AActor*> In[Parts];
	int32 Num = 0;
	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		if (!It->GetClass()->GetName().StartsWith(TEXT("BP_Dirt_"))) continue;
		const int32 P = DoborokuRefl::GetInt(*It, TEXT("SectionIndex"), -1);
		if (P >= 0 && P < Parts) { In[P].Add(*It); ++Num; }
	}
	const int32 Want = FMath::Clamp(S.Dirt, Parts, Parts * Places);
	for (int32 I = Num; I > Want; --I)   // fewer: always from the fullest part
	{
		int32 P = 0;
		for (int32 K = 1; K < Parts; ++K) if (In[K].Num() > In[P].Num()) P = K;
		AActor* A = In[P].Last();   // any kind, so that all four kinds stay
		const int32 Pick = (I * 5 + P) % In[P].Num();
		A = In[P][Pick]; In[P].RemoveAt(Pick);
		A->Destroy();
	}
	for (int32 I = Num; I < Want; ++I)   // more: a copy of a piece in the emptiest part, on a free place
	{
		int32 P = 0;
		for (int32 K = 1; K < Parts; ++K) if (In[K].Num() < In[P].Num()) P = K;
		if (In[P].Num() == 0) break;
		uint32 Used = 0;
		for (const AActor* A : In[P]) Used |= 1u << (DoborokuRefl::GetInt(A, TEXT("CellIndex")) % Places);
		int32 Cell = 0;
		while (Cell < Places - 1 && (Used >> Cell & 1u)) ++Cell;
		AActor* From = In[P][(I * 5 + 3) % In[P].Num()];
		FActorSpawnParameters SP;
		SP.Template = From;
		SP.bDeferConstruction = true;
		SP.ObjectFlags |= RF_Transient;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		const FTransform At = From->GetActorTransform();
		AActor* New = World.SpawnActor<AActor>(From->GetClass(), At, SP);
		if (!New) break;
		Put(New, TEXT("CellIndex"), Cell);
		New->FinishSpawning(At, true);
		In[P].Add(New);
	}
	UE_LOG(LogTemp, Log, TEXT("Minigame settings: sewer %.0f s, %d pieces of dirt (level: %d), %d monsters"), S.PlaySeconds, In[0].Num() + In[1].Num() + In[2].Num() + In[3].Num() + In[4].Num() + In[5].Num(), Num, S.Slimes);
}

void DoborokuMinigameSetup::Bridge(UWorld& World)
{
	const UDoborokuBridgeSettings& S = *GetDefault<UDoborokuBridgeSettings>();
	UObject* GS = World.GetGameState();
	Put(GS, TEXT("RemainingTime"), S.PlaySeconds);
	Put(GS, TEXT("StunTime"), S.WrongStopSeconds);
	Put(GS, TEXT("MagSpeed"), S.GlassSpeed);
	int32 Steel = 3, Each = 4;
	if (S.Damages != 15)
	{
		// rust (steel) + three kinds in the concrete with the same number each; the tables of the pictures have at most 5 of a kind
		float Best = 1e9f;
		for (int32 A = 1; A <= 5; ++A)
			for (int32 B = 1; B <= 5; ++B)
			{
				const float D = FMath::Abs(A + 3 * B - S.Damages) * 10.f + FMath::Abs(A - S.Damages / 5.f);
				if (D < Best) { Best = D; Steel = A; Each = B; }
			}
		Put(GS, TEXT("SteelPerBridge"), Steel);
		Put(GS, TEXT("PerConcreteType"), Each);
		// the second and third picture have their own numbers (4 4 4 and 6 rust, 4 1 4): scale them
		auto Scale = [GS](const TCHAR* Name, float By, int32 Max)
		{
			const FArrayProperty* A = CastField<FArrayProperty>(GS->GetClass()->FindPropertyByName(Name));
			const FIntProperty* N = A ? CastField<FIntProperty>(A->Inner) : nullptr;
			if (!N) return;
			FScriptArrayHelper H(A, A->ContainerPtrToValuePtr<void>(GS));
			for (int32 I = 0; I < H.Num(); ++I) N->SetPropertyValue(H.GetRawPtr(I), FMath::Clamp(FMath::RoundToInt(N->GetPropertyValue(H.GetRawPtr(I)) * By), 1, Max));
		};
		Scale(TEXT("NeedSteel"), Steel / 3.f, 8);
		for (const TCHAR* N : { TEXT("NeedRebar"), TEXT("NeedSpall"), TEXT("NeedEff") }) Scale(N, Each / 4.f, 5);
	}
	UE_LOG(LogTemp, Log, TEXT("Minigame settings: bridge %.0f s, %d damages (rust %d, others %d each), wrong stop %.1f s, glass %.0f"), S.PlaySeconds, Steel + 3 * Each, Steel, Each, S.WrongStopSeconds, S.GlassSpeed);
}

int32 DoborokuMinigameSetup::PaintNumber(FSlateWindowElementList& Out, int32 Layer, const FGeometry& In, const FBox2f& Box, const FLinearColor& Back, const FLinearColor& Ink, int32 Number)
{
	const FVector2f Size(In.GetLocalSize()), At = Box.Min * Size, Ext = (Box.Max - Box.Min) * Size;
	FSlateDrawElement::MakeBox(Out, Layer + 1, In.ToPaintGeometry(Ext, FSlateLayoutTransform(At)), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, Back);
	UFont* Jp = LoadObject<UFont>(nullptr, TEXT("/Game/Doboroku/UI/Fonts/F_BIZUDGothicB.F_BIZUDGothicB"));
	const FString Text = FString::FromInt(Number);
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Font = [Jp](float Px) { return Jp ? FSlateFontInfo(Jp, Px, TEXT("Bold")) : FCoreStyle::GetDefaultFontStyle("Bold", Px); };
	const FVector2f M(Measure->Measure(Text, Font(100.f)));
	const float Px = FMath::Max(4.f, 100.f * FMath::Min(Ext.X * 0.94f / FMath::Max(M.X, 1.f), Ext.Y * 1.12f / FMath::Max(M.Y, 1.f)));
	const FVector2f T = M * (Px / 100.f);
	FSlateDrawElement::MakeText(Out, Layer + 2, In.ToPaintGeometry(T, FSlateLayoutTransform(At + (Ext - T) * 0.5f)), Text, Font(Px), ESlateDrawEffect::None, Ink);
	return Layer + 2;
}

int32 UDoborokuTimePatch::NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	const UImage* P = Picture.Get();
	if (!P || !P->IsVisible()) return Layer;
	// the picture in the coordinates of this widget
	const FGeometry& G = P->GetPaintSpaceGeometry();   // not the cached one: that is in desktop space, off by the place of the window
	const FVector2f A(Geo.AbsoluteToLocal(G.LocalToAbsolute(FVector2D::ZeroVector))), B(Geo.AbsoluteToLocal(G.LocalToAbsolute(G.GetLocalSize())));
	if (B.X - A.X < 10.f) return Layer;
	const FGeometry Pic = Geo.MakeChild(B - A, FSlateLayoutTransform(A));
	return DoborokuMinigameSetup::PaintNumber(Out, Layer, Pic, FBox2f(FVector2f(0.2065f, 0.7435f), FVector2f(0.2600f, 0.8045f)),
		FLinearColor::FromSRGBColor(FColor(0, 92, 232)), FLinearColor::FromSRGBColor(FColor(255, 206, 48)), Number);
}

bool DoborokuMinigameSetup::FixSewerPicture(UWorld& World)
{
	const int32 Number = FMath::RoundToInt(GetDefault<UDoborokuSewerSettings>()->PlaySeconds);
	if (Number == 45) return true;
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		if (It->GetWorld() != &World || !It->IsInViewport() || !It->WidgetTree) continue;
		UImage* Found = nullptr;
		It->WidgetTree->ForEachWidget([&Found](UWidget* W)
		{
			UImage* I = Cast<UImage>(W);
			const UObject* R = I ? I->GetBrush().GetResourceObject() : nullptr;
			if (R && R->GetName().StartsWith(TEXT("T_PipeCleanerIntro"))) Found = I;
		});
		if (!Found) continue;
		UDoborokuTimePatch* Patch = CreateWidget<UDoborokuTimePatch>(&World, UDoborokuTimePatch::StaticClass());
		if (!Patch) return true;
		Patch->Picture = Found;
		Patch->Number = Number;
		Patch->SetVisibility(ESlateVisibility::HitTestInvisible);
		Patch->AddToViewport(700);
		return true;
	}
	return false;
}
