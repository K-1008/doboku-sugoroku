#include "DoborokuShowArbiter.h"
#include "DoborokuScorePopupWidget.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameStateBase.h"

namespace
{
	// flags of presentations that are only QUEUED (waiting for a free turn); a running show keeps its flag too,
	// but the slot below stops a second show from starting while it runs
	const TCHAR* const GShowFlags[] = {
		TEXT("bBridgeEventBlocking"),
		TEXT("bRainEventBlocking"),
		TEXT("bConstructionEventBlocking"),
		TEXT("bQuakeEventBlocking"),
		TEXT("bInspectionEventBlocking"),  // ADoborokuInspectionShow (2026-09-25)
		TEXT("bPostGoalQuizQueued"),     // Blueprint side: it waits for the map shows, never the other way round
	};

	TWeakObjectPtr<const AActor> GSlot;
	int32 GNoDamageSerial = 0;

	bool CallBoolFunction(UObject* Obj, FName FuncName, bool& Out)
	{
		if (!Obj) return false;
		UFunction* F = Obj->FindFunction(FuncName);
		if (!F) return false;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		Obj->ProcessEvent(F, Buf);
		bool bFound = false;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (It->HasAnyPropertyFlags(CPF_OutParm))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { Out = B->GetPropertyValue_InContainer(Buf); bFound = true; }
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return bFound;
	}
}

namespace DoborokuShows
{
	bool IsTurnBlockedIgnoringShows(UWorld* World)
	{
		UObject* GS = World ? World->GetGameState() : nullptr;
		if (!GS) return true;
		FBoolProperty* Props[UE_ARRAY_COUNT(GShowFlags)] = {};
		bool Saved[UE_ARRAY_COUNT(GShowFlags)] = {};
		for (int32 i = 0; i < UE_ARRAY_COUNT(GShowFlags); ++i)
		{
			Props[i] = FindFProperty<FBoolProperty>(GS->GetClass(), GShowFlags[i]);
			if (!Props[i]) continue;
			Saved[i] = Props[i]->GetPropertyValue_InContainer(GS);
			Props[i]->SetPropertyValue_InContainer(GS, false);
		}
		bool bBlocked = true;
		CallBoolFunction(GS, TEXT("IsTurnInputBlocked"), bBlocked);
		for (int32 i = 0; i < UE_ARRAY_COUNT(GShowFlags); ++i)
			if (Props[i]) Props[i]->SetPropertyValue_InContainer(GS, Saved[i]);
		return bBlocked;
	}

	bool IsSlotFree(const AActor* Who)
	{
		const AActor* Holder = GSlot.Get();
		return !Holder || Holder == Who || Holder->GetWorld() != (Who ? Who->GetWorld() : nullptr);
	}

	bool IsAnyPlaying(const UWorld* World) { const AActor* H = GSlot.Get(); return H && World && H->GetWorld() == World; }

	void Acquire(AActor* Who) { GSlot = Who; }

	int32 GetNoDamageSerial() { return GNoDamageSerial; }
	void BumpNoDamageSerial() { ++GNoDamageSerial; }

	void TickBeforeGameState(AActor* Who)
	{
		static TSet<TObjectKey<AActor>> Ordered;
		UWorld* World = Who ? Who->GetWorld() : nullptr;
		AGameStateBase* GS = World ? World->GetGameState() : nullptr;
		if (!GS || Ordered.Contains(TObjectKey<AActor>(Who))) return;
		GS->AddTickPrerequisiteActor(Who);
		Ordered.Add(TObjectKey<AActor>(Who));
	}

	void Release(const AActor* Who)
	{
		if (GSlot.Get() == Who || !GSlot.IsValid()) GSlot.Reset();
		// hand the turn straight to the score popups of this show (e.g. a build's +points) in this same frame,
		// before the GameState ticks and passes the turn on (2026-09-29)
		if (Who && Who->GetWorld() && Who->GetWorld()->IsGameWorld() && !Who->GetWorld()->bIsTearingDown) UDoborokuScorePopupWidget::StartIfReady(Who->GetWorld());
	}
}
