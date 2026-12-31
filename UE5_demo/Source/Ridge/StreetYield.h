#pragma once
#include "CoreMinimal.h"

// Drivers only see the obstacle in front of them, so four polite cars can wait
// for each other forever. Keep the "who waits for whom" graph and let exactly
// one member of a closed loop move. Pure functions, shared with the tests.
namespace StreetYield
{
constexpr double Patience=1.4;   // Real seconds before a stop counts as a wait.
constexpr double Turn=6.;        // How long one driver of a loop keeps priority.
constexpr double MaxShift=290.;  // Widest swing around an obstacle, in cm.

// The driver allowed to go first when Self is part of (or queued behind) a
// closed loop. Round moves the priority on if the first choice stays boxed in.
inline int Leader(int Self,const TMap<int,int>& Waiting,int Round=0)
{
    TArray<int,TInlineAllocator<32>> Chain;
    int At=Self;
    while(At>=0&&Chain.Num()<96)
    {
        const int Seen=Chain.Find(At);
        if(Seen!=INDEX_NONE)
        {
            TArray<int,TInlineAllocator<32>> Loop;
            for(int J=Seen;J<Chain.Num();++J)Loop.Add(Chain[J]);
            Loop.Sort();
            return Loop[FMath::Max(0,Round)%Loop.Num()];
        }
        Chain.Add(At);
        const int* Next=Waiting.Find(At);
        At=Next?*Next:INDEX_NONE;
    }
    return INDEX_NONE;
}

// Smallest sideways offsets which clear an obstacle centred Lateral cm from
// the lane. Half is the obstacle's half width across this lane.
inline void Sides(double Lateral,double Half,double Out[2])
{
    const double A=Lateral-Half-118.,B=Lateral+Half+118.;
    const bool First=FMath::Abs(A)<=FMath::Abs(B);
    Out[0]=First?A:B;Out[1]=First?B:A;
}
}
