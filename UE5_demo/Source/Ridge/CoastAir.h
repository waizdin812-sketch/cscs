#pragma once
#include "CoreMinimal.h"

// Gate and cabin positions are in UE centimetres. Timetable seconds run
// on the same clock as M1, including when waiting or resuming a game.
namespace CoastAir
{
    struct FGate
    {
        FVector Feet=FVector::ZeroVector;
        double Yaw=0.,Dwell=0.,Touchdown=0.;
    };
    struct FTrip
    {
        FVector At=FVector::ZeroVector;
        FRotator Attitude=FRotator::ZeroRotator;
        double Speed=0.,Throttle=0.,Flaps=0.,Door=0.;
        double Seconds=0.,Spin=0.,Wheel=0.;
        int32 Stage=0,Leg=0;
        FVector Local(double X,double Y,double Z) const
        {
            return At+Attitude.RotateVector(FVector(X,Y,Z)*100.);
        }
    };
    struct FSchedule
    {
        static constexpr int32 Period=270,Frequency=10,Frames=2*Period*Frequency;
        TArray<FTrip> Samples;
        FGate Gates[2];
        bool Operational() const { return Samples.Num()==Frames; }
        bool Load(const FString& Root,uint32 RegionCRC);
        FTrip Sample(double Time) const;
        static const TCHAR* Name(int32 Which){return Which==0?TEXT("北湾机场"):TEXT("西汀机场");}
    };
}
