#pragma once
#include "CoreMinimal.h"

// All distances in centimetres. Use the actual wheelbase and tread of
// the chosen car. Point order is front left, front right, rear left, rear right.
namespace StreetContact
{
struct FPatch
{
    FVector Shoe[4]={};
    FVector Support[4]={};
    double Lift=0.,Pitch=0.,Roll=0.;

    template<typename FSurface>
    bool Measure(const FVector& Centre,const FRotator& Pose,double Front,double Rear,double Track,FSurface&& Surface)
    {
        if(Front<45.||Rear>-45.||Track<32.)return false;
        const FQuat Facing=Pose.Quaternion();
        double D[4]={};
        for(int32 I=0;I<4;++I)
        {
            Shoe[I]=FVector(I<2?Front:Rear,I%2?Track:-Track,0.);
            const FVector Foot=Centre+Facing.RotateVector(Shoe[I]);
            double RoadZ=0.;
            if(!Surface(Foot,RoadZ))return false;
            D[I]=RoadZ-Foot.Z;
            if(!FMath::IsFinite(D[I])||FMath::Abs(D[I])>42.)return false;
            Support[I]=FVector(Foot.X,Foot.Y,RoadZ);
        }
        // A single tyre on top of a post, or one wheel over the edge
        // of the bridge, cannot describe the plane supporting the car.
        if(FMath::Abs(D[0]-D[1]-D[2]+D[3])>39.)return false;
        const double Nose=(D[0]+D[1])*.5,Tail=(D[2]+D[3])*.5;
        const double Bank=(D[0]+D[2]-D[1]-D[3])*.5;
        const double Base=Front-Rear;
        // The body origin need not be halfway between the axles.
        Lift=FMath::Clamp((Tail*Front-Nose*Rear)/Base,-26.,26.);
        Pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Nose-Tail,Base)),-5.7,5.7);
        Roll=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Bank,2.*Track)),-5.2,5.2);
        return true;
    }

    double Travel(int32 I,const FVector& Centre,const FQuat& Facing)const
    {
        return FMath::Clamp(Facing.UnrotateVector(Support[I]-Centre).Z,-8.5,8.5);
    }
};
}
