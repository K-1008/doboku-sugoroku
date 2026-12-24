#include "DoborokuImitationBrain.h"
#include "DoborokuReflection.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "LearningAgentsManager.h"
#include "LearningAgentsPolicy.h"
#include "LearningAgentsNeuralNetwork.h"
#include "LearningAgentsObservations.h"
#include "LearningAgentsActions.h"
#include "LearningAgentsRecorder.h"
#include "LearningAgentsRecording.h"
#include "LearningAgentsImitationTrainer.h"
#include "LearningAgentsCommunicator.h"
#include "LearningAgentsTrainer.h"
#include "LearningNeuralNetwork.h"

using namespace DoborokuImitation;

DEFINE_LOG_CATEGORY_STATIC(LogDoborokuImitationBrain, Log, All);

const TCHAR* UDoborokuImitationLibrary::ConstructionModelPath = TEXT("/Game/Doboroku/AI/Imitation/DA_ConstructionModel.DA_ConstructionModel");
const TCHAR* UDoborokuImitationLibrary::PreventionModelPath = TEXT("/Game/Doboroku/AI/Imitation/DA_PreventionModel.DA_PreventionModel");

namespace
{
	/** Network shape. Changing it needs a retrain (the saved networks no longer fit). */
	FLearningAgentsPolicySettings MakePolicySettings()
	{
		FLearningAgentsPolicySettings S;
		S.HiddenLayerNum = 2;
		S.HiddenLayerSize = 64;
		S.MemoryStateSize = 16;   // each decision is independent: memory is zeroed before every inference
		return S;
	}

	FString JsonToString(const TSharedRef<FJsonObject>& O)
	{
		FString S;
		TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> W = TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S);
		FJsonSerializer::Serialize(O, W);
		return S;
	}

	UWorld* WorldOf(UObject* Ctx)
	{
		if (UWorld* W = Cast<UWorld>(Ctx)) return W;
		return Ctx ? Ctx->GetWorld() : nullptr;
	}

	UClass* ConstructionInteractorClass() { return UDoborokuConstructionInteractor::StaticClass(); }
	UClass* PreventionInteractorClass() { return UDoborokuPreventionInteractor::StaticClass(); }

	/** Everything that differs between the decision kinds. */
	struct FKindInfo
	{
		const TCHAR* DecisionType;     // "decision_type" in the logs
		const TCHAR* ModelPath;
		int32 ObsVersion;
		int32 ActionNum;
		const TArray<FString>& (*Names)();
		FString (*ActionName)(int32);
		int32 (*FromName)(const FString&);
		void (*ToVector)(const TArray<float>&, TArray<float>&);
		UClass* (*InteractorClass)();
		const TCHAR* TaskName;
	};

	const FKindInfo& KindInfo(EDoborokuDecisionKind K)
	{
		static const FKindInfo C = { TEXT("construction"), UDoborokuImitationLibrary::ConstructionModelPath, ConstructionObsVersion, ConstructionActionNum,
			&ConstructionFeatureNames, &ConstructionActionName, &ConstructionActionFromName, &ConstructionFeaturesToVector,
			&ConstructionInteractorClass, TEXT("DoborokuConstructionImitation") };
		static const FKindInfo P = { TEXT("prevention"), UDoborokuImitationLibrary::PreventionModelPath, PreventionObsVersion, PreventionActionNum,
			&PreventionFeatureNames, &PreventionActionName, &PreventionActionFromName, &PreventionFeaturesToVector,
			&PreventionInteractorClass, TEXT("DoborokuPreventionImitation") };
		return K == EDoborokuDecisionKind::Prevention ? P : C;
	}
}

// ------------------------------------------------------------------------------------------- interactor / controller

void UDoborokuDecisionInteractor::SetPending(int32 InAgentId, const TArray<float>& Vector, const TArray<bool>& Legal, int32 Chosen)
{
	PendingVector.Add(InAgentId, Vector);
	TArray<int32> Masked;
	for (int32 A = 0; A < ActionNum(); ++A) if (!Legal.IsValidIndex(A) || !Legal[A]) Masked.Add(A);
	PendingMasked.Add(InAgentId, MoveTemp(Masked));
	PendingChosen.Add(InAgentId, Chosen);
}

void UDoborokuDecisionInteractor::SpecifyAgentObservation_Implementation(FLearningAgentsObservationSchemaElement& Out, ULearningAgentsObservationSchema* Schema)
{
	Out = ULearningAgentsObservations::SpecifyContinuousObservation(Schema, ObsNum());
}

