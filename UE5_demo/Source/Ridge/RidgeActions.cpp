#include "RidgeActions.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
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
    // Some entries advertise a Surface63 mesh that was never shipped.
    // Resolve the same detail tier for both the model and its animations.
    // Package lookup works with loose assets and cooked containers.
    if (Detailed)
    {
        const FString* DetailMesh = ActionPath(Prefix + TEXT("HD.Mesh"));
        if (DetailMesh && FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(*DetailMesh)))
            if (const FString* DetailPath = ActionPath(Prefix + TEXT("HD.") + Action))
                return DetailPath;
    }
    return ActionPath(Prefix + Action);
}
}

UAnimSequence* URidgeActions::BodyClip(FName Action)
{
    const FString* Path = ActionPath(TEXT("Body.") + Action.ToString());
    return Path ? LoadObject<UAnimSequence>(nullptr, **Path) : nullptr;
}

UAnimSequence* URidgeActions::BodyAction(USkeletalMesh* CharacterMesh, FName Action, FName Variant)
{
    if (!CharacterMesh) return nullptr;
    auto Try = [CharacterMesh](FName Key) -> UAnimSequence*
    {
        UAnimSequence* Clip = URidgeActions::BodyClip(Key);
        return Clip && Clip->GetSkeleton()==CharacterMesh->GetSkeleton() ? Clip : nullptr;
    };
    if (!Variant.IsNone())
        if (UAnimSequence* Clip = Try(FName(*(Action.ToString() + TEXT(".") + Variant.ToString())))) return Clip;
    return Try(Action);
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
