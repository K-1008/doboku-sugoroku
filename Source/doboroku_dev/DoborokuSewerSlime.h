// ヘドロくん: the nuisance of the sewer cleaning minigame (2026-12-23 user request: only finding and cleaning was not
// much of a game). A few sludge monsters climb out of the floor a little after the start and wander through the main pipe.
// A robot they touch loses points and cannot move for a moment, then it is left alone for a while. The flush of clean
// water knocks them flat: they lie still and harmless until some seconds after it (user 2026-12-23), so cleaning half of
// the pipe together pays twice. Every robot is treated the same, people and CPUs.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "DoborokuSewerSlime.generated.h"

class UMaterialInstanceDynamic;
class UStaticMesh;
class UStaticMeshComponent;
class UTextRenderComponent;

UCLASS(NotPlaceable, Transient)
class DOBOROKU_DEV_API ADoborokuSewerSlime : public AActor
{
	GENERATED_BODY()
public:
	ADoborokuSewerSlime();
	virtual void BeginPlay() override;
	/** Patrol = centre and half size of the stretch of pipe it wanders through (floor height in Z). */
	void Setup(const FVector& InCentre, const FVector2D& InHalf, float InSeed) { Centre = InCentre; Half = InHalf; Seed = InSeed; }
	void Rise();
	void Sink();
	bool IsUp() const { return Level > 0.85f && Flat < 0.3f && bWantUp; }
	/** Knocked flat by the water. */
	void SetWashed(bool b) { bWashed = b; }
	/** Drops of slime fly up from a place. */
	void Splash(const FVector& At, float Power);
	bool IsDown() const { return Level <= 0.f; }
	/** Moves and animates. */
	void Step(float Dt);
	/** The spot it would come up at, and whether a robot is too near to it. */
	FVector SpotAt(float T) const;
	void Gloat() { Laugh = 1.2f; }

	static constexpr float Radius = 125.f;
private:
	UStaticMeshComponent* Part(const TCHAR* Name, const FVector& At, const FVector& Scale);
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<USceneComponent> Pivot;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Sludge;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Whites;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Darks;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Drops;
	TArray<FVector> DropVel;
	float DropAge = 10.f, Flat = 0.f;
	bool bWashed = false;
	FVector Centre = FVector::ZeroVector;
	FVector2D Half = FVector2D(1500.f, 600.f);
	float Seed = 0.f, Clock = 0.f, Level = 0.f, Laugh = 0.f;
	bool bWantUp = false;
};

/** Runs the sludge monsters in the sewer level, and gives the CPUs of the race the strength chosen for the board game. */
UCLASS()
class DOBOROKU_DEV_API UDoborokuMinigameExtras : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDoborokuMinigameExtras, STATGROUP_Tickables); }

	/** Seconds a robot is stuck, points it loses, seconds it is safe afterwards. */
	static constexpr float StunTime = 1.5f;
	static constexpr float SafeTime = 3.f;
	/** Seconds the monsters stay flat after the water has gone. */
	static constexpr float WashedAfter = 4.f;
	static constexpr int32 LostPoints = 2;
	/** A pipe, lamp or valve nearer than this to a camera covered half of a split screen (2026-12-23). */
	static constexpr float HideDistance = 380.f;
	static constexpr float ShowDistance = 460.f;

private:
	struct FVictim
	{
		TWeakObjectPtr<AActor> Robot;
		TWeakObjectPtr<USceneComponent> Mesh;
		FRotator MeshRest = FRotator::ZeroRotator;
		TWeakObjectPtr<UTextRenderComponent> Text;
		float Stun = 0.f, Safe = 0.f, TextAge = 100.f;
		int32 Hits = 0;
	};
	void TickSewer(float Dt);
	void TickRace();
	/** Race: a player who has turned round gets a sign that says so and where to turn (a child drove back past the start). */
	void TickWrongWay(float Dt);
	struct FWrongWay { TWeakObjectPtr<class UDoborokuKeyGuideWidget> Sign; float Time = 0.f; int32 Shown = 0; };
	TMap<TWeakObjectPtr<class APlayerController>, FWrongWay> WrongWay;
	/** The third car in the goal cuts the clock to 15 s: those still driving are told, for a few seconds. */
	double LastClock = -1.0;
	float HurryTime = 0.f;
	/** Wall fittings right in front of a player's camera are not drawn in that player's picture. */
	void ClearView();
	/** Next to a wall the camera is pushed over the robot, which then left the picture at the bottom: look down as much as needed. */
	void KeepRobotInPicture(float Dt);
	void Hit(FVictim& V, ADoborokuSewerSlime& S, UObject* GS);
	void Free(FVictim& V);

	UPROPERTY(Transient) TArray<TObjectPtr<ADoborokuSewerSlime>> Slimes;
	TArray<FVictim> Victims;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Fittings;
	bool bFittingsFound = false;
	struct FTilt { FRotator Rest = FRotator::ZeroRotator; float Extra = 0.f; };
	TMap<TWeakObjectPtr<USceneComponent>, FTilt> Tilts;
	bool bSewer = false, bRace = false, bRaceDone = false, bLogged = false, bPictureDone = false;
	float PlayTime = 0.f, FloorZ = 0.f, WashLeft = 0.f;
};