void UDoborokuDecisionInteractor::GatherAgentObservation_Implementation(FLearningAgentsObservationObjectElement& Out, ULearningAgentsObservationObject* Object, const int32 InAgentId)
{
	const TArray<float>* V = PendingVector.Find(InAgentId);
	TArray<float> Zero;
	if (!V) Zero.SetNumZeroed(ObsNum());
	Out = ULearningAgentsObservations::MakeContinuousObservation(Object, V ? *V : Zero);
}

void UDoborokuDecisionInteractor::SpecifyAgentAction_Implementation(FLearningAgentsActionSchemaElement& Out, ULearningAgentsActionSchema* Schema)
{
	TArray<float> Prior;
	Prior.Init(1.f / ActionNum(), ActionNum());
	Out = ULearningAgentsActions::SpecifyExclusiveDiscreteAction(Schema, ActionNum(), Prior);
}

void UDoborokuDecisionInteractor::MakeAgentActionModifier_Implementation(FLearningAgentsActionModifierElement& Out, ULearningAgentsActionModifier* Modifier,
	const ULearningAgentsObservationObject*, const FLearningAgentsObservationObjectElement&, const int32 InAgentId)
{
	const TArray<int32>* M = PendingMasked.Find(InAgentId);
	Out = ULearningAgentsActions::MakeExclusiveDiscreteActionModifier(Modifier, M ? *M : TArray<int32>());
}

void UDoborokuDecisionInteractor::PerformAgentAction_Implementation(const ULearningAgentsActionObject* Object, const FLearningAgentsActionObjectElement& Element, const int32 InAgentId)
{
	int32 Index = INDEX_NONE;
	if (ULearningAgentsActions::GetExclusiveDiscreteAction(Index, Object, Element)) LastPerformed.Add(InAgentId, Index);
}

void UDoborokuConstructionDemoController::EvaluateAgentController_Implementation(FLearningAgentsActionObjectElement& Out, ULearningAgentsActionObject* Object,
	const ULearningAgentsObservationObject*, const FLearningAgentsObservationObjectElement&, const int32 InAgentId)
{
	const UDoborokuDecisionInteractor* I = Cast<UDoborokuDecisionInteractor>(Interactor);
	Out = ULearningAgentsActions::MakeExclusiveDiscreteAction(Object, I ? FMath::Clamp(I->GetPendingChosen(InAgentId), 0, I->ActionNum() - 1) : 0);
}

// ------------------------------------------------------------------------------------------------------------ brain

ADoborokuImitationBrain::ADoborokuImitationBrain()
{
	PrimaryActorTick.bCanEverTick = false;
	SetHidden(true);
	Manager = CreateDefaultSubobject<ULearningAgentsManager>(TEXT("LearningAgentsManager"));
}

