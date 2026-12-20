#include "DoborokuImitationRecorder.h"
#include "DoborokuReflection.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/EngineVersion.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonWriter.h"
#include "Serialization/JsonSerializer.h"

using namespace DoborokuRefl;

DEFINE_LOG_CATEGORY_STATIC(LogDoborokuImitation, Log, All);

static TAutoConsoleVariable<int32> CVarImitationRecord(
	TEXT("doboroku.ImitationRecord"), 1,
	TEXT("1 = record human construction / disaster-prevention decisions to Saved/ImitationLearning/Logs (imitation learning demos), 0 = off."));

namespace
{
	/** Rules / data version written into every match. Change it together with any rule change that affects decisions. */
	const TCHAR* RuleVersion = TEXT("spec_v1.0+2026-09-26");

	TSharedRef<FJsonObject> PlayerSummary(UObject* P)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		static const TPair<const TCHAR*, const TCHAR*> Cats[] = {
			{ TEXT("safety"), TEXT("SafetyPoints") }, { TEXT("convenience"), TEXT("ConveniencePoints") },
			{ TEXT("development"), TEXT("DevelopmentPoints") }, { TEXT("knowledge"), TEXT("KnowledgePoints") },
			{ TEXT("minigame"), TEXT("MinigameBonusPoints") }, { TEXT("rank_bonus"), TEXT("RankBonusPoints") },
			{ TEXT("coin_bonus"), TEXT("RemainingCoinBonusPoints") } };
		int32 Total = 0;
		for (const auto& C : Cats) { const int32 V = GetInt(P, C.Value); O->SetNumberField(C.Key, V); Total += V; }
		O->SetNumberField(TEXT("seat"), GetInt(P, TEXT("PlayerNumber")));
		O->SetBoolField(TEXT("is_cpu"), GetBool(P, TEXT("IsCPUPlayer")));
		O->SetNumberField(TEXT("total"), Total);
		O->SetNumberField(TEXT("coins"), GetInt(P, TEXT("Coins")));
		O->SetNumberField(TEXT("position"), GetInt(P, TEXT("BoardPosition")));
		O->SetBoolField(TEXT("goaled"), GetBool(P, TEXT("HasGoaled")));
		O->SetNumberField(TEXT("goal_order"), GetInt(P, TEXT("GoalOrder")));
		return O;
	}

	FString ToLine(const TSharedRef<FJsonObject>& Obj)
	{
		FString S;
		TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> W = TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S);
		FJsonSerializer::Serialize(Obj, W);
		return S;
	}
}

void UDoborokuImitationRecorder::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	WorldInitHandle = FWorldDelegates::OnWorldInitializedActors.AddUObject(this, &UDoborokuImitationRecorder::OnWorldActorsInitialized);
	WorldCleanupHandle = FWorldDelegates::OnWorldCleanup.AddUObject(this, &UDoborokuImitationRecorder::OnWorldCleanup);
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UDoborokuImitationRecorder::Tick), 0.25f);
	StartNewMatch();
}

void UDoborokuImitationRecorder::Deinitialize()
{
	FWorldDelegates::OnWorldInitializedActors.Remove(WorldInitHandle);
	FWorldDelegates::OnWorldCleanup.Remove(WorldCleanupHandle);
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	Super::Deinitialize();
}

UDoborokuImitationRecorder* UDoborokuImitationRecorder::Get(const UObject* WorldContextObject)
{
	const UGameInstance* GI = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GI ? GI->GetSubsystem<UDoborokuImitationRecorder>() : nullptr;
}

FString UDoborokuImitationRecorder::LogDir()
{
	return FPaths::ProjectSavedDir() / TEXT("ImitationLearning") / TEXT("Logs");
}

void UDoborokuImitationRecorder::StartNewMatch()
{
	MatchId = FString::Printf(TEXT("%s_%s"), *FDateTime::UtcNow().ToString(TEXT("%Y%m%dT%H%M%S")), *FGuid::NewGuid().ToString(EGuidFormats::Digits).Left(8));
	DecisionIndex = 0;
	PreventionDecisionIndex = 0;
	bStartWritten = false;
	bEndWritten = false;
	TurnNumber = 0;
	LastGS.Reset();
	LastRound = LastTurnIndex = -1;
	PendingEnd.Reset();
}

