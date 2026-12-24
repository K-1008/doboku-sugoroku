#include "DoborokuTownFinale.h"
#include "DoborokuReflection.h"
#include "DoborokuShowArbiter.h"
#include "DoborokuAudioDirector.h"
#include "DoborokuBuiltSwitch.h"
#include "DoborokuBridge.h"
#include "DoborokuQuakeBuildings.h"
#include "EngineUtils.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Blueprint/UserWidget.h"
#include "Components/Widget.h"
#include "Engine/Texture2D.h"
#include "Kismet/GameplayStatics.h"
#include "InputCoreTypes.h"
#include "DoborokuDiceTurnWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Engine/GameViewportClient.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"

// Ruby markup of the rich text block in WBP_TileExplanation: <ruby text="よみ">漢字</>
#define RB(Kanji, Yomi) TEXT("<ruby text=\"") TEXT(Yomi) TEXT("\">") TEXT(Kanji) TEXT("</>")

namespace
{
	const TCHAR* GMajor = TEXT("MajorConstructionStates");
	const TCHAR* GPrevent = TEXT("DisasterPreventionStates");

	/** The facilities in the order the finale visits them. DamageType = the disaster this one stops (-1: none). */
	struct FFacility { const TCHAR* Array; int32 Index; int32 DamageType; };
	const FFacility GFacilities[] = {
		{ GMajor,   0, -1 },   // 0 道路舗装
		{ GMajor,   1,  1 },   // 1 堤防
		{ GMajor,   2, -1 },   // 2 橋
		{ GMajor,   3, -1 },   // 3 下水処理場
		{ GMajor,   4,  0 },   // 4 ダム
		{ GPrevent, 2,  2 },   // 5 水門
		{ GPrevent, 3,  3 },   // 6 擁壁
		{ GPrevent, 1,  5 },   // 7 建物の耐震補強
		{ GPrevent, 0,  4 },   // 8 橋の耐震補強
	};
	constexpr int32 NumFacilities = UE_ARRAY_COUNT(GFacilities);
	constexpr int32 IdxPaving = 0, IdxBridge = 2, IdxBuildingSeismic = 7, IdxBridgeSeismic = 8;

	// Ruby only on kanji taught from the 4th grade on (or not taught at school): the players are elementary school children.
	// 1st-3rd grade kanji (道 車 走 大雨 水 川 通 橋 下水 水門 回 発表 ...) are written plain.
	// Every text is at most TWO lines (the speech bubble holds two): the first line says who built what, the second line what it does.
	const TCHAR* GFacilityName[NumFacilities] = {
		RB("道路舗装", "どうろほそう"),
		RB("堤防", "ていぼう"),
		TEXT("橋"),
		RB("下水処理場", "げすいしょりじょう"),
		TEXT("ダム"),
		TEXT("水門"),
		RB("擁壁", "ようへき"),
		RB("建物", "たてもの") TEXT("の") RB("耐震補強", "たいしんほきょう"),
		TEXT("橋の") RB("耐震補強", "たいしんほきょう"),
	};

	const TCHAR* GFacilityEffect[NumFacilities] = {
		TEXT("道が なめらかになって、車が 走りやすく なったよ！"),
		TEXT("大雨で ") RB("街", "まち") TEXT("が 水びたしに なるのを ふせぐよ！"),
		TEXT("川の むこうまで、車が 通れるように なったよ！"),
		TEXT("よごれた水を きれいにして、川や 海に もどすよ！"),
		TEXT("水を ためて、川の") RB("氾濫", "はんらん") TEXT("を ふせぐよ！"),
		TEXT("大雨で 下水が") RB("逆流", "ぎゃくりゅう") TEXT("するのを ふせぐよ！"),
		TEXT("がけが") RB("崩", "くず") TEXT("れるのを ふせぐよ！"),
		RB("地震", "じしん") TEXT("で ゆれても、") RB("建物", "たてもの") TEXT("が たおれにくく なったよ！"),
		RB("地震", "じしん") TEXT("でも、橋が こわれにくく なったよ！"),
	};

