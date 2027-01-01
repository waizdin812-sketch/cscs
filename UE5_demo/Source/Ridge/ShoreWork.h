#pragma once

#include "CoreMinimal.h"
#include "IslandDirectory.h"
#include "IslandChronicle.h"
#include "ResidentPose.h"

struct FPineClerk;

namespace Isles
{
    // The job, the resident and the current pose have separate lifetimes.
    // Loading the street only creates a rendering of an existing shift.
    struct FWorkerView
    {
        TSharedPtr<FPineClerk> Body;
        double Travel=0.,HoldUntil=0.,LastPose=-1.,Yaw=0.;
        int32 Trip=0,FrameBank=-1;
        bool ComingBack=false;
        float PoseSeconds=0.f;
    };
    struct FActivityPose
    {
        FVector Ground=FVector::ZeroVector;
        double Heading=0.;
        int32 Clip=ResidentPose::Idle;
        bool Active=false,Here=false;
    };
    int32 WorkerKey(int32 PostId);
    int32 UniformFor(int32 PostId,int32 WardNumber,const FServicePoint* Desk);
    FString WorkMesh(int32 PostId,int32 WardNumber,const FServicePoint* Desk=nullptr,const TSet<int32>* AvailableModels=nullptr);
    int32 ChooseLodging(const FDirectory& Streets,const FSite& JobSite);
    FActivityPose WorkDay(const FDuty& Role,const FSite& Post,const FSite& Unit,
        FWorkerView& Current,FLocalState& Local,double Seconds,bool Serving,bool Interrupted);

    enum class ECounterUse : uint8
    {
        Goods, FirstAid, ServiceGear, WarmUp, Weather, FieldTrip, Account, Shipping, Transfer,
        HandIn, Statement, Enquiry, Collect, Decline, Route, Restock, Observe
    };
    struct FChoice
    {
        ECounterUse Use=ECounterUse::Enquiry;
        int32 Product=0,Fee=0,Amount=1;
        FString Label;
    };
    struct FWindowView
    {
        TArray<FChoice> Menu;
        int32 Current=0,Selection=0;
        double Refreshed=-1.;
        bool Open=false,Attended=false;
        FString Hint,Status,Receipt;
        double Until=0.;
        void Leave()
        {
            Current=0;Selection=0;Refreshed=-1.;Open=false;Attended=false;
            Menu.Reset();Hint.Reset();Status.Reset();Receipt.Reset();
        }
    };
}