void UDoborokuImitationRecorder::OnWorldActorsInitialized(const FActorsInitializedParams& Params)
{
	// same rule as UDoborokuFirstPersonSettings: runs before BeginPlay, i.e. before RestoreGameAfterMinigame clears
	// bHasSavedGame. A board opened without a saved game is a new match.
	UWorld* W = Params.World;
	if (!W || W->GetGameInstance() != GetGameInstance() || !W->GetMapName().Contains(TEXT("Doboroku_Main"))) return;
	const bool bRestoring = GetBool(GetGameInstance(), TEXT("bHasSavedGame"));
	if (!bRestoring) StartNewMatch();
}

UObject* UDoborokuImitationRecorder::FindBoardGameState() const
{
	const UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	AGameStateBase* GS = W ? W->GetGameState() : nullptr;
	return (GS && GS->FindFunction(TEXT("SubmitConstructionChoice"))) ? GS : nullptr;
}

bool UDoborokuImitationRecorder::Tick(float)
{
	UObject* GS = FindBoardGameState();
	if (!GS) return true;

	// turn counter (a new GameState instance after a minigame trip is adopted without counting)
	const int32 Round = GetInt(GS, TEXT("CurrentRound"));
	const int32 Index = GetInt(GS, TEXT("CurrentTurnIndex"));
	if (LastGS.Get() != GS) { LastGS = GS; LastRound = Round; LastTurnIndex = Index; }
	else if (Round != LastRound || Index != LastTurnIndex) { ++TurnNumber; LastRound = Round; LastTurnIndex = Index; }

	// keep the final state fresh while the game-end presentation runs; written at board world cleanup
	if (bStartWritten && !bEndWritten && (GetBool(GS, TEXT("bGameEndPending")) || GetBool(GS, TEXT("TurnResultGameEnded"))))
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("type"), TEXT("match_end"));
		O->SetNumberField(TEXT("schema_version"), DoborokuImitation::LogSchemaVersion);
		O->SetStringField(TEXT("match_id"), MatchId);
		O->SetStringField(TEXT("utc"), FDateTime::UtcNow().ToIso8601());
		O->SetNumberField(TEXT("round_number"), Round);
		O->SetNumberField(TEXT("turn_number"), TurnNumber);
		TArray<TSharedRef<FJsonObject>> Ps;
		for (UObject* P : GetObjArray(GS, TEXT("TurnOrderPlayers"))) if (P) Ps.Add(PlayerSummary(P));
		// final rank per spec 11.3: total points, then goal order / progress, then remaining coins; ties share a rank
		auto Key = [](const TSharedRef<FJsonObject>& J)
		{
			const bool bGoal = J->GetBoolField(TEXT("goaled"));
			const int32 Progress = bGoal ? 1000 - (int32)J->GetNumberField(TEXT("goal_order")) : (int32)J->GetNumberField(TEXT("position"));
			return FIntVector((int32)J->GetNumberField(TEXT("total")), Progress, (int32)J->GetNumberField(TEXT("coins")));
		};
		TArray<TSharedPtr<FJsonValue>> Arr;
		for (const TSharedRef<FJsonObject>& J : Ps)
		{
			const FIntVector K = Key(J);
			int32 Rank = 1;
			for (const TSharedRef<FJsonObject>& Other : Ps)
			{
				const FIntVector OK = Key(Other);
				if (OK.X > K.X || (OK.X == K.X && (OK.Y > K.Y || (OK.Y == K.Y && OK.Z > K.Z)))) ++Rank;
			}
			J->SetNumberField(TEXT("rank"), Rank);
			Arr.Add(MakeShared<FJsonValueObject>(J));
		}
		O->SetArrayField(TEXT("final"), Arr);
		PendingEnd = O;
	}
	return true;
}

void UDoborokuImitationRecorder::OnWorldCleanup(UWorld* World, bool, bool)
{
	if (!World || World->GetGameInstance() != GetGameInstance() || !World->GetMapName().Contains(TEXT("Doboroku_Main"))) return;
	if (PendingEnd.IsValid() && bStartWritten && !bEndWritten)
	{
		AppendLine(PendingEnd.ToSharedRef());
		bEndWritten = true;
		UE_LOG(LogDoborokuImitation, Log, TEXT("match_end written: %s"), *MatchId);
	}
	PendingEnd.Reset();
}

