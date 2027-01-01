#pragma once

#include "CoreMinimal.h"
#include "IslandChronicle.h"
#include "ShoreConflict.h"
#include "IslandDirectory.h"
#include "ResidentPose.h"

class ARidgeDoor;
struct FPineClerk;

namespace Isles
{
    // All residents use the existing local save records. A view is
    // disposable and contains no ownership, reward or schedule state.
    enum class EStreetRole : uint8
    {
        Neighbour, Visitor, Companion, Witness, Patrol, Custodian, Artisan
    };
    enum class EEnquiry : int32
    {
        NoCase, OnWay, Incident, Reported, Responding, Interview, Detained, Clearing, Resolved, Cancelled
    };
    struct FWalkPose
    {
        int32 Key=0,Ward=0,Door=0,Clip=ResidentPose::Idle;
        EStreetRole Role=EStreetRole::Neighbour;
        FVector Feet=FVector::ZeroVector;
        double Heading=0.,Speed=0.;
        bool Armed=false,Visible=false,Inside=false;
        // Borrowed from the live island directory. No pointers are saved.
        const FFootway* Track=nullptr;
        double Distance=0.;
        void Locate(const FFootway& Way,double Metres,bool Inbound);
    };
    struct FRouteRecovery
    {
        const FFootway* Track=nullptr;
        double Distance=0.;
        bool Delayed=false;
        void Sample(FWalkPose& Pose,double DeltaSeconds,bool Paused,bool Reset);
    };
    struct FWalkImage
    {
        TSharedPtr<FPineClerk> Body;
        FVector Ground=FVector::ZeroVector;
        double Angle=0.,NextPoseAt=0.;
        int32 Clip=-1;
        float Phase=0.f;
        FRouteRecovery Route;
    };
    struct FPassageView
    {
        TWeakObjectPtr<ARidgeDoor> Leaf;
        double CloseAfter=0.;
        bool Opened=false;
    };
    struct FStreetScene
    {
        FShoreConflict Conflict;
        TMap<int32,FWalkImage> Images;
        TMap<int32,FPassageView> Gates;
        TMap<int32,FWalkPose> Visible;
        FString Title,Hint;
        int32 Case=0,Action=0;
        double NextDraw=-1.;
    };
    struct FCaseTime
    {
        double Trouble=0.,Notice=0.,Arrival=0.,Interview=0.,Arrest=0.,Return=0.,Fixed=0.;
    };
    struct FSiteRule
    {
        int32 Group=0;
        const TCHAR* Headline=TEXT("");
        const TCHAR* Request=TEXT("");
        const TCHAR* Attending=TEXT("");
        const TCHAR* Result=TEXT("");
        double Shut=0.;
    };
    const FSiteRule& RuleFor(int32 Cell);
    int32 LocalNumber(int32 Cell,int32 Part);
    int32 ResidentOutfit(int32 Key,const FLocalState& Person,EStreetRole Role);
    double PlannedTrip(int32 Day,int32 Cell,int32 Seed);
    FCaseTime DateCase(const FReport& CaseFile,const FFootway& Way,const FFootway* Approach);
    const FFootway* Relief(const FDirectory& Atlas,const FFootway& Way);
    bool Telephone(FChronicle& Records,const FDirectory& Atlas,int32 Cell,double When,bool FromVisitor);
    bool Assist(FChronicle& Records,const FDirectory& Atlas,int32 Cell,double When);
    void StreetDay(const FDirectory& Atlas,FChronicle& Records,double Clock,int32 Seed,
                   const FVector& Eye,TMap<int32,FWalkPose>& Visible);
}
