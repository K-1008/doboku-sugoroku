#include "DoborokuGameLibrary.h"
#include "DoborokuPerfBench.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "DoborokuImitationBrain.h"
#include "DoborokuFirstPersonSettings.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuLoadingScreen.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/GameStateBase.h"
#include "UObject/UObjectIterator.h"
#include "DoborokuReflection.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/TextBlock.h"
#include "Components/RichTextBlock.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"

int32 UDoborokuGameLibrary::RemoveExtraLocalPlayers(const UObject* WorldContextObject)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
	if (!GI) return 0;
	int32 Removed = 0;
	const TArray<ULocalPlayer*> Players = GI->GetLocalPlayers();
	for (int32 I = Players.Num() - 1; I >= 1; --I)
	{
		if (Players[I] && GI->RemoveLocalPlayer(Players[I])) ++Removed;
	}
	return Removed;
}

void UDoborokuGameLibrary::PlayResultAnimation(USkeletalMeshComponent* Mesh, UAnimSequenceBase* Anim, TSubclassOf<UAnimInstance> AnimClass, float BlendIn)
{
	if (!Mesh || !Anim) return;
	if (AnimClass && (Mesh->GetAnimationMode() != EAnimationMode::AnimationBlueprint || Mesh->GetAnimClass() != AnimClass))
	{
		Mesh->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		Mesh->SetAnimInstanceClass(AnimClass);
		BlendIn = 0.f;   // nothing to fade from yet
	}
	UAnimInstance* AI = Mesh->GetAnimInstance();
	if (!AI) { Mesh->PlayAnimation(Anim, true); return; }
	const FString Name = Anim->GetName();
	const bool bLoop = Name.Contains(TEXT("Idle")) || Name.Contains(TEXT("Clap"));
	// build the montage ourselves so "hold the last pose" is set before it starts (the running instance copies it at
	// play time); a new montage in the same slot group fades the previous one out over this one's blend-in
	UAnimMontage* M = UAnimMontage::CreateSlotAnimationAsDynamicMontage(Anim, TEXT("DefaultSlot"), BlendIn, 0.25f, 1.f, bLoop ? 100000 : 1);
	if (!M) return;
	M->bEnableAutoBlendOut = bLoop;
	AI->Montage_Play(M, 1.f);
}

void UDoborokuGameLibrary::ReportDisasterWithoutDamage(const UObject* WorldContextObject)
{
	DoborokuShows::BumpNoDamageSerial();
}

int32 UDoborokuGameLibrary::GetPlayerCoinsSafe(const UObject* Player)
{
	if (!Player) return 0;
	const FIntProperty* P = FindFProperty<FIntProperty>(Player->GetClass(), TEXT("Coins"));
	return P ? P->GetPropertyValue_InContainer(Player) : 0;
}

int32 UDoborokuGameLibrary::GetBlockingDamageIndex(const UObject* GameState, bool bPrevention, int32 Index)
{
	// DamageStates: 0 river flood, 1 urban flooding, 2 sewage backflow, 3 landslide, 4 bridge damage, 5 building damage
	static const int32 MajorDamage[5] = { -1, 1, 4, -1, 0 };        // Road, Levee, Bridge, Sewage, Dam
	static const int32 PreventionDamage[4] = { 4, 5, 2, 3 };       // BridgeRetrofit, BuildingRetrofit, FloodGate, RetainingWall
	int32 D = -1;
	if (bPrevention) { if (Index >= 0 && Index < 4) D = PreventionDamage[Index]; }
	else if (Index >= 0 && Index < 5) D = MajorDamage[Index];
	if (D < 0 || !GameState) return -1;
	return DoborokuRefl::GetStructArrayBool(GameState, TEXT("DamageStates"), D, TEXT("IsActive")) ? D : -1;
}

bool UDoborokuGameLibrary::IsBlockedByDamage(const UObject* GameState, bool bPrevention, int32 Index)
{
	return GetBlockingDamageIndex(GameState, bPrevention, Index) >= 0;
}

