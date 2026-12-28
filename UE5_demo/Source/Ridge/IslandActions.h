#pragma once
#include "CoreMinimal.h"
#include "ResidentPose.h"

// Real seconds. The island clock advances separately, including during rest.
class UProceduralMeshComponent;
namespace IslandActions
{
    constexpr int Samples=73;
    constexpr double Seconds=2.4;
    struct FTransfer
    {
        double Phase,Open,Slide,Turn;
        int Frame;
        FTransfer(double Progress,int Side)
        {
            Phase=FMath::Clamp(Progress,0.,1.);
            Open=FMath::SmoothStep(.11,.31,Phase)*(1.-FMath::SmoothStep(.76,.94,Phase));
            Slide=FMath::SmoothStep(.30,.77,Phase);
            Turn=FMath::SmoothStep(.20,.65,Phase);
            Frame=(Side>0?Samples:0)+FMath::RoundToInt(Phase*(Samples-1));
        }
        FVector At(const FVector& Outside,const FVector& Seat)const
        {
            return FMath::Lerp(Outside,Seat,Slide);
        }
    };
    inline float Nutrition(int Food,int Boost)
    {
        return Boost>0?float(Boost):Food>0?FMath::Max(5.f,Food*.5f):0.f;
    }
    inline bool Exert(float& Energy,bool& Winded,bool WantsRun,bool Moving,float Dt)
    {
        if(Energy<=0)Winded=true;
        if(Energy>=20.f)Winded=false;
        const bool Run=Moving&&WantsRun&&!Winded;
        Energy=FMath::Clamp(Energy+Dt*(Run?-12.f:Moving?3.f:6.f),0.f,100.f);
        if(Energy<=0)Winded=true;
        return Run&&!Winded;
    }
    inline float Restored(float Energy,double Hours)
    {
        return FMath::Clamp(Energy+float(Hours*50.),0.f,100.f);
    }
    struct FDoor
    {
        TWeakObjectPtr<UProceduralMeshComponent> Leaf;
        bool Prepared=false;
        float Last=0;
    };
    struct FPlayer
    {
        bool Winded=false,Run=false,Follow=false,Visible=false,Hotel=false,Committed=false;
        int Action=-1,Selected=0,Bed=-1,DamageMark=0,Side=-1;
        double Slept=0,Time=0,RestSeconds=0,Stride=0,ShowAt=0;
        int Transfer=0;
        FVector LastFeet=FVector::ZeroVector,Exit=FVector::ZeroVector,Focus=FVector::ZeroVector,Origin=FVector::ZeroVector;
        double Facing=0,Look=0;
        FDoor Doors[2];
        bool Busy()const{return Action>=0||Transfer!=0;}
    };
}

