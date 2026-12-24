#include "DoborokuPieceMotion.h"
#include "Animation/AnimSequenceBase.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DoborokuReflection.h"
#include "EngineUtils.h"

namespace
{
	/** Ground covered per second by A_Run_* at rate 1, in mesh units (Tools/Test/run_retarget.py measures it). */
	float RunStride(const UAnimSequenceBase* A)
	{
		const FString N = A ? A->GetName() : FString();
		if (!N.StartsWith(TEXT("A_Run_"))) return 0.f;
		return N.EndsWith(TEXT("Red")) ? 2.11f : 2.26f;
	}
}

void UDoborokuPieceMotion::FMeshYaw::Apply(float Offset)
{
	USkeletalMeshComponent* M = Mesh.Get();
	if (!M) return;
	const FRotator Cur = M->GetRelativeRotation();
	if (!bInit || !Cur.Equals(Set, 0.05f)) { Base = Cur; Set = Cur; bInit = true; }   // the Blueprint changed it: new base
	const FRotator Want(Base.Pitch, FRotator::NormalizeAxis(Base.Yaw + Offset), Base.Roll);
	if (Want.Equals(Set, 0.02f)) return;
	M->SetRelativeRotation(Want);
	Set = M->GetRelativeRotation();
}

void UDoborokuPieceMotion::Scan()
{
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		const FString Cls = It->GetClass()->GetName();
		if (Cls.StartsWith(TEXT("BP_PlayerPiece")))
		{
			if (Pieces.ContainsByPredicate([&](const FPiece& P) { return P.Actor.Get() == *It; })) continue;
			FPiece& P = Pieces.AddDefaulted_GetRef();
			P.Actor = *It;
			TInlineComponentArray<USkeletalMeshComponent*> Comps(*It);
			for (USkeletalMeshComponent* C : Comps)
			{
				if (C->GetFName() == TEXT("PieceSkeletalMesh")) P.Walk.Mesh = C;
				else if (C->GetFName() == TEXT("PieceIdleSkeletalMesh")) P.Idle.Mesh = C;
			}
		}
		else if (Cls.StartsWith(TEXT("BP_RaceMachine")))
		{
			if (Machines.ContainsByPredicate([&](const FMachine& M) { return M.Actor.Get() == *It; })) continue;
			FMachine& M = Machines.AddDefaulted_GetRef();
			M.Actor = *It;
			M.Phase = 1.7f * Machines.Num();
			TInlineComponentArray<UStaticMeshComponent*> Comps(*It);
			for (UStaticMeshComponent* C : Comps)
				if (C->GetName().StartsWith(TEXT("Mesh_"))) M.Bodies.AddDefaulted_GetRef().Comp = C;
		}
	}
}

void UDoborokuPieceMotion::TickMachine(FMachine& M, float Dt)
{
	AActor* A = M.Actor.Get();
	if (!A) return;
	const float Speed = FVector::DotProduct(A->GetVelocity(), A->GetActorForwardVector());
	const float Yaw = A->GetActorRotation().Yaw;
	if (!M.bInit) { M.bInit = true; M.Speed = Speed; M.Yaw = Yaw; }
	const float Accel = (Speed - M.Speed) / Dt;
	const float YawRate = FRotator::NormalizeAxis(Yaw - M.Yaw) / Dt;
	M.Speed = Speed;
	M.Yaw = Yaw;
	const float Run = FMath::Clamp(FMath::Abs(Speed) / 2400.f, 0.f, 1.f);
	const float K = 1.f - FMath::Exp(-Dt * 6.f);
	M.Pitch += (FMath::Clamp(Accel / 3000.f, -1.f, 1.f) * 2.4f - M.Pitch) * K;                    // nose up when pulling away, down when braking
	M.Roll += (-FMath::Clamp(YawRate / 100.f, -1.f, 1.f) * (0.3f + 0.7f * Run) * 4.f - M.Roll) * K;   // the body leans out of the turn
	M.Phase += Dt;
	const FName Road = [A]() { const FNameProperty* P = FindFProperty<FNameProperty>(A->GetClass(), TEXT("CurrentSurface")); return P ? P->GetPropertyValue_InContainer(A) : NAME_None; }();
	const float Rough = Road == TEXT("Gravel") ? 1.f : Road == TEXT("Mud") ? 0.8f : Road == TEXT("Snow") ? 0.45f : 0.25f;
	const float Shake = 0.10f + 0.42f * Run * Rough;
	const float T = M.Phase;
	const FRotator Tilt(M.Pitch + Shake * FMath::Sin(T * 31.f) * FMath::Cos(T * 7.3f), 0.f, M.Roll + Shake * FMath::Sin(T * 37.f + 1.1f) * FMath::Cos(T * 9.1f));
	for (FMachine::FBody& B : M.Bodies)
	{
		USceneComponent* C = B.Comp.Get();
		if (!C || !C->IsVisible()) continue;
		const FQuat Cur = C->GetRelativeRotation().Quaternion();
		if (!B.bInit || Cur.AngularDistance(B.Set) > 0.002f) { B.Base = Cur; B.bInit = true; }
		C->SetRelativeRotation(Tilt.Quaternion() * B.Base);
		B.Set = C->GetRelativeRotation().Quaternion();
	}
}

void UDoborokuPieceMotion::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Dt <= 0.f) return;
	ScanLeft -= Dt;
	Pieces.RemoveAll([](const FPiece& P) { return !P.Actor.IsValid(); });
	Machines.RemoveAll([](const FMachine& M) { return !M.Actor.IsValid(); });
	if (ScanLeft <= 0.f)
	{
		ScanLeft = 1.f;
		Scan();
	}
	for (FMachine& M : Machines) TickMachine(M, Dt);

	for (FPiece& P : Pieces)
	{
		AActor* A = P.Actor.Get();
		USkeletalMeshComponent* Walk = P.Walk.Mesh.Get();
		if (!A || !Walk) continue;
		const bool bMoving = DoborokuRefl::GetBool(A, TEXT("bIsMoving"));
		const UAnimSequenceBase* Anim = Walk->GetSingleNodeInstance() ? Cast<UAnimSequenceBase>(Walk->GetSingleNodeInstance()->GetAnimationAsset()) : nullptr;
		const float Stride = RunStride(Anim);
		const bool bRunning = bMoving && Stride > 0.f;   // false while the bridge shows the swimming figure
		if (bRunning)
		{
			float Speed = 3300.f;
			if (const FDoubleProperty* D = FindFProperty<FDoubleProperty>(A->GetClass(), TEXT("MoveSpeed"))) Speed = D->GetPropertyValue_InContainer(A);
			const float Rate = Speed / FMath::Max(Stride * Walk->GetComponentScale().Z, 1.f);
			if (!FMath::IsNearlyEqual(Walk->GetPlayRate(), Rate, 0.01f)) Walk->SetPlayRate(Rate);
		}
		// the standing figure's face is on its local -X (the Blueprint adds 180 to look at the camera)
		const float Facing = A->GetActorRotation().Yaw + (bMoving ? 0.f : 180.f);
		const float Err = FRotator::NormalizeAxis(Facing - P.Yaw);
		if (!P.bInit || (bMoving && !bRunning)) P.Yaw = Facing;
		else P.Yaw = FRotator::NormalizeAxis(P.Yaw + Err * (1.f - FMath::Exp(-Dt * (bMoving ? 11.f : 7.f))));
		P.bInit = true;
		const float Off = FRotator::NormalizeAxis(P.Yaw - Facing);
		P.Walk.Apply(Off);
		P.Idle.Apply(Off);
	}
}
