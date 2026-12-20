// Speech bubble for a major construction (道路舗装 / 堤防 ...): a resident says the "before" line while the facility
// is not built and the "after" line for a while once it is. Shown only while a player piece is close to the speaker.
// The speaker is any actor (the resident NPC once it exists; until then a placeholder such as a parked car).
// Like ADoborokuBridge this only presents rule data: GameState.<StateArray>[MajorIndex].IsBuilt.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuFacilityBubble.generated.h"

class UDoborokuSpeechBubble;
class UTexture2D;

UCLASS()
class DOBOROKU_DEV_API ADoborokuFacilityBubble : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuFacilityBubble();
	virtual void Tick(float DeltaSeconds) override;

	/** Index into StateArray. MajorConstructionStates: 0 道路舗装, 1 堤防, 2 橋, 3 下水処理場, 4 ダム.
	 *  DisasterPreventionStates: 0 橋の耐震補強, 1 建物の耐震補強, 2 水門, 3 擁壁. */
	UPROPERTY(EditAnywhere, Category = "Bubble") int32 MajorIndex = 0;
	/** Off = this bubble never shows (kept in the level so it can be switched back on; 堤防 is off since 2026-09-29). */
	UPROPERTY(EditAnywhere, Category = "Bubble") bool bEnabled = true;
	/** GameState array holding the IsBuilt flag (MajorConstructionStates or DisasterPreventionStates). */
	UPROPERTY(EditAnywhere, Category = "Bubble") FName StateArray = TEXT("MajorConstructionStates");
	UPROPERTY(EditAnywhere, Category = "Bubble") TObjectPtr<UTexture2D> BeforeTexture;
	UPROPERTY(EditAnywhere, Category = "Bubble") TObjectPtr<UTexture2D> AfterTexture;
	/** The one who talks (the fixed resident NPC of this facility). Falls back to this actor's own location when unset. */
	UPROPERTY(EditAnywhere, Category = "Bubble") TObjectPtr<AActor> Speaker;
	/** Says the "after" line once the facility is built (a different resident from Speaker, standing further back,
	 *  user request 2026-09-28). Falls back to Speaker when unset. */
	UPROPERTY(EditAnywhere, Category = "Bubble") TObjectPtr<AActor> AfterSpeaker;
	UPROPERTY(EditAnywhere, Category = "Bubble") TSubclassOf<AActor> PieceClass;
	UPROPERTY(EditAnywhere, Category = "Bubble") FVector SpeakerOffset = FVector(0.f, 0.f, 420.f);
	UPROPERTY(EditAnywhere, Category = "Bubble") FVector2D TailAlignment = FVector2D(0.03, 0.53);
	UPROPERTY(EditAnywhere, Category = "Bubble") float BubbleWidth = 520.f;
	UPROPERTY(EditAnywhere, Category = "Bubble") float PieceRange = 5000.f;
	/** The bubble shows only while a piece within PieceRange is walking, and stays this long after it stops
	 *  (bridges the one-frame gaps between walk legs). A piece standing still near the speaker shows nothing. */
	UPROPERTY(EditAnywhere, Category = "Bubble") float MovingHoldTime = 0.f;
	/** How long the "after" line is offered once the facility has been built. */
	UPROPERTY(EditAnywhere, Category = "Bubble") float AfterTime = 12.f;

protected:
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	bool ReadBuilt(bool& bOut) const;
	void Hide();
	/** Makes Who talk (nullptr: nobody); the other resident of this bubble stops. */
	void SetTalker(AActor* Who);

	bool bHaveState = false;
	bool bWasBuilt = false;
	bool bWarned = false;
	float AfterLeft = 0.f;
	float ShowLeft = 0.f;

	UPROPERTY(Transient) TObjectPtr<UDoborokuSpeechBubble> Bubble;
	TWeakObjectPtr<AActor> Talker;
};