FString UDoborokuGameLibrary::ExpandRuby(const FString& In, bool bMarkup)
{
	// "{地震|じしん}" -> "<ruby text="じしん">地震</>" (RichTextBlock) or "地震" (plain TextBlock)
	FString Out;
	Out.Reserve(In.Len() + 32);
	int32 i = 0;
	while (i < In.Len())
	{
		if (In[i] == TEXT('{'))
		{
			const int32 Bar = In.Find(TEXT("|"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i);
			const int32 End = In.Find(TEXT("}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i);
			if (Bar > i && End > Bar)
			{
				const FString Base = In.Mid(i + 1, Bar - i - 1);
				const FString Read = In.Mid(Bar + 1, End - Bar - 1);
				Out += bMarkup ? FString::Printf(TEXT("<ruby text=\"%s\">%s</>"), *Read, *Base) : Base;
				i = End + 1;
				continue;
			}
		}
		Out.AppendChar(In[i++]);
	}
	return Out;
}

FString UDoborokuGameLibrary::AddAutoRuby(const FString& In)
{
	// fixed hiragana phrases of the CPU action result, rewritten in kanji (grade 4+ kanji get a reading)
	static const TPair<const TCHAR*, const TCHAR*> Phrases[] = {
		{ TEXT("なにも できませんでした（こうじコインぶそく）"), TEXT("何もできませんでした（こうじコイン{不足|ぶそく}）") },
		{ TEXT("なにも しませんでした"), TEXT("何もしませんでした") },
		{ TEXT("ぼうさいしせつを てんけんしました"), TEXT("{防災施設|ぼうさいしせつ}を{点検|てんけん}しました") },
		{ TEXT("しゅうふくしました"), TEXT("{修復|しゅうふく}しました") },
		// paving and reinforcement are works, not buildings: "〜を行いました" (buildings keep "建てました")
		{ TEXT("道路舗装 を たてました"), TEXT("道路舗装を行いました") },
		{ TEXT("耐震補強 を たてました"), TEXT("耐震補強を行いました") },
		{ TEXT("たてました"), TEXT("{建|た}てました") },
		{ TEXT(" が "), TEXT("が") },
		{ TEXT(" を "), TEXT("を") },
	};
	// facility / damage names used in the game (longest first)
	static const TPair<const TCHAR*, const TCHAR*> Words[] = {
		{ TEXT("下水処理場"), TEXT("げすいしょりじょう") }, { TEXT("道路舗装"), TEXT("どうろほそう") },
		{ TEXT("耐震補強"), TEXT("たいしんほきょう") }, { TEXT("市街地"), TEXT("しがいち") },
		{ TEXT("土砂崩れ"), TEXT("どしゃくずれ") }, { TEXT("防災"), TEXT("ぼうさい") },
		{ TEXT("建物"), TEXT("たてもの") }, { TEXT("擁壁"), TEXT("ようへき") }, { TEXT("堤防"), TEXT("ていぼう") },
		{ TEXT("損傷"), TEXT("そんしょう") }, { TEXT("増水"), TEXT("ぞうすい") }, { TEXT("氾濫"), TEXT("はんらん") },
		{ TEXT("浸水"), TEXT("しんすい") }, { TEXT("逆流"), TEXT("ぎゃくりゅう") }, { TEXT("修復"), TEXT("しゅうふく") },
		{ TEXT("被害"), TEXT("ひがい") }, { TEXT("点検"), TEXT("てんけん") }, { TEXT("完成"), TEXT("かんせい") },
	};
	FString S = In;
	for (const auto& P : Phrases) S.ReplaceInline(P.Key, P.Value, ESearchCase::CaseSensitive);
	for (const auto& W : Words)
	{
		// replace only outside existing {..|..} groups
		FString Out;
		int32 i = 0;
		const FString Key(W.Key);
		while (i < S.Len())
		{
			if (S[i] == TEXT('{'))
			{
				const int32 End = S.Find(TEXT("}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i);
				if (End > i) { Out += S.Mid(i, End - i + 1); i = End + 1; continue; }
			}
			if (S.Mid(i, Key.Len()) == Key) { Out += FString::Printf(TEXT("{%s|%s}"), W.Key, W.Value); i += Key.Len(); continue; }
			Out.AppendChar(S[i++]);
		}
		S = Out;
	}
	return S;
}

bool UDoborokuGameLibrary::SetWidgetText(UWidget* Widget, const FText& Text)
{
	const FString S = Text.ToString();
	if (UTextBlock* T = Cast<UTextBlock>(Widget)) { T->SetText(FText::FromString(ExpandRuby(S, false))); return true; }
	if (URichTextBlock* R = Cast<URichTextBlock>(Widget)) { R->SetText(FText::FromString(ExpandRuby(S, true))); return true; }
	return false;
}

FVector UDoborokuGameLibrary::GetPieceFacingTarget(const UObject* WorldContextObject)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(WorldContextObject, 0);
	if (!PC || !PC->PlayerCameraManager) return FVector::ZeroVector;
	const FVector ViewLoc = PC->PlayerCameraManager->GetCameraLocation();
	static TWeakObjectPtr<UClass> PieceClass;
	if (!PieceClass.IsValid()) PieceClass = LoadObject<UClass>(nullptr, TEXT("/Game/Doboroku/Blueprints/Board/BP_PlayerPiece.BP_PlayerPiece_C"));
	const AActor* ViewTarget = PC->GetViewTarget();
	if (!ViewTarget || !PieceClass.IsValid() || !ViewTarget->IsA(PieceClass.Get())) return ViewLoc;
	// 1P walk POV: face the board camera (the possessed pawn's camera), not the POV inside the walking piece
	if (const APawn* Pawn = PC->GetPawn())
		if (const UCameraComponent* Cam = Pawn->FindComponentByClass<UCameraComponent>()) return Cam->GetComponentLocation();
	return ViewLoc;
}

bool UDoborokuGameLibrary::IsFirstPersonEnabled(const UObject* WorldContextObject, int32 PlayerNumber)
{
	const UDoborokuFirstPersonSettings* S = UDoborokuFirstPersonSettings::Get(WorldContextObject);
	return S && S->IsEnabled(PlayerNumber);
}

void UDoborokuGameLibrary::SetFirstPersonEnabled(const UObject* WorldContextObject, int32 PlayerNumber, bool bEnabled)
{
	if (UDoborokuFirstPersonSettings* S = UDoborokuFirstPersonSettings::Get(WorldContextObject)) S->SetEnabled(PlayerNumber, bEnabled);
}

FName UDoborokuGameLibrary::PickMinigameLevel()
{
	static const FName Levels[] = {
		FName(TEXT("/Game/Prototype/RaceSwap/Lvl_RaceSwap")),	// new version since 2026-12-23; the old level is still /Game/Maps/Lvl_RaceTest
		FName(TEXT("/Game/MiniGames/PipeCleaner/Next/Lvl_PipeCleaner_Next")),	// new version since 2026-12-23; the old level is still /Game/MiniGames/PipeCleaner/Maps/Lvl_PipeCleaner
		FName(TEXT("/Game/MiniGames/BridgeInspection/Next/Lvl_BridgeInspection_Next")),	// new version since 2026-12-23; the old level is still /Game/MiniGames/BridgeInspection/Maps/Lvl_BridgeInspection
		FName(TEXT("/Game/Prototype/TunnelDig/Lvl_TunnelDig")) };	// the fourth game, since 2026-12-24
	constexpr int32 Num = UE_ARRAY_COUNT(Levels);

	// A new order for every game (user 2026-12-24): all four are played before one comes again. The first one is never the
	// first one of the game before, and after a full round the next round never starts with the one just played.
	// The count lives on the GameInstance (BP_DoborokuGameInstance.MinigamePickCount);
	// BP_DoborokuGameMode sets it back to 0 on a new game (right after GameState InitializeGame).
	static TArray<int32> Bag;	// still to come; the next one is at the end
	static int32 LastPlayed = INDEX_NONE, LastFirst = INDEX_NONE;
	static FRandomStream Rnd(static_cast<int32>(FDateTime::Now().GetTicks() / 10000));	// from the clock: another order after every start
	UGameInstance* GI = nullptr;
	if (GEngine)
	{
		for (const FWorldContext& C : GEngine->GetWorldContexts())
		{
			if ((C.WorldType == EWorldType::PIE || C.WorldType == EWorldType::Game) && C.OwningGameInstance)
			{
				GI = C.OwningGameInstance;
				break;
			}
		}
	}
	FIntProperty* CountProp = GI ? FindFProperty<FIntProperty>(GI->GetClass(), TEXT("MinigamePickCount")) : nullptr;
	const int32 Count = CountProp ? FMath::Max(CountProp->GetPropertyValue_InContainer(GI), 0) : 0;
	if (!CountProp) UE_LOG(LogTemp, Warning, TEXT("PickMinigameLevel: no GameInstance with MinigamePickCount, using the first minigame"));
	if (Count == 0) Bag.Reset();
	if (Bag.Num() == 0)
	{
		for (int32 I = 0; I < Num; ++I) Bag.Add(I);
		for (int32 I = Num - 1; I > 0; --I) Bag.Swap(I, Rnd.RandRange(0, I));
		const int32 Not = Count == 0 ? LastFirst : LastPlayed;
		if (Bag.Last() == Not) Bag.Swap(Num - 1, Rnd.RandRange(0, Num - 2));
		int32 First = 0;   // test switch: -DoborokuFirstMinigame=0..3 (race, sewer, bridge, tunnel) is played first
		if (Count == 0 && FParse::Value(FCommandLine::Get(), TEXT("DoborokuFirstMinigame="), First)) Bag.Swap(Num - 1, Bag.Find(FMath::Clamp(First, 0, Num - 1)));
		if (Count == 0) LastFirst = Bag.Last();
		UE_LOG(LogTemp, Log, TEXT("PickMinigameLevel: new order %d %d %d %d"), Bag[3], Bag[2], Bag[1], Bag[0]);
	}
	LastPlayed = Bag.Pop();
	const FName Pick = Levels[LastPlayed];
	if (CountProp) CountProp->SetPropertyValue_InContainer(GI, Count + 1);
	UE_LOG(LogTemp, Log, TEXT("PickMinigameLevel #%d -> %s"), Count + 1, *Pick.ToString());
	return Pick;
}

int32 UDoborokuGameLibrary::NextBridgeArt(int32 Count, bool bNewGame)
{
	static TArray<int32> Bag;
	static int32 LastShown = INDEX_NONE;
	static int32 LastFirst = INDEX_NONE;	// what the previous game started with
	if (Count <= 1) return 0;
	if (bNewGame) Bag.Reset();
	Bag.RemoveAll([Count](int32 A) { return A >= Count; });
	if (Bag.Num() == 0)
	{
		for (int32 i = 0; i < Count; ++i) Bag.Add(i);
		for (int32 i = Count - 1; i > 0; --i) Bag.Swap(i, FMath::RandRange(0, i));
		// taken from the end: the picture that must not come first swaps with one of the others
		const int32 Avoid = bNewGame ? LastFirst : LastShown;
		if (Bag.Last() == Avoid) Bag.Swap(Count - 1, FMath::RandRange(0, Count - 2));
	}
	LastShown = Bag.Pop();
	if (bNewGame) LastFirst = LastShown;
	UE_LOG(LogTemp, Log, TEXT("NextBridgeArt -> %d%s"), LastShown, bNewGame ? TEXT(" (new game)") : TEXT(""));
	return LastShown;
}

namespace
{
	/** GameState function taking (Player, Index, RowName) or (Player, Kind, RowName); returns its bool output. */
	bool DGLCallPIN(UObject* O, FName Func, UObject* Player, int32 Index, FName RowName)
	{
		UFunction* F = O ? O->FindFunction(Func) : nullptr;
		if (!F) return false;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm)) continue;
			if (FObjectPropertyBase* OP = CastField<FObjectPropertyBase>(*It)) OP->SetObjectPropertyValue_InContainer(Buf, Player);
			else if (FIntProperty* IP = CastField<FIntProperty>(*It)) IP->SetPropertyValue_InContainer(Buf, Index);
			else if (FNameProperty* NP = CastField<FNameProperty>(*It)) NP->SetPropertyValue_InContainer(Buf, RowName);
		}
		O->ProcessEvent(F, Buf);
		bool bOut = false;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm))
				if (FBoolProperty* B = CastField<FBoolProperty>(*It)) { bOut = B->GetPropertyValue_InContainer(Buf); break; }
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return bOut;
	}
	FName DGLRowName(UObject* GS, int32 Index)
	{
		UFunction* F = GS ? GS->FindFunction(TEXT("GetConstructionRowName")) : nullptr;
		if (!F) return NAME_None;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		FName Out = NAME_None;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (!It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm))
				if (FIntProperty* IP = CastField<FIntProperty>(*It)) IP->SetPropertyValue_InContainer(Buf, Index);
		GS->ProcessEvent(F, Buf);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm))
				if (FNameProperty* NP = CastField<FNameProperty>(*It)) Out = NP->GetPropertyValue_InContainer(Buf);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return Out;
	}
	bool DGLStructBool(UObject* O, FName Arr, int32 I, const TCHAR* Field)
	{
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), Arr) : nullptr;
		const FStructProperty* SP = AP ? CastField<FStructProperty>(AP->Inner) : nullptr;
		if (!SP) return false;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		if (!H.IsValidIndex(I)) return false;
		for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
			if (It->GetName() == Field || It->GetName().StartsWith(FString(Field) + TEXT("_")))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) return B->GetPropertyValue_InContainer(H.GetRawPtr(I));
		return false;
	}
}