void ADoborokuImitationBrain::EndPlay(const EEndPlayReason::Type Reason)
{
	if (TrainTicker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(TrainTicker);
	Super::EndPlay(Reason);
}

ADoborokuImitationBrain* ADoborokuImitationBrain::Get(UWorld* World, EDoborokuDecisionKind InKind)
{
	if (!World) return nullptr;
	for (TActorIterator<ADoborokuImitationBrain> It(World); It; ++It) if (IsValid(*It) && It->Kind == InKind) return *It;
	FActorSpawnParameters P;
	P.ObjectFlags |= RF_Transient;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ADoborokuImitationBrain* B = World->SpawnActor<ADoborokuImitationBrain>(P);
	if (B) B->Kind = InKind;
	return B;
}

bool ADoborokuImitationBrain::SetupPolicy(UDoborokuImitationModel* InModel, bool bReinitialize)
{
	if (!InModel || !InModel->EncoderNetwork || !InModel->PolicyNetwork || !InModel->DecoderNetwork || !Manager) return false;
	if (Policy && Model == InModel && !bReinitialize) return AgentId != INDEX_NONE;
	if (Policy) return false;   // one setup per brain: release the brain to switch models

	Model = InModel;
	ULearningAgentsManager* M = Manager;
	ULearningAgentsInteractor* I = ULearningAgentsInteractor::MakeInteractor(M, KindInfo(Kind).InteractorClass(), TEXT("DecisionInteractor"));
	Interactor = Cast<UDoborokuDecisionInteractor>(I);
	if (!Interactor) return false;
	Policy = ULearningAgentsPolicy::MakePolicy(M, I, ULearningAgentsPolicy::StaticClass(), TEXT("DecisionPolicy"),
		Model->EncoderNetwork, Model->PolicyNetwork, Model->DecoderNetwork, bReinitialize, bReinitialize, bReinitialize, MakePolicySettings());
	if (!Policy) return false;
	AgentId = Manager->AddAgent(this);
	return AgentId != INDEX_NONE;
}

int32 ADoborokuImitationBrain::Infer(const TArray<float>& Vector, const TArray<bool>& Legal, float Noise)
{
	if (!IsPolicyReady() || !Legal.Contains(true)) return INDEX_NONE;
	Manager->ResetAgent(AgentId);   // zero the policy memory: every decision stands alone (trained with Window 1)
	Interactor->SetPending(AgentId, Vector, Legal);
	Interactor->ClearLastPerformed(AgentId);
	Policy->RunInference(FMath::Max(0.f, Noise));
	return Interactor->GetLastPerformed(AgentId);
}

ULearningAgentsRecording* ADoborokuImitationBrain::BuildRecording(const TArray<FDoborokuLoggedDecision>& Samples)
{
	if (!IsPolicyReady()) return nullptr;
	ULearningAgentsManager* M = Manager;
	ULearningAgentsInteractor* I = Interactor;
	if (!DemoController)
		DemoController = Cast<UDoborokuConstructionDemoController>(ULearningAgentsController::MakeController(M, I, UDoborokuConstructionDemoController::StaticClass(), TEXT("DemoController")));
	if (!Recorder)
		Recorder = ULearningAgentsRecorder::MakeRecorder(M, I, ULearningAgentsRecorder::StaticClass(), TEXT("DemoRecorder"));
	if (!DemoController || !Recorder) return nullptr;

	Recorder->BeginRecording();
	FString LastMatch;
	for (const FDoborokuLoggedDecision& S : Samples)
	{
		if (!LastMatch.IsEmpty() && S.MatchId != LastMatch) Manager->ResetAgent(AgentId);   // one record per match
		LastMatch = S.MatchId;
		Interactor->SetPending(AgentId, S.Vector, S.Legal, S.Chosen);
		Interactor->GatherObservations();
		DemoController->EvaluateController();
		Recorder->AddExperience();
	}
	Recorder->EndRecording();
	Manager->ResetAgent(AgentId);
	return const_cast<ULearningAgentsRecording*>(Recorder->GetRecordingAsset());
}

bool ADoborokuImitationBrain::StartTraining(ULearningAgentsRecording* Recording, int32 Iterations, bool bUseGPU)
{
	if (!IsPolicyReady() || !Recording || bTraining) return false;
	ULearningAgentsManager* M = Manager;
	ULearningAgentsInteractor* I = Interactor;
	ULearningAgentsPolicy* P = Policy;

	FLearningAgentsTrainerProcessSettings ProcessSettings;
	ProcessSettings.TaskName = KindInfo(Kind).TaskName;
	const FLearningAgentsCommunicator Communicator = ULearningAgentsCommunicatorLibrary::MakeSharedMemoryTrainingProcess(ProcessSettings);
	Trainer = ULearningAgentsImitationTrainer::MakeImitationTrainer(M, I, P, Communicator, ULearningAgentsImitationTrainer::StaticClass(), TEXT("DecisionImitationTrainer"));
	if (!Trainer) { Status = TEXT("failed: could not create the trainer"); return false; }

	FLearningAgentsImitationTrainerTrainingSettings TS;
	// The engine's Python trainer sends "completed" BEFORE its last network push, and IterateTraining then reports the
	// encoder receive as an error (UE 5.8 race). So the Python side gets a generous iteration budget and we stop it
	// ourselves once enough complete network sets (policy + encoder + decoder) have arrived; see TickTraining.
	PendingIterations = FMath::Max(10, Iterations);
	TS.Hyperparameters.NumberOfIterations = PendingIterations * 3 + 100;
	TS.Hyperparameters.Window = 1;          // one decision = one step; no temporal context
	TS.Hyperparameters.BatchSize = 64;
	TS.Hyperparameters.LearningRate = 0.001f;
	TS.LoggingSettings.bSaveSnapshots = false;
	TS.Device = bUseGPU ? ELearningAgentsTrainingDevice::GPU : ELearningAgentsTrainingDevice::CPU;

	TrainingRecording = Recording;
	Trainer->BeginTraining(Recording, FLearningAgentsImitationTrainerSettings(), TS, ProcessSettings);
	if (!Trainer->IsTraining() || Trainer->HasTrainingFailed()) { Status = TEXT("failed: trainer did not start (see LogLearning)"); return false; }
	bTraining = true;
	ReceivedSyncs = 0;
	TrainStartTime = FPlatformTime::Seconds();
	Status = TEXT("training");
	TrainTicker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &ADoborokuImitationBrain::TickTraining), 0.f);
	return true;
}

