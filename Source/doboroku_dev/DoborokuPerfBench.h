// Performance measurement for development builds (2026-12-23, performance work for laptops with integrated graphics).
//
// -DoborokuPerf=title,board,race1,race4,raceN1,raceN4,pipe1,pipe4,pipeN1,pipeN4,bridge1,bridge4,bridgeN1,bridgeN4
//   opens each scene in turn (the digit = number of human players, N = the new version of the minigame), runs every
//   case of -DoborokuBenchFile=<path> on it and writes one line per scene and case to Saved/AutoPlay/perf.log:
//   average fps, 1% low, GPU / game thread / render thread / RHI thread ms, draw calls. The game then quits.
//   A case is "name|cvar value;cvar value"; the special key "quality N" switches the graphics tier first.
// -DoborokuPerfPause   pauses the game while measuring (compares settings on a still picture)
// -DoborokuPerfShots=<path prefix>   one screenshot per scene and case (with the HUD)
// -DoborokuPerfWarm=<s> -DoborokuPerfSecs=<s>   settle / measure time (default 4 / 10)
// Nothing here runs without -DoborokuPerf.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuPerfBench.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuPerfBench : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	/** -DoborokuPerf was given: the frame rate cap, vertical sync and the automatic resolution stay off. */
	static bool IsRequested();
	/** Human players forced for the minigame being measured (0 = not measuring). */
	static int32 ForcedHumans;

private:
	bool Tick(float DeltaTime);
	bool PrepareScene(UWorld* W);
	void ApplyCase(int32 I);
	void RevertCase();
	void StartScene(int32 I);
	void Report();
	void Log(const FString& Line);

	struct FCase { FString Name; FString Cmds; };
	TArray<FString> Scenes;
	TArray<FCase> Cases;
	TMap<FString, FString> SavedCVars;
	FTSTicker::FDelegateHandle TickHandle;
	FString LogPath, ShotPrefix;
	int32 Scene = -1;
	int32 Case = 0;
	int32 Phase = 0;   // 0 opening the map, 1 getting to the play state, 2 settling, 3 measuring
	double PhaseStart = 0.0, SceneStart = 0.0, ReadyAt = 0.0, LastTick = 0.0, LastAct = 0.0;
	double Warm = 4.0, Secs = 10.0, T0 = 0.0;
	bool bPause = false, bShotTaken = false, bQuitting = false, bStartedGame = false;
	float BusyMs = 0.f;   // case key "busy": pretend the game thread needs this long
	TWeakObjectPtr<UWorld> OldWorld;
	TArray<float> Frames;
	double SumGPU = 0.0, SumGT = 0.0, SumRT = 0.0, SumRHI = 0.0, SumDraws = 0.0;
};