// Imitation-learning CPU (2026-09-27): Learning Agents glue for the CPU decisions.
//
// Two decision kinds, each with its own model asset and networks (same code, different sizes):
//   construction  11 actions  /Game/Doboroku/AI/Imitation/DA_ConstructionModel
//   prevention    12 actions  /Game/Doboroku/AI/Imitation/DA_PreventionModel   (disaster-prevention cell, 2026-09-27)
//
//   UDoborokuImitationModel             data asset pointing at the three Learning Agents network assets + training metadata.
//                                       bTrained false = no model.
//   UDoborokuDecisionInteractor         observation = the fixed feature vector of DoborokuImitationTypes, action = one of N
//                                       exclusive choices; illegal choices are masked with an action modifier. One subclass
//                                       per kind (only the sizes differ).
//   UDoborokuConstructionDemoController turns a logged human choice into the action vector (used to build the recording).
//   ADoborokuImitationBrain             transient actor holding the manager / interactor / policy (+ recorder / trainer in
//                                       the editor). One per world and decision kind, created on demand.
//   UDoborokuImitationLibrary           entry points: CPU inference (game), recording + training + evaluation (editor,
//                                       driven from Tools/Imitation/*.py).
//
// Training never starts during normal play; the game only loads the saved networks and runs inference.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameFramework/Actor.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Containers/Ticker.h"
#include "LearningAgentsInteractor.h"
#include "LearningAgentsController.h"
#include "DoborokuImitationTypes.h"
#include "DoborokuImitationBrain.generated.h"

class ULearningAgentsManager;
class ULearningAgentsPolicy;
class ULearningAgentsNeuralNetwork;
class ULearningAgentsRecorder;
class ULearningAgentsRecording;
class ULearningAgentsImitationTrainer;

UENUM(BlueprintType)
enum class EDoborokuDecisionKind : uint8
{
	Construction,
	Prevention,
};

UCLASS(BlueprintType)
class DOBOROKU_DEV_API UDoborokuImitationModel : public UDataAsset
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Imitation") TObjectPtr<ULearningAgentsNeuralNetwork> EncoderNetwork;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Imitation") TObjectPtr<ULearningAgentsNeuralNetwork> PolicyNetwork;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Imitation") TObjectPtr<ULearningAgentsNeuralNetwork> DecoderNetwork;

	/** False until a training run finished; the game falls back to the random CPU while false. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Imitation") bool bTrained = false;
	/** Trained on autoplay (test-driver) choices = a pipeline smoke test, not human imitation. The game ignores such a
	 *  model unless doboroku.ImitationCPU is 2. */
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") bool bSmokeTestModel = false;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") int32 ObsVersion = 0;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") int32 ObsSize = 0;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") FString TrainedUtc;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") int32 TrainMatchNum = 0;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") int32 TrainSampleNum = 0;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") int32 TrainIterations = 0;
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") TArray<FString> TrainMatchIds;
	/** Last evaluation (held-out matches) as JSON, for reference. */
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Imitation") FString LastEvaluation;
};

/** Shared interactor: a continuous observation of ObsNum() values and ActionNum() exclusive choices. */
UCLASS(Abstract)
class DOBOROKU_DEV_API UDoborokuDecisionInteractor : public ULearningAgentsInteractor
{
	GENERATED_BODY()
public:
	virtual int32 ObsNum() const { return 0; }
	virtual int32 ActionNum() const { return 0; }