bool ADoborokuImitationBrain::TickTraining(float)
{
	if (!bTraining || !Trainer) return false;
	if (Trainer->HasTrainingFailed()) { FinishTraining(false); return false; }
	if (!Trainer->IsTraining()) { FinishTraining(true); return false; }
	ULearningNeuralNetworkData* Dec = Model && Model->DecoderNetwork ? Model->DecoderNetwork->NeuralNetworkData.Get() : nullptr;
	const int32 Before = Dec ? Dec->GetContentHash() : 0;
	Trainer->IterateTraining();
	if (Trainer->HasTrainingFailed()) { FinishTraining(false); return false; }
	// the decoder is the last of the three networks pushed each sync (every 10 iterations of the Python trainer)
	if (Dec && Dec->GetContentHash() != Before) ++ReceivedSyncs;
	const int32 Done = ReceivedSyncs * 10;
	Status = FString::Printf(TEXT("training %d/%d iterations (%.0fs)"), Done, PendingIterations, FPlatformTime::Seconds() - TrainStartTime);
	if (Done >= PendingIterations)
	{
		Trainer->EndTraining();   // stop request: the Python side exits without another push, the last full set stays
		FinishTraining(true);
		return false;
	}
	return true;
}

void ADoborokuImitationBrain::FinishTraining(bool bSuccess)
{
	bTraining = false;
	TrainTicker.Reset();
	if (bSuccess && Model)
	{
		Model->bTrained = true;
		Model->ObsVersion = KindInfo(Kind).ObsVersion;
		Model->ObsSize = KindInfo(Kind).Names().Num();
		Model->TrainedUtc = FDateTime::UtcNow().ToIso8601();
		Model->TrainIterations = ReceivedSyncs * 10;
		Model->EncoderNetwork->ForceMarkDirty();
		Model->PolicyNetwork->ForceMarkDirty();
		Model->DecoderNetwork->ForceMarkDirty();
		Model->MarkPackageDirty();
		Status = FString::Printf(TEXT("done (%.0fs) - save the model and network assets"), FPlatformTime::Seconds() - TrainStartTime);
	}
	else Status = TEXT("failed (see LogLearning)");
	UE_LOG(LogDoborokuImitationBrain, Log, TEXT("Training finished: %s"), *Status);
}

// ---------------------------------------------------------------------------------------------------------- library

static TAutoConsoleVariable<int32> CVarImitationCPU(
	TEXT("doboroku.ImitationCPU"), 1,
	TEXT("1 = CPU construction / disaster-prevention decisions use the trained imitation policies (the old CPU logic when there is no trained model), 0 = old CPU logic (spec 2.3), 2 = also accept a smoke-test model."));
static TAutoConsoleVariable<float> CVarImitationCPUNoise(
	TEXT("doboroku.ImitationCPUNoise"), 1.0f,
	TEXT("Sampling noise of the imitation CPU: 1 = choose like the demonstrations (probabilities), 0 = always the most likely legal action."));
static TAutoConsoleVariable<float> CVarImitationWeakRandom(
	TEXT("doboroku.ImitationWeakRandom"), 0.5f,
	TEXT("CPU strength よわい: share of decisions picked uniformly among the legal actions (the rest are sampled from the imitation policy like ふつう)."));

namespace
{
	UDoborokuImitationModel* UsableModel(EDoborokuDecisionKind K)
	{
		const FKindInfo& KI = KindInfo(K);
		UDoborokuImitationModel* Model = LoadObject<UDoborokuImitationModel>(nullptr, KI.ModelPath);
		if (!Model || !Model->bTrained || Model->ObsVersion != KI.ObsVersion || Model->ObsSize != KI.Names().Num()
			|| (Model->bSmokeTestModel && CVarImitationCPU.GetValueOnGameThread() != 2)) return nullptr;
		return Model;
	}

	/** Game-side inference shared by the kinds. Returns a legal action or INDEX_NONE. */
	/** CPU strength (GameState.CPUStrengthLevel, player setup: 0 よわい / 1 ふつう / 2 つよい, 2026-09-28 user decision):
	 *  つよい = the most likely human move every time, ふつう = sampled like the demonstrations,
	 *  よわい = ふつう with a share of uniformly random legal moves (doboroku.ImitationWeakRandom). */
	int32 StrengthLevel(UWorld* World)
	{
		const UObject* GS = World ? World->GetGameState() : nullptr;
		const FIntProperty* P = GS ? FindFProperty<FIntProperty>(GS->GetClass(), TEXT("CPUStrengthLevel")) : nullptr;
		return P ? P->GetPropertyValue_InContainer(GS) : 1;
	}