void UDoborokuImitationRecorder::AppendLine(const TSharedRef<FJsonObject>& Obj)
{
	const FString Path = LogDir() / (MatchId + TEXT(".jsonl"));
	IPlatformFile& PF = FPlatformFileManager::Get().GetPlatformFile();
	PF.CreateDirectoryTree(*LogDir());
	FFileHelper::SaveStringToFile(ToLine(Obj) + TEXT("\n"), *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
}

void UDoborokuImitationRecorder::EnsureMatchStart(UObject* GS)
{
	if (bStartWritten) return;
	TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("type"), TEXT("match_start"));
	O->SetNumberField(TEXT("schema_version"), DoborokuImitation::LogSchemaVersion);
	O->SetStringField(TEXT("match_id"), MatchId);
	O->SetStringField(TEXT("utc"), FDateTime::UtcNow().ToIso8601());
	O->SetStringField(TEXT("rule_version"), RuleVersion);
	O->SetStringField(TEXT("engine_version"), FEngineVersion::Current().ToString());
	O->SetNumberField(TEXT("construction_obs_version"), DoborokuImitation::ConstructionObsVersion);
	TArray<TSharedPtr<FJsonValue>> Names;
	for (const FString& N : DoborokuImitation::ConstructionFeatureNames()) Names.Add(MakeShared<FJsonValueString>(N));
	O->SetArrayField(TEXT("construction_feature_names"), Names);
	O->SetNumberField(TEXT("prevention_obs_version"), DoborokuImitation::PreventionObsVersion);
	TArray<TSharedPtr<FJsonValue>> PNames;
	for (const FString& N : DoborokuImitation::PreventionFeatureNames()) PNames.Add(MakeShared<FJsonValueString>(N));
	O->SetArrayField(TEXT("prevention_feature_names"), PNames);
	// the board game uses the unseeded global random stream (dice, quiz order, disasters): there is no seed to store
	O->SetField(TEXT("random_seed"), MakeShared<FJsonValueNull>());
	int32 ModeByte = 0;
	if (const FByteProperty* P = FindFProperty<FByteProperty>(GS->GetClass(), TEXT("CurrentGameMode"))) ModeByte = P->GetPropertyValue_InContainer(GS);
	O->SetStringField(TEXT("mode"), ModeByte == 0 ? TEXT("experience") : TEXT("normal"));
	O->SetNumberField(TEXT("max_rounds"), GetInt(GS, TEXT("MaxRounds")));
	O->SetNumberField(TEXT("cpu_strength"), GetInt(GS, TEXT("CPUStrengthLevel")));
	TArray<TSharedPtr<FJsonValue>> Seats;
	for (UObject* P : GetObjArray(GS, TEXT("TurnOrderPlayers")))
	{
		if (!P) continue;
		TSharedRef<FJsonObject> S = MakeShared<FJsonObject>();
		S->SetNumberField(TEXT("seat"), GetInt(P, TEXT("PlayerNumber")));
		S->SetBoolField(TEXT("is_cpu"), GetBool(P, TEXT("IsCPUPlayer")));
		Seats.Add(MakeShared<FJsonValueObject>(S));
	}
	O->SetArrayField(TEXT("seats"), Seats);
	AppendLine(O);
	bStartWritten = true;
}

void UDoborokuImitationRecorder::RecordConstructionDecision(UObject* GS, UObject* Player, const DoborokuImitation::FConstructionSample& Before, int32 Action, bool bApplied, const TCHAR* Source)
{
	using namespace DoborokuImitation;
	if (CVarImitationRecord.GetValueOnGameThread() == 0 || !GS || !Player) return;
	if (GetBool(Player, TEXT("IsCPUPlayer"))) return;   // CPU choices are never demonstrations
	EnsureMatchStart(GS);

	TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("type"), TEXT("decision"));
	O->SetNumberField(TEXT("schema_version"), LogSchemaVersion);
	O->SetStringField(TEXT("match_id"), MatchId);
	O->SetNumberField(TEXT("decision_index"), DecisionIndex++);
	O->SetStringField(TEXT("utc"), FDateTime::UtcNow().ToIso8601());
	O->SetNumberField(TEXT("turn_number"), TurnNumber);
	O->SetNumberField(TEXT("round_number"), Before.Round);
	O->SetNumberField(TEXT("player_id"), Before.Seat);
	O->SetStringField(TEXT("mode"), Before.bExperienceMode ? TEXT("experience") : TEXT("normal"));
	O->SetStringField(TEXT("decision_type"), TEXT("construction"));
	// human_input = a person pressed the button / key; test_driver = DebugAutoChoose (autoplay). Only human_input trains.
	O->SetStringField(TEXT("demo_source"), Source ? Source : TEXT("human_input"));
	O->SetNumberField(TEXT("obs_version"), ConstructionObsVersion);
	O->SetNumberField(TEXT("coins"), Before.Coins);

	TSharedRef<FJsonObject> Obs = MakeShared<FJsonObject>();
	const TArray<FString>& Names = ConstructionFeatureNames();
	for (int32 I = 0; I < Names.Num() && I < Before.Features.Num(); ++I) Obs->SetNumberField(Names[I], Before.Features[I]);
	O->SetObjectField(TEXT("observation"), Obs);

	TArray<TSharedPtr<FJsonValue>> Legal;
	for (int32 A = 0; A < ConstructionActionNum; ++A) if (Before.Legal[A]) Legal.Add(MakeShared<FJsonValueString>(ConstructionActionName(A)));
	O->SetArrayField(TEXT("legal_actions"), Legal);
	O->SetStringField(TEXT("chosen_action"), ConstructionActionName(Action));
	O->SetNumberField(TEXT("chosen_action_index"), Action);
	O->SetBoolField(TEXT("chosen_was_legal"), Action >= 0 && Action < ConstructionActionNum && Before.Legal[Action]);
	O->SetBoolField(TEXT("applied"), bApplied);
	O->SetNumberField(TEXT("coins_after"), GetInt(Player, TEXT("Coins")));
	AppendLine(O);
	UE_LOG(LogDoborokuImitation, Log, TEXT("decision %s #%d seat %d: %s (legal %d, applied %d)"), *MatchId, DecisionIndex - 1, Before.Seat, *ConstructionActionName(Action), Before.LegalCount(), bApplied ? 1 : 0);
}