bool UDoborokuGameLibrary::CPUPreventionTurn(UObject* GameState, UObject* Player)
{
	using namespace DoborokuImitation;
	if (!GameState || !Player) return false;
	int32 A = INDEX_NONE;
	if (DoborokuRefl::GetInt(GameState, TEXT("CPUStrengthLevel"), 1) >= 2)
	{
		// つよい (user 2026-12-23): the facility that pays best comes first. The retaining wall is worth the most points and
		// stops landslides in heavy rain AND in earthquakes, the others each stop one kind of damage.
		static const int32 Order[] = { 3 /*RetainingWall*/, 2 /*FloodGate*/, 1 /*BuildingSeismic*/, 0 /*BridgeSeismic*/ };
		FPreventionSample S;
		FObjectPropertyBase* ChooserProp = FindFProperty<FObjectPropertyBase>(GameState->GetClass(), TEXT("PreventionChoicePlayer"));
		UObject* OldChooser = ChooserProp ? ChooserProp->GetObjectPropertyValue_InContainer(GameState) : nullptr;
		if (ChooserProp) ChooserProp->SetObjectPropertyValue_InContainer(GameState, Player);
		const bool bOk = GatherPreventionSample(GameState, Player, S);
		if (ChooserProp) ChooserProp->SetObjectPropertyValue_InContainer(GameState, OldChooser);
		if (bOk) for (int32 I : Order) if (S.Legal[I]) { A = I; break; }
		if (A >= 0) UE_LOG(LogTemp, Log, TEXT("CPUPreventionTurn: strong CPU takes %s"), *PreventionActionName(A));
	}
	if (A < 0) A = UDoborokuImitationLibrary::ChoosePreventionAction(GameState, Player);
	if (A < 0) return false;
	if (!ExecutePreventionAction(GameState, Player, A))
	{
		UE_LOG(LogTemp, Warning, TEXT("CPUPreventionTurn: rules refused the imitation choice %s -> old CPU logic"), *PreventionActionName(A));
		return false;
	}
	if (A == PreventionActionDoNothing)
	{
		DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, 6, NAME_None);
		if (FStrProperty* T = FindFProperty<FStrProperty>(GameState->GetClass(), TEXT("CPUActionResultText")))
		{
			FString& Txt = *T->ContainerPtrToValuePtr<FString>(GameState);
			Txt = Txt.Replace(TEXT("なにも できませんでした（こうじコインぶそく）"), TEXT("なにも しませんでした"));
		}
	}
	else if (A == PreventionActionInspect) DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, 5, NAME_None);
	else DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, A < PreventionNum ? 3 : 4, PreventionDataRow(A));
	UE_LOG(LogTemp, Log, TEXT("CPUPreventionTurn: imitation -> %s"), *PreventionActionName(A));
	return true;
}

