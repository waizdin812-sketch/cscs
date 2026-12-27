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

    bool IsFrontier() const { return Expansion && !Weapon.Key.ToString().StartsWith(TEXT("uni_")); }
    const FRidgeHeritage* MotionSource() const
    {
        return Weapon.Key==TEXT("type97") ? Find(TEXT("type38")) : this;
    }
    bool IsRevival() const { return Weapon.Key==TEXT("type38") || Weapon.Key==TEXT("zb26"); }

    FString Directory() const
    {
        if(IsFrontier())return TEXT("/Game/CSCS/Frontier/");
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
        if(Variant)return Variant->Rig;
        const auto* Classic=RidgeArmory().FindByPredicate([Id](const FRidgeWeapon& W){return W.Key==Id;});
        if(Classic && Classic->Group>0 && Classic->Group<6)
        {
            static const TSet<FName> Direct={TEXT("m4a1"),TEXT("awp"),TEXT("m3"),TEXT("xm1014"),TEXT("mp5navy"),TEXT("p90"),TEXT("ak47"),TEXT("aug"),TEXT("scout"),TEXT("m249"),TEXT("mg3")};
            if(!Direct.Contains(Id))
            {
                static const TCHAR* Templates[]={TEXT("usp"),TEXT("m3"),TEXT("mp5navy"),TEXT("m4a1"),TEXT("awp"),TEXT("m249")};
                return FName(Templates[Classic->Group]);
            }
        }
        return Id;
    }
};

