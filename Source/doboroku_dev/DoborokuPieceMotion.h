// How the player pieces move, on top of BP_PlayerPiece (2026-12-23). The Blueprint moves the actor along the cells at a
// constant MoveSpeed and snaps its rotation at every corner; this only changes what is SEEN:
//   - the meshes turn smoothly at corners, when setting off and when turning to the camera (the actor's own rotation,
//     which cameras and rules read, is untouched)
//   - race machines (BP_RaceMachine) lean in turns, dip when braking / accelerating and shake with the engine and the road
//   - the run cycle (A_Run_*) plays at the rate that matches the ground speed, so the feet do not slide
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "DoborokuPieceMotion.generated.h"

class USkeletalMeshComponent;

UCLASS()
class DOBOROKU_DEV_API UDoborokuPieceMotion : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool DoesSupportWorldType(const EWorldType::Type T) const override { return T == EWorldType::Game || T == EWorldType::PIE; }
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDoborokuPieceMotion, STATGROUP_Tickables); }

private:
	struct FMeshYaw
	{
		TWeakObjectPtr<USkeletalMeshComponent> Mesh;
		FRotator Base = FRotator::ZeroRotator;   // the rotation the Blueprint gave the mesh
		FRotator Set = FRotator::ZeroRotator;    // the rotation written last
		bool bInit = false;
		void Apply(float Offset);
	};
	struct FPiece
	{
		TWeakObjectPtr<AActor> Actor;
		FMeshYaw Walk, Idle;
		float Yaw = 0.f;      // the direction the figure is seen facing
		bool bInit = false;
	};
	struct FMachine
	{
		TWeakObjectPtr<AActor> Actor;
		struct FBody { TWeakObjectPtr<USceneComponent> Comp; FQuat Base = FQuat::Identity; FQuat Set = FQuat::Identity; bool bInit = false; };
		TArray<FBody> Bodies;
		float Speed = 0.f, Yaw = 0.f, Pitch = 0.f, Roll = 0.f, Phase = 0.f;
		bool bInit = false;
	};
	void Scan();
	static void TickMachine(FMachine& M, float Dt);
	TArray<FPiece> Pieces;
	TArray<FMachine> Machines;
	float ScanLeft = 0.f;
};
