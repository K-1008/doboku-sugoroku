// Unattended full-game auto play for the PACKAGED game (2026-12-12 request: "play 2 whole games on the Intel GPU and
// check it never crashes"). Tools/Test/autoplay.py does the same inside the editor, but a packaged game has no Python.
//
// Only active with the command line switch, e.g.
//   doboroku_dev.exe -preferIntel -DoborokuAutoPlay=2 -DoborokuAutoPlayModes=seven,normal
// All four players are CPUs; the driver only presses what a person would press outside the CPU turns: title -> mode
// -> setup confirm, the game start explanation, the minigame intros / results, and "back to title" on the result
// screen (then the next game). After the last game it quits the game.
//
// It writes <Saved>/AutoPlay/autoplay.log (packaged: %LOCALAPPDATA%/doboroku_dev/Saved/AutoPlay): events, every 10 s
// the frame rate, a per-level frame-rate summary (average / 1% low / frames over 50 ms) and STALL lines when nothing
// moved for 2 minutes. A log without the final "AUTOPLAY DONE" line means the game died (crash) or was closed.
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DoborokuAutoPlay.generated.h"

UCLASS()
class DOBOROKU_DEV_API UDoborokuAutoPlay : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	/** Clicks a button of an on-screen widget (also used by UDoborokuPerfBench). */
	static bool IsPlaying() { return FCString::Strifind(FCommandLine::Get(), TEXT("DoborokuAutoPlay")) != nullptr; }
	static bool ClickButton(UWorld* W, const TCHAR* WidgetClassPrefix, FName ButtonName);

private:
	bool Tick(float DeltaTime);
	void Board(UWorld* W);
	void Race(UWorld* W);
	void Pipe(UWorld* W);
	void Result(UWorld* W);
	void OnLevelChanged(const FString& NewLevel);
	/** -DoborokuMotionShots=<prefix>: while the camera moves fast, saves a picture as it is (_off) and, a few frames later,
	 *  one with the motion blur the game used to have (_on). Up to 4 pairs per level. */
	void MotionShots(UWorld* W, float Dt);
	FString MotionPrefix;
	FVector MotionLoc = FVector::ZeroVector;
	FRotator MotionRot = FRotator::ZeroRotator;
	int32 MotionSecond = 0, MotionFrames = 0, MotionStep = 0, MotionIndex = 0, MotionInLevel = 0;
	double NextMotion = 0.0;
	void FlushLevelStats();
	FString Signature(UWorld* W) const;
	/** True once, Delay real seconds after the first call with this key (keys are reset on every level change). */
	bool Once(const FString& Key, double Delay);
	void Log(const FString& Line);
	static void PressPadA();

	/** -DoborokuAutoPlayHumans=N: 1P..NP are people, played by random presses through the real input path (their own
	 *  devices: with "1P on the keyboard" 1P presses keys and the pads start at 2P). Finds what an all-CPU game cannot:
	 *  the menus, answering quizzes, split screen, somebody pressing in another player's turn. */
	void PlayHumans(UWorld* W);
	void HoldKey(int32 Seat, const FKey& Key, bool bDown);
	int32 HumansWanted = 0;
	/** -DoborokuMenuHold=<s>: the player setup and the menus stay open that long (recordings) */
	float MenuHold = 0.f;
	double MenuSince = 0.0, SetupUntil = 0.0;
	bool bKeyboard1P = false;
	double NextHuman = 0.0;
	TMap<int32, TSet<FKey>> Held;

	/** -DoborokuBench: stay on the title screen (town in the background) and measure the frame rate of each
	 *  candidate setting in turn (8 s each, the baseline again between them), then quit. */
	void Bench(UWorld* W);
	bool bBench = false;
	int32 BenchStep = -1;       // -1 warm-up
	double BenchStepStart = 0.0;
	int32 BenchFrames = 0;
	bool bBenchMeasuring = false;
	TMap<FString, FString> BenchSaved;

	FTSTicker::FDelegateHandle TickHandle;
	FString LogPath;
	double T0 = 0.0;
	int32 GamesWanted = 2;
	int32 GamesDone = 0;
	TArray<FString> Modes;
	bool bStarted = false;      // a game is running (set at title, cleared when leaving the result screen)
	bool bConfigured = false;   // all players set to CPU
	bool bQuitting = false;
	FString Level;
	TMap<FString, double> FirstSeen;
	TSet<FString> Done;
	// stall watch
	FString LastSig;
	double SigTime = 0.0;
	bool bStallReported = false;
	// frame rate
	TArray<float> LevelFrames;   // real frame times (s) since the level started
	double LevelStart = 0.0;
	int32 WinFrames = 0;
	float WinWorst = 0.f;
	double WinStart = 0.0;
	double LastTick = 0.0;
};