	/** Damage type (DT_Damages order) -> the facility that stops it, and how the disaster is called. */
	const int32 GDamageFacility[UDoborokuTownLog::NumDamageTypes] = { 4, 1, 5, 6, 8, 7 };
	const TCHAR* GDisasterName[UDoborokuTownLog::NumDamageTypes] = {
		TEXT("川の") RB("氾濫", "はんらん"),
		RB("市街地", "しがいち") TEXT("の") RB("浸水", "しんすい"),
		TEXT("下水の") RB("逆流", "ぎゃくりゅう"),
		RB("土砂崩", "どしゃくず") TEXT("れ"),
		TEXT("橋の") RB("損傷", "そんしょう"),
		RB("建物", "たてもの") TEXT("の") RB("損傷", "そんしょう"),
	};

	int32 StructArrayInt(const UObject* Obj, FName ArrayName, int32 Index, const FString& Field, int32 Def = 0)
	{
		if (!Obj) return Def;
		const FArrayProperty* AP = FindFProperty<FArrayProperty>(Obj->GetClass(), ArrayName);
		const FStructProperty* SP = AP ? CastField<FStructProperty>(AP->Inner) : nullptr;
		if (!SP) return Def;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(Obj));
		if (!H.IsValidIndex(Index)) return Def;
		for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
		{
			const FString N = It->GetName();
			if (N == Field || N.StartsWith(Field + TEXT("_")))
				if (const FIntProperty* I = CastField<FIntProperty>(*It)) return I->GetPropertyValue_InContainer(H.GetRawPtr(Index));
		}
		return Def;
	}

	bool IsFacilityBuilt(const UObject* GS, int32 Facility)
	{
		return DoborokuRefl::GetStructArrayBool(GS, GFacilities[Facility].Array, GFacilities[Facility].Index, TEXT("IsBuilt"));
	}

	bool IsAnythingBuilt(const UObject* GS)
	{
		for (int32 I = 0; I < NumFacilities; ++I) if (IsFacilityBuilt(GS, I)) return true;
		return false;
	}

	float SmoothStep(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

// ---------------------------------------------------------------- UDoborokuTownLog

UDoborokuTownLog* UDoborokuTownLog::Get(const UObject* WorldContextObject)
{
	const UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	UGameInstance* GI = W ? W->GetGameInstance() : nullptr;
	return GI ? GI->GetSubsystem<UDoborokuTownLog>() : nullptr;
}

UWorld* UDoborokuTownLog::GetTickableGameObjectWorld() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetWorld() : nullptr;
}

void UDoborokuTownLog::Clear()
{
	for (int32 I = 0; I < NumDamageTypes; ++I) { DefendedCount[I] = 0; DefenderPlayer[I] = 0; }
	TotalEvents = 0;
}

void UDoborokuTownLog::Tick(float DeltaTime)
{
	UWorld* World = GetTickableGameObjectWorld();
	if (!World || World->bIsTearingDown || !World->IsGameWorld()) return;
	const AGameStateBase* GS = World->GetGameState();
	// only the board's GameState has the disaster counter (not the minigames' or the result level's)
	if (!GS || !FindFProperty<FIntProperty>(GS->GetClass(), TEXT("DisasterEventCount"))) return;

	const int32 Count = DoborokuRefl::GetInt(GS, TEXT("DisasterEventCount"));
	if (WatchedGameState.Get() != GS)
	{
		// a new board level (the game just started, or we are back from a minigame, which does not restore the counter):
		// what happened before is not a new event
		WatchedGameState = GS;
		LastEventCount = Count;
	}

	// a facility used to be built and none is any more: a new game has started
	if (IsAnythingBuilt(GS)) bSawBuilt = true;
	else if (bSawBuilt) { bSawBuilt = false; Clear(); }

	if (Count > LastEventCount)
	{
		LastEventCount = Count;
		++TotalEvents;
		const int32 DamageType = DoborokuRefl::GetInt(GS, TEXT("LastDisasterDamageType"), -1);
		const bool bDefended = DoborokuRefl::GetBool(GS, TEXT("DisasterDefendedScratch"));
		if (bDefended && DamageType >= 0 && DamageType < NumDamageTypes)
		{
			++DefendedCount[DamageType];
			const int32 Who = DoborokuRefl::GetInt(GS, TEXT("DisasterDefenderPlayerNumScratch"));
			if (Who > 0) DefenderPlayer[DamageType] = Who;
		}
	}
	else if (Count < LastEventCount)
	{
		LastEventCount = Count;
	}
}

