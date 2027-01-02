#pragma once
#include "CoreMinimal.h"
#include "ResidentPose.h"

// Real seconds. The island clock advances separately, including during rest.
class UProceduralMeshComponent;
class UStaticMeshComponent;
namespace IslandActions
{
    enum class EUse { None, Car, Resident, Street, Pickup, Remains, Rest, Delivery, TaskPoint, Witness, PublicPhone, Ride };
    enum class EBeam { Off, Near, Far };
    // Short interactions are visual only. The inventory, door and quest code
    // remain the only owners of their effects, even when a gesture is interrupted.
    enum class EHands : uint8
    {
        None, Present, Stow, Take, Give, Search, Push, Pull, Knock, Reach, Speak, Sign, Card,
        Eat, Drink, Treat, Wrap, Adjust, Mend, Punch, Guard, Light, Booth, Car,
        Squat, Sit, SeatedRest, SeatedTalk, Sleep, Type, Computer, Hail, Button, Board, Alight, Brace, Down, Unfasten
    };
    // The selection, camera and pose must agree. A clip with no arm track
    // continues to use its full-body animation instead of a generic reach.
    struct FLifeChoice
    {
        int Clip;
        EHands Gesture;
        const TCHAR* Label;
    };
    inline constexpr FLifeChoice LifeChoices[]={
        {ResidentPose::Talk,EHands::Speak,TEXT("交谈")},
        {ResidentPose::Reach,EHands::Reach,TEXT("向前探手")},
        {ResidentPose::Pickup,EHands::Take,TEXT("拾取")},
        {ResidentPose::Repair,EHands::Mend,TEXT("检修")},
        {ResidentPose::SquatCycle,EHands::Squat,TEXT("蹲下起身")},
        {ResidentPose::SeatConversation,EHands::SeatedTalk,TEXT("入座交谈")},
        {ResidentPose::SeatRest,EHands::SeatedRest,TEXT("坐姿")},
        {ResidentPose::Cover,EHands::Guard,TEXT("掩护")},
        {ResidentPose::RestCycle,EHands::Sleep,TEXT("床边睡觉")},
        {100,EHands::Type,TEXT("键盘办公")},
        {101,EHands::Computer,TEXT("使用电脑")},
        {112,EHands::SeatedTalk,TEXT("坐姿交谈")},
        {ResidentPose::Strike,EHands::Punch,TEXT("挥拳")},
        {ResidentPose::Seated,EHands::Sit,TEXT("坐下")},
        {ResidentPose::SeatChat,EHands::SeatedTalk,TEXT("坐着聊天")}
    };
    inline EHands LifeGesture(int Clip)
    {
        if(Clip==ResidentPose::Bread)return EHands::Eat;
        for(const auto& Entry:LifeChoices)if(Entry.Clip==Clip)return Entry.Gesture;
        return EHands::None;
    }
    // Time along the three different-length mattress clips. The turn and
    // brace include a short pause either side of the actual sleep window.
    struct FBedTrack
    {
        double Phase=0;
        int Side=0;
        void Sample(double Time,double Down,double Wake,double End,int Mirror)
        {
            Side=Mirror==2?0:Mirror==0?1:-1;
            Phase=Time<Down?Time/Down:Time<Wake?1.+(Time-Down)/(Wake-Down):
                2.+FMath::Clamp((Time-Wake)/(End-Wake),0.,1.);
        }
        double Recline()const
        {
            return FMath::SmoothStep(.53,.88,Phase)*(1.-FMath::SmoothStep(2.12,2.47,Phase));
        }
        double Turn()const
        {
            return FMath::SmoothStep(.38,.79,Phase)*(1.-FMath::SmoothStep(2.19,2.62,Phase));
        }
    };