void UDoborokuGameLibrary::CPUConstructionTurn(UObject* GameState, UObject* Player)
{
	if (!GameState || !Player) return;
	// imitation-learning CPU (2026-09-27, user decision: always on when a trained model exists). The policy only ever
	// returns a legal action; it still goes through the rules, and anything unexpected falls back to the random CPU.
	int32 Learned = INDEX_NONE;
	if (DoborokuRefl::GetInt(GameState, TEXT("CPUStrengthLevel"), 1) >= 2)
	{
		// つよい (user 2026-12-23): of what it can pay for, the facility that brings the most. Dam (4 points, stops river
		// floods), bridge and sewage plant (3), levee (2, stops urban flooding), road paving (2); then the grade-ups.
		static const int32 Order[] = { 4, 2, 3, 1, 0 };
		DoborokuImitation::FConstructionSample S;
		if (DoborokuImitation::GatherConstructionSample(GameState, Player, S))
			for (int32 Up = 0; Up < 2; ++Up)
				for (int32 I : Order)
				{
					// the rules still refuse a facility whose river / slope is damaged: then the next best one, not a random one
					if (!S.Legal[I + Up * DoborokuImitation::FacilityNum]) continue;
					const FName Row = DGLRowName(GameState, I);
					if (!DGLCallPIN(GameState, Up ? TEXT("UpgradeMajorConstruction") : TEXT("BuildMajorConstruction"), Player, I, Row)) continue;
					DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, Up ? 2 : 1, Row);
					UE_LOG(LogTemp, Log, TEXT("CPUConstructionTurn: strong CPU -> %s %s"), Up ? TEXT("grade-up") : TEXT("build"), *Row.ToString());
					return;
				}
	}
	if (Learned < 0) Learned = UDoborokuImitationLibrary::ChooseConstructionAction(GameState, Player);
	if (Learned == DoborokuImitation::ActionDoNothing)
	{
		DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, 6, NAME_None);
		// kind 6 reads "could not do anything (not enough coins)"; this CPU chose to skip like a human can
		if (FStrProperty* T = FindFProperty<FStrProperty>(GameState->GetClass(), TEXT("CPUActionResultText")))
		{
			FString& Txt = *T->ContainerPtrToValuePtr<FString>(GameState);
			Txt = Txt.Replace(TEXT("なにも できませんでした（こうじコインぶそく）"), TEXT("なにも しませんでした"));
		}
		UE_LOG(LogTemp, Log, TEXT("CPUConstructionTurn: imitation -> do nothing"));
		return;
	}
	if (Learned >= 0)
	{
		const bool bUp = Learned >= DoborokuImitation::FacilityNum;
		const int32 Idx = bUp ? Learned - DoborokuImitation::FacilityNum : Learned;
		const FName Row = DGLRowName(GameState, Idx);
		if (DGLCallPIN(GameState, bUp ? TEXT("UpgradeMajorConstruction") : TEXT("BuildMajorConstruction"), Player, Idx, Row))
		{
			DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, bUp ? 2 : 1, Row);
			UE_LOG(LogTemp, Log, TEXT("CPUConstructionTurn: imitation -> %s %s"), bUp ? TEXT("grade-up") : TEXT("build"), *Row.ToString());
			return;
		}
		UE_LOG(LogTemp, Warning, TEXT("CPUConstructionTurn: rules refused the imitation choice %d -> random CPU"), Learned);
	}
	TArray<FIntPoint> Cands;   // (index, 0 build / 1 grade-up)
	for (int32 I = 0; I < 5; ++I)
	{
		const bool bBuilt = DGLStructBool(GameState, TEXT("MajorConstructionStates"), I, TEXT("IsBuilt"));
		const bool bUp = DGLStructBool(GameState, TEXT("MajorConstructionStates"), I, TEXT("IsUpgraded"));
		if (!bBuilt) Cands.Add(FIntPoint(I, 0));
		else if (!bUp) Cands.Add(FIntPoint(I, 1));
	}
	// random order; the rules refuse what the player cannot pay for, so the first accepted one is a uniform pick
	// among the affordable candidates
	for (int32 I = Cands.Num() - 1; I > 0; --I) Cands.Swap(I, FMath::RandRange(0, I));
	for (const FIntPoint& C : Cands)
	{
		const FName Row = DGLRowName(GameState, C.X);
		const bool bOk = DGLCallPIN(GameState, C.Y ? TEXT("UpgradeMajorConstruction") : TEXT("BuildMajorConstruction"), Player, C.X, Row);
		if (bOk)
		{
			DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, C.Y ? 2 : 1, Row);
			UE_LOG(LogTemp, Log, TEXT("CPUConstructionTurn: %s %s"), C.Y ? TEXT("grade-up") : TEXT("build"), *Row.ToString());
			return;
		}
	}
	DGLCallPIN(GameState, TEXT("SetCPUActionResult"), Player, 6, NAME_None);
	UE_LOG(LogTemp, Log, TEXT("CPUConstructionTurn: nothing affordable"));
}

