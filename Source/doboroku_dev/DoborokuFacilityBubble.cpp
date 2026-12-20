#include "DoborokuFacilityBubble.h"
#include "DoborokuReflection.h"
#include "DoborokuSpeechBubble.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "DoborokuBuiltSwitch.h"
#include "DoborokuResidentNPC.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

DEFINE_LOG_CATEGORY_STATIC(LogFacilityBubble, Log, All);

namespace
{
	// Array<UserDefinedStruct>[Index].Field (user-defined struct fields are named "Field_<n>_<GUID>")
	bool GetStructArrayBool(const UObject* Obj, FName ArrayName, int32 Index, const FString& Field, bool& Out)
	{
		if (!Obj) return false;
		const FArrayProperty* AP = FindFProperty<FArrayProperty>(Obj->GetClass(), ArrayName);
		if (!AP) return false;
		const FStructProperty* SP = CastField<FStructProperty>(AP->Inner);
		if (!SP) return false;
		FScriptArrayHelper Helper(AP, AP->ContainerPtrToValuePtr<void>(Obj));
		if (!Helper.IsValidIndex(Index)) return false;
		const uint8* Elem = Helper.GetRawPtr(Index);
		for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
		{
			const FString N = It->GetName();
			if (N == Field || N.StartsWith(Field + TEXT("_")))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { Out = B->GetPropertyValue_InContainer(Elem); return true; }
		}
		return false;
	}
}

ADoborokuFacilityBubble::ADoborokuFacilityBubble()
{
	PrimaryActorTick.bCanEverTick = true;
	// project the bubble after the camera has moved this frame, or it trails the speaker while the camera pans
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

bool ADoborokuFacilityBubble::ReadBuilt(bool& bOut) const
{
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!GetStructArrayBool(GS, StateArray, MajorIndex, TEXT("IsBuilt"), bOut)) return false;
	// The rules mark it built the moment it is chosen, before its construction show has played. Follow what the map
	// actually shows (the BuiltSwitch for the same construction) so the "after" line never comes before the paving.
	for (TActorIterator<ADoborokuBuiltSwitch> It(GetWorld()); It; ++It)
		if (It->MajorIndex == MajorIndex && It->StateArray == StateArray) { bOut = It->bShownBuilt; break; }
	return true;
}

void ADoborokuFacilityBubble::Hide()
{
	if (Bubble && Bubble->IsInViewport()) Bubble->RemoveFromParent();
	SetTalker(nullptr);
}

void ADoborokuFacilityBubble::SetTalker(AActor* Who)
{
	// a resident speaker turns to the camera and plays its talking animation while its line is on screen
	if (ADoborokuResidentNPC* Old = Cast<ADoborokuResidentNPC>(Talker.Get()))
		if (Old != Who && Old->IsSpeaking()) Old->SetSpeaking(false);
	Talker = Who;
	if (ADoborokuResidentNPC* NPC = Cast<ADoborokuResidentNPC>(Who))
		if (!NPC->IsSpeaking()) NPC->SetSpeaking(true);
}

void ADoborokuFacilityBubble::EndPlay(const EEndPlayReason::Type Reason)
{
	Hide();
	Super::EndPlay(Reason);
}

void ADoborokuFacilityBubble::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bEnabled) { Hide(); return; }
	if (!BeforeTexture) return;

	bool bBuilt = false;
	if (!ReadBuilt(bBuilt)) { Hide(); return; }   // title screen / rules not initialised yet
	if (bHaveState && bBuilt && !bWasBuilt) AfterLeft = AfterTime;
	if (!bBuilt) AfterLeft = 0.f;
	bWasBuilt = bBuilt;
	bHaveState = true;
	if (AfterLeft > 0.f) AfterLeft -= Dt;

	if (!Speaker && !bWarned)
	{
		bWarned = true;
		UE_LOG(LogFacilityBubble, Warning, TEXT("%s: Speaker is not assigned; using the actor's own location."), *GetName());
	}
	// the "after" line comes from another resident (AfterSpeaker) when one is set
	AActor* Who = (bBuilt && AfterSpeaker) ? AfterSpeaker.Get() : Speaker.Get();
	const FVector Base = Who ? Who->GetActorLocation() : GetActorLocation();

	// checked every frame: the bubble must vanish the moment the piece stops
	bool bWalkerNear = false;
	{
		// speak only while a piece near the speaker is actually walking (user request 2026-09-25)
		if (PieceClass)
		{
			TArray<AActor*> Pieces;
			UGameplayStatics::GetAllActorsOfClass(this, PieceClass, Pieces);
			for (AActor* P : Pieces)
				if (P && DoborokuRefl::GetBool(P, TEXT("bIsMoving")) && FVector::Dist2D(P->GetActorLocation(), Base) <= PieceRange)
				{
					bWalkerNear = true;
					break;
				}
		}
	}
	if (bWalkerNear) ShowLeft = MovingHoldTime;
	else if (ShowLeft > 0.f) ShowLeft -= Dt;

	const bool bHasLine = !bBuilt || (AfterLeft > 0.f && AfterTexture);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!bHasLine || (!bWalkerNear && ShowLeft <= 0.f) || !PC) { Hide(); return; }

	if (!Bubble)
	{
		Bubble = CreateWidget<UDoborokuSpeechBubble>(PC);
		if (!Bubble) return;
		Bubble->Setup(BeforeTexture, AfterTexture, nullptr, BubbleWidth, TailAlignment);
		Bubble->SetAlignmentInViewport(TailAlignment);
	}
	Bubble->SetKind(bBuilt ? EBubbleKind::Completed : EBubbleKind::Before);

	FVector2D Screen;
	if (PC->ProjectWorldLocationToScreen(Base + SpeakerOffset, Screen, true))
	{
		// the viewport slot (and its alignment) is dropped on RemoveFromParent, so set it again on every re-add
		if (!Bubble->IsInViewport()) { Bubble->AddToViewport(-10); Bubble->SetAlignmentInViewport(Bubble->TailAlignment()); }
		Bubble->SetPositionInViewport(Screen, true);
		SetTalker(Who);
	}
	else Hide();
}