	int32 ChooseWith(EDoborokuDecisionKind K, UWorld* World, const TArray<float>& Vector, const TArray<bool>& Legal)
	{
		const int32 Level = StrengthLevel(World);
		if (Level <= 0 && FMath::FRand() < CVarImitationWeakRandom.GetValueOnGameThread())
		{
			TArray<int32> Options;
			for (int32 A = 0; A < Legal.Num(); ++A) if (Legal[A]) Options.Add(A);
			if (Options.Num() > 0)
			{
				const int32 A = Options[FMath::RandRange(0, Options.Num() - 1)];
				UE_LOG(LogDoborokuImitationBrain, Log, TEXT("%s: weak CPU -> random legal action %d"), KindInfo(K).DecisionType, A);
				return A;
			}
		}
		UDoborokuImitationModel* Model = UsableModel(K);
		if (!Model) { UE_LOG(LogDoborokuImitationBrain, Verbose, TEXT("No usable %s model -> old CPU logic"), KindInfo(K).DecisionType); return INDEX_NONE; }
		ADoborokuImitationBrain* Brain = ADoborokuImitationBrain::Get(World, K);
		if (!Brain || !Brain->SetupPolicy(Model, false)) { UE_LOG(LogDoborokuImitationBrain, Warning, TEXT("Imitation %s policy setup failed -> old CPU logic"), KindInfo(K).DecisionType); return INDEX_NONE; }
		const float Noise = Level >= 2 ? 0.f : CVarImitationCPUNoise.GetValueOnGameThread();
		const int32 A = Brain->Infer(Vector, Legal, Noise);
		if (!Legal.IsValidIndex(A) || !Legal[A])
		{
			UE_LOG(LogDoborokuImitationBrain, Warning, TEXT("Imitation %s policy returned %d (not legal) -> old CPU logic"), KindInfo(K).DecisionType, A);
			return INDEX_NONE;
		}
		return A;
	}
}

namespace
{
	/** The demonstrations never contain "do nothing" while anything else could be chosen (0 of 35 decisions, 2026-12-23),
	 *  but with so few samples the model still answers it once a few facilities stand, so a CPU stopped building with
	 *  coins left. Take it out of the candidates unless it is the only legal action (user decision 2026-12-23). */
	void DropDoNothing(TArray<bool>& Legal, int32 DoNothing)
	{
		if (!Legal.IsValidIndex(DoNothing)) return;
		for (int32 A = 0; A < Legal.Num(); ++A)
			if (A != DoNothing && Legal[A]) { Legal[DoNothing] = false; return; }
	}
}

int32 UDoborokuImitationLibrary::ChooseConstructionAction(UObject* GameState, UObject* Player)
{
	if (CVarImitationCPU.GetValueOnGameThread() == 0 || !GameState || !Player) return INDEX_NONE;
	if (!UsableModel(EDoborokuDecisionKind::Construction)) return INDEX_NONE;
	FConstructionSample S;
	if (!GatherConstructionSample(GameState, Player, S)) return INDEX_NONE;
	TArray<float> V;
	ConstructionFeaturesToVector(S.Features, V);
	TArray<bool> Legal(S.Legal, ConstructionActionNum);
	DropDoNothing(Legal, ActionDoNothing);
	return ChooseWith(EDoborokuDecisionKind::Construction, GameState->GetWorld(), V, Legal);
}

int32 UDoborokuImitationLibrary::ChoosePreventionAction(UObject* GameState, UObject* Player)
{
	if (CVarImitationCPU.GetValueOnGameThread() == 0 || !GameState || !Player) return INDEX_NONE;
	if (!UsableModel(EDoborokuDecisionKind::Prevention)) return INDEX_NONE;
	// the option-info functions read PreventionChoicePlayer: point it at this CPU while gathering, then restore it
	FObjectPropertyBase* ChooserProp = FindFProperty<FObjectPropertyBase>(GameState->GetClass(), TEXT("PreventionChoicePlayer"));
	UObject* OldChooser = ChooserProp ? ChooserProp->GetObjectPropertyValue_InContainer(GameState) : nullptr;
	if (ChooserProp) ChooserProp->SetObjectPropertyValue_InContainer(GameState, Player);
	FPreventionSample S;
	const bool bOk = GatherPreventionSample(GameState, Player, S);
	if (ChooserProp) ChooserProp->SetObjectPropertyValue_InContainer(GameState, OldChooser);
	if (!bOk) return INDEX_NONE;
	// inspection never appeared while the human demonstrations were collected, so the model always answered
	// do_nothing here: a CPU that can inspect (all preventions built, no damage, a coin to pay) always inspects
	// (rules 7.2 / 9.2, user decision 2026-09-27)
	if (S.Legal[PreventionActionInspect]) return PreventionActionInspect;
	TArray<float> V;
	PreventionFeaturesToVector(S.Features, V);
	TArray<bool> Legal(S.Legal, PreventionActionNum);
	DropDoNothing(Legal, PreventionActionDoNothing);
	return ChooseWith(EDoborokuDecisionKind::Prevention, GameState->GetWorld(), V, Legal);
}

