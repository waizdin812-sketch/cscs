#pragma once
#include "CoreMinimal.h"

namespace Isles
{
    // Metres in the authored survey. The only conversions to centimetres
    // are at the actor, navigation, profile and line-trace boundaries.
    struct FSite
    {
        int32 Code=0, Ward=0, Storey=0;
        FString Use,Title,Tags;
        FVector Door=FVector::ZeroVector;
        double Facing=0., Opens=0., Closes=24.;
        FVector At(double U=0.,double V=0.,double H=0.) const
        {
            return Door+FRotator(0.,Facing,0.).RotateVector(FVector(U,V,H));
        }
        bool Open(double Seconds) const
        {
            const double Hour=FMath::Fmod(Seconds/3600.,24.);
            return Opens<=Closes?Hour>=Opens&&Hour<Closes:Hour>=Opens||Hour<Closes;
        }
    };
    struct FChamber
    {
        int32 Index=0;
        FString Name;
        FBox2D Bounds=FBox2D(ForceInit);
        uint32 Flag() const {return 1u<<uint32(Index);}
    };
    struct FDivider
    {
        FVector2D A=FVector2D::ZeroVector,B=FVector2D::ZeroVector;
        uint32 Visible=0;
        int32 Passage=0;
    };
    struct FCellar
    {
        int32 Key=0,Ward=0,Capacity=0;
        FString Name;
        FVector Paving=FVector::ZeroVector;
        double Depth=0.,Width=0.,Length=0.;
        TArray<FChamber> Rooms;
        TArray<FDivider> Walls;
        TArray<FVector> Trail;
        bool Near(double X,double Y) const
        {
            return FMath::Abs(Paving.X-X)<12.1&&FMath::Abs(Paving.Y-Y)<8.1;
        }
        const FChamber* Chamber(FVector Feet) const
        {
            if(!Near(Feet.X,Feet.Y)||Feet.Z>Paving.Z-.20||Feet.Z<Paving.Z-Depth-1.2)return nullptr;
            const FVector2D Local(Feet-Paving);
            return Rooms.FindByPredicate([&](const FChamber& Space)
            {
                const auto& Outline=Space.Bounds;
                return Local.X>=Outline.Min.X&&Local.X<=Outline.Max.X&&Local.Y>=Outline.Min.Y&&Local.Y<=Outline.Max.Y;
            });
        }
    };
    struct FDirectory
    {
        TArray<FSite> Addresses;
        TMap<int32,int32> Index;
        TArray<FCellar> Cellars;
        // Public basements use ordinary addresses and circulation. They
        // never participate in secret-room exploration or local crime.
        struct FBelowGrade
        {
            FBox2D Limits=FBox2D(ForceInit);
            double Level=0.;
        };
        TArray<FBelowGrade> PublicFloors;
        bool Import(const FString& Source);
        const FSite* Find(int32 Code) const
        {
            const int32* K=Index.Find(Code);
            return K?&Addresses[*K]:nullptr;
        }
        const FCellar* Underground(FVector Feet) const
        {
            return Cellars.FindByPredicate([&](const FCellar& Vault){return Vault.Chamber(Feet)!=nullptr;});
        }
        double Excavate(double X,double Y,double Land) const
        {
            for(const auto& Cell:Cellars)
                if(Cell.Near(X,Y))return FMath::Min(Land,Cell.Paving.Z-Cell.Depth-1.33);
            for(const auto& Site:PublicFloors)
                if(Site.Limits.IsInsideOrOn(FVector2D(X,Y)))return FMath::Min(Land,Site.Level);
            return Land;
        }
    };
}