    // Both rigs and the positional sound share the same contact times.
    // Negative digits are right-handed, 1 is the index and 4 the pinky.
    struct FStroke { double Time; int Digit; };
    inline TConstArrayView<FStroke> Strokes(EHands Gesture)
    {
        static constexpr FStroke Typing[]={{.86,1},{1.03,-2},{1.22,3},{1.37,-1},{1.54,2},{1.82,-3},
            {2.01,-2},{2.18,1},{2.40,4},{2.58,-1},{2.97,2},{3.14,-3},{3.33,1},{3.50,-4},{3.72,-1}};
        static constexpr FStroke Pointing[]={{1.04,-1},{1.25,-1},{1.89,2},{2.25,-2},{2.69,1},
            {3.32,-1},{3.97,4},{4.22,-1}};
        if(Gesture==EHands::Type)return MakeArrayView(Typing);
        if(Gesture==EHands::Computer)return MakeArrayView(Pointing);
        return {};
    }
    inline double Pressure(double Time,double At)
    {
        return FMath::SmoothStep(At-.104,At-.018,Time)*(1.-FMath::SmoothStep(At+.026,At+.146,Time));
    }
    struct FHands
    {
        EHands Cue=EHands::None;
        bool SignAfterHandoff=false;
        int Item=INDEX_NONE;
        int64 Carried=0;
        double Elapsed=0,Duration=0;
        FVector Target=FVector::ZeroVector;
        TWeakObjectPtr<UStaticMeshComponent> Leaf;
        TOptional<FTransform> GroundPose;
        TWeakObjectPtr<UProceduralMeshComponent> Placed;
        void Play(EHands Kind,double Seconds,int Object=INDEX_NONE,FVector Aim=FVector::ZeroVector)
        {
            Cue=Kind;Item=Object;Elapsed=0;Duration=Seconds;Target=Aim;Leaf.Reset();
            GroundPose.Reset();Placed.Reset();SignAfterHandoff=false;
        }
        void PickUp(int Object,const FTransform& Origin)
        {
            Play(EHands::Take,1.26,Object);
            GroundPose=Origin;
        }
        void HandOverDelivery()
        {
            Play(EHands::Give,1.24,0);
            SignAfterHandoff=true;
        }
        void Clear(){Play(EHands::None,0);}
        bool Active()const{return Cue!=EHands::None&&Elapsed<Duration;}
        void FinishGesture()
        {
            if(Cue==EHands::None||Active())return;
            if(SignAfterHandoff)Play(EHands::Sign,1.27);
            else Clear();
        }
    };
    // A prompt can consume F even while the doors are locked. Only animate
    // a ride after the passenger or lift state has actually changed.
    struct FTransitView
    {
        bool Riding=false,Alight=false;
        double Height=0.;
        EHands Change(const FTransitView& Now,bool Used)const
        {
            if(Riding!=Now.Riding)return Now.Riding?EHands::Board:EHands::Alight;
            if(Used&&(Alight!=Now.Alight||(!Riding&&FMath::Abs(Height-Now.Height)>180.)))return EHands::Button;
            return EHands::None;
        }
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
        static constexpr double TakeWheel=.90;
        static FVector Hinge(int Side){return {82,Side*91.,0};}
        static FRotator Rotation(int Side,double Fraction){return FRotator(0,-Side*56.*Fraction,0);}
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
        FVector Handle(int Side)const
        {
            // The saloon's handle spans [-10.4,4.8] along its door at Z=80.8.
            const FVector Pivot=Hinge(Side);
            return Pivot+Rotation(Side,Open).RotateVector(FVector(-2.8,Side*96.3,80.8)-Pivot);
        }
        // The first person cabin is centred on the driver's seat. Mirror the
        // short return panel for an approach from the passenger side.
        FTransform Trim(int Side)const
        {
            return FTransform(Rotation(Side,Open),FVector(80,-38.+Side*49.,0),FVector(1,-double(Side),1));
        }
        static FVector Rail(){return {-31,16,90};}
    };
    // Side entry on the inter-island bodies. A city bay and a village
    // bay start at different offsets from the driver's seat. Keep both
    // surveyed endpoints, with one continuous path around the door edge.
    struct FDriverDoor
    {
        static constexpr double Angle=71.;
        static double Open(double T)
        {
            return FMath::SmoothStep(.157,.367,T)*(1.-FMath::SmoothStep(.85,.998,T));
        }
        static int32 Sample(const FTransfer& Motion)
        {
            // Finish drawing the hand in before the door shuts. Preserve
            // the full seated hold on either side of the driving interval.
            const double Lead=5.*FMath::SmoothStep(.75,.853,Motion.Phase);
            return FMath::Min(Samples-1,FMath::RoundToInt(Motion.Phase*(Samples-1)+Lead));
        }
        // Height of the door pull changes with body style. Let the
        // driver lean in while reaching for it, and straighten before
        // the door swings past. Both directions use the same motion.
        static double Lean(const FTransfer& Motion,int32 Style)
        {
            constexpr double Degrees[8]={13.,15.,7.,15.,13.,0.,0.,3.};
            if(Style<0||Style>=8)return 0.;
            return FMath::DegreesToRadians(Degrees[Style])*FMath::SmoothStep(0.,.113,Motion.Phase)*
                (1.-FMath::SmoothStep(.133,.24,Motion.Phase));
        }
        static FVector Feet(const FTransfer& Motion,const FVector& Entry,const FVector& Mount,int32 Style=INDEX_NONE)
        {
            const double T=Motion.Phase;
            constexpr double Grip[8]={3.,1.,2.,1.,3.,0.,1.,4.};
            const double Reach=FMath::Clamp(117.+Mount.Y,15.,30.)+(Style>=0&&Style<8?Grip[Style]:0.);
            const double Room=Mount.X<63.?19.74:10.48;
            auto Ease=[T](double A,double B){return FMath::SmoothStep(A,B,T);};
            // Step back from the handle as the panel sweeps outward,
            // pivot, then bring both knees into the footwell.
            const double X=(-53.*Ease(.0,.137)-37.*Ease(.102,.24))*(1.-Ease(.255,.565))
                          -Room*Ease(.32,.494)*(1.-Ease(.882,.99));
            const double Y=Reach*Ease(.0,.126)*(1.-Ease(.136,.215))
                          -15.*Ease(.154,.259)*(1.-Ease(.3,.495));
            // Both starting positions meet before the hand reaches
            // the pull on the wider pick-up door.
            const FVector Gate=FMath::Lerp(Entry,FVector(.0,-168.3,.0),Ease(.0,.119));
            // Pivot at waist height and keep the inboard sole above
            // the paving as weight shifts onto that foot.
            const double Tilt=FMath::Sin(Lean(Motion,Style));
            return Gate*(1.-Motion.Slide)+FVector(X,Y-97.*Tilt,7.*Tilt);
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
        Energy=FMath::Clamp(Energy+Dt*(Run?-2.f:Moving?3.f:6.f),0.f,100.f);
        if(Energy<=0)Winded=true;
        return Run&&!Winded;
    }
    inline float Restored(float Energy,double Hours)
    {
        return FMath::Clamp(Energy+float(Hours*50.),0.f,100.f);
    }
    // Return game seconds in bed. The caller advances the shared clock once,
    // at its normal rate for any remainder of the frame after waking.
    constexpr double SleepRate=10.;
    inline double SleepStep(double NormalSeconds,double Remaining,bool Wake)
    {
        return Wake?0.:FMath::Clamp(NormalSeconds*SleepRate,0.,FMath::Max(0.,Remaining));
    }
    inline double ClockStep(double NormalSeconds,double SleepingSeconds)
    {
        return SleepingSeconds+(NormalSeconds-SleepingSeconds/SleepRate);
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
        FBedTrack BedTrack;
        bool AtDesk=false;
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
        bool Asleep()const{return RestSeconds>0&&!Committed&&BedTrack.Phase>=1.;}
        bool FirstPerson()const{return !Follow&&(Transfer||LifeGesture(Action)!=EHands::None);}
    };
}