void UDoborokuImitationLibrary::LoadDecisionLogs(EDoborokuDecisionKind Kind, const TArray<FString>& Files, TArray<FDoborokuLoggedDecision>& Out, TArray<FString>& OutProblems, bool bAcceptTestDriver)
{
	const FKindInfo& KI = KindInfo(Kind);
	const TArray<FString>& Names = KI.Names();
	for (const FString& File : Files)
	{
		TArray<FString> Lines;
		if (!FFileHelper::LoadFileToStringArray(Lines, *File)) { OutProblems.Add(File + TEXT(": cannot read")); continue; }
		for (int32 L = 0; L < Lines.Num(); ++L)
		{
			TSharedPtr<FJsonObject> J;
			if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Lines[L]), J) || !J.IsValid()) { OutProblems.Add(FString::Printf(TEXT("%s:%d bad json"), *File, L + 1)); continue; }
			if (J->GetStringField(TEXT("type")) != TEXT("decision") || J->GetStringField(TEXT("decision_type")) != KI.DecisionType) continue;
			if ((int32)J->GetNumberField(TEXT("schema_version")) != LogSchemaVersion || (int32)J->GetNumberField(TEXT("obs_version")) != KI.ObsVersion)
			{ OutProblems.Add(FString::Printf(TEXT("%s:%d version mismatch"), *File, L + 1)); continue; }
			FDoborokuLoggedDecision D;
			D.MatchId = J->GetStringField(TEXT("match_id"));
			D.DecisionIndex = (int32)J->GetNumberField(TEXT("decision_index"));
			D.Chosen = KI.FromName(J->GetStringField(TEXT("chosen_action")));
			const TSharedPtr<FJsonObject>* Obs = nullptr;
			if (!J->TryGetObjectField(TEXT("observation"), Obs)) { OutProblems.Add(FString::Printf(TEXT("%s:%d no observation"), *File, L + 1)); continue; }
			bool bOk = true;
			TArray<float> Raw;
			for (const FString& N : Names)
			{
				double V = 0.0;
				if (!(*Obs)->TryGetNumberField(N, V)) { bOk = false; break; }
				Raw.Add((float)V);
			}
			D.Legal.Init(false, KI.ActionNum);
			const TArray<TSharedPtr<FJsonValue>>* Legal = nullptr;
			if (bOk && J->TryGetArrayField(TEXT("legal_actions"), Legal))
				for (const TSharedPtr<FJsonValue>& V : *Legal)
				{
					const int32 A = KI.FromName(V->AsString());
					if (A >= 0) D.Legal[A] = true;
				}
			const bool bApplied = J->GetBoolField(TEXT("applied"));
			FString Source = TEXT("human_input");
			J->TryGetStringField(TEXT("demo_source"), Source);
			if (Source != TEXT("human_input") && !bAcceptTestDriver) { OutProblems.Add(FString::Printf(TEXT("%s:%d not a human demo (%s)"), *File, L + 1, *Source)); continue; }
			if (!bOk) { OutProblems.Add(FString::Printf(TEXT("%s:%d missing features"), *File, L + 1)); continue; }
			if (D.Chosen < 0 || !D.Legal[D.Chosen] || !bApplied) { OutProblems.Add(FString::Printf(TEXT("%s:%d chosen action illegal or not applied"), *File, L + 1)); continue; }
			// a decision with a single legal action (not enough coins: only 何もしない) says nothing about how the
			// player chooses, but it still taught the policy to "do nothing" (2026-09-27: 5 of 9 do_nothing labels):
			// kept in the log, left out of training and evaluation
			int32 NumLegal = 0;
			for (const bool B : D.Legal) NumLegal += B ? 1 : 0;
			if (NumLegal <= 1) { OutProblems.Add(FString::Printf(TEXT("%s:%d forced (single legal action), skipped"), *File, L + 1)); continue; }
			KI.ToVector(Raw, D.Vector);
			Out.Add(MoveTemp(D));
		}
	}
	Out.StableSort([](const FDoborokuLoggedDecision& A, const FDoborokuLoggedDecision& B)
		{ return A.MatchId != B.MatchId ? A.MatchId < B.MatchId : A.DecisionIndex < B.DecisionIndex; });
}