// ---------------------------------------------------------------- ADoborokuTownFinale

ADoborokuTownFinale::ADoborokuTownFinale()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

FString ADoborokuTownFinale::PlayerLabel(int32 Num) const
{
	if (Num <= 0) return FString();
	const UObject* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	for (UObject* P : DoborokuRefl::GetObjArray(GS, TEXT("TurnOrderPlayers")))
	{
		if (P && DoborokuRefl::GetInt(P, TEXT("PlayerNumber")) == Num)
			return FString::Printf(TEXT("%dP%s"), Num, DoborokuRefl::GetBool(P, TEXT("IsCPUPlayer")) ? TEXT("（CPU）") : TEXT(""));
	}
	return FString::Printf(TEXT("%dP"), Num);
}

bool ADoborokuTownFinale::FacilityCamera(int32 Facility, FVector& OutLoc, FRotator& OutRot) const
{
	if (Facility < 0 || Facility >= NumFacilities) return false;
	if (Switches.IsValidIndex(Facility) && Switches[Facility].IsValid())
	{
		Switches[Facility]->GetFinaleCamera(OutLoc, OutRot);
		return true;
	}
	UWorld* W = GetWorld();
	if (Facility == IdxBridge || Facility == IdxBridgeSeismic)
	{
		for (TActorIterator<ADoborokuBridge> It(W); It; ++It)
		{
			OutLoc = It->GetActorLocation() + It->CameraOffset;
			OutRot = It->CameraRotation;
			return true;
		}
	}
	if (Facility == IdxBuildingSeismic)
	{
		for (TActorIterator<ADoborokuQuakeBuildings> It(W); It; ++It)
		{
			if (It->CameraLocation.IsNearlyZero()) return false;
			OutLoc = It->CameraLocation;
			OutRot = It->CameraRotation;
			return true;
		}
	}
	return false;
}