// round whose cut-in is still waiting (0 = none); static because the board level is reloaded after a minigame
static int32 GCutinWaitsForRound = 0;

// 0 = no cut-in widget, 1 = waiting for its turn, 2 = playing
static int32 DGLTurnCutinState(const UWorld* W)
{
	int32 State = 0;
	for (TObjectIterator<UUserWidget> It; It; ++It)
	{
		if (It->GetWorld() != W || !It->IsInViewport() || It->GetClass()->GetName() != TEXT("WBP_TurnStart_C")) continue;
		if (DoborokuRefl::GetBool(*It, TEXT("bStarted"))) return 2;
		State = 1;
	}
	return State;
}

int32 UDoborokuGameLibrary::GetShownRound(const UObject* WorldContextObject)
{
	const UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	const int32 Round = W && W->GetGameState() ? DoborokuRefl::GetInt(W->GetGameState(), TEXT("CurrentRound")) : 0;
	if (Round <= 1) return Round;
	const int32 Cutin = DGLTurnCutinState(W);
	return Cutin == 1 || (Cutin == 0 && GCutinWaitsForRound == Round) ? Round - 1 : Round;
}

void UDoborokuGameLibrary::WatchTurnCutin(UWorld* World)
{
	UObject* GS = World ? World->GetGameState() : nullptr;
	const int32 Round = GS ? DoborokuRefl::GetInt(GS, TEXT("CurrentRound")) : 0;
	if (Round <= 0) return;   // title, or the saved game is not restored yet
	const int32 Cutin = DGLTurnCutinState(World);
	if (Cutin == 1) GCutinWaitsForRound = Round;
	else if (Cutin == 2 || Round != GCutinWaitsForRound) GCutinWaitsForRound = 0;
	else
	{
		// the last player of the round landed on a minigame: the waiting cut-in died with the level, and the new
		// round (also the last one of the 7 turn game) began without a word
		const UDoborokuLoadingScreen* L = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UDoborokuLoadingScreen>() : nullptr;
		if (L && L->IsCovering()) return;
		UE_LOG(LogTemp, Log, TEXT("TurnCutin: round %d asked for again after the minigame"), Round);
		if (UFunction* F = GS->FindFunction(TEXT("RequestTurnCutin"))) GS->ProcessEvent(F, nullptr);
	}
}

