// 豪雨の災害演出 (土木すごろく_災害実装手順書_MCP用_v1.0 §11-§24).
// Rain never breaks a model the way the earthquake does: it darkens the sky, makes it rain, and then
// changes the WATER and the GROUND. The damage itself is a persistent state, not an animation — the
// muddy flood stays on the map until a player repairs it, which is what makes "this place is broken"
// readable from the board camera.
//
// Like ADoborokuBridge this actor only PRESENTS rule data it reads by reflection from the Blueprint
// GameState (DamageStates[0..3].IsActive, DisasterEventCount, LastDisasterDamageType,
// DisasterDefendedScratch, LastDisasterType) and never changes the rules. Turn input is held through
// GameState.bRainEventBlocking while a show is queued or running.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DoborokuRainDisaster.generated.h"

class UUserWidget;
class ACameraActor;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UStaticMesh;
class AStaticMeshActor;

/** DT_Damages row order: the first four rows are the heavy-rain damages. */
UENUM(BlueprintType)
enum class EDoborokuRainDamage : uint8
{
	RiverFlood,      // 川の増水・氾濫   (ダム)
	CityFlood,       // 市街地の浸水     (堤防)
	SewerBackflow,   // 下水の逆流       (水門)
	Landslide        // 土砂崩れ         (擁壁)
};

UENUM()
enum class ERainSequence : uint8
{
	Idle,
	Damage,     // the damage was not prevented: show it happening, then leave it on the map
	Defended,   // a facility stopped it: 「まちは だいじょうぶ！」
	Repair,     // a player repaired it: the flood drains away
	NoDamage    // heavy rain, but every place it could hit is already damaged: rain, then 「あたらしい ひがいは なかった」
};

/** What one damage looks like on the map, and where the camera watches it from. */
USTRUCT(BlueprintType)
struct FDoborokuDamageView
{
	GENERATED_BODY()

	/** Actors shown only while this damage is active (flood water planes, landslide rocks, ...). */
	UPROPERTY(EditAnywhere, Category = "Damage") TArray<TObjectPtr<AActor>> Actors;
	/** Camera placement for this damage's show. */
	UPROPERTY(EditAnywhere, Category = "Damage") FVector CameraLocation = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category = "Damage") FRotator CameraRotation = FRotator(-40.f, 90.f, 0.f);
	/** The actors rise this far from below while appearing (water welling up). 0 = appear at once. */
	UPROPERTY(EditAnywhere, Category = "Damage") float RiseHeight = 500.f;
	UPROPERTY(EditAnywhere, Category = "Damage") float RiseTime = 2.0f;
};

UCLASS()
class DOBOROKU_DEV_API ADoborokuRainDisaster : public AActor
{
	GENERATED_BODY()

public:
	ADoborokuRainDisaster();
	virtual void Tick(float DeltaSeconds) override;
#if WITH_EDITOR
	/** Keeps the damage actors out of sight while editing — they only belong on screen once a disaster hits. */
	virtual void OnConstruction(const FTransform& Transform) override;
	/** Ticks in the editor world too, only to re-apply the editor hide once after the level has loaded:
	 *  OnConstruction alone left Flood_RiverSurge on show in the editor (2026-09-26 report). */
	virtual bool ShouldTickIfViewportsOnly() const override { return true; }
	void HideDamageActorsInEditor();
	bool bEditorHideDone = false;
#endif

	UPROPERTY(VisibleAnywhere, Category = "Rain") TObjectPtr<USceneComponent> Root;