void ADoborokuTownFinale::BuildBeats()
{
	Beats.Reset();
	UWorld* W = GetWorld();
	const AGameStateBase* GS = W ? W->GetGameState() : nullptr;
	FVector OvLoc; FRotator OvRot;
	DoborokuShows::QuakeOverview(OvLoc, OvRot);

	{
		FBeat B;
		B.Kind = EBeatKind::Intro;
		B.Face = EFace::Smile;
		B.CamLoc = OvLoc; B.CamRot = OvRot;
		// the 7 turn game ends with the last turn, mostly before everybody is at the goal
		int32 Players = 0, Goaled = 0;
		for (UObject* P : DoborokuRefl::GetObjArray(GS, TEXT("TurnOrderPlayers")))
			if (P) { ++Players; if (DoborokuRefl::GetBool(P, TEXT("HasGoaled"))) ++Goaled; }
		const FString Opening = Players > 0 && Goaled < Players
			? FString::Printf(TEXT("%dターン おしまい！ みんな おつかれさま！\n"), FMath::Max(1, DoborokuRefl::GetInt(GS, TEXT("MaxRounds"), 7)))
			: FString(TEXT("ぜんいん ゴールだ！ おつかれさま！\n"));
		B.Text = Opening + RB("街", "まち") TEXT("の ") RB("成果", "せいか") TEXT("を ふりかえろう！");
		B.Duration = IntroTime;
		Beats.Add(B);
	}

	// with many facilities each visit is a little shorter, so the whole finale stays around half a minute at most
	int32 NumBuilt = 0;
	for (int32 F = 0; F < NumFacilities; ++F) if (IsFacilityBuilt(GS, F)) ++NumBuilt;
	const float Hold = FMath::Max(1.1f, FacilityHoldTime * FMath::Clamp(5.f / FMath::Max(NumBuilt, 1), 0.6f, 1.f));
	for (int32 F = 0; F < NumFacilities; ++F)
	{
		if (!IsFacilityBuilt(GS, F)) continue;
		FBeat B;
		B.Kind = EBeatKind::Facility;
		B.Facility = F;
		B.Face = EFace::Smile;
		if (!FacilityCamera(F, B.CamLoc, B.CamRot)) { B.CamLoc = OvLoc; B.CamRot = OvRot; }
		const int32 Builder = StructArrayInt(GS, GFacilities[F].Array, GFacilities[F].Index, TEXT("BuiltByPlayer"));
		const FString Who = Builder > 0 ? PlayerLabel(Builder) + TEXT("が ") : FString(TEXT("みんなで "));
		B.Text = Who + GFacilityName[F] + (F == IdxPaving || F == IdxBuildingSeismic || F == IdxBridgeSeismic ? TEXT("を したよ！\n") : TEXT("を つくったよ！\n")) + GFacilityEffect[F];
		B.MoveTime = CameraMoveTime;
		const bool bRises = Switches.IsValidIndex(F) && Switches[F].IsValid();
		B.RevealTime = bRises ? RevealTime : 0.f;
		B.Duration = B.MoveTime + B.RevealTime + Hold + (bRises ? 0.f : 0.8f);
		Beats.Add(B);
	}

	// the disasters the facilities stopped
	if (const UDoborokuTownLog* Log = UDoborokuTownLog::Get(this))
	{
		TArray<TPair<int32, int32>> Stopped;   // (count, damage type)
		for (int32 D = 0; D < UDoborokuTownLog::NumDamageTypes; ++D)
			if (Log->DefendedCount[D] > 0) Stopped.Add(TPair<int32, int32>(Log->DefendedCount[D], D));
		Stopped.Sort([](const TPair<int32, int32>& A, const TPair<int32, int32>& B) { return A.Key != B.Key ? A.Key > B.Key : A.Value < B.Value; });
		for (int32 I = 0; I < Stopped.Num() && I < MaxDefendBeats; ++I)
		{
			const int32 D = Stopped[I].Value;
			const int32 F = GDamageFacility[D];
			FBeat B;
			B.Kind = EBeatKind::Defend;
			B.Facility = F;
			B.Face = EFace::Surprised;
			if (!FacilityCamera(F, B.CamLoc, B.CamRot)) { B.CamLoc = OvLoc; B.CamRot = OvRot; }
			const FString Who = Log->DefenderPlayer[D] > 0 ? PlayerLabel(Log->DefenderPlayer[D]) + TEXT("が つくった ") : FString();
			B.Text = Who + GFacilityName[F] + TEXT("が、\n") + GDisasterName[D] + TEXT("を ") + FString::FromInt(Stopped[I].Key) + TEXT("回 ふせいだよ！");
			B.MoveTime = CameraMoveTime;
			B.Duration = B.MoveTime + DefendHoldTime;
			Beats.Add(B);
		}
		if (Stopped.Num() == 0 && Log->TotalEvents > 0)
		{
			FBeat B;
			B.Kind = EBeatKind::NoDefense;
			B.Face = EFace::Worried;
			B.CamLoc = OvLoc; B.CamRot = OvRot;
			B.MoveTime = CameraMoveTime;
			B.Text = RB("災害", "さいがい") TEXT("から ") RB("街", "まち") TEXT("を まもれなかった ことも あったね。\nつぎは ") RB("防災", "ぼうさい") RB("施設", "しせつ") TEXT("を つくって ") RB("街", "まち") TEXT("を まもろう！");
			B.Duration = B.MoveTime + DefendHoldTime + 0.6f;
			Beats.Add(B);
		}
	}

	{
		FBeat B;
		B.Kind = EBeatKind::Outro;
		B.Face = EFace::Smile;
		B.CamLoc = OvLoc; B.CamRot = OvRot;
		B.MoveTime = CameraMoveTime;
		if (NumBuilt > 0)
			B.Text = TEXT("みんなで ") + FString::FromInt(NumBuilt) + TEXT("この ") RB("施設", "しせつ") TEXT("を つくったよ！\n") RB("街", "まち") TEXT("が こんなに ") RB("変", "か") TEXT("わったね！ さあ、") RB("結果", "けっか") TEXT("発表だ！");
		else
			B.Text = TEXT("まだ ") RB("施設", "しせつ") TEXT("は つくれなかったね。\nつぎは ") RB("施設", "しせつ") TEXT("を つくって、") RB("街", "まち") TEXT("を ") RB("便利", "べんり") TEXT("にしよう！");
		B.Duration = B.MoveTime + OutroTime;
		Beats.Add(B);
	}
}

