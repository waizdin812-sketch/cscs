#pragma once
#include "CoreMinimal.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
class ARidgeDoor;
namespace Isles { struct FDirectory; }
namespace IslandLayout
{
    constexpr int Classic=8132,Coast=13253,Roads=13254;
    inline int Requested()
    {
        return FParse::Param(FCommandLine::Get(),TEXT("ClassicIsland"))?Classic:
            FParse::Param(FCommandLine::Get(),TEXT("RoadSurvey"))?Roads:Coast;
    }
    inline int& Active(){static int Layout=Requested();return Layout;}
    inline bool Survey(){return Active()==Roads;}
    inline bool Expanded(){return Active()!=Classic;}
    // The road survey and classic saves use the same central grid.
    // Neither may borrow parking indices from the coastal rebuild.
    inline bool OldGrid(){return Active()!=Coast;}
    inline const TCHAR* Roster(){return OldGrid()?TEXT("Survey/Services.rdg"):TEXT("Union/Services.rdg");}
    // Classic and Survey number their streets alike, but Classic still has
    // its original kerbs and loading yards. Never borrow the other pack.
    inline const TCHAR* Journeys()
    {
        if(!Expanded())return TEXT("HighwaysClassic.bin");
        return Survey()?TEXT("HighwaysSurvey.bin"):TEXT("Highways.bin");
    }
}