FString UDoborokuImitationLibrary::StartConstructionTraining(UObject* Ctx, const TArray<FString>& TrainLogFiles, int32 Iterations, bool bUseGPU, bool bIncludeTestDriverDemos)
{
	return StartTraining(Ctx, EDoborokuDecisionKind::Construction, TrainLogFiles, Iterations, bUseGPU, bIncludeTestDriverDemos);
}

FString UDoborokuImitationLibrary::StartTraining(UObject* Ctx, EDoborokuDecisionKind Kind, const TArray<FString>& TrainLogFiles, int32 Iterations, bool bUseGPU, bool bIncludeTestDriverDemos)
{
	TSharedRef<FJsonObject> R = MakeShared<FJsonObject>();
	UWorld* W = WorldOf(Ctx);
	UDoborokuImitationModel* Model = LoadObject<UDoborokuImitationModel>(nullptr, KindInfo(Kind).ModelPath);
	TArray<FDoborokuLoggedDecision> Samples;
	TArray<FString> Problems;
	LoadDecisionLogs(Kind, TrainLogFiles, Samples, Problems, bIncludeTestDriverDemos);
	R->SetStringField(TEXT("kind"), KindInfo(Kind).DecisionType);
	R->SetBoolField(TEXT("includes_test_driver_demos"), bIncludeTestDriverDemos);
	TSet<FString> Matches;
	for (const FDoborokuLoggedDecision& S : Samples) Matches.Add(S.MatchId);
	R->SetNumberField(TEXT("samples"), Samples.Num());
	R->SetNumberField(TEXT("matches"), Matches.Num());
	TArray<TSharedPtr<FJsonValue>> P;
	for (const FString& S : Problems) P.Add(MakeShared<FJsonValueString>(S));
	R->SetArrayField(TEXT("skipped"), P);

	auto Fail = [&R](const TCHAR* Why) { R->SetBoolField(TEXT("started"), false); R->SetStringField(TEXT("error"), Why); return JsonToString(R); };
	if (!W) return Fail(TEXT("no world"));
	if (!Model) return Fail(TEXT("model asset missing (run Tools/Imitation/setup_assets.py)"));
	if (Samples.Num() == 0) return Fail(TEXT("no valid decisions in the given logs"));
	for (TActorIterator<ADoborokuImitationBrain> It(W); It; ++It) if (It->IsBusy()) return Fail(TEXT("a training run is still going (see T.status)"));

	ReleaseBrain(W);   // a fresh brain: the policy is re-created with new random weights
	ADoborokuImitationBrain* Brain = ADoborokuImitationBrain::Get(W, Kind);
	if (!Brain || !Brain->SetupPolicy(Model, true)) return Fail(TEXT("policy setup failed"));
	ULearningAgentsRecording* Rec = Brain->BuildRecording(Samples);
	if (!Rec || Rec->GetRecordNum() == 0) return Fail(TEXT("recording is empty"));
	R->SetNumberField(TEXT("records"), Rec->GetRecordNum());

	Model->bTrained = false;
	Model->bSmokeTestModel = bIncludeTestDriverDemos;
	Model->TrainMatchNum = Matches.Num();
	Model->TrainSampleNum = Samples.Num();
	Model->TrainMatchIds = Matches.Array();
	Model->TrainMatchIds.Sort();
	if (!Brain->StartTraining(Rec, Iterations, bUseGPU)) return Fail(*Brain->GetTrainingStatus());
	R->SetBoolField(TEXT("started"), true);
	return JsonToString(R);
}

FString UDoborokuImitationLibrary::GetTrainingStatus(UObject* Ctx)
{
	UWorld* W = WorldOf(Ctx);
	FString Last = TEXT("no brain");
	for (TActorIterator<ADoborokuImitationBrain> It(W); W && It; ++It)
	{
		if (It->IsBusy()) return It->GetTrainingStatus();
		if (It->GetTrainingStatus() != TEXT("idle")) Last = It->GetTrainingStatus();
	}
	return Last;
}