void ADoborokuTownFinale::Begin()
{
	if (bBegun) return;
	bBegun = true;
	UWorld* W = GetWorld();
	if (!W) { bFinished = true; return; }
	// the game's fast mode (2x during a CPU's turn, DoborokuDiceTurnWidget) may still be applied when the last turn ends
	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);

	// which BuiltSwitch shows which facility
	Switches.Init(nullptr, NumFacilities);
	for (TActorIterator<ADoborokuBuiltSwitch> It(W); It; ++It)
	{
		ADoborokuBuiltSwitch* S = *It;
		AllSwitches.Add(S);
		for (int32 F = 0; F < NumFacilities; ++F)
			if (S->StateArray == FName(GFacilities[F].Array) && S->MajorIndex == GFacilities[F].Index && S->ShowWhenBuilt.Num() > 0)
				Switches[F] = S;
	}
	// the town as it was at the start
	for (TWeakObjectPtr<ADoborokuBuiltSwitch>& S : AllSwitches)
		if (S.IsValid()) { S->FinaleHold(true); S->FinaleShowBefore(); }

	BuildBeats();
	HideBoardHud();
	bSkipWasDown = NextPressed();       // a button still held from the last screen does not count as a press
	bSkipAllWasDown = SkipAllPressed();

	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	FVector OvLoc; FRotator OvRot;
	DoborokuShows::QuakeOverview(OvLoc, OvRot);
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	ViewCamera = W->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), OvLoc, OvRot, SP);
	if (ViewCamera) ViewCamera->GetCameraComponent()->bConstrainAspectRatio = false;
	if (PC && ViewCamera)
	{
		PreviousViewTarget = PC->GetViewTarget();
		PC->SetViewTargetWithBlend(ViewCamera, 1.2f, VTBlend_Cubic);
	}
	StartBeat(0);
}

void ADoborokuTownFinale::StartBeat(int32 Index)
{
	if (!Beats.IsValidIndex(Index)) { Finish(); return; }
	// the previous facility is completed if the beat was skipped
	if (Beats.IsValidIndex(BeatIndex))
	{
		const FBeat& Prev = Beats[BeatIndex];
		if (Prev.Kind == EBeatKind::Facility && Switches.IsValidIndex(Prev.Facility) && Switches[Prev.Facility].IsValid())
			Switches[Prev.Facility]->FinaleReveal(1.f);
	}
	BeatIndex = Index;
	BeatTime = 0.f;
	bDefendSEPlayed = false;
	const FBeat& B = Beats[Index];
	CamFromLoc = ViewCamera ? ViewCamera->GetActorLocation() : B.CamLoc;
	CamFromRot = ViewCamera ? ViewCamera->GetActorRotation() : B.CamRot;
	CamToLoc = B.CamLoc;
	CamToRot = B.CamRot;
	ShowText(B.Text, B.Face);
}

void ADoborokuTownFinale::Finish()
{
	if (bFinished) return;
	bFinished = true;
	// every facility that was built is standing when the finale ends
	const AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	for (int32 F = 0; F < NumFacilities; ++F)
		if (Switches.IsValidIndex(F) && Switches[F].IsValid() && IsFacilityBuilt(GS, F)) Switches[F]->FinaleReveal(1.f);
	HideText();
	if (UDoborokuTownLog* Log = UDoborokuTownLog::Get(this)) Log->Clear();
}

bool ADoborokuTownFinale::NextPressed() const
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return false;
	return PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom) || PC->IsInputKeyDown(EKeys::SpaceBar)
		|| PC->IsInputKeyDown(EKeys::Enter) || PC->IsInputKeyDown(EKeys::LeftMouseButton);
}

bool ADoborokuTownFinale::SkipAllPressed() const
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return false;
	return PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::X);
}