	/** One entry per EDoborokuRainDamage, in that order. */
	UPROPERTY(EditAnywhere, Category = "Rain") TArray<FDoborokuDamageView> Views;

	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") TSubclassOf<UUserWidget> MessageWidgetClass;
	/** The level's DirectionalLight / SkyLight — dimmed while it rains. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") TObjectPtr<AActor> SunLight;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") TObjectPtr<AActor> SkyLightActor;
	/** A rain "curtain" actor (cylinder with M_RainCurtain) moved over whatever the rain is hitting. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") TObjectPtr<AActor> RainActor;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainHeight = 2600.f;
	/** The curtain is kept this far in front of the show camera every frame, and stretched from the ground up past the
	 *  camera, so it is raining in the whole-town shot, during the flight, and at the damaged place alike. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainAhead = 9000.f;
	/** Rain (like the earthquake) opens on the whole town, then the camera flies to the damaged place. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float OverviewFlyTime = 2.0f;
	/** Light intensity multiplier at full rain, and how long the sky takes to change. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainDarkness = 0.30f;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float SkyFadeTime = 1.5f;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float CameraBlendTime = 1.0f;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float MessageTime = 3.5f;
	/** How long 「ごううが きた！」 stays up before the damage happens. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainIntroTime = 2.8f;

	/** Once the levee (MajorConstructionStates[LeveeMajorIndex]) is built, the river flood (damage 0, stopped only by the
	 *  dam in the rules) stays between the levees: its water planes are narrowed to this lateral scale. */
	UPROPERTY(EditAnywhere, Category = "Rain|Levee") int32 LeveeMajorIndex = 1;
	UPROPERTY(EditAnywhere, Category = "Rain|Levee") float LeveeFloodWidthScale = 46.f;

