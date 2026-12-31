#pragma once
#include "IslandDirectory.h"

class UPrimitiveComponent;
namespace Isles
{
    // Indices are the six showroom variants. Inventory, aiming and first
    // person animations always use the real keys from the game's armory.
    inline constexpr const TCHAR* RangeKeys[]={
        TEXT("glock18"),TEXT("usp"),TEXT("uni_m1911a1"),TEXT("uni_uzi"),TEXT("mp5navy"),TEXT("uni_thompson")
    };
    inline constexpr const TCHAR* Drills[]={TEXT("定点十环"),TEXT("横移练习"),TEXT("限时十发")};
    constexpr int32 GunCount=UE_ARRAY_COUNT(RangeKeys);
    inline const TCHAR* RangeLabel(int32 Choice)
    {
        constexpr const TCHAR* Titles[]={
            TEXT("紧凑手枪  G18"),TEXT("全尺寸手枪  USP"),TEXT("复古手枪  M1911A1"),
            TEXT("短冲锋枪  UZI"),TEXT("标准冲锋枪  MP5"),TEXT("复古冲锋枪  THOMPSON")};
        return Choice>=0&&Choice<GunCount?Titles[Choice]:TEXT("");
    }
    struct FPractice
    {
        // Loans only live in the view controller. No temporary backpack
        // item or price change can escape through an intervening autosave.
        int32 Shop=0,Place=0,Choice=0,Mode=0,Loan=0,PriorSlot=0,LoanSlot=0,StoredRounds=0,StoredReserve=0,StoredCap=0;
        float StoredInterval=0;
        FName StoredModel;
        int32 Shots=0,Score=0,Last=0;
        TArray<FVector2D> Marks;
        TArray<TWeakObjectPtr<UPrimitiveComponent>> Holes;
        double Time=0.,Remaining=0.,Reel=-1.;
        bool Open=false,AtLine=false,NewRecord=false;
        TWeakObjectPtr<UPrimitiveComponent> Paper;
        FVector Surface=FVector::ZeroVector;
        bool Active() const {return Loan!=0;}
        int32 Card() const {return 100*(Place-9010)+Mode*10+Choice;}
        static FVector Reference(const FSite& Centre)
        {
            return Centre.At(9.42);
        }
        static bool Inside(const FSite& Centre,const FVector& Shoes)
        {
            const FVector Delta=Shoes-Reference(Centre);
            return FMath::Abs(Delta.X)<=.797&&FMath::Abs(Delta.Y)<.777&&FMath::Abs(Delta.Z)<.61;
        }
        static int32 Points(FVector2D Offset)
        {
            const double Radius=Offset.Size();
            return Radius>.42?0:FMath::Clamp(10-FMath::FloorToInt32(Radius/.042),1,10);
        }
        static bool Plane(const FVector& Start,const FVector& Forward,const FVector& Centre,FVector2D& Offset)
        {
            if(Forward.Y<.80||Start.Y>=Centre.Y)return false;
            const double Length=(Centre.Y-Start.Y)/Forward.Y;
            const FVector Relative=Start+Forward*Length-Centre;
            Offset={Relative.X,Relative.Z};
            return FMath::Abs(Relative.X)<250.&&FMath::Abs(Relative.Z)<180.;
        }
    };
}