int32 UDoborokuGameLibrary::GetBoardHumanPlayerCount(const UObject* WorldContextObject, int32 Fallback)
{
	if (UDoborokuPerfBench::ForcedHumans > 0) return UDoborokuPerfBench::ForcedHumans;   // -DoborokuPerf measurement only
	const UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
	const FArrayProperty* AP = GI ? FindFProperty<FArrayProperty>(GI->GetClass(), TEXT("SavedPlayers")) : nullptr;
	const FStructProperty* SP = AP ? CastField<FStructProperty>(AP->Inner) : nullptr;
	if (!SP) return Fallback;
	const FBoolProperty* CPU = nullptr;
	for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
		if (It->GetName().StartsWith(TEXT("IsCPUPlayer"))) { CPU = CastField<FBoolProperty>(*It); break; }
	if (!CPU) return Fallback;
	FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(GI));
	if (H.Num() == 0) return Fallback;
	int32 Humans = 0;
	for (int32 I = 0; I < H.Num(); ++I) if (!CPU->GetPropertyValue_InContainer(H.GetRawPtr(I))) ++Humans;
	UE_LOG(LogTemp, Log, TEXT("GetBoardHumanPlayerCount: %d humans of %d players"), Humans, H.Num());
	return FMath::Clamp(Humans, 1, 4);
}

