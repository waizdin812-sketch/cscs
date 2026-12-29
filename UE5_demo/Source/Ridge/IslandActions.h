#pragma once
#include "CoreMinimal.h"
#include "ResidentPose.h"

// Real seconds. The island clock advances separately, including during rest.
class UProceduralMeshComponent;
namespace IslandActions
{
    enum class EUse { None, Car, Resident, Street, Pickup, Remains, Rest, Delivery, TaskPoint, Witness, PublicPhone };
    enum class EBeam { Off, Near, Far };
    // Short interactions are visual only. The inventory, door and quest code
    // remain the only owners of their effects, even when a gesture is interrupted.
    enum class EHands : uint8
    {
        None, Present, Take, Give, Search, Push, Pull, Knock, Reach, Speak, Sign, Card,
        Eat, Drink, Treat, Wrap, Adjust, Mend, Punch, Guard, Light, Booth, Car
    };
    struct FHands
    {
        EHands Cue=EHands::None;
        int Item=INDEX_NONE;
        int64 Carried=0;
        double Elapsed=0,Duration=0;
        FVector Target=FVector::ZeroVector;
        void Play(EHands Kind,double Seconds,int Object=INDEX_NONE,FVector Aim=FVector::ZeroVector)
        {
            Cue=Kind;Item=Object;Elapsed=0;Duration=Seconds;Target=Aim;
        }
        void Clear(){Play(EHands::None,0);}
        bool Active()const{return Cue!=EHands::None&&Elapsed<Duration;}
    };
    inline EBeam NextBeam(bool Lit,bool High)
    {
        if(!Lit)return EBeam::Near;
        return High?EBeam::Off:EBeam::Far;
    }
    inline bool RunRequested(bool Walk,bool Crouched,bool Aiming,bool InMenu)
    {
        return !Walk&&!Crouched&&!Aiming&&!InMenu;
    }
    struct FUseTarget
    {
        EUse Kind=EUse::None;
        int Index=INDEX_NONE;
        FString OwnerId;
        double Score=-1.;
        void Consider(EUse Candidate,int Slot,double Alignment,double Distance)
        {
            const double Rank=Alignment-Distance*.00035;
            if(Rank>Score){Kind=Candidate;Index=Slot;Score=Rank;}
        }
    };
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
        Energy=FMath::Clamp(Energy+Dt*(Run?-4.f:Moving?3.f:6.f),0.f,100.f);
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
        FHands Hands;
        double DoorPhase=0;
        FRotator EntryView=FRotator::ZeroRotator;
        bool Winded=false,Run=false,Follow=false,Visible=false,Committed=false;
        int Action=-1,Selected=0,Bed=-1,DamageMark=0,Side=-1;
        double Slept=0,Time=0,RestSeconds=0,Stride=0,ShowAt=0;
        int Transfer=0;
        FVector LastFeet=FVector::ZeroVector,Exit=FVector::ZeroVector,Focus=FVector::ZeroVector,Origin=FVector::ZeroVector;
        double Facing=0,Look=0;
        FDoor Doors[2];
        bool Busy()const{return Action>=0||Transfer!=0;}
        bool FirstPerson()const
        {
            if(Follow)return false;
            if(Transfer)return true;
            switch(Action)
            {
            case ResidentPose::Talk: case ResidentPose::Reach: case ResidentPose::Pickup:
            case ResidentPose::Repair: case ResidentPose::Strike: case ResidentPose::Cover:
            case ResidentPose::Bread:return true;
            default:return false;
            }
        }
    };
}

