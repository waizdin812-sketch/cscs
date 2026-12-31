#pragma once

#include "CoreMinimal.h"

// The forecast is a function of the saved island seed, island seconds and
// position (metres). No loaded player, wall clock, or render tick is needed.
namespace IslandClimate
{
    struct FReading
    {
        float Celsius=0.f, Cloud=0.f, Fog=0.f, Rain=0.f, Snow=0.f;
        float Wind=0.f, Azimuth=0.f;
        int32 Front() const;
        const TCHAR* Description() const;
    };
    struct FCover
    {
        float DepthCm=0.f, Water=0.f;
        float Mask() const { return FMath::SmoothStep(.12f,6.f,DepthCm); }
    };
    FReading At(const FVector& Metres,double Seconds,int32 Seed);
    FCover Ground(const FVector& Metres,double Seconds,int32 Seed,float Insolation=1.f);
}