// The atlas, patrol network, and saved citizens retain their original IDs.
// Transit stop numbers are private to this file and never become quest targets.
namespace IslandTransit
{
constexpr int Codec=13254;
constexpr int Rural=10001;
constexpr double Day=86400.;
constexpr double Rate=24.;
constexpr double Board=2.3;
enum class EStage:uint8 { Home, Approach, BoardCar, Road, Alight, Doorstep, Duty, Visit };

struct FStop
{
    int32 Door=0,Bay=0,Entrance=-1,Landing=-1,Level=1;
    bool Surveyed=false,Interior=false;
    // A covered service counter is a waiting place with no hinged door.
    bool CounterStop=false;
    // Derived from the room roster when linking services, outside the file format.
    bool Auditorium=false;
    // A shoreline business keeps its real directory code. It never indexes
    // the city door or village tables, which can have overlapping numbers.
    int32 Shore=0;
    FString Caption,Locality;
    FVector At=FVector::ZeroVector;
    float Heading=0;
    TArray<FVector3f> Line;
    TArray<float> Walk;
    int32 Lot()const{return Door-Rural;}
    FVector Threshold()const{return FVector(Line[Entrance]);}
};

struct FPoint
{
    FVector3f Position;
    float At,Yaw,Pitch,Roll,Flags;
};
static_assert(sizeof(FPoint)==32);
// The same lane can carry many journeys with different acceleration ramps.
struct FTimedPose
{
    int32 Point;
    float At;
};
static_assert(sizeof(FTimedPose)==8);
struct FLink
{
    int32 Start=0,End=0;
    TArray<FPoint> Curve;
    FBox Bounds=FBox(ForceInit);
    TArray<FTimedPose> Course;
    float Duration()const{return Course.IsEmpty()?Curve.Last().At:Course.Last().At;}
};
struct FAppointment
{
    int32 Drive=0,Reason=0,Days=0;
    float Begin=0;
    double Walk=0,EndDrive=0,Total=0;
    // Ordinary appointments retain their two-bit work/rest pattern.
    // A detour can replace the usual return only on named rota phases.
    bool Due(int32 WeekdaySlot)const
    {
        return (Days&(WeekdaySlot<5?1:2))!=0&&(Week==0||(Week&(1<<WeekdaySlot))!=0);
    }
    int32 Week=0;
    // Resolve optional trips once when linking the timetable to the ledger.
    // Bit zero is calendar day zero, regardless of the driver's days off.
    int32 Calendar(int32 Rota)const
    {
        int32 Mask=0;
        for(int32 Date=0;Date<7;++Date)
            if(Due((Date+Rota)%7))Mask|=1<<Date;
        return Mask;
    }
};
struct FFrame
{
    FVector At=FVector::ZeroVector;
    FRotator Yaw=FRotator::ZeroRotator;
    FVector Step=FVector::ZeroVector;
    float Speed=0;
    int32 Lamps=0;
    // Sideways offset already applied to At while passing an obstacle.
    double Side=0;
};
struct FSchedule
{
    TArray<FAppointment> Legs;
    int32 Start=0,Work=0,Job=0,Vehicle=0,Order=-1,Flat=-1,Rota=0;
    int32 Car=-1,Role=-1,Apartment=-1,Key=-1;
    float Pace=1.36f;
    EStage Stage=EStage::Home;
    int32 Date=-1,Leg=-1,Where=-1,Goal=-1,Activity=0;
    double Stamp=0,Delay=0,Begin=0,Travel=0,Offset=0,Hold=0;
    // A passenger can take a quicker route than the owner's timetable.
    // Early time belongs only to this leg. At the destination, wait for
    // the published departure of the next appointment.
    int32 EarlyLeg=INDEX_NONE;
    int32 SaveDelay()const;
    void RestoreDelay(int32 Value);
    double VisitTime(double Today,int32 WeekdaySlot);
    double Progress=1.;
    // Queueing and passing, in real seconds and centimetres. Never saved.
    double Stuck=0,Shift=0,ShiftTo=0,ShiftLeft=0,GoUntil=0;
    double NextPassCheck=0.,PassLength=0.,PassYaw=0.;
    FVector PassAt=FVector::ZeroVector;
    int32 Passing=-1,Blocker=-1;
    FFrame Now;
    bool OwnerAbsent=false;
    bool Intercity=false;
    bool Outside()const{return Stage==EStage::Approach||Stage==EStage::Doorstep;}
    bool Boarding()const{return Stage==EStage::Alight||Stage==EStage::BoardCar;}
    bool Active()const{return Stage==EStage::Road;}
    bool AtWork()const{return Stage==EStage::Duty;}
};

struct FServices
{
    TArray<int32> Deck;
    TArray<FStop> Stops;
    TArray<FLink> Links;
    TArray<FSchedule> Plans;
    TMap<int32,int32> ByKey;
    TMap<int32,TWeakObjectPtr<ARidgeDoor>> Gates;
    TMap<int32,double> AutoClose;
    int32 Regular=0,Linked=0;
    TArray<FPoint> Highway;
    bool Load(const FString& Root,int Buildings,int Lots);
    bool Extend(const FString& Root,const Isles::FDirectory& Directory,TArray<FLink>& PublicLanes);
    void KeepClassicVisits();
    // Allow moving traffic to approach a long sight line from outside
    // the no-pop-in observation radius. Parked city cars retain their range.
    double ViewRange(const FSchedule& S,bool Loaded)const
    {
        if(S.Active())
        {
            const auto& L=Links[S.Legs[S.Leg].Drive];
            return L.Course.IsEmpty()?11000.:(Loaded?32100.:29100.);
        }
        if(Stops[S.Where].Shore)return Loaded?16400.:14800.;
        return Loaded?10800.:9900.;
    }
    void Seek(FSchedule& S,double When,int32 Seed)const;
    FFrame Sample(const FSchedule& S,double Clock)const;
    bool Assigned(int32 Plan,int32 Car,int32 Owner)const
    {
        const int32* Binding=ByKey.Find(Owner);
        return Car>=0&&Binding&&*Binding==Plan&&Plans.IsValidIndex(Plan)&&
            Plans[Plan].Car==Car&&Plans[Plan].Key==Owner;
    }
    FVector OnFoot(const FSchedule& S,double& Facing,float* Flight=nullptr)const;
    const FSchedule* For(int32 Key)const
    {
        const int32* I=ByKey.Find(Key);
        return I?&Plans[*I]:nullptr;
    }
};
}
