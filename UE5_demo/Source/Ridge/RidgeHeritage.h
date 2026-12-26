#pragma once
#include "RidgeLobby.h"

// Cosmetic first-person variants. Their animations use the listed hand skeleton.
// Timing is in frames at 30 Hz, in the same timeline as the imported sequences.
struct FRidgeCuePoint
{
    int Frame;
    FName Sound;
};
struct FRidgeHeritage
{
    FRidgeWeapon Weapon;
    FName Rig;
    FVector Tip;
    float SightHeight;
    int ReloadFrames;
    bool Automatic;
    FName Report;
    TArray<FRidgeCuePoint> Magazine, Cycle;

    bool Expansion=false;
    TArray<FRidgeCuePoint> Draw;

    bool IsRevival() const { return Weapon.Key==TEXT("type38") || Weapon.Key==TEXT("zb26"); }

    FString Directory() const
    {
        if(IsRevival())return TEXT("/Game/CSCS/Revival/");
        return Expansion ? TEXT("/Game/CSCS/Expansion/") : TEXT("/Game/CSCS/Heritage/");
    }

    FString Asset(bool Female) const
    {
        return Directory()+FString::Printf(TEXT("SK_%s_%d"),*Weapon.Key.ToString().ToLower(),int(Female));
    }
    static const TArray<FRidgeHeritage>& All();
    static const FRidgeHeritage* Find(FName Id)
    {
        return All().FindByPredicate([Id](const auto& Entry){ return Entry.Weapon.Key==Id; });
    }
    static FName GripKey(FName Id)
    {
        const auto* Variant=Find(Id);
        return Variant?Variant->Rig:Id;
    }
};