	/** Next decision to observe for an agent: network input vector, legal actions, and the demonstrated action
	 *  (recording) or -1 (inference). */
	void SetPending(int32 AgentId, const TArray<float>& Vector, const TArray<bool>& Legal, int32 Chosen = INDEX_NONE);
	int32 GetPendingChosen(int32 AgentId) const { const int32* C = PendingChosen.Find(AgentId); return C ? *C : INDEX_NONE; }
	int32 GetLastPerformed(int32 AgentId) const { const int32* C = LastPerformed.Find(AgentId); return C ? *C : INDEX_NONE; }
	void ClearLastPerformed(int32 AgentId) { LastPerformed.Remove(AgentId); }

protected:
	virtual void SpecifyAgentObservation_Implementation(FLearningAgentsObservationSchemaElement& OutObservationSchemaElement, ULearningAgentsObservationSchema* InObservationSchema) override;
	virtual void GatherAgentObservation_Implementation(FLearningAgentsObservationObjectElement& OutObservationObjectElement, ULearningAgentsObservationObject* InObservationObject, const int32 AgentId) override;
	virtual void SpecifyAgentAction_Implementation(FLearningAgentsActionSchemaElement& OutActionSchemaElement, ULearningAgentsActionSchema* InActionSchema) override;
	virtual void MakeAgentActionModifier_Implementation(FLearningAgentsActionModifierElement& OutActionModifierElement, ULearningAgentsActionModifier* InActionModifier,
		const ULearningAgentsObservationObject* InObservationObject, const FLearningAgentsObservationObjectElement& InObservationObjectElement, const int32 AgentId) override;
	virtual void PerformAgentAction_Implementation(const ULearningAgentsActionObject* InActionObject, const FLearningAgentsActionObjectElement& InActionObjectElement, const int32 AgentId) override;

private:
	TMap<int32, TArray<float>> PendingVector;
	TMap<int32, TArray<int32>> PendingMasked;
	TMap<int32, int32> PendingChosen;
	TMap<int32, int32> LastPerformed;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuConstructionInteractor : public UDoborokuDecisionInteractor
{
	GENERATED_BODY()
public:
	virtual int32 ObsNum() const override { return DoborokuImitation::ConstructionFeatureNames().Num(); }
	virtual int32 ActionNum() const override { return DoborokuImitation::ConstructionActionNum; }
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuPreventionInteractor : public UDoborokuDecisionInteractor
{
	GENERATED_BODY()
public:
	virtual int32 ObsNum() const override { return DoborokuImitation::PreventionFeatureNames().Num(); }
	virtual int32 ActionNum() const override { return DoborokuImitation::PreventionActionNum; }
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuConstructionDemoController : public ULearningAgentsController
{
	GENERATED_BODY()
protected:
	virtual void EvaluateAgentController_Implementation(FLearningAgentsActionObjectElement& OutActionObjectElement, ULearningAgentsActionObject* InActionObject,
		const ULearningAgentsObservationObject* InObservationObject, const FLearningAgentsObservationObjectElement& InObservationObjectElement, const int32 AgentId) override;
};

/** One logged human decision read back from the JSONL (any kind). */
struct FDoborokuLoggedDecision
{
	FString MatchId;
	int32 DecisionIndex = 0;
	TArray<float> Vector;   // network input (already scaled)
	TArray<bool> Legal;
	int32 Chosen = INDEX_NONE;
	int32 LegalCount() const { int32 N = 0; for (bool B : Legal) N += B ? 1 : 0; return N; }
};

UCLASS(Transient, NotPlaceable)
class DOBOROKU_DEV_API ADoborokuImitationBrain : public AActor
{
	GENERATED_BODY()
public:
	ADoborokuImitationBrain();
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Finds or spawns the brain of this world for one decision kind. */
	static ADoborokuImitationBrain* Get(UWorld* World, EDoborokuDecisionKind Kind);

	/** Interactor + policy on the model's networks. bReinitialize = fresh random networks (start of training). */
	bool SetupPolicy(UDoborokuImitationModel* InModel, bool bReinitialize);
	bool IsPolicyReady() const { return Policy != nullptr && AgentId != INDEX_NONE; }
	UDoborokuImitationModel* GetModel() const { return Model; }
	EDoborokuDecisionKind GetKind() const { return Kind; }

	/** Runs the policy on one decision. Noise 0 = most likely legal action, 1 = sample like the demonstrations.
	 *  Returns INDEX_NONE on failure. */
	int32 Infer(const TArray<float>& Vector, const TArray<bool>& Legal, float Noise);

	/** Editor: turns logged decisions into a Learning Agents recording (one record per match). */
	ULearningAgentsRecording* BuildRecording(const TArray<FDoborokuLoggedDecision>& Samples);

	/** Editor: starts the external Python trainer on the recording. Progress with GetTrainingStatus(). */
	bool StartTraining(ULearningAgentsRecording* Recording, int32 Iterations, bool bUseGPU);
	FString GetTrainingStatus() const { return Status; }
	bool IsBusy() const { return bTraining; }

private:
	bool TickTraining(float DeltaTime);
	void FinishTraining(bool bSuccess);

	UPROPERTY() TObjectPtr<ULearningAgentsManager> Manager;
	UPROPERTY() TObjectPtr<UDoborokuDecisionInteractor> Interactor;
	UPROPERTY() TObjectPtr<ULearningAgentsPolicy> Policy;
	UPROPERTY() TObjectPtr<UDoborokuConstructionDemoController> DemoController;
	UPROPERTY() TObjectPtr<ULearningAgentsRecorder> Recorder;
	UPROPERTY() TObjectPtr<ULearningAgentsImitationTrainer> Trainer;
	UPROPERTY() TObjectPtr<ULearningAgentsRecording> TrainingRecording;
	UPROPERTY() TObjectPtr<UDoborokuImitationModel> Model;

	EDoborokuDecisionKind Kind = EDoborokuDecisionKind::Construction;
	int32 AgentId = INDEX_NONE;
	bool bTraining = false;
	int32 PendingIterations = 0;
	int32 ReceivedSyncs = 0;
	double TrainStartTime = 0.0;
	FString Status = TEXT("idle");
	FTSTicker::FDelegateHandle TrainTicker;
};

UCLASS()
class DOBOROKU_DEV_API UDoborokuImitationLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Asset paths of the models. */
	static const TCHAR* ConstructionModelPath;
	static const TCHAR* PreventionModelPath;

	/** Game: the imitation policy's construction choice for a CPU (0..10), or -1 when the model is missing / untrained /
	 *  incompatible or inference failed (caller falls back to the random CPU). Never returns an illegal action. */
	static int32 ChooseConstructionAction(UObject* GameState, UObject* Player);

	/** Game: the policy's disaster-prevention choice (0..11, see DoborokuImitationTypes.h), -1 = use the old CPU logic.
	 *  Call while GameState.PreventionChoicePlayer can be anything: the legal actions are read with Player as the chooser. */
	static int32 ChoosePreventionAction(UObject* GameState, UObject* Player);

	/** Editor: reads the given JSONL logs (Saved/ImitationLearning/Logs/<id>.jsonl) and trains the model of this decision
	 *  kind on their valid decisions. Returns a JSON summary; progress with GetTrainingStatus. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static FString StartTraining(UObject* WorldContextObject, EDoborokuDecisionKind Kind, const TArray<FString>& TrainLogFiles, int32 Iterations = 3000, bool bUseGPU = false, bool bIncludeTestDriverDemos = false);

	/** Kept for the existing tools: StartTraining(Construction, ...). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static FString StartConstructionTraining(UObject* WorldContextObject, const TArray<FString>& TrainLogFiles, int32 Iterations = 3000, bool bUseGPU = false, bool bIncludeTestDriverDemos = false);

	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static FString GetTrainingStatus(UObject* WorldContextObject);

	/** Editor: accuracy of the trained policy on held-out logs (most likely action vs the human's), illegal-action
	 *  count (must be 0), per-action breakdown and the random-legal baseline. JSON string. */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static FString EvaluateModel(UObject* WorldContextObject, EDoborokuDecisionKind Kind, const TArray<FString>& EvalLogFiles, bool bIncludeTestDriverDemos = false);

	/** Kept for the existing tools: EvaluateModel(Construction, ...). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static FString EvaluateConstructionModel(UObject* WorldContextObject, const TArray<FString>& EvalLogFiles, bool bIncludeTestDriverDemos = false);

	/** Removes the brain actors of this world (frees the policies / trainer). */
	UFUNCTION(BlueprintCallable, Category = "Doboroku|Imitation", meta = (WorldContext = "WorldContextObject"))
	static void ReleaseBrain(UObject* WorldContextObject);

	/** Parses decisions of one kind out of JSONL logs; skips invalid lines and reports them in OutProblems.
	 *  bAcceptTestDriver: also take autoplay (DebugAutoChoose) choices - only for smoke-testing the pipeline, never for a real model. */
	static void LoadDecisionLogs(EDoborokuDecisionKind Kind, const TArray<FString>& Files, TArray<FDoborokuLoggedDecision>& Out, TArray<FString>& OutProblems, bool bAcceptTestDriver = false);
};
