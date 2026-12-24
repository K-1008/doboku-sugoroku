// トンネルほり: the fourth minigame (2026-12-24, agreed with the user), level /Game/Prototype/TunnelDig/Lvl_TunnelDig.
// From the board (SavedPlayers in the GameInstance): seats, CPU and strength come from the board, the ranking goes back to it.
// Opened on its own (トンネルほり_試作を遊ぶ.bat) it asks who plays and goes round and round.
// How hard it is: DoborokuTunnelSettings.h (Project Settings > Game > トンネルほり).
//
// Four tunnels seen from the side, one above the other; each picture scrolls with its machine. Mash A to dig. Ten times on
// the way, at other places for everybody, the roof starts to crumble: stop and press B to put up a steel arch. Quick hands
// make the machine faster (up to five steps), and the faster it is the sooner the roof comes down; who digs on for too long, or waits too long, gets a load of earth, is stuck
// for a while and loses the extra speed. 45 seconds: whoever is through the mountain is ranked by time, the others by metres.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "DoborokuTunnelDig.generated.h"

class UFont;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UPoseableMeshComponent;
class USkeletalMeshComponent;
class USoundBase;
class UStaticMesh;
class UStaticMeshComponent;

UCLASS()
class DOBOROKU_DEV_API ADoborokuTunnelGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ADoborokuTunnelGameMode();
	virtual void BeginPlay() override;
};

/** The flags every minigame shows to the music, the automatic play and the speed test (the names of the pipe game). */
UCLASS()
class DOBOROKU_DEV_API ADoborokuTunnelGameState : public AGameStateBase
{
	GENERATED_BODY()
public:
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") bool bIntroActive = false;
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") bool bCountdownActive = false;
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") bool bGameActive = false;
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") bool bResultsFinalized = false;
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") double RemainingTime = 0.0;
	UPROPERTY(BlueprintReadOnly, Category = "Tunnel") TArray<int32> PlayerScores;    // decimetres, filled at the end
	/** Closes the picture of the rules. */
	UFUNCTION(BlueprintCallable, Category = "Tunnel") void CloseIntro();
};

enum class ETunnelPhase : uint8 { Join, HowTo, Count, Play, Over, Result };

struct FTunnelLane
{
	// who
	int32 Device = -1;          // -2 = CPU, -1 = keyboard, 0.. = controller
	bool bHuman = false;
	// digging
	float Metres = 0.f, Budget = 0.f, Speed = 0.f;
	TArray<float> Spots;        // metres where the roof crumbles: other places for everybody, the same number
	int32 NextSpot = 0, Boost = 0;
	float BoostNow = 0.f, BoostShow = 0.f;
	bool bDanger = false;
	float DangerTime = 0.f, DugInDanger = 0.f, DangerLimit = 1.f, WaitLimit = 2.f, SpotMachineX = 0.f;
	int32 Taught = 0;           // dangerous places behind it: the button is shown for the first one only (TeachTimes)
	bool bBang = false;         // the arch has hit the roof
	float Peril() const { return FMath::Clamp(FMath::Max(DugInDanger / DangerLimit, DangerTime / WaitLimit), 0.f, 1.f); }
	float Placing = 0.f, Stuck = 0.f, Early = 0.f, Shake = 0.f, Flash = 0.f, Praise = 0.f, PebbleIn = 0.f, DustIn = 0.f, PileOut = 0.f;
	float DoneAt = -1.f;        // seconds, through the mountain
	int32 Rank = 0, Falls = 0;
	int32 Lot = 0;              // decides between equal results at the end, as in the other games
	bool bByLot = false;
	// CPU
	float CpuPressIn = 0.f, CpuReactIn = 0.f, CpuRate = 5.f;
	// picture
	float ArmPhase = 0.f, DrumTurn = 0.f;
	float Scroll = 0.f;         // how far the picture of this lane has moved
	USceneComponent* Root = nullptr;
	UStaticMeshComponent *Tiles[4] = {}, *Arches[12] = {}, *Steel[8] = {}, *Fossils[4] = {};
	float SteelAt[8] = {};
	int32 SteelNum = 0;
	TArray<float> FossilAt;
	int32 NextFossil = 0;
	TArray<UMaterialInstanceDynamic*> Soil;
	TArray<USceneComponent*> Town;
	TArray<USkeletalMeshComponent*> Folk;
	UStaticMeshComponent *Body = nullptr, *Arm = nullptr, *Drum = nullptr, *Fill = nullptr, *Wall = nullptr, *Plug = nullptr, *Light = nullptr;
	UStaticMeshComponent *Ghost = nullptr, *Zone = nullptr, *Crack = nullptr, *Pile = nullptr, *Jack = nullptr, *Loose[3] = {};
	// the worker of the board game on the seat, posed bone by bone
	UPoseableMeshComponent* Driver = nullptr;
	TArray<FTransform> RefLocal, RefWhole;
	TArray<int32> Parent;
	int32 Bones[12];
	FVector Fwd, Right, Up, SeatAt, Pose[12];
};

