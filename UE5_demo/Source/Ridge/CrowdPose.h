#pragma once
#include "CoreMinimal.h"

// Game thread only. Give deferred bodies first claim next frame. Rotate
// priority by age so iteration order cannot starve the back of the crowd.
struct FCrowdPoseBudget
{
    static constexpr int32 Limit=8;
    uint64 FrameNumber=0;
    int32 Used=0,Waiting[16]={},Priority=0,Reserved=0;

    bool Allow(uint64 TickNumber,uint8& Delay,bool Immediate)
    {
        if(TickNumber!=FrameNumber)
        {
            FrameNumber=TickNumber;
            Used=Reserved=Priority=0;
            for(int32 I=15;I>0;--I)
            {
                if(Reserved<Limit&&Waiting[I]){Priority=I;Reserved+=Waiting[I];}
                Waiting[I]=0;
            }
            Reserved=FMath::Min(Reserved,Limit);
        }
        const bool Due=Delay>=Priority;
        if(Due&&Reserved>0)--Reserved;
        if(Immediate||Delay>=15||Used+Reserved<Limit)
        {
            if(!Immediate)++Used;
            Delay=0;
            return true;
        }
        ++Delay;
        ++Waiting[Delay];
        return false;
    }
};
