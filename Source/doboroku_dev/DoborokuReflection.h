// Small reflection helpers for C++ code that reads / drives the Blueprint rules (GameState, PlayerState).
#pragma once

#include "CoreMinimal.h"
#include "UObject/UnrealType.h"

namespace DoborokuRefl
{
	inline bool GetBool(const UObject* O, FName N, bool Def = false)
	{
		if (O) if (const FBoolProperty* P = FindFProperty<FBoolProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		return Def;
	}
	inline int32 GetInt(const UObject* O, FName N, int32 Def = 0)
	{
		if (O) if (const FIntProperty* P = FindFProperty<FIntProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		return Def;
	}
	/** byte or enum property (Blueprint enums are FByteProperty or FEnumProperty) */
	inline double GetNumber(const UObject* O, FName N, double Def = 0.0)
	{
		const FNumericProperty* P = O ? CastField<FNumericProperty>(O->GetClass()->FindPropertyByName(N)) : nullptr;
		return !P ? Def : P->IsFloatingPoint() ? P->GetFloatingPointPropertyValue(P->ContainerPtrToValuePtr<void>(O)) : double(P->GetSignedIntPropertyValue(P->ContainerPtrToValuePtr<void>(O)));
	}
	inline int32 GetByte(const UObject* O, FName N, int32 Def = 0)
	{
		if (!O) return Def;
		if (const FByteProperty* P = FindFProperty<FByteProperty>(O->GetClass(), N)) return P->GetPropertyValue_InContainer(O);
		if (const FEnumProperty* P = FindFProperty<FEnumProperty>(O->GetClass(), N))
			return (int32)P->GetUnderlyingProperty()->GetSignedIntPropertyValue(P->ContainerPtrToValuePtr<void>(O));
		return Def;
	}
	inline UObject* GetObj(const UObject* O, FName N)
	{
		if (O) if (const FObjectPropertyBase* P = FindFProperty<FObjectPropertyBase>(O->GetClass(), N)) return P->GetObjectPropertyValue_InContainer(O);
		return nullptr;
	}
	/** Array<UserDefinedStruct>[Index].Field (bool); user struct fields are named "Field_<n>_<GUID>". */
	inline bool GetStructArrayBool(const UObject* O, FName ArrayName, int32 Index, const FString& Field, bool Def = false)
	{
		if (!O) return Def;
		const FArrayProperty* AP = FindFProperty<FArrayProperty>(O->GetClass(), ArrayName);
		const FStructProperty* SP = AP ? CastField<FStructProperty>(AP->Inner) : nullptr;
		if (!SP) return Def;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		if (!H.IsValidIndex(Index)) return Def;
		for (TFieldIterator<FProperty> It(SP->Struct); It; ++It)
		{
			// same match as before ("Field" or "Field_..."), without allocating a string per field per call
			FNameBuilder Nb(It->GetFName());
			const FStringView Nm = Nb.ToView();
			if (Nm.StartsWith(Field) && (Nm.Len() == Field.Len() || Nm[Field.Len()] == TEXT('_')))
				if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) return B->GetPropertyValue_InContainer(H.GetRawPtr(Index));
		}
		return Def;
	}
	inline TArray<UObject*> GetObjArray(const UObject* O, FName N)
	{
		TArray<UObject*> Out;
		const FArrayProperty* AP = O ? FindFProperty<FArrayProperty>(O->GetClass(), N) : nullptr;
		const FObjectPropertyBase* IP = AP ? CastField<FObjectPropertyBase>(AP->Inner) : nullptr;
		if (!IP) return Out;
		FScriptArrayHelper H(AP, AP->ContainerPtrToValuePtr<void>(O));
		for (int32 I = 0; I < H.Num(); ++I) Out.Add(IP->GetObjectPropertyValue(H.GetRawPtr(I)));
		return Out;
	}

	/** Calls a Blueprint function. Inputs are filled in order from Ints / Objs (by type); returns the first bool and
	 *  int outputs through OutBool / OutInt. */
	inline bool Call(UObject* O, FName Func, TArrayView<const int32> Ints = {}, TArrayView<UObject* const> Objs = {}, bool* OutBool = nullptr, int32* OutInt = nullptr)
	{
		if (!O) return false;
		UFunction* F = O->FindFunction(Func);
		if (!F) return false;
		uint8* Buf = static_cast<uint8*>(FMemory_Alloca(FMath::Max<int32>(F->ParmsSize, 1)));
		FMemory::Memzero(Buf, F->ParmsSize);
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->InitializeValue_InContainer(Buf);
		int32 IntI = 0, ObjI = 0;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm)) continue;
			if (const FIntProperty* IP = CastField<FIntProperty>(*It)) { if (Ints.IsValidIndex(IntI)) IP->SetPropertyValue_InContainer(Buf, Ints[IntI++]); }
			else if (const FObjectPropertyBase* OP = CastField<FObjectPropertyBase>(*It)) { if (Objs.IsValidIndex(ObjI)) OP->SetObjectPropertyValue_InContainer(Buf, Objs[ObjI++]); }
		}
		O->ProcessEvent(F, Buf);
		bool bGotB = false, bGotI = false;
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (!It->HasAnyPropertyFlags(CPF_OutParm | CPF_ReturnParm)) continue;
			if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { if (!bGotB && OutBool) *OutBool = B->GetPropertyValue_InContainer(Buf); bGotB = true; }
			else if (const FIntProperty* IP = CastField<FIntProperty>(*It)) { if (!bGotI && OutInt) *OutInt = IP->GetPropertyValue_InContainer(Buf); bGotI = true; }
		}
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) It->DestroyValue_InContainer(Buf);
		return true;
	}
}
