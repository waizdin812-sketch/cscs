#include "RidgeActions.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
const FString* ActionPath(const FString& Id)
{
    static const TMap<FName,FString> Entries = []()
    {
        TMap<FName,FString> Result;
        TArray<FString> Lines;
        if (!FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectContentDir()/TEXT("RidgeData/Actions.tsv"))))
        {
            UE_LOG(LogTemp,Warning,TEXT("RidgeData/Actions.tsv missing"));
            return Result;
        }
        for (const FString& Line : Lines)
        {
            FString Name, Path;
            if (Line.Split(TEXT("\t"),&Name,&Path) && Path.StartsWith(TEXT("/Game/")))
                Result.Add(FName(*Name),Path);
        }
        return Result;
    }();
    return Entries.Find(FName(*Id));
}

const FString* ViewPath(FName Weapon, bool Female, bool Detailed, const FString& Action)
{
    const FString Prefix = Weapon.ToString() + (Female ? TEXT(".1.") : TEXT(".0."));
    if (Detailed && ActionPath(Prefix + TEXT("HD.Mesh")))
        return ActionPath(Prefix + TEXT("HD.") + Action);
    return ActionPath(Prefix + Action);
}
}

UAnimSequence* URidgeActions::BodyAction(USkeletalMesh* CharacterMesh, FName Action, FName Variant)
{
    if (!CharacterMesh) return nullptr;
    const FString Id = TEXT("Body.") + Action.ToString();
    auto Try = [CharacterMesh](const FString& Key) -> UAnimSequence*
    {
        if (const FString* Path = ActionPath(Key))
        {
            UAnimSequence* Clip = LoadObject<UAnimSequence>(nullptr, **Path);
            if (Clip && Clip->GetSkeleton()==CharacterMesh->GetSkeleton()) return Clip;
        }
        return nullptr;
    };
    if (!Variant.IsNone())
        if (UAnimSequence* Clip = Try(Id + TEXT(".") + Variant.ToString())) return Clip;
    return Try(Id);
}

USkeletalMesh* URidgeActions::WeaponMesh(FName Weapon, bool Female, bool Detailed)
{
    const FString* Path = ViewPath(Weapon,Female,Detailed,TEXT("Mesh"));
    return Path ? LoadObject<USkeletalMesh>(nullptr,**Path) : nullptr;
}

UAnimSequence* URidgeActions::WeaponAction(FName Weapon, bool Female, bool Detailed, FName Action)
{
    const FString* Path = ViewPath(Weapon,Female,Detailed,Action.ToString());
    return Path ? LoadObject<UAnimSequence>(nullptr,**Path) : nullptr;
}