bool UDoborokuGameLibrary::OrderRaceDraftByLastRound(UObject* RaceGameState)
{
	if (!RaceGameState) return false;
	const int32 Round = DoborokuRefl::GetInt(RaceGameState, TEXT("Round"));
	auto IntArray = [RaceGameState](const TCHAR* Name) -> TPair<const FArrayProperty*, void*>
	{
		const FArrayProperty* AP = FindFProperty<FArrayProperty>(RaceGameState->GetClass(), Name);
		if (!AP || !CastField<FIntProperty>(AP->Inner)) return { nullptr, nullptr };
		return { AP, AP->ContainerPtrToValuePtr<void>(RaceGameState) };
	};
	const auto Finish = IntArray(TEXT("FinishOrder"));
	const auto Pick = IntArray(TEXT("PickOrder"));
	if (!Finish.Key || !Pick.Key) return false;
	FScriptArrayHelper FH(Finish.Key, Finish.Value);
	FScriptArrayHelper PH(Pick.Key, Pick.Value);
	const int32 Players = PH.Num();
	if (Round <= 0 || FH.Num() == 0 || Players == 0)
	{
		UE_LOG(LogTemp, Log, TEXT("Race draft round %d: random order"), Round + 1);
		return false;
	}
	TArray<int32> Finished;
	for (int32 I = 0; I < FH.Num(); ++I)
	{
		const int32 P = *reinterpret_cast<const int32*>(FH.GetRawPtr(I));
		if (P >= 0 && P < Players && !Finished.Contains(P)) Finished.Add(P);
	}
	TArray<int32> Order;
	for (int32 P = 0; P < Players; ++P) if (!Finished.Contains(P)) Order.Add(P);   // not ranked at all = last
	for (int32 I = Finished.Num() - 1; I >= 0; --I) Order.Add(Finished[I]);
	FString Log;
	for (int32 I = 0; I < Players; ++I)
	{
		*reinterpret_cast<int32*>(PH.GetRawPtr(I)) = Order[I];
		Log += FString::Printf(TEXT(" %dP"), Order[I] + 1);
	}
	UE_LOG(LogTemp, Log, TEXT("Race draft round %d: from the bottom of round %d:%s"), Round + 1, Round, *Log);
	return true;
}