	/** Landslide (damage 3, heavy rain or earthquake). LandslideDebris is the debris mass (SM_LandslideDebris,
	 *  M_LandslideMud): its "Reveal" parameter shows it top-down, so the mud flows down the slope. The other actors
	 *  of Views[LandslideIndex] (rocks, fallen trees) tumble down from the scarp to where they sit in the level.
	 *  The slide is described in its own frame: SlideTop (crown), SlideDir (downhill), SlideLength. */
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") int32 LandslideIndex = 3;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") TObjectPtr<AActor> LandslideDebris;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") FVector SlideTop = FVector(37900.f, 22400.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") FVector SlideDir = FVector(-0.3191f, -0.9477f, 0.f);
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float SlideLength = 6000.f;
	/** Distance down the slide of the cliff edge: with a retaining wall the loose stones stop just above it. */
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float SlideEdge = 2470.f;
	/** Heavy rain: stones trickle first, then the wet mud flows slowly. Earthquake: the slope gives way at once. */
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float RainTrickleTime = 1.1f;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float RainSlideTime = 4.2f;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float QuakeSlideTime = 2.0f;
	/** Earthquake dust: soft translucent spheres (M_DustPuff) that swell, rise and fade where the slope breaks, along the
	 *  running front and where rocks land. (NS_Ground_Dust never showed when spawned at a location here.) */
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") TObjectPtr<UMaterialInterface> DustPuffMaterial;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") TObjectPtr<UStaticMesh> DustPuffMesh;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float DustPuffLife = 1.8f;
	UPROPERTY(EditAnywhere, Category = "Rain|Landslide") float SlideDustScale = 2.5f;

	/** River flood (damage 0) and sewer backflow (damage 2) use materials with a "Reveal" parameter (M_FloodRiver:
	 *  the surge front runs downstream; M_SewerPool: the pool spreads from the manhole) and "MaxAcross" (the river
	 *  flood stays inside the levee line once the levee is built). */
	UPROPERTY(EditAnywhere, Category = "Rain|Flood") float LeveeMaxAcross = 1.05f;
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") int32 SewerIndex = 2;
	/** The manhole lids that blow off; dirty water gushes out of each (a geyser is spawned at the lid's rest place). */
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") TArray<TObjectPtr<AActor>> SewerManholes;
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") TObjectPtr<UMaterialInterface> GeyserMaterial;
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") float GeyserHeight = 1300.f;
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") float GeyserRadius = 120.f;
	UPROPERTY(EditAnywhere, Category = "Rain|Sewer") float SewerGushTime = 3.4f;

	/** Urban flooding (damage 1, 2026-09-25): muddy water comes over the east bank of the river at CityBreach and spreads
	 *  through the town. Flood_City carries M_CityFlood, whose "Reveal" is the flooded radius in UU around the breach
	 *  (the terrain and the buildings decide where the water shows). Junk floats on the flooded streets and the ambient
	 *  cars stall. The camera opens on the breach (CityCameraStart) and pulls back to Views[CityIndex]'s camera. */
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") int32 CityIndex = 1;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") FVector CityBreach = FVector(2600.f, 7000.f, 0.f);
	/** Half the length of the bank that overflows (it runs roughly north-south). */
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityBreachHalfWidth = 2600.f;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityFloodRadius = 24000.f;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityOverflowTime = 1.8f;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CitySpreadTime = 6.0f;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") FVector CityCameraStart = FVector(6500.f, -2600.f, 4300.f);
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") FRotator CityCameraStartRotation = FRotator(-26.f, 112.f, 0.f);
	/** Floating junk (crates, pallets, barrels, tyres, boxes, logs); empty = the Modular_Rural_Cabin props. */
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") TArray<TObjectPtr<UStaticMesh>> CityDebrisMeshes;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") int32 CityDebrisCount = 18;
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityDebrisScale = 5.f;
	/** How far each piece drifts away from the breach while the water spreads. */
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityDebrisDrift = 900.f;
	/** The unlit flood water is dimmed this much while it rains (the dark rain scene's auto exposure brightens it). */
	UPROPERTY(EditAnywhere, Category = "Rain|CityFlood") float CityRainDim = 0.3f;

	/** Heavy rain: the height fog thickens by this factor, a second near curtain of big drops surrounds the camera, and
	 *  lightning flashes now and then. */
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") TObjectPtr<AActor> FogActor;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainFogMultiplier = 5.f;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") float RainNearRadius = 1500.f;
	UPROPERTY(EditAnywhere, Category = "Rain|Presentation") bool bLightning = true;

	/** Which damages are currently shown on the map (mirrors the rules once each show has played). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Rain") TArray<bool> ShownDamage;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	bool ReadDamage(int32 Index, bool& bActive) const;
	void ApplyDamageVisual(int32 Index, bool bVisible, float Alpha = 1.f);
	bool IsOtherwiseBlocked() const;
	void SetBlocking(bool bOn) const;
	void QueueSequence(ERainSequence Seq, int32 DamageIndex);
	void StartSequence();
	void TickSequence(float Dt);
	void EndSequence();
	void ShowMessage(const FString& Main, const FString& Sub);
	void HideMessage();
	void CameraIn(int32 DamageIndex);
	void CameraOut();
	void SetRain(bool bOn);
	void ShakeCamera(float Alpha);
	void TickSky(float Dt);
	void UpdateRainActor();
	FVector RainBaseScale = FVector(120.f, 120.f, 180.f);
	float DebrisBrightness = 650.f;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RainMID;

	bool bInitialized = false;
	int32 LastDisasterCount = -1;
	ERainSequence Queued = ERainSequence::Idle;
	ERainSequence Running = ERainSequence::Idle;
	int32 QueuedIndex = -1;
	int32 RunningIndex = -1;
	int32 Phase = 0;
	float PhaseTime = 0.f;
	bool bJustEntered = false;

	bool bLastEventQuake = false;    // the last disaster the rules processed was an earthquake
	int32 LastNoDamageSerial = 0;
	bool bQueuedQuake = false;       // the queued/running landslide was caused by an earthquake: no rain, shake instead
	bool bRunningQuake = false;
	bool bRaining = false;
	float SkyAlpha = 0.f;            // 0 = clear, 1 = full rain
	float SunRest = -1.f;
	float SkyRest = -1.f;
	TMap<TObjectPtr<AActor>, FVector> RestLocations;   // where each damage actor really sits
	TMap<TObjectPtr<AActor>, FVector> RestScales;
	bool IsLeveeBuilt() const;
	bool bLastLevee = false;

	// ---- landslide motion ----
	struct FSlidePiece
	{
		TWeakObjectPtr<AActor> Actor;
		FVector Start = FVector::ZeroVector, Rest = FVector::ZeroVector, Pos = FVector::ZeroVector;
		FQuat Rot = FQuat::Identity, RestRot = FQuat::Identity, StartRot = FQuat::Identity;
		float Delay = 0.f, Duration = 1.f, Radius = 100.f, Vz = 0.f;
		bool bTree = false, bStarted = false, bDone = false;
	};
	TArray<FSlidePiece> SlidePieces;
	TMap<TObjectPtr<AActor>, FRotator> RestRotations;
	struct FDustPuff { TWeakObjectPtr<AStaticMeshActor> Actor; TWeakObjectPtr<UMaterialInstanceDynamic> MID; float Age = 0.f, Size = 1000.f, Life = 1.8f, Rise = 260.f, Peak = 0.7f; };
	void SpawnPuff(const FVector& At, float Size, const FLinearColor& Color, float Life, float Rise, float Peak);

	// ---- river flood / sewer backflow ----
	UPROPERTY(Transient) TMap<TObjectPtr<AActor>, TObjectPtr<UMaterialInstanceDynamic>> FloodMIDs;
	TMap<TObjectPtr<UMaterialInstanceDynamic>, float> DimBrightness;
	TMap<TObjectPtr<UMaterialInstanceDynamic>, float> FloodOpacity;   // unlit water: dimmed with the sky like the mud
	TMap<TObjectPtr<AActor>, FTransform> LidRest;
	struct FGeyser { TWeakObjectPtr<AStaticMeshActor> Actor; TWeakObjectPtr<UMaterialInstanceDynamic> MID; FVector Base = FVector::ZeroVector; };
	TArray<FGeyser> Geysers;
	float SewerClock = 0.f;
	float SprayClock = 0.f;
	bool bLidAnimating = false;
	struct FFloatDebris
	{
		TWeakObjectPtr<AStaticMeshActor> Actor;
		FVector Home = FVector::ZeroVector;   // on the water surface
		FVector Dir = FVector::ForwardVector; // drift direction (away from the breach)
		float Yaw = 0.f, Spin = 0.f, Phase = 0.f, Drift = 0.f, Roll = 0.f, Show = 0.f;
	};
	TArray<FFloatDebris> CityDebris;
	float CityClock = 0.f;
	float CitySprayClock = 0.f;
	float CityRadius = 0.f;              // the radius currently shown (debris / stalled cars follow it)
	float CityWaterZ = 110.f;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CityMID;
	void BuildCityDebris();
	void SetCityExtras(float Radius);
	void BeginCityFlood();
	bool TickCityFlood(float Dt);
	void TickCityDebris(float Dt);

	void BeginSewer();
	bool TickSewer(float Dt);
	void ClearGeysers();
	void SetLidDisplaced(bool bOn);
	FTransform LidDisplacedPose(const FTransform& Rest) const;

	// ---- heavy rain extras ----
	UPROPERTY(Transient) TObjectPtr<AStaticMeshActor> RainNear;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RainNearMID;
	float FogRest = -1.f;
	float LightningClock = 2.f;
	float FlashTime = -1.f;
	TArray<FDustPuff> Puffs;
	void TickPuffs(float Dt);
	void ClearPuffs();
	float CurrentReveal = 1.1f;
	float SlideClock = 0.f;
	float DustClock = 0.f;
	bool bSlideDefended = false;
	FVector SlideAcross() const { return FVector(-SlideDir.Y, SlideDir.X, 0.f); }
	FVector SlidePoint(float T, float V) const;
	float SlideGroundZ(const FVector& P) const;
	void SetDebrisReveal(float Reveal, float Wetness);
	void BeginSlide(bool bQuake, bool bDefended);
	bool TickSlide(float Dt, bool bQuake);
	float SlideReveal(bool bQuake) const;
	void SpawnDust(const FVector& At, float Scale);

	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> DebrisMID;
	UPROPERTY(Transient) TObjectPtr<UUserWidget> MessageWidget;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> ViewCamera;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
};
