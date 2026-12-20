#include "DoborokuImitationTypes.h"
#include "DoborokuReflection.h"
#include "Engine/DataTable.h"

using namespace DoborokuRefl;

namespace DoborokuImitation
{
	const TCHAR* const FacilityRows[FacilityNum] = { TEXT("RoadPaving"), TEXT("Levee"), TEXT("Bridge"), TEXT("SewageTreatmentPlant"), TEXT("Dam") };

	namespace
	{
		// PreventionNum / DamageNum: see the header

		struct FFeatureSpec { FString Name; float Scale; };

		const TArray<FFeatureSpec>& Specs()
		{
			static TArray<FFeatureSpec> S = []
			{
				TArray<FFeatureSpec> A;
				auto Add = [&A](const FString& N, float Sc) { A.Add({ N, Sc }); };
				Add(TEXT("self_coins"), 10.f);
				Add(TEXT("self_position"), 28.f);
				Add(TEXT("self_goaled"), 1.f);
				Add(TEXT("self_safety"), 20.f);
				Add(TEXT("self_convenience"), 20.f);
				Add(TEXT("self_development"), 20.f);
				Add(TEXT("self_knowledge"), 20.f);
				Add(TEXT("self_minigame"), 20.f);
				Add(TEXT("self_total"), 50.f);
				Add(TEXT("self_rank_by_total"), 4.f);          // 1..4
				Add(TEXT("mode_experience"), 1.f);
				Add(TEXT("round"), 10.f);
				Add(TEXT("rounds_left"), 7.f);                // experience mode only, 0 in normal mode
				Add(TEXT("goaled_count"), 4.f);
				Add(TEXT("active_count"), 4.f);
				for (int32 I = 0; I < FacilityNum; ++I)
				{
					const FString F = FacilityRows[I];
					Add(F + TEXT("_built"), 1.f);
					Add(F + TEXT("_upgraded"), 1.f);
					Add(F + TEXT("_built_by_self"), 1.f);
					Add(F + TEXT("_upgrade_defense_left"), 1.f);
				}
				for (int32 I = 0; I < PreventionNum; ++I) Add(FString::Printf(TEXT("prevention%d_built"), I), 1.f);
				for (int32 I = 0; I < DamageNum; ++I) Add(FString::Printf(TEXT("damage%d_active"), I), 1.f);
				for (int32 I = 1; I <= 3; ++I)
				{
					Add(FString::Printf(TEXT("opp%d_coins"), I), 10.f);
					Add(FString::Printf(TEXT("opp%d_position"), I), 28.f);
					Add(FString::Printf(TEXT("opp%d_total"), I), 50.f);
					Add(FString::Printf(TEXT("opp%d_goaled"), I), 1.f);
				}
				for (int32 I = 0; I < ConstructionActionNum; ++I) Add(TEXT("legal_") + ConstructionActionName(I), 1.f);
				return A;
			}();
			return S;
		}

		int32 StructArrayInt(const UObject* O, FName ArrayName, int32 Index, const FString& Field, int32 Def = 0)
		{
			if (!O) return Def;
			const FArrayProperty* AP = FindFProperty<FArrayProperty>(O->GetClass(), ArrayName);
			const FStructProperty* SP = AP ? CastField<FStructProperty>(AP->Inner) : nullptr;
			if (!SP) return Def;
			FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
			if (!H.IsValidIndex(Index)) return Def;
			for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
			{
				const FString Nm = It->GetName();
				if (Nm == Field || Nm.StartsWith(Field + TEXT("_")))
					if (const FIntProperty* P = CastField<FIntProperty>(*It)) return P->GetPropertyValue_InContainer(H.GetRawPtr(Index));
			}
			return Def;
		}