UCLASS(NotPlaceable, Transient)
class DOBOROKU_DEV_API ADoborokuTunnelDig : public AActor
{
	GENERATED_BODY()
public:
	ADoborokuTunnelDig();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;
	/** A key of the keyboard (Device -1) or of a controller, and the player it belongs to (0 = 1P); true = used. */
	bool OnKey(int32 Device, int32 User, const FKey& Key);

	void CloseIntro() { if (Phase == ETunnelPhase::HowTo) SetPhase(ETunnelPhase::Count); }

	static float GameSeconds();   // project settings
	static constexpr float Length = 220.f;
	static constexpr float StartFace = 445.f;
	static constexpr float ExitX = 22800.f;     // 19 tiles of the ground
	static constexpr float FloorZ = 42.f;
	static constexpr float LaneH = 300.f;
	static constexpr float Reach = 205.f;
	/** Place along the lane of the end of the tunnel; on the screen it is that minus the Scroll of the lane. */
	static float FaceX(float Metres) { return FMath::Lerp(StartFace, ExitX, FMath::Clamp(Metres / Length, 0.f, 1.f)); }
	static float LaneZ(int32 Lane) { return (3 - Lane) * LaneH; }

	ETunnelPhase Phase = ETunnelPhase::Join;
	float PhaseTime = 0.f, PlayTime = 0.f;
	int32 CpuLevel = 0;
	int32 Humans = 0;
	bool bBoard = false;        // came from the board game and goes back to it
	FTunnelLane Lanes[4];
	float ViewHalf = 1220.f;    // half of the width that is seen; more on windows wider than 16:9

private:
	struct FChunk { UStaticMeshComponent* C = nullptr; FVector V = FVector::ZeroVector; FRotator Spin = FRotator::ZeroRotator; float Life = 0.f, Floor = 0.f; int32 Lane = 0; };
	struct FPuff { UStaticMeshComponent* C = nullptr; UMaterialInstanceDynamic* M = nullptr; FVector V = FVector::ZeroVector; float Age = 1.f, Life = 1.f, Size = 50.f, Alpha = 0.5f; FLinearColor Col; int32 Lane = 0; };
	UStaticMeshComponent* Mesh(const TCHAR* Name, const FVector& At, int32 Lane = -1, USceneComponent* Parent = nullptr);
	UStaticMeshComponent* Card(const TCHAR* Material, const FVector& At, float W, float H, const FLinearColor& Color, USceneComponent* Parent = nullptr);
	void BuildScene();
	void BuildTown(int32 I);
	void BuildDriver(int32 I);
	void PoseDriver(int32 I, float Dt, int32 Mood);
	void ShowResult();
	void FinishRanks();
	void SendRanksToBoard();
	void FitCamera();
	UPROPERTY(Transient) TObjectPtr<class UCameraComponent> Camera;
	void ResetRound();
	void SetPhase(ETunnelPhase P);
	void PressDig(int32 I);
	void PressSupport(int32 I);
	void StepLane(int32 I, float Dt);
	void StepCpu(int32 I, float Dt);
	void Collapse(int32 I);
	void Support(int32 I);
	void Through(int32 I);
	void RankAll();
	void Dress(int32 I, float Dt);
	void Chunks(int32 Lane, const FVector& At, const FVector& Spread, int32 N, float Up, float Side, float Size, float Life);
	void Dust(int32 Lane, const FVector& At, float Spread, int32 N, float Size, float Life, float Alpha, const FLinearColor& Col);
	void StepBits(float Dt);
	void Sound(const TCHAR* Path, float Volume = 1.f, float Pitch = 1.f);
	/** /Game/Audio/SE/Minigame/<Name>_<N> */
	void Variant(const TCHAR* Name, int32 N, float Volume, float Pitch);

	UPROPERTY(Transient) TArray<TObjectPtr<UObject>> Keep;
	UPROPERTY(Transient) TObjectPtr<class UDoborokuTunnelHud> Hud;
	TArray<FChunk> ChunkPool;
	TArray<FPuff> PuffPool;
	int32 NextChunk = 0, NextPuff = 0;
	UPROPERTY(Transient) TObjectPtr<UUserWidget> ResultScreen;
	TSharedPtr<class FTunnelKeys> Keys;
	FRandomStream Rnd;
	bool bAuto = false, bQuiet = false, bLeft = false;
	void Simulate(int32 Rounds);          // test: the rules alone, many rounds, how often they fail
	int32 KeyTest = 0, KeysSent = 0, Frames = 0;     // test: this many people press real keys
	double SlowFrame = 0.0;
	void TestKey(int32 Seat, bool bDig);
	int32 LastCount = 0;
	float DigSoundIn = 0.f;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuTunnelHud : public UUserWidget
{
	GENERATED_BODY()
public:
	TWeakObjectPtr<ADoborokuTunnelDig> Game;
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
	virtual void NativeConstruct() override;
	UPROPERTY(Transient) TObjectPtr<UFont> Font;
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> HowTo;
	/** The parts the other minigames use: clock plate, faces 1P-4P, "start", "finish", the numbers 3 2 1, striped tape. */
	UPROPERTY(Transient) TArray<TObjectPtr<class UTexture2D>> Art;
};