void UDoborokuImitationLibrary::ReleaseBrain(UObject* Ctx)
{
	UWorld* W = WorldOf(Ctx);
	if (!W) return;
	TArray<ADoborokuImitationBrain*> All;
	for (TActorIterator<ADoborokuImitationBrain> It(W); It; ++It) All.Add(*It);
	for (ADoborokuImitationBrain* B : All) if (!B->IsBusy()) B->Destroy();
}

FString UDoborokuImitationLibrary::EvaluateConstructionModel(UObject* Ctx, const TArray<FString>& EvalLogFiles, bool bIncludeTestDriverDemos)
{
	return EvaluateModel(Ctx, EDoborokuDecisionKind::Construction, EvalLogFiles, bIncludeTestDriverDemos);
}

FString UDoborokuImitationLibrary::EvaluateModel(UObject* Ctx, EDoborokuDecisionKind Kind, const TArray<FString>& EvalLogFiles, bool bIncludeTestDriverDemos)
{
	const FKindInfo& KI = KindInfo(Kind);
	TSharedRef<FJsonObject> R = MakeShared<FJsonObject>();
	R->SetStringField(TEXT("kind"), KI.DecisionType);
	UWorld* W = WorldOf(Ctx);
	UDoborokuImitationModel* Model = LoadObject<UDoborokuImitationModel>(nullptr, KI.ModelPath);
	if (!W || !Model || !Model->bTrained) { R->SetStringField(TEXT("error"), TEXT("no trained model")); return JsonToString(R); }

	TArray<FDoborokuLoggedDecision> Samples;
	TArray<FString> Problems;
	LoadDecisionLogs(Kind, EvalLogFiles, Samples, Problems, bIncludeTestDriverDemos);
	TSet<FString> TrainIds(Model->TrainMatchIds);
	int32 Leaked = 0;
	for (const FDoborokuLoggedDecision& S : Samples) if (TrainIds.Contains(S.MatchId)) ++Leaked;

	ReleaseBrain(W);
	ADoborokuImitationBrain* Brain = ADoborokuImitationBrain::Get(W, Kind);
	if (!Brain || !Brain->SetupPolicy(Model, false)) { R->SetStringField(TEXT("error"), TEXT("policy setup failed")); return JsonToString(R); }

	int32 Hit = 0, Illegal = 0, Failed = 0;
	double RandomExpected = 0.0;
	TArray<int32> PerChosen, PerHit, PerPred;
	PerChosen.Init(0, KI.ActionNum);
	PerHit.Init(0, KI.ActionNum);
	PerPred.Init(0, KI.ActionNum);
	for (const FDoborokuLoggedDecision& S : Samples)
	{
		const int32 A = Brain->Infer(S.Vector, S.Legal, 0.f);
		RandomExpected += 1.0 / FMath::Max(1, S.LegalCount());
		++PerChosen[S.Chosen];
		if (A < 0 || A >= KI.ActionNum) { ++Failed; continue; }
		if (!S.Legal[A]) ++Illegal;
		++PerPred[A];
		if (A == S.Chosen) { ++Hit; ++PerHit[A]; }
	}
	const int32 N = Samples.Num();
	R->SetNumberField(TEXT("samples"), N);
	R->SetNumberField(TEXT("accuracy_top1"), N ? (double)Hit / N : 0.0);
	R->SetNumberField(TEXT("random_legal_baseline"), N ? RandomExpected / N : 0.0);
	R->SetNumberField(TEXT("illegal_predictions"), Illegal);
	R->SetNumberField(TEXT("inference_failures"), Failed);
	R->SetNumberField(TEXT("samples_from_training_matches"), Leaked);
	TSharedRef<FJsonObject> Per = MakeShared<FJsonObject>();
	for (int32 A = 0; A < KI.ActionNum; ++A)
	{
		if (!PerChosen[A] && !PerPred[A]) continue;
		TSharedRef<FJsonObject> E = MakeShared<FJsonObject>();
		E->SetNumberField(TEXT("human"), PerChosen[A]);
		E->SetNumberField(TEXT("predicted"), PerPred[A]);
		E->SetNumberField(TEXT("correct"), PerHit[A]);
		Per->SetObjectField(KI.ActionName(A), E);
	}
	R->SetObjectField(TEXT("per_action"), Per);
	TArray<TSharedPtr<FJsonValue>> P;
	for (const FString& S : Problems) P.Add(MakeShared<FJsonValueString>(S));
	R->SetArrayField(TEXT("skipped"), P);
	const FString Json = JsonToString(R);
	Model->LastEvaluation = Json;
	Model->MarkPackageDirty();
	return Json;
}