		int32 GetByte(const UObject* O, FName N, int32 Def = 0)
		{
			if (!O) return Def;
			if (const FByteProperty* P = FindFProperty<FByteProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
			if (const FEnumProperty* E = FindFProperty<FEnumProperty>(O->GetClass(), N))
				return (int32)E->GetUnderlyingProperty()->GetSignedIntPropertyValue(E->ContainerPtrToValuePtr<void>(O));
			return Def;
		}

		/** Int column (user struct field "<Field>_<n>_<GUID>") of a rule table row, -1 if missing. */
		int32 TableInt(const TCHAR* TablePath, FName Row, const FString& Field)
		{
			const UDataTable* DT = LoadObject<UDataTable>(nullptr, TablePath);
			if (!DT || !DT->RowStruct) return -1;
			const uint8* Data = DT->FindRowUnchecked(Row);
			if (!Data) return -1;
			for (TFieldIterator<FProperty> It(DT->RowStruct); It; ++It)
			{
				const FString Nm = It->GetName();
				if (Nm == Field || Nm.StartsWith(Field + TEXT("_")))
					if (const FIntProperty* P = CastField<FIntProperty>(*It)) return P->GetPropertyValue_InContainer(Data);
			}
			return -1;
		}

		int32 TotalPoints(const UObject* P)
		{
			static const FName Cats[] = { TEXT("SafetyPoints"), TEXT("ConveniencePoints"), TEXT("DevelopmentPoints"), TEXT("KnowledgePoints"),
				TEXT("MinigameBonusPoints"), TEXT("RankBonusPoints"), TEXT("RemainingCoinBonusPoints") };
			int32 T = 0;
			for (const FName& C : Cats) T += GetInt(P, C);
			return T;
		}

		bool CallBuildLike(UObject* GS, FName Func, UObject* Player, int32 Index, FName Row)
		{
			UFunction* F = GS ? GS->FindFunction(Func) : nullptr;
			if (!F) return false;
			uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
			FMemory::Memzero(Buf, F->ParmsSize);
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
			{
				if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm)) continue;
				if (FObjectPropertyBase* OP = CastField<FObjectPropertyBase>(*It)) OP->SetObjectPropertyValue_InContainer(Buf, Player);
				else if (FIntProperty* IP = CastField<FIntProperty>(*It)) IP->SetPropertyValue_InContainer(Buf, Index);
				else if (FNameProperty* NP = CastField<FNameProperty>(*It)) NP->SetPropertyValue_InContainer(Buf, Row);
			}
			GS->ProcessEvent(F, Buf);
			bool bOut = false;
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
				if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm))
					if (FBoolProperty* B = CastField<FBoolProperty>(*It)) { bOut = B->GetPropertyValue_InContainer(Buf); break; }
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
			return bOut;
		}

		constexpr const TCHAR* MajorTable = TEXT("/Game/Doboroku/Data/Tables/DT_MajorConstructions.DT_MajorConstructions");
		constexpr const TCHAR* GradeUpTable = TEXT("/Game/Doboroku/Data/Tables/DT_GradeUps.DT_GradeUps");
	}

	FString ConstructionActionName(int32 Action)
	{
		if (Action >= 0 && Action < FacilityNum) return FString(TEXT("build_")) + FacilityRows[Action];
		if (Action >= FacilityNum && Action < 2 * FacilityNum) return FString(TEXT("upgrade_")) + FacilityRows[Action - FacilityNum];
		if (Action == ActionDoNothing) return TEXT("do_nothing");
		return TEXT("invalid");
	}

	int32 ConstructionActionFromName(const FString& Name)
	{
		for (int32 A = 0; A < ConstructionActionNum; ++A) if (ConstructionActionName(A) == Name) return A;
		return INDEX_NONE;
	}

	const TArray<FString>& ConstructionFeatureNames()
	{
		static TArray<FString> Names = []
		{
			TArray<FString> N;
			for (const FFeatureSpec& S : Specs()) N.Add(S.Name);
			return N;
		}();
		return Names;
	}

	void ConstructionFeaturesToVector(const TArray<float>& Features, TArray<float>& OutVector)
	{
		const TArray<FFeatureSpec>& S = Specs();
		OutVector.SetNumZeroed(S.Num());
		for (int32 I = 0; I < S.Num() && I < Features.Num(); ++I) OutVector[I] = Features[I] / S[I].Scale;
	}

	int32 ConstructionActionCost(UObject* GameState, int32 Action)
	{
		if (Action == ActionDoNothing) return 0;
		if (Action >= 0 && Action < FacilityNum) return TableInt(MajorTable, FacilityRows[Action], TEXT("Cost"));
		if (Action >= FacilityNum && Action < 2 * FacilityNum) return TableInt(GradeUpTable, FacilityRows[Action - FacilityNum], TEXT("Cost"));
		return -1;
	}

	bool GatherConstructionSample(UObject* GS, UObject* Player, FConstructionSample& Out)
	{
		if (!GS || !Player) return false;
		const TArray<UObject*> Players = GetObjArray(GS, TEXT("TurnOrderPlayers"));
		if (Players.Num() == 0) return false;

		Out = FConstructionSample();
		Out.Seat = GetInt(Player, TEXT("PlayerNumber"));
		Out.Coins = GetInt(Player, TEXT("Coins"));
		Out.Round = GetInt(GS, TEXT("CurrentRound"));
		Out.bExperienceMode = GetByte(GS, TEXT("CurrentGameMode")) == 0;   // E_GameModeType: 0 体験, 1 通常

		// legality: rule costs + facility states + coins
		for (int32 I = 0; I < FacilityNum; ++I)
		{
			const bool bBuilt = GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsBuilt"));
			const bool bUp = GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsUpgraded"));
			const int32 BuildCost = ConstructionActionCost(GS, I);
			const int32 UpCost = ConstructionActionCost(GS, FacilityNum + I);
			Out.Legal[I] = !bBuilt && BuildCost >= 0 && Out.Coins >= BuildCost;
			Out.Legal[FacilityNum + I] = bBuilt && !bUp && UpCost >= 0 && Out.Coins >= UpCost;
		}
		Out.Legal[ActionDoNothing] = true;

		int32 Goaled = 0, MyTotal = TotalPoints(Player), Better = 0;
		UObject* BySeat[5] = {};
		for (UObject* P : Players)
		{
			if (!P) continue;
			const int32 S = GetInt(P, TEXT("PlayerNumber"));
			if (S >= 1 && S <= 4) BySeat[S] = P;
			if (GetBool(P, TEXT("HasGoaled"))) ++Goaled;
			if (P != Player && TotalPoints(P) > MyTotal) ++Better;
		}
		const int32 PlayerNum = Players.Num();
		const int32 MaxRounds = GetInt(GS, TEXT("MaxRounds"), 7);

		TArray<float>& F = Out.Features;
		F.Reserve(ConstructionFeatureNames().Num());
		F.Add(Out.Coins);
		F.Add(GetInt(Player, TEXT("BoardPosition")));
		F.Add(GetBool(Player, TEXT("HasGoaled")) ? 1.f : 0.f);
		F.Add(GetInt(Player, TEXT("SafetyPoints")));
		F.Add(GetInt(Player, TEXT("ConveniencePoints")));
		F.Add(GetInt(Player, TEXT("DevelopmentPoints")));
		F.Add(GetInt(Player, TEXT("KnowledgePoints")));
		F.Add(GetInt(Player, TEXT("MinigameBonusPoints")));
		F.Add(MyTotal);
		F.Add(1 + Better);
		F.Add(Out.bExperienceMode ? 1.f : 0.f);
		F.Add(Out.Round);
		F.Add(Out.bExperienceMode ? FMath::Max(0, MaxRounds - Out.Round + 1) : 0);
		F.Add(Goaled);
		F.Add(PlayerNum - Goaled);
		for (int32 I = 0; I < FacilityNum; ++I)
		{
			const bool bBuilt = GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsBuilt"));
			const bool bUp = GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("IsUpgraded"));
			const bool bUsed = GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, TEXT("UpgradeDefenseConsumed"));
			F.Add(bBuilt ? 1.f : 0.f);
			F.Add(bUp ? 1.f : 0.f);
			F.Add(bBuilt && StructArrayInt(GS, TEXT("MajorConstructionStates"), I, TEXT("BuiltByPlayer")) == Out.Seat ? 1.f : 0.f);
			F.Add(bUp && !bUsed ? 1.f : 0.f);
		}
		for (int32 I = 0; I < PreventionNum; ++I) F.Add(GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), I, TEXT("IsBuilt")) ? 1.f : 0.f);
		for (int32 I = 0; I < DamageNum; ++I) F.Add(GetStructArrayBool(GS, TEXT("DamageStates"), I, TEXT("IsActive")) ? 1.f : 0.f);
		for (int32 K = 1; K <= 3; ++K)
		{
			// opponents in seat order after this player (next seat first), so "opp1" always acts right after me
			const int32 S = ((Out.Seat - 1 + K) % 4) + 1;
			const UObject* O = (Out.Seat >= 1 && Out.Seat <= 4) ? BySeat[S] : nullptr;
			F.Add(GetInt(O, TEXT("Coins")));
			F.Add(GetInt(O, TEXT("BoardPosition")));
			F.Add(O ? TotalPoints(O) : 0);
			F.Add(GetBool(O, TEXT("HasGoaled")) ? 1.f : 0.f);
		}
		for (int32 A = 0; A < ConstructionActionNum; ++A) F.Add(Out.Legal[A] ? 1.f : 0.f);

		check(F.Num() == ConstructionFeatureNames().Num());
		return true;
	}

	bool ExecuteConstructionAction(UObject* GS, UObject* Player, int32 Action)
	{
		if (Action == ActionDoNothing) return true;
		if (Action < 0 || Action >= 2 * FacilityNum) return false;
		const bool bUp = Action >= FacilityNum;
		const int32 I = bUp ? Action - FacilityNum : Action;
		return CallBuildLike(GS, bUp ? TEXT("UpgradeMajorConstruction") : TEXT("BuildMajorConstruction"), Player, I, FacilityRows[I]);
	}

	bool WasConstructionActionApplied(UObject* GS, int32 Action, const FConstructionSample& Before)
	{
		if (Action == ActionDoNothing) return true;
		if (Action < 0 || Action >= 2 * FacilityNum) return false;
		const bool bUp = Action >= FacilityNum;
		const int32 I = bUp ? Action - FacilityNum : Action;
		return GetStructArrayBool(GS, TEXT("MajorConstructionStates"), I, bUp ? TEXT("IsUpgraded") : TEXT("IsBuilt"));
	}

	// ------------------------------------------------------------------------------------------ disaster-prevention cell

	namespace
	{
		const TCHAR* const PreventionRows[PreventionNum] = { TEXT("BridgeSeismic"), TEXT("BuildingSeismic"), TEXT("FloodGate"), TEXT("RetainingWall") };
		const TCHAR* const DamageRows[DamageNum] = { TEXT("RiverFloodOverflow"), TEXT("UrbanFlooding"), TEXT("SewageBackflow"), TEXT("Landslide"),
			TEXT("BridgeDamage"), TEXT("BuildingDamage") };

		/** Calls a GameState option-info function (optional int input); collects its bool outputs in order. */
		void CallOptionInfo(UObject* GS, FName Func, int32 Index, bool bHasIndex, TArray<bool>& OutBools)
		{
			OutBools.Reset();
			UFunction* F = GS ? GS->FindFunction(Func) : nullptr;
			if (!F) return;
			uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
			FMemory::Memzero(Buf, F->ParmsSize);
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
				if (!It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm) && bHasIndex)
					if (FIntProperty* IP = CastField<FIntProperty>(*It)) IP->SetPropertyValue_InContainer(Buf, Index);
			GS->ProcessEvent(F, Buf);
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
				if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm))
					if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) OutBools.Add(B->GetPropertyValue_InContainer(Buf));
			for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		}

		/** Construction feature count without its trailing legal_ flags = the shared board state part. */
		int32 SharedFeatureNum() { return ConstructionFeatureNames().Num() - ConstructionActionNum; }
	}

	FString PreventionActionName(int32 Action)
	{
		if (Action >= 0 && Action < PreventionNum) return FString(TEXT("build_")) + PreventionRows[Action];
		if (Action >= PreventionNum && Action < PreventionNum + DamageNum) return FString(TEXT("repair_")) + DamageRows[Action - PreventionNum];
		if (Action == PreventionActionInspect) return TEXT("inspect");
		if (Action == PreventionActionDoNothing) return TEXT("do_nothing");
		return TEXT("invalid");
	}

	const TArray<FString>& PreventionFeatureNames()
	{
		static TArray<FString> Names = []
		{
			TArray<FString> N;
			const TArray<FString>& C = ConstructionFeatureNames();
			for (int32 I = 0; I < SharedFeatureNum(); ++I) N.Add(C[I]);
			for (int32 A = 0; A < PreventionActionNum; ++A) N.Add(TEXT("legal_") + PreventionActionName(A));
			return N;
		}();
		return Names;
	}

	bool GatherPreventionSample(UObject* GS, UObject* Player, FPreventionSample& Out)
	{
		FConstructionSample C;
		if (!GatherConstructionSample(GS, Player, C)) return false;
		Out = FPreventionSample();
		Out.Seat = C.Seat;
		Out.Coins = C.Coins;
		Out.Round = C.Round;
		Out.bExperienceMode = C.bExperienceMode;
		for (int32 I = 0; I < PreventionNum; ++I) Out.PreventionBuilt[I] = GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), I, TEXT("IsBuilt"));
		for (int32 I = 0; I < DamageNum; ++I) Out.DamageActive[I] = GetStructArrayBool(GS, TEXT("DamageStates"), I, TEXT("IsActive"));
		Out.InspectionCount = GetInt(GS, TEXT("InspectionCount"));

		// same rule answers as UDoborokuDisasterMenu::BindFromGame: [0] = choosable, [1] = offered (damaged / inspectable)
		TArray<bool> B;
		for (int32 I = 0; I < PreventionNum; ++I)
		{
			CallOptionInfo(GS, TEXT("GetPreventionBuildOptionInfo"), I, true, B);
			Out.Legal[I] = !Out.PreventionBuilt[I] && B.Num() > 0 && B[0];
		}
		for (int32 D = 0; D < DamageNum; ++D)
		{
			CallOptionInfo(GS, TEXT("GetDamageRepairOptionInfo"), D, true, B);
			Out.Legal[PreventionNum + D] = B.Num() > 1 && B[1] && B[0];
		}
		CallOptionInfo(GS, TEXT("GetInspectOptionInfo"), 0, false, B);
		Out.Legal[PreventionActionInspect] = B.Num() > 1 && B[1] && B[0];
		Out.Legal[PreventionActionDoNothing] = true;   // the menu always offers 何もしない (2026-09-27)

		Out.Features.Append(C.Features.GetData(), SharedFeatureNum());
		for (int32 A = 0; A < PreventionActionNum; ++A) Out.Features.Add(Out.Legal[A] ? 1.f : 0.f);
		check(Out.Features.Num() == PreventionFeatureNames().Num());
		return true;
	}

	bool WasPreventionActionApplied(UObject* GS, int32 Action, const FPreventionSample& Before)
	{
		if (Action == PreventionActionDoNothing) return true;
		if (Action >= 0 && Action < PreventionNum) return !Before.PreventionBuilt[Action] && GetStructArrayBool(GS, TEXT("DisasterPreventionStates"), Action, TEXT("IsBuilt"));
		if (Action >= PreventionNum && Action < PreventionNum + DamageNum)
		{
			const int32 D = Action - PreventionNum;
			return Before.DamageActive[D] && !GetStructArrayBool(GS, TEXT("DamageStates"), D, TEXT("IsActive"));
		}
		if (Action == PreventionActionInspect) return GetInt(GS, TEXT("InspectionCount")) > Before.InspectionCount;
		return false;
	}

	int32 PreventionActionFromName(const FString& Name)
	{
		for (int32 A = 0; A < PreventionActionNum; ++A) if (PreventionActionName(A) == Name) return A;
		return INDEX_NONE;
	}

	void PreventionFeaturesToVector(const TArray<float>& Features, TArray<float>& OutVector)
	{
		const TArray<FFeatureSpec>& S = Specs();
		const int32 N = PreventionFeatureNames().Num();
		OutVector.SetNumZeroed(N);
		for (int32 I = 0; I < N && I < Features.Num(); ++I) OutVector[I] = I < SharedFeatureNum() ? Features[I] / S[I].Scale : Features[I];
	}

	FName PreventionDataRow(int32 Action)
	{
		static const TCHAR* const PrevDT[PreventionNum] = { TEXT("BridgeSeismicReinforcement"), TEXT("BuildingSeismicReinforcement"), TEXT("FloodGate"), TEXT("RetainingWall") };
		if (Action >= 0 && Action < PreventionNum) return PrevDT[Action];
		if (Action >= PreventionNum && Action < PreventionNum + DamageNum) return DamageRows[Action - PreventionNum];
		return NAME_None;
	}

	bool ExecutePreventionAction(UObject* GS, UObject* Player, int32 Action)
	{
		if (Action == PreventionActionDoNothing) return true;
		if (Action >= 0 && Action < PreventionNum) return CallBuildLike(GS, TEXT("BuildDisasterPrevention"), Player, Action, PreventionDataRow(Action));
		if (Action >= PreventionNum && Action < PreventionNum + DamageNum)
			return CallBuildLike(GS, TEXT("RepairDamage"), Player, Action - PreventionNum, PreventionDataRow(Action));
		if (Action == PreventionActionInspect) return CallBuildLike(GS, TEXT("InspectDisasterPrevention"), Player, 0, NAME_None);
		return false;
	}
}