int32 UDoborokuGameLibrary::GetSharedFinalRank(UObject* GameState, UObject* Player)
{
	auto Key = [GameState](UObject* P)
	{
		int32 K = 0;
		UObject* const Args[] = { P };
		DoborokuRefl::Call(GameState, TEXT("GetPlayerFinalSortKey"), {}, Args, nullptr, &K);
		return K;
	};
	if (!GameState || !Player) return 1;
	const int32 Mine = Key(Player);
	int32 Rank = 1;
	for (UObject* P : DoborokuRefl::GetObjArray(GameState, TEXT("TurnOrderPlayers"))) if (P && P != Player && Key(P) > Mine) ++Rank;
	return Rank;
}

void UDoborokuGameLibrary::MatchResultPodium(AActor* Character, int32 Rank)
{
	UWorld* World = Character ? Character->GetWorld() : nullptr;
	const int32 Place = DoborokuRefl::GetInt(Character, TEXT("SlotIndex"));
	if (!World || Rank < 1 || Rank >= Place) return;   // the first of a tie always stands on its own podium
	AActor* Model = nullptr;
	for (TActorIterator<AActor> It(World, Character->GetClass()); It; ++It) if (DoborokuRefl::GetInt(*It, TEXT("SlotIndex")) == Rank) Model = *It;
	auto PodiumOf = [World](const AActor* C)
	{
		AStaticMeshActor* Best = nullptr;
		double BestD = 100.0;
		for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
		{
			const UStaticMesh* M = It->GetStaticMeshComponent()->GetStaticMesh();
			const double D = FVector::Dist2D(It->GetActorLocation(), C->GetActorLocation());
			if (M && M->GetFName() == TEXT("Cylinder") && D < BestD) { BestD = D; Best = *It; }
		}
		return Best;
	};
	AStaticMeshActor* From = Model ? PodiumOf(Model) : nullptr;
	AStaticMeshActor* To = Model ? PodiumOf(Character) : nullptr;
	if (!From || !To) { UE_LOG(LogTemp, Warning, TEXT("MatchResultPodium: no podium for place %d / rank %d"), Place, Rank); return; }
	UStaticMeshComponent* C = To->GetStaticMeshComponent();
	C->SetMobility(EComponentMobility::Movable);
	FVector S = To->GetActorScale3D(), L = To->GetActorLocation();
	S.Z = From->GetActorScale3D().Z;   // the width stays: it is fitted to the panel below
	L.Z = From->GetActorLocation().Z;
	To->SetActorScale3D(S);
	To->SetActorLocation(L);
	C->SetMaterial(0, From->GetStaticMeshComponent()->GetMaterial(0));
	FVector CL = Character->GetActorLocation();
	CL.Z = Model->GetActorLocation().Z;
	Character->SetActorLocation(CL);
	UE_LOG(LogTemp, Log, TEXT("Result: place %d shares rank %d"), Place, Rank);
}
