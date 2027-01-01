#pragma once

#include "CoreMinimal.h"

// The forecast is a function of the saved island seed, island seconds and
// position (metres). No loaded player, wall clock, or render tick is needed.
namespace IslandClimate
{
    // Stable across streaming and saves. Keep two circuits on for night shifts.
    inline int32 RoomCircuit(int32 PageOffset)
    {
        return int32((uint32(PageOffset)*2654435761u)>>28);
    }
    // The first sixteen circuits retain their original residential programme.
    // A public building may supply its opening interval separately on a
    // diffuser page. The low byte contains unrelated geometry flags.
    constexpr int32 ServiceLightFlag=1<<23;
    constexpr int32 CircuitSlots=1024;
    inline uint16 ServiceCircuit(int32 Flags)
    {
        if((Flags&ServiceLightFlag)==0)return 0;
        const int32 Begins=(Flags>>8)&31;
        const int32 Ends=(Flags>>13)&31;
        if(Begins>=24||Ends>24||Begins==Ends)return 0;
        return uint16(16+Begins*25+Ends);
    }
    inline float RoomPower(int32 Circuit,double LocalHour)
    {
        if(Circuit>=16)
        {
            const int32 Begins=(Circuit-16)/25;
            const int32 Ends=(Circuit-16)%25;
            const double Span=double(Ends>Begins?Ends-Begins:Ends+24-Begins);
            if(Span>=24.)return 1.f;
            // Evening shifts can run across midnight. Staff turn up before
            // opening. Leave a low path light after the last customer.
            const double At=FMath::Fmod(LocalHour-double(Begins)+24.,24.);
            const double Closing=1.-FMath::SmoothStep(Span+.18,Span+.47,At);
            const double Opening=FMath::SmoothStep(23.54,23.86,At);
            return float(.147+.853*FMath::Max(Closing,Opening));
        }
        if(Circuit<2)return 1.f;
        const double OffAt=19.75+(Circuit-2)*.25;
        const double OnAt=5.45+(Circuit%5)*.27;
        return float(FMath::SmoothStep(OnAt,OnAt+.18,LocalHour)*
            (1.-FMath::SmoothStep(OffAt,OffAt+.18,LocalHour)));
    }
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