void ADoborokuTownFinale::HideBoardHud()
{
	TArray<UUserWidget*> All;
	UWidgetBlueprintLibrary::GetAllWidgetsOfClass(this, All, UUserWidget::StaticClass(), true);
	for (UUserWidget* W : All)
	{
		if (!W || W == Foreman) continue;
		if (W->IsA<UDoborokuDiceTurnWidget>() || W->GetClass()->GetName() == TEXT("WBP_TurnHUD_C"))
			W->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void ADoborokuTownFinale::HideText()
{
	if (Foreman) { Foreman->RemoveFromParent(); Foreman = nullptr; }
}

void ADoborokuTownFinale::ShowText(const FString& Text, EFace Face)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	if (!Foreman)
	{
		UClass* Cls = LoadClass<UUserWidget>(nullptr, TEXT("/Game/Doboroku/Blueprints/UI/WBP_TileExplanation.WBP_TileExplanation_C"));
		if (!Cls) return;
		Foreman = CreateWidget<UUserWidget>(PC, Cls);
		if (!Foreman) return;
		Foreman->AddToViewport(45);
		// the "next" button belongs to the tile explanation of the rules (it would call the game mode); the finale moves on by itself
		if (UWidget* Btn = Foreman->GetWidgetFromName(TEXT("Btn_Next"))) Btn->SetVisibility(ESlateVisibility::Collapsed);
		// its own buttons at the same places in the bubble (they were a black strip over the players' panels, user 2026-12-23)
		if (UCanvasPanel* Band = Cast<UCanvasPanel>(Foreman->GetWidgetFromName(TEXT("BandPanel"))))
		{
			auto Button = [this, Band](const TCHAR* Name, const TCHAR* Texture, const FAnchors& At)
			{
				UImage* I = Foreman->WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), Name);
				I->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Doboroku/UI/Textures/%s.%s"), Texture, Texture)));
				I->SetVisibility(ESlateVisibility::HitTestInvisible);
				if (UCanvasPanelSlot* S = Band->AddChildToCanvas(I)) { S->SetAnchors(At); S->SetOffsets(FMargin(0.f)); S->SetZOrder(2); }
			};
			Button(TEXT("IMG_FinaleNext"), TEXT("T_Btn_Next"), FAnchors(0.855f, 0.8f, 0.99f, 0.97f));
			Button(TEXT("IMG_FinaleSkip"), TEXT("T_Btn_Skip"), FAnchors(0.855f, 0.15f, 0.978f, 0.305f));
		}
	}

	const TCHAR* FaceName = TEXT("T_Supervisor_Normal");
	switch (Face)
	{
	case EFace::Smile: FaceName = TEXT("T_Supervisor_Smile"); break;
	case EFace::Surprised: FaceName = TEXT("T_Supervisor_Surprised"); break;
	case EFace::Worried: FaceName = TEXT("T_Supervisor_Worried"); break;
	default: break;
	}
	UTexture2D* Face2D = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Doboroku/UI/Textures/%s.%s"), FaceName, FaceName));
	// it said "goal tile" here
	UTexture2D* Icon = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Doboroku/UI/Textures/T_TileIcon_Town.T_TileIcon_Town"));
	UTexture2D* Name = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Doboroku/UI/Textures/T_TileName_Town.T_TileName_Town"));

	UFunction* F = Foreman->FindFunction(TEXT("SetupTileExplanation"));
	if (!F) return;
	uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
	FMemory::Memzero(Buf, F->ParmsSize);
	for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
	for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
	{
		const FString N = It->GetName();
		if (const FObjectPropertyBase* OP = CastField<FObjectPropertyBase>(*It))
		{
			if (N.StartsWith(TEXT("TileIcon"))) OP->SetObjectPropertyValue_InContainer(Buf, Icon);
			else if (N.StartsWith(TEXT("TileNameImage"))) OP->SetObjectPropertyValue_InContainer(Buf, Name);
			else if (N.StartsWith(TEXT("SupervisorImage"))) OP->SetObjectPropertyValue_InContainer(Buf, Face2D);
		}
		else if (const FTextProperty* TP = CastField<FTextProperty>(*It))
		{
			TP->SetPropertyValue_InContainer(Buf, FText::FromString(Text));
		}
		else if (const FBoolProperty* BP = CastField<FBoolProperty>(*It))
		{
			BP->SetPropertyValue_InContainer(Buf, false);   // bFirstVisit
		}
	}
	Foreman->ProcessEvent(F, Buf);
	for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
}

