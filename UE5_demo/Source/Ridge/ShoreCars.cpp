#include "ShoreCars.h"
#include "Components/PrimitiveComponent.h"
#include "Components/BoxComponent.h"

void Isles::FCarView::DropParts()
{
    auto Remove=[](auto& Link)
    {
        if(Link.IsValid())Link->DestroyComponent();
        Link.Reset();
    };
    Remove(Shell);Remove(Hull);
    for(auto& P:FrontDoors)Remove(P);
    for(auto& P:Rims)Remove(P);
    Grade=-1;
}

Isles::FCarPose Isles::Journey(const FDirectory& Gazetteer,int32 Number,double Seconds)
{
    FCarPose Result;
    const double Clock=FMath::Fmod(Seconds,86400.);
    const bool Back=Clock>=Evening(Number);
    const int32 JourneyKey=Back?-Number:Number;
    const auto* Route=Gazetteer.Drives.Find(JourneyKey);
    const auto* Profile=Gazetteer.MotorTimes.Find(JourneyKey);
    const bool Timed=Route&&Profile&&Profile->Times.Num()>=2&&Profile->Times.Num()==Route->Nodes.Num();
    const double Since=Clock-(Back?Evening(Number):Morning(Number));
    // In-world time runs at 24:1. Keep the driver visible while the door
    // opens and closes. Ease into the road and reverse into the final spot.
    constexpr double TransferSeconds=2.43*24.;
    const double D=Route?Route->Length():0.;
    const double Cruise=Number/100==1?10.28:4.27;
    const double Duration=(Timed?Profile->Times.Last().At:D/Cruise+3.5)*24.;
    const double End=TransferSeconds*2.+Duration;
    const bool Reached=Since>=End;
    const bool Working=Back?!Reached:Reached;
    const int32 Bay=(Working?860000:850000)+Number;
    const FSite* Slot=Gazetteer.Find(Bay);
    if(Slot)
    {
        Result.Feet=Slot->Door;Result.Yaw=Slot->Facing;Result.Park=Bay;
    }
    if(!Route||Since<0.||Reached)return Result;
    Result.Driving=true;
    Result.Transfer=FMath::Clamp(FMath::Min(Since,End-Since)/TransferSeconds,0.,1.);
    const double T=FMath::Clamp((Since-TransferSeconds)/Duration,0.,1.);
    if(Timed)
    {
        Result.Course=JourneyKey;
        Result.DriveTime=T*Duration/24.;
        Result.Travel=Profile->Distance(*Route,Result.DriveTime);
    }
    else
    {
        // Preserve the original interpolation for sparse legacy routes.
        const double Ramp=FMath::Min(.28,1.75*24./Duration);
        const double Blend=T<Ramp?T*T/(2.*Ramp):(T>1.-Ramp?1.-Ramp-(1.-T)*(1.-T)/(2.*Ramp):T-.5*Ramp);
        Result.Travel=D*Blend/(1.-Ramp);
    }
    Route->Pose(Result.Travel,Result.Feet,Result.Yaw);
    Result.Park=T<=0.?(Back?860000:850000)+Number:T>=1.?(Back?850000:860000)+Number:0;
    FVector A,B;
    double A0=0.,B0=0.;
    Route->Pose(Result.Travel-1.51,A,A0);
    Route->Pose(Result.Travel+1.51,B,B0);
    const double Turn=FMath::FindDeltaAngleDegrees(A0,B0);
    const FVector Forward=FRotator(0.,Result.Yaw,0.).Vector();
    const double Sign=FVector::DotProduct(Forward,B-A)<0.?-1.:1.;
    Result.Pitch=FMath::Clamp((B-A).Rotation().Pitch*Sign,-12.,12.);
    Result.Steering=FMath::Clamp(Sign*Turn,-34.,34.);
    return Result;
}
