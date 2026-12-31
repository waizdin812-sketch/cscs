#pragma once
#include "FiveIsles.h"
#include "IslandFerries.h"

namespace Isles
{
    // Immutable after loading. The old one-metre graph continues to handle
    // the centre's narrow passages. Long journeys use a four-metre survey.
    class FNetwork
    {
        TArray<uint8> Walk;
        TBitArray<> Centre,Airfield;
        TArray<FIntPoint> Landings;
        TMap<int32,int32> Quays;
        static int32 Key(FVector2D Cm);
        static FVector2D Point(int32 Index);
        int32 Nearest(FVector2D Where) const;
    public:
        using FFinePath=TArray<FVector2D>(*)(const TArray<uint8>&,FVector2D,FVector2D);
        bool Build(const FWorld& Land,const TArray<uint8>& Streets);
        bool SeaTransfer(FVector2D Begin,FVector2D Finish) const;
        TArray<FVector2D> Plan(const TArray<uint8>& Streets,FVector2D Begin,FVector2D Finish,
            double Clock,bool Driving,FFinePath Fine,bool LandOnly=false) const;
    };
    using FPlanRef=TSharedPtr<const FNetwork,ESPMode::ThreadSafe>;
    int32 Pier(const FVector& Cm,double Reach=6.);
    int32 Sailing(FVector2D FromCm,FVector2D ToCm);
}