void UDoborokuImitationRecorder::RecordPreventionDecision(UObject* GS, UObject* Player, const DoborokuImitation::FPreventionSample& Before, int32 Action, bool bApplied, const TCHAR* Source)
{
	using namespace DoborokuImitation;
	if (CVarImitationRecord.GetValueOnGameThread() == 0 || !GS || !Player) return;
	if (GetBool(Player, TEXT("IsCPUPlayer"))) return;   // CPU choices are never demonstrations
	EnsureMatchStart(GS);

	TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("type"), TEXT("decision"));
	O->SetNumberField(TEXT("schema_version"), LogSchemaVersion);
	O->SetStringField(TEXT("match_id"), MatchId);
	O->SetNumberField(TEXT("decision_index"), PreventionDecisionIndex++);
	O->SetStringField(TEXT("utc"), FDateTime::UtcNow().ToIso8601());
	O->SetNumberField(TEXT("turn_number"), TurnNumber);
	O->SetNumberField(TEXT("round_number"), Before.Round);
	O->SetNumberField(TEXT("player_id"), Before.Seat);
	O->SetStringField(TEXT("mode"), Before.bExperienceMode ? TEXT("experience") : TEXT("normal"));
	O->SetStringField(TEXT("decision_type"), TEXT("prevention"));
	O->SetStringField(TEXT("demo_source"), Source ? Source : TEXT("human_input"));
	O->SetNumberField(TEXT("obs_version"), PreventionObsVersion);
	O->SetNumberField(TEXT("coins"), Before.Coins);

	TSharedRef<FJsonObject> Obs = MakeShared<FJsonObject>();
	const TArray<FString>& Names = PreventionFeatureNames();
	for (int32 I = 0; I < Names.Num() && I < Before.Features.Num(); ++I) Obs->SetNumberField(Names[I], Before.Features[I]);
	O->SetObjectField(TEXT("observation"), Obs);

	TArray<TSharedPtr<FJsonValue>> Legal;
	for (int32 A = 0; A < PreventionActionNum; ++A) if (Before.Legal[A]) Legal.Add(MakeShared<FJsonValueString>(PreventionActionName(A)));
	O->SetArrayField(TEXT("legal_actions"), Legal);
	O->SetStringField(TEXT("chosen_action"), PreventionActionName(Action));
	O->SetNumberField(TEXT("chosen_action_index"), Action);
	O->SetBoolField(TEXT("chosen_was_legal"), Action >= 0 && Action < PreventionActionNum && Before.Legal[Action]);
	O->SetBoolField(TEXT("applied"), bApplied);
	O->SetNumberField(TEXT("coins_after"), GetInt(Player, TEXT("Coins")));
	AppendLine(O);
	UE_LOG(LogDoborokuImitation, Log, TEXT("prevention decision %s #%d seat %d: %s (legal %d, applied %d)"), *MatchId, PreventionDecisionIndex - 1, Before.Seat, *PreventionActionName(Action), Before.LegalCount(), bApplied ? 1 : 0);
}
