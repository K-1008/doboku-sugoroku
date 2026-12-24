// Town resident NPC (2026-09-26, spec: Docs/マップ/建設マス/堤防/Doboroku_Levee_UE_Implementation_Guide_Fixed_NPC.md).
//
// About 15 residents live in the town. Most of them stay where they were placed (standing, chatting in pairs, sitting
// on a bench); a few walk along a fixed list of sidewalk waypoints (Tools/NPC/place_npc.py builds those lists).
// A construction's resident speaker (e.g. the levee) is one of the standing residents: ADoborokuFacilityBubble refers
// to it directly as its Speaker and calls SetSpeaking while its speech bubble is up, so the resident turns toward the
// camera and plays its talking animation. Residents never take part in the rules.
//
// The body is a Mixamo character (hips is the root bone, walk cycles made in place by Tools/NPC/inplace_walk.py).
// Its forward is mesh +Y, hence BodyYaw -90 so the actor's +X is the way it faces (checked in PIE from the
// foot -> toe bone direction).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuResidentNPC.generated.h"

class USkeletalMeshComponent;
class UAnimSequenceBase;
class UAnimInstance;

UENUM(BlueprintType)
enum class EDoborokuResidentMode : uint8
{
	Stand,   // idle on the spot (occasionally the Extra animation)
	Chat,    // stands facing FaceTarget and alternates talking / listening
	Sit,     // sits (on a bench) with SitAnim
	Walk,    // walks Waypoints, pausing at each end
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuResidentNPC : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuResidentNPC();
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Resident") TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Resident") TObjectPtr<USkeletalMeshComponent> Body;

	UPROPERTY(EditAnywhere, Category = "Resident") EDoborokuResidentMode Mode = EDoborokuResidentMode::Stand;
	/** Visible height of the resident in UU (the pieces are ~990). The body scale is derived from it. */
	UPROPERTY(EditAnywhere, Category = "Resident") float Height = 990.f;
	/** Height of the mesh asset itself (the Mixamo characters are all 1.9). */
	UPROPERTY(EditAnywhere, Category = "Resident") float MeshHeight = 1.9f;
	UPROPERTY(EditAnywhere, Category = "Resident") float BodyYaw = -90.f;
	/** Extra body offset in actor space (e.g. to put a sitting pose on a bench seat). */
	UPROPERTY(EditAnywhere, Category = "Resident") FVector BodyOffset = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TObjectPtr<UAnimSequenceBase> IdleAnim;
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TObjectPtr<UAnimSequenceBase> TalkAnim;
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TObjectPtr<UAnimSequenceBase> WalkAnim;
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TObjectPtr<UAnimSequenceBase> SitAnim;
	/** Played once in a while instead of the idle (Stand mode only), e.g. "Telling A Secret". */
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TObjectPtr<UAnimSequenceBase> ExtraAnim;
	/** Slot-only anim blueprint used to cross-fade (ABP_ResultBlend). Without it animations switch without blending. */
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") TSubclassOf<UAnimInstance> AnimClass;
	UPROPERTY(EditAnywhere, Category = "Resident|Anim") float BlendTime = 0.3f;

	/** Chat: the one this resident talks to (faces it). */
	UPROPERTY(EditAnywhere, Category = "Resident|Chat") TObjectPtr<AActor> FaceTarget;
	UPROPERTY(EditAnywhere, Category = "Resident|Chat") FVector2D ChatTalkTime = FVector2D(3.f, 6.f);
	UPROPERTY(EditAnywhere, Category = "Resident|Chat") FVector2D ChatListenTime = FVector2D(3.f, 6.f);

	/** Walk: world points walked in order (ping-pong unless bLoopPath). The actor starts at the first one. */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") TArray<FVector> Waypoints;
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") bool bLoopPath = false;
	/** Distance the walk animation covers per second in mesh units (Tools/NPC/inplace_walk.py prints it). */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float StrideSpeed = 1.4f;
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float TurnRate = 220.f;
	/** Rest at the ends of the path (and sometimes on the way) for this many seconds. */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") FVector2D PauseTime = FVector2D(2.f, 5.f);
	/** Walkers keep this far (2D) from each other and from a player piece: they wait instead of walking into them. */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float PersonalSpace = 700.f;
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") TSubclassOf<AActor> PieceClass;
	/** A walker blocked this long turns back (two walkers meeting head-on would otherwise wait for each other). */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float GiveWayTime = 2.f;
	/** Ground accepted only within [planned - Down, planned + Up] of the pavement height carried by the waypoints. */
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float GroundWindowUp = 90.f;
	UPROPERTY(EditAnywhere, Category = "Resident|Walk") float GroundWindowDown = 250.f;

	/** Seconds between updates while a non-walking resident is off screen (0 = every frame). No resident's pose is
	 *  evaluated off screen (OnlyTickPoseWhenRendered). */
	UPROPERTY(EditAnywhere, Category = "Resident|Performance") float OffscreenTickInterval = 0.2f;

	/** Called by ADoborokuFacilityBubble while this resident's speech bubble is shown. */
	UFUNCTION(BlueprintCallable, Category = "Resident") void SetSpeaking(bool bSpeaking);
	UFUNCTION(BlueprintPure, Category = "Resident") bool IsSpeaking() const { return bSpeakingNow; }
	/** Re-applies scale / offset and the editor preview pose (call after changing properties from Python). */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "Resident") void RefreshPose();

protected:
	virtual void BeginPlay() override;

private:
	enum class EPlay : uint8 { None, Idle, Talk, Walk, Sit, Extra };
	void Play(EPlay What);
	void ApplyBody();
	void EvaluatePoseOnce();
	void UpdateTickRate();
	bool TraceGround(const FVector& At, float RefZ, float& OutZ) const;
	void TickWalk(float Dt);
	void TickChat(float Dt);
	void TickStand(float Dt);
	void TurnToward(const FVector& Target, float Dt);
	/** Moves along the facing direction with CurSpeed easing to WantSpeed; the walk animation's rate follows it (no sliding feet). */
	void Advance(float WantSpeed, float Dt, float MaxStep = 1.e6f);
	float FullSpeed() const { return StrideSpeed * Height / FMath::Max(MeshHeight, 0.01f); }
	bool IsBlocked(const FVector& Dir) const;

	EPlay Playing = EPlay::None;
	bool bSpeakingNow = false;
	FRandomStream Rng;

	// walk
	int32 NextPoint = 1;
	int32 Step = 1;
	float PauseLeft = 0.f;
	float GroundZ = 0.f;
	float TraceClock = 0.f;
	float BlockedTime = 0.f;
	/** Eased walking speed (cm/s) and turning speed (deg/s): nobody starts, stops or turns in a single frame. */
	float CurSpeed = 0.f;
	float CurTurn = 0.f;

	// chat / stand
	float PhaseLeft = 0.f;
	bool bChatTalking = false;
	float ExtraLeft = 0.f;
};
