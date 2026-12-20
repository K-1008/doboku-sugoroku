// Drives one placed car actor back and forth along a road polyline (橋仕様書 §6–8, §17, §24).
// The path is the road centre line in world space; the car keeps to the left lane of its travel direction.
// Path[GapIndex] -> Path[GapIndex+1] is the bridge span: while the bridge is not passable the car waits
// StopMargin before it (Bridge_StopPoint) and drives on as soon as the bridge becomes passable.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuTrafficCar.generated.h"

class ADoborokuBridge;
class UDoborokuSpeechBubble;
class UTexture2D;

UCLASS()
class DOBOROKU_DEV_API ADoborokuTrafficCar : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuTrafficCar();
	virtual void Tick(float DeltaSeconds) override;

	/** The visible car (a Cartoon City car actor placed in the level). */
	UPROPERTY(EditAnywhere, Category = "Traffic") TObjectPtr<AActor> CarActor;
	/** Road centre line, world space (CarStart ... Bridge ends ... CarEnd). */
	UPROPERTY(EditAnywhere, Category = "Traffic") TArray<FVector> Path;
	/** Path[GapIndex] -> Path[GapIndex+1] is the span that needs the bridge (-1: no bridge on this route). */
	UPROPERTY(EditAnywhere, Category = "Traffic") int32 GapIndex = -1;
	UPROPERTY(EditAnywhere, Category = "Traffic") TObjectPtr<ADoborokuBridge> Bridge;
	UPROPERTY(EditAnywhere, Category = "Traffic") float Speed = 1100.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float LaneOffset = 360.f;
	/** Distance before the bridge end where a car waits (Bridge_StopPoint). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float StopMargin = 700.f;
	/** Extra length past each bridge end where a car still counts as on the deck (car half length). */
	UPROPERTY(EditAnywhere, Category = "Traffic") float DeckHideMargin = 350.f;
	/** Mesh yaw correction: the car's nose must point along +X after this is added. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float YawOffset = 90.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") float ZOffset = 12.f;
	/** Where the car starts along the path (0..1) and which way it drives first. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float StartFraction = 0.f;
	UPROPERTY(EditAnywhere, Category = "Traffic") bool bStartForward = true;
	/** Pause at either end of the path before turning around. */
	UPROPERTY(EditAnywhere, Category = "Traffic") float EndPause = 1.5f;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Traffic") bool bWaitingAtBridge = false;

	/** Speech bubble textures (橋建設前 / 橋建設済み / 橋実装後_災害). The bubble shows while a player piece walks near the car. */
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") bool bShowBubble = true;
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") TObjectPtr<UTexture2D> BeforeTexture;
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") TObjectPtr<UTexture2D> CompletedTexture;
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") TObjectPtr<UTexture2D> DamagedTexture;
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") float BubbleWidth = 520.f;
	/** A piece closer than this (horizontal distance to the car) makes the car speak. */
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") float PieceRange = 5000.f;
	/** The bubble shows only while a piece within PieceRange is walking, and stays this long after it stops
	 *  (bridges the one-frame gaps between walk legs). A piece standing still near the car shows nothing. */
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") float MovingHoldTime = 0.f;
	/** How long the "bridge completed" bubble may show after the car was released. */
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") float CelebrateTime = 10.f;
	UPROPERTY(EditAnywhere, Category = "Traffic|Bubble") float BubbleHeight = 420.f;

protected:
	virtual void BeginPlay() override;

private:
	bool CanCross() const;
	void Place(bool bSnapRotation);
	void UpdateBubble(float Dt);
	void UpdateDeckHiding();

	TArray<float> Cum;    // cumulative length at each path point
	float S = 0.f;        // distance along the path
	float Dir = 1.f;      // +1 forward, -1 backward
	float Pause = 0.f;
	float SpeedNow = 0.f;
	float CelebrateLeft = 0.f;
	float ShowLeft = 0.f;
	bool bWasWaiting = false;
	bool bDeckHidden = false;

	UPROPERTY(Transient) TObjectPtr<UDoborokuSpeechBubble> Bubble;
};
