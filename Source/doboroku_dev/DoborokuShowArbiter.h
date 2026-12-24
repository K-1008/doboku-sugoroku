// Shared turn-taking for the map presentations (bridge, heavy rain, construction shows).
//
// Each presentation queues itself by raising its own GameState flag (bBridgeEventBlocking / bRainEventBlocking /
// bConstructionEventBlocking, all OR'd into IsTurnInputBlocked) and then waits until nothing else holds the turn.
// Each used to test "blocked, ignoring my own flag" only, so two shows queued in the same blocked stretch (e.g. a
// disaster rolled while the piece is still walking, plus a bridge repair or a post-goal quiz queued in the same turn)
// each saw the OTHER's flag and waited forever: the game froze on the disaster cell (reproduced 2026-09-22).
//
// Now every show ignores ALL queued-show flags (and the post-goal quiz's queued flag, so map shows go first) and a
// single slot makes sure only one of them actually plays at a time.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

class AActor;
class UWorld;

namespace DoborokuShows
{
	/** GameState.IsTurnInputBlocked(), evaluated with every queued-presentation flag temporarily cleared. */
	bool IsTurnBlockedIgnoringShows(UWorld* World);
	/** True when no other presentation holds the show slot. */
	bool IsSlotFree(const AActor* Who);
	/** True while any presentation plays in this world. */
	bool IsAnyPlaying(const UWorld* World);
	/** Takes the show slot (call when the show actually starts). */
	void Acquire(AActor* Who);
	/** Frees the slot if Who holds it (call when the show ends, and in EndPlay). */
	void Release(const AActor* Who);
	/** Makes the GameState tick AFTER Who (call from Who's Tick). A presentation notices a rule change on its own
	 *  Tick and only then raises its blocking flag; if the GameState ticked first in that frame, IsTurnInputBlocked
	 *  was briefly false: the human's build menu had already closed but the build show's flag was not up yet, so
	 *  the turn passed to the next CPU (and its dice could be rolled) while the build show played (2026-09-29). */
	void TickBeforeGameState(AActor* Who);
	/** A disaster was rolled but every candidate was already damaged (spec 10.1: no new damage). The Blueprint
	 *  TriggerDisaster reports it through UDoborokuGameLibrary::ReportDisasterWithoutDamage; the rain / quake
	 *  presenters compare this serial with the last one they saw and play a short "nothing new was damaged" show. */
	/** Where every earthquake show starts: a high shot of the whole town while it shakes, before the camera moves to
	 *  the damaged place (2026-09-22 request). */
	inline void QuakeOverview(FVector& OutLoc, FRotator& OutRot) { OutLoc = FVector(0.f, -38000.f, 38000.f); OutRot = FRotator(-43.f, 90.f, 0.f); }
	int32 GetNoDamageSerial();
	void BumpNoDamageSerial();
	/** Whether a queued show may start now. */
	inline bool CanStart(AActor* Who, UWorld* World) { return IsSlotFree(Who) && !IsTurnBlockedIgnoringShows(World); }
	/** Hide / show a presentation actor (flood water, rain curtain, facility parts). bHidden alone is ignored by
	 *  editor show flags, so a paused-and-ejected PIE view drew every hidden flood / rain / facility (2026-09-26
	 *  report). The editor-only temporary hide is switched along with it. */
	inline void SetHidden(AActor* A, bool bHidden)
	{
		if (!A) return;
		A->SetActorHiddenInGame(bHidden);
#if WITH_EDITOR
		if (A->IsTemporarilyHiddenInEditor() != bHidden) A->SetIsTemporarilyHiddenInEditor(bHidden);
#endif
	}
}
