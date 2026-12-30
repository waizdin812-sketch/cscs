#pragma once
#include "CoreMinimal.h"

// Time in seconds of actual movement. Like the air and rail services the
// observation wheel runs on the island clock (24 game seconds per second).
namespace CoastWheel
{
    constexpr int32 Seats=12;
    constexpr double Dwell=6.,Interval=15.,Period=Interval*Seats;
    constexpr double Radius=1121.6,Floor=-216.3,BoardHeight=-1337.9;

    inline double Wrap(double Seconds)
    {
        return Seconds-Period*FMath::FloorToDouble(Seconds/Period);
    }

    struct FFrame
    {
        int32 Slot=0;
        double Phase=0.,Angle=0.,Speed=0.,Acceleration=0.;

        bool Ready() const {return Phase<4.92;}
        double Wait() const {return Ready()?0.:Interval-Phase+.25;}
        int32 Bottom() const {return (Seats-Slot)%Seats;}
        double Cabin(int32 Index) const {return Angle+2.*UE_DOUBLE_PI*Index/Seats;}
        FVector Pin(double A) const {return FVector(-Radius*FMath::Sin(A),0.,-Radius*FMath::Cos(A));}
        double Swing(double A) const
        {
            // The hanging car follows apparent gravity. Acceleration is in
            // cm/s^2, positive rotation about Y takes its floor toward -X.
            const double Inward=Radius*Speed*Speed;
            const double Side=Inward*FMath::Sin(A)-Radius*Acceleration*FMath::Cos(A);
            const double Vertical=Inward*FMath::Cos(A)+Radius*Acceleration*FMath::Sin(A);
            return FMath::Atan2(Side,981.+Vertical);
        }
        FTransform Car(int32 Index) const
        {
            const double A=Cabin(Index);
            return FTransform(FQuat(FVector::RightVector,Swing(A)),Pin(A));
        }
    };

    inline FFrame Sample(double Seconds)
    {
        FFrame Frame;
        const double T=Wrap(Seconds);
        Frame.Slot=FMath::Clamp(FMath::FloorToInt32(T/Interval),0,Seats-1);
        Frame.Phase=T-Frame.Slot*Interval;
        constexpr double Length=Interval-Dwell;
        constexpr double Pitch=2.*UE_DOUBLE_PI/Seats;
        const double U=FMath::Clamp((Frame.Phase-Dwell)/Length,0.,1.);
        // Quintic easing gives a level, stationary boarding floor with
        // zero acceleration at both the start and the end of the dwell.
        const double Ease=U*U*U*(10.+U*(6.*U-15.));
        Frame.Angle=Pitch*(double(Frame.Slot)+Ease);
        Frame.Speed=Pitch*30.*U*U*(1.-U)*(1.-U)/Length;
        Frame.Acceleration=Pitch*60.*U*(1.-U)*(1.-2.*U)/(Length*Length);
        return Frame;
    }
}