void ADoborokuTownFinale::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bBegun || bFinished) return;
	if (!Beats.IsValidIndex(BeatIndex)) { Finish(); return; }

	BeatTime += DeltaSeconds;
	const FBeat& B = Beats[BeatIndex];

	// camera travel
	if (ViewCamera)
	{
		const float Alpha = B.MoveTime > 0.f ? SmoothStep(BeatTime / B.MoveTime) : 1.f;
		ViewCamera->SetActorLocationAndRotation(FMath::Lerp(CamFromLoc, CamToLoc, Alpha),
			FQuat::Slerp(CamFromRot.Quaternion(), CamToRot.Quaternion(), Alpha).Rotator());
	}

	// the facility rises / the sound of the moment
	if (BeatTime >= B.MoveTime)
	{
		if (B.Kind == EBeatKind::Facility)
		{
			// the build sound comes when the facility is nearly up, not when it starts to rise; the road paving is not a
			// building going up, so it has none (user 2026-09-29)
			if (!bDefendSEPlayed && BeatTime >= B.MoveTime + BuildSEDelay)
			{
				bDefendSEPlayed = true;
				if (B.Facility != IdxPaving) UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardBuild);
			}
			if (B.RevealTime > 0.f && Switches.IsValidIndex(B.Facility) && Switches[B.Facility].IsValid())
				Switches[B.Facility]->FinaleReveal((BeatTime - B.MoveTime) / B.RevealTime);
		}
		else if (B.Kind == EBeatKind::Defend && !bDefendSEPlayed)
		{
			bDefendSEPlayed = true;
			UDoborokuAudioDirector::PlaySE(this, EDoborokuSE::BoardDefend);
		}
	}

	// A / Enter / Space / click: the next scene. X: the whole finale is skipped (the town stays as it is, then the result screen).
	const bool bDown = NextPressed();
	const bool bNext = bDown && !bSkipWasDown && BeatTime > 0.5f;
	bSkipWasDown = bDown;
	const bool bAllDown = SkipAllPressed();
	const bool bAll = bAllDown && !bSkipAllWasDown && BeatTime > 0.3f;
	bSkipAllWasDown = bAllDown;
	if (bAll)
	{
		if (ViewCamera)
		{
			FVector OvLoc; FRotator OvRot;
			DoborokuShows::QuakeOverview(OvLoc, OvRot);
			ViewCamera->SetActorLocationAndRotation(OvLoc, OvRot);
		}
		Finish();
		return;
	}
	HudTimer += DeltaSeconds;
	if (HudTimer > 0.5f) { HudTimer = 0.f; HideBoardHud(); }   // the turn HUD may show itself again
	if (BeatTime >= B.Duration || bNext) StartBeat(BeatIndex + 1);
}

void ADoborokuTownFinale::EndPlay(const EEndPlayReason::Type Reason)
{
	HideText();
	for (TWeakObjectPtr<ADoborokuBuiltSwitch>& S : AllSwitches) if (S.IsValid()) S->FinaleHold(false);
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------- Blueprint entry

bool ADoborokuTownFinale::IsPlaying(const UWorld* World)
{
	if (World) for (TActorIterator<ADoborokuTownFinale> It(World); It; ++It) return It->bBegun && !It->bFinished;
	return false;
}

bool UDoborokuTownFinaleLibrary::TownFinaleShouldHold(const UObject* WorldContextObject, bool bTurnBlocked)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (!W) return bTurnBlocked;
	for (TActorIterator<ADoborokuTownFinale> It(W); It; ++It)
		return !It->IsFinished();
	if (bTurnBlocked) return true;   // another show is still playing: the finale starts when it is over
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ADoborokuTownFinale* Fin = W->SpawnActor<ADoborokuTownFinale>(ADoborokuTownFinale::StaticClass(), FTransform::Identity, SP);
	if (!Fin) return false;
	Fin->Begin();
	return !Fin->IsFinished();
}
