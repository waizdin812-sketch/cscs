#pragma once
#include "CoreMinimal.h"
#include "CharacterRange.h"
#include "ResidentPose.h"
#include "AdventurerPose.h"
#include "FootBypass.h"
#include "IslandActions.h"
#include "IslandGear.h"
#include "Vitals.h"
#include "ResidentLife.h"
#include "IslandTransit.h"
#include "IslandItinerary.h"
#include "IslandChronicle.h"
#include "ShoreCars.h"
#include "ShoreWork.h"
#include "ShoreLife.h"
#include "IslandVenue.h"
#include "RideRoads.h"
#include "Async/Async.h"
#include "UObject/StrongObjectPtr.h"

class ARidgePawn;
class UCanvas;
struct FCollisionQueryParams;

// One timeline for the contact panel, physical keypad and fingertip.
namespace IslandPhone
{
    constexpr int Threshold=3;
    constexpr float Lead=.36f,Step=.22f,Connect=Lead+8*Step,End=4.35f;
    inline int NumberValue(int Person){return 7000001+Person;}
    inline double Beat(double Time){return FMath::Clamp((Time-Lead)/Step,0.,8.);}
    inline int Digits(double Time){return FMath::Min(7,int(Beat(Time)+.55));}
}

// Time is measured in island seconds. Never use the host clock for deadlines.
struct FLanItem
{
    int64 Id=0;
    int Kind=0,Cell=0;
    int Loaded=0,Spare=0,Count=1,Durability=100;
    bool Vertical=false;
    friend FArchive& operator<<(FArchive& A,FLanItem& I){return A<<I.Id<<I.Kind<<I.Cell<<I.Vertical<<I.Loaded<<I.Spare<<I.Count<<I.Durability;}
};
namespace Isles
{
    struct FBooking
    {
        int32 Chamber=0;
        double Departure=0.;
        // Each checked bag stays in the physical lodge, even on expiry.
        TMap<int32,FLanItem> Baggage;
        bool Holds(int32 Key,double Second)const
        {
            return Key>0&&Chamber==Key&&Departure>Second;
        }
        friend FArchive& operator<<(FArchive& A,FBooking& Entry)
        {
            return A<<Entry.Chamber<<Entry.Departure<<Entry.Baggage;
        }
    };
    struct FReception
    {
        int32 Desk=0,Selection=0,Choice=0,Luggage=-1,Rate=0;
        bool Available=false,Open=false;
        TWeakObjectPtr<class UPrimitiveComponent> Pendulum;
    };
}
struct FLanRunner
{
    FVector Position=FVector::ZeroVector;
    FRotator Face=FRotator::ZeroRotator;
    int Cash=0,Bank=0,Hp=100,Trust=0,Done=0,Spawn=-1,Size=0;
    float Food=88,Rest=95,Energy=100,BodyC=37,Illness=0;
    double Due=0,Down=0,Return=0;
    int Destination=0;
    int64 Equipped=0,PackId=0,Armor=0,Helmet=0;
    int Mass() const;
    bool SwapPack(int Index);
    TArray<FLanItem> Bag,Vault,Remains;
    void ClearDelivery()
    {
        Bag.RemoveAll([](const FLanItem& Item){return Item.Kind==0;});
        Due=0;Destination=0;
    }
    bool Put(FLanItem Item);
    int Find(int Kind) const {return Bag.IndexOfByPredicate([Kind](auto& I){return I.Kind==Kind;});}
    friend FArchive& operator<<(FArchive& A,FLanRunner& R)
    {
        return A<<R.Position<<R.Face<<R.Cash<<R.Bank<<R.Hp<<R.Trust<<R.Done<<R.Spawn<<R.Size
          <<R.Food<<R.Rest<<R.Energy<<R.BodyC<<R.Due<<R.Down<<R.Return<<R.Destination<<R.Equipped<<R.PackId<<R.Armor<<R.Helmet<<R.Bag<<R.Vault<<R.Remains;
    }
};
struct FLanPeer
{
    FString Id;
    int From=1,To=0,Cash=0,Trust=0,Jobs=0;
    TArray<FLanItem> Collection;
    double Leave=0,Arrive=0;
    friend FArchive& operator<<(FArchive& A,FLanPeer& P)
    {return A<<P.Id<<P.From<<P.To<<P.Cash<<P.Trust<<P.Jobs<<P.Leave<<P.Arrive<<P.Collection;}
};
struct FLanInfected
{
    FVector Position=FVector::ZeroVector,Goal=FVector::ZeroVector;
    double NextHit=0,Alert=0,RiseAt=0;
    float Heading=0;
    int HP=90;
    int Kind=-1;
    bool Carrier=false,Resting=false;
    int DispatchRoute=INDEX_NONE;
    double Decide=0;
    friend FArchive& operator<<(FArchive& A,FLanInfected& Z)
    {return A<<Z.Position<<Z.Goal<<Z.NextHit<<Z.Alert<<Z.Heading<<Z.HP;}
};
struct FLanBody
{
    TSharedPtr<struct FPineClerk> Figure;
    TWeakObjectPtr<class UCapsuleComponent> Hit;
    int Pose=-1;
    double Start=0,Repath=0,NextMove=0,ContactAt=0,RecoverAt=0;
    int SwingTarget=-2;
    TArray<FVector2D> Path;
    FVector Push=FVector::ZeroVector;
    float StaggerUntil=0,BraceUntil=0;
    double RetaliateUntil=0;
    int Attacker=-2;
};

struct FLanDrop
{
    FLanItem Item;
    FVector Pos=FVector::ZeroVector;
    float Yaw=0;
    TWeakObjectPtr<class UProceduralMeshComponent> Mesh;
    // Serialized separately so legacy loose drops keep their original record width.
    TArray<FLanItem> Contents;
    friend FArchive& operator<<(FArchive& A,FLanDrop& D){return A<<D.Item<<D.Pos<<D.Yaw;}
};
// Saved identifiers refer to the signed-off roster and to Doors.tsv.
struct FLanCitizen
{
    FString Skin;
    FVector Feet=FVector::ZeroVector;
    int Stop=0,Target=0,Trust=0,Stock=0,Wallet=0,Day=-1,Paid=-2,Finished=-2;
    double Served=0;
    double Until=0,Alarm=0,NextTrade=0;
    float Facing=0;
    friend FArchive& operator<<(FArchive& A,FLanCitizen& C)
    {
        return A<<C.Skin<<C.Feet<<C.Stop<<C.Target<<C.Trust<<C.Stock<<C.Wallet<<C.Day
            <<C.Until<<C.Alarm<<C.NextTrade<<C.Facing<<C.Paid<<C.Finished<<C.Served;
    }
};
struct FLanStreet
{
    TSharedPtr<struct FPineClerk> Performer;
    FAdventurerPlayback Playback;
    int Peer=-1;
    float AwayAge=0;
    double PlanAt=0,ChatUntil=0;
    float Phase=0,DisplayAt=0;
    bool Walking=false,Running=false;
    FVector Beat=FVector::ZeroVector;
    FVector ProgressAt=FVector::ZeroVector;
    int WalkingTo=INDEX_NONE;
    double BeatAt=0;
    double Jam=0;
};

struct FIslandRequest
{
    int Fight=0,CaseId=0;
    int Source=-1,Story=-1,Stage=0,First=0,Last=0;
    double Deadline=0,Since=0;
    friend FArchive& operator<<(FArchive& A,FIslandRequest& R)
    {return A<<R.Source<<R.Story<<R.Stage<<R.First<<R.Last<<R.Deadline<<R.Since;}
};
struct FIslandRoom
{
    FVector A,B,Feet=FVector::ZeroVector;
    TArray<FVector2D> Way;
    int Leg=0,Shift=-1;
    bool GoingHome=false;
    int Door=0,Role=0;
    FString ActivitySound;
    int Activity=-1,Appearance=-1,Outfit=0,WorkOffset=0,Rota=0;
    float StationYaw=0;
    bool OnGuard=false,AtDesk=false,Away=false;
    int HomeStyle=-1,UnitNumber=0;
    FString UnitLabel()const
    {
        return UnitNumber?FString::Printf(TEXT("%d层 %d室"),UnitNumber/100,UnitNumber):FString();
    }
    FVector Landing=FVector::ZeroVector;
    int32 Village=0,FarmLot=-1,RuralTrade=-1;
    int32 WorkOrder=-1,FlatOrder=-1,Service=-1;
    int TillKey()const{return Village?-60000-FarmLot:-Door;}
    int ClassicUniform=INDEX_NONE;
    TCHAR ClassicTone=0;
    FString WorkSkin()const
    {
        if(ClassicUniform>=0&&ClassicTone)return FString::Printf(TEXT("W%02d%c"),ClassicUniform,ClassicTone);
        return ClassicUniform>=0?FString::Printf(TEXT("W%02d"),ClassicUniform):
                                 FString::Printf(TEXT("W%d%d"),Appearance,Outfit);
    }
    float Heading=0,Timer=0;
    int RestWindow=-1,RestClip=-1;
    TSharedPtr<struct FPineClerk> Figure;
};
struct FIslandLocal
{
    FVector Feet;
    int Key;
    bool Guard;
};
struct FPoliceCall
{
    int Route=INDEX_NONE,Order=0,Crew=1;
    double Depart=0;
    friend FArchive& operator<<(FArchive& A,FPoliceCall& C)
    {return A<<C.Route<<C.Order<<C.Crew<<C.Depart;}
};
struct FLanWorld;
namespace Lan { int AmmoTarget(const FLanWorld* State,const FLanRunner& Runner,int Pack); }
#include "Expedition.h"
struct FIslandRoomSearch
{
    double Until=0,LookAt=0;
    FVector Aim=FVector::ZeroVector;
    friend FArchive& operator<<(FArchive& A,FIslandRoomSearch& R){return A<<R.Until<<R.LookAt<<R.Aim;}
};
struct FIslandFatality
{
    FVector Feet=FVector::ZeroVector;
    float Facing=0;
    double Until=0;
    friend FArchive& operator<<(FArchive& A,FIslandFatality& F){return A<<F.Feet<<F.Facing<<F.Until;}
};
// Where a resident died. Slot is the live key, the map key is unique.
struct FResidentRemains
{
    int Slot=0,Art=0;
    FVector Feet=FVector::ZeroVector;
    float Facing=0;
    FString Skin;
    double At=0,Rise=0;
    TSharedPtr<struct FPineClerk> Figure;
    friend FArchive& operator<<(FArchive& A,FResidentRemains& R)
    {return A<<R.Slot<<R.Art<<R.Feet<<R.Facing<<R.Skin<<R.At<<R.Rise;}
};

struct FResidentCase
{
    FString Offender;
    int Victim=INDEX_NONE;
    double Death=0.;
    bool Matches(const FResidentRemains& Body)const
    {return Victim==Body.Slot&&Death==Body.At;}
    bool Discoverable(const FResidentRemains& Body,double Now)const
    {return Matches(Body)&&!Body.Rise&&FMath::FloorToInt(Now/86400.)>FMath::FloorToInt(Death/86400.);}
    friend FArchive& operator<<(FArchive& Ar,FResidentCase& Entry)
    {return Ar<<Entry.Offender<<Entry.Victim<<Entry.Death;}
};

struct FLanWorld
{
    int32 RaidLayout=IslandLayout::Classic;
    TMap<FString,FIslandRun> Runs;
    // Append-only profile directory. Street indices have no persistence.
    TMap<FString,FString> OperatorCodes;
    bool RegisterOperators()
    {
        TSet<FString> Unique;
        int NextCode=0;
        for(const auto& Pair:OperatorCodes)
        {
            int Number=FCString::Atoi(*Pair.Value+FMath::Min(2,Pair.Value.Len()));
            if(Number<=0||Number>9999999||Pair.Value!=FString::Printf(TEXT("CC%03d"),Number)||Unique.Contains(Pair.Value))return false;
            Unique.Add(Pair.Value);NextCode=FMath::Max(NextCode,Number);
        }
        TSet<FString> Registered;
        for(const auto& B:Peers)
        {
            if(B.Id.IsEmpty()||Registered.Contains(B.Id))return false;
            Registered.Add(B.Id);
            if(!OperatorCodes.Contains(B.Id))OperatorCodes.Add(B.Id,FString::Printf(TEXT("CC%03d"),++NextCode));
        }
        return true;
    }
    const FString& OperatorCode(const FString& Skin)const{return OperatorCodes.FindChecked(Skin);}
    FIslandRun& Sortie(const FString& Skin){return Runs.FindChecked(OperatorCode(Skin));}
    FIslandRun* ActiveRun(const FString& Skin)
    {
        const auto* Code=OperatorCodes.Find(Skin);
        return Code?Runs.Find(*Code):nullptr;
    }
    Neighbours::FCommunity Community;
    struct FAddressBook
    {
        TMap<int,int> Completed;
        friend FArchive& operator<<(FArchive& A,FAddressBook& Book){return A<<Book.Completed;}
    };
    TMap<FString,FAddressBook> AddressBooks;
    Isles::FChronicle Chronicle;
    TMap<FString,Isles::FBooking> Reservations;
    int64 Revision=0,Serial=0;
    FVector CarPos=FVector(231600,91400,750);
    float Yaw=180,Fuel=100;
    FString Driver;
    double Time=0,Next=60;
    int Cases=0,Reports=0,Closed=0,Site=0,SuspectHP=0;
    double Dispatch=0,NextCrime=2400;
    FVector Suspect=FVector::ZeroVector;
    int Seed=1,Orders=4,Stock=8,Weather=0,Route=0;
    float Elapsed=0,Wet=0,Frost=0;
    TMap<FString,FLanRunner> People;
    TArray<FLanCitizen> Town;
    TArray<FIntPoint> PeerHomes;
    TMap<int,int> Injuries;
    TMap<int,double> FatalAt;
    TMap<int,FResidentRemains> Remains;
    FVector LastCrime=FVector::ZeroVector;
    double WantedUntil=0,CallAt=0,OutbreakAt=0,OutbreakStart=0;
    int Fatalities=0;
    TArray<FResidentCase> Unreported;
    TMap<FString,double> Warrants;
    void ArchiveCases(FArchive& Ar){Ar<<Unreported<<Warrants;}
    void ReportCrime(const FString& Offender,const FVector& Location,bool Fatal)
    {
        LastCrime=Location;
        double& Until=Warrants.FindOrAdd(Offender);
        Until=FMath::Max(Until,Fatal?1.e30:Time+3600.);
    }
    void Crime(FArchive& A){A<<Injuries<<FatalAt<<LastCrime<<WantedUntil<<CallAt<<Fatalities<<OutbreakAt;}
    // Island objectives are shared. Inventory and finances belong to each profile.
    int Lessons=0,Tracking=-1,Landing=0;
    TMap<int,int> Claimed;

    int VictimId=-1,Incident=-1;
    // The base contract layout is shared with older saves. Only combat jobs
    // need an extra record for their type and the specific incident.
    void Journal(FArchive& A,bool Legacy=false)
    {
        A<<Lessons<<Tracking<<Landing<<Claimed<<VictimId<<Incident;
        if(Legacy)
        {
            int Fight=0,Case=0;A<<Fight<<Case;
            if(auto* Job=Contracts.Find(-1)){Job->Fight=Fight;Job->CaseId=Case;}
            return;
        }
        TMap<int,FIntPoint> Events;
        if(A.IsSaving())for(const auto& Pair:Contracts)
            if(Pair.Key<0&&Pair.Value.Fight)Events.Add(Pair.Key,FIntPoint(Pair.Value.Fight,Pair.Value.CaseId));
        A<<Events;
        if(A.IsLoading())for(const auto& Pair:Events)
            if(auto* Job=Contracts.Find(Pair.Key)){Job->Fight=Pair.Value.X;Job->CaseId=Pair.Value.Y;}
    }
    static constexpr int MaxAgents=100;
    int Agents=MaxAgents,Edition=0,Wave=0;
    // Only the overlapping 24 traveller slots need relocation in larger raids.
    int TravelKey(int Slot)const {return Agents>76&&Slot<24?9900+Slot:100+Slot;}
    int TravelSlot(int Key)const
    {
        if(Agents>76&&Key>=9900&&Key<9924)return Key-9900;
        return Key<(Agents>76?124:100)?-1:Key-100;
    }
    TMap<int,FIslandRequest> Contracts;
    TMap<int,int> Memories;
    TSet<int64> Taken;
    TMap<int,int> Purses;
    TMap<int,double> Meals;
    void Life(FArchive& A){A<<Agents<<Edition<<Wave<<Contracts<<Memories<<Taken<<Purses<<Meals;}
    TArray<FLanPeer> Peers;
    TArray<FLanDrop> Drops;
    void ForgetFinds(){Drops.RemoveAll([](const FLanDrop& D){return D.Item.Id<0;});}
    TArray<FLanInfected> Wild;
    static constexpr int WaveSize=20,WildLimit=24;
    static constexpr double SpawnClearance=18000.;
    void ScheduleOutbreak()
    {
        // One random instant in the third island day, independent of task or lobby activity.
        FRandomStream Rng(HashCombineFast(Seed,Wave));
        OutbreakAt=Time+Rng.RandRange(2*86400,3*86400-1);
    }
    TArray<FPoliceCall> Calls;
    void ArchiveDispatch(FArchive& A,int64 PayloadEnd=INDEX_NONE)
    {
        A<<OutbreakStart;
        for(auto& Z:Wild)A<<Z.DispatchRoute<<Z.RiseAt;
        // Early 0x4C57000E saves end here. The trailing CRC is not a call count.
        if(A.IsLoading()&&A.Tell()==PayloadEnd){Calls.Reset();return;}
        A<<Calls;
    }
    TSet<int> Converted;
    TMap<int,double> Hosted;
    void Outbreak(FArchive& A)
    {
        for(auto& Z:Wild)A<<Z.Kind<<Z.Carrier<<Z.Resting<<Z.Decide;
        A<<Converted<<Hosted;
    }
    // Owner selects one of the independent human profiles in People.
    FString Owner;
    TArray<FString> Unlocked;
    TMap<int64,FString> Models,Contacts;
    TArray<int> Exits;
    int ExitDay=-1;
    TArray<FVector> ExitSites;
    static constexpr double Recovery=3.*86400.;
    TMap<FString,FIslandFatality> Fallen;
    TMap<FString,double> RecoveryUntil;
    bool Refilling=false;
    void IslandDay(FArchive& A){A<<ExitDay<<ExitSites<<Fallen<<RecoveryUntil<<Refilling;}
    bool RestingOperator(const FString& Skin) const {return RecoveryUntil.FindRef(Skin)>Time;}
    bool CanDeploy(const FString& Skin) const {return CanChoose(Skin)&&!RestingOperator(Skin);}
    double WaitForRoster() const;
    // The human can return to the lobby without ending the island simulation.
    bool PlayerAway=false;
    bool HasIsland() const {return Exits.Num()==10;}
    bool InRaid() const {return HasIsland()&&!PlayerAway;}
    TMap<int,FIslandRoomSearch> Searches;
    TMap<int,double> AlarmUntil,CoverUntil;
    TMap<int,FVector> Danger;
    void Checkpoint(FArchive& A)
    {
        A<<PlayerAway<<Searches<<AlarmUntil<<CoverUntil<<Danger;
        TMap<FString,int> Rivals;
        if(A.IsSaving())for(const auto& Pair:Runs)
            if(Pair.Value.Rival!=-2)Rivals.Add(Pair.Key,Pair.Value.Rival);
        A<<Rivals;
        if(A.IsLoading())for(const auto& Pair:Rivals)
            if(auto* Run=Runs.Find(Pair.Key))Run->Rival=Pair.Value;
    }
    bool FinishLoss();
    void Extra(FArchive& A){A<<Owner<<Unlocked<<Models<<Contacts<<Exits;}
    bool Snapshot() const;
    FLanRunner& Account(const FString& Skin);
    bool CanChoose(const FString& Skin) const;
    void Roster(const TArray<FString>& Names);
    void ShopAI(FLanPeer& Peer);
    void Advance(double Seconds);
    void Archive(FArchive& A);
    TSharedPtr<struct FLanWrite> PendingWrite;
    FString WarehouseText(bool AI) const;
    bool FinishWrite(bool Wait);
    bool Save(bool Background=false);
    bool Load();
};
struct FIslandTrip
{
    TArray<FVector> Points;
    TArray<float> Arc;
    int Start=0,End=0;
    bool Motor=false;
    FBox Bounds=FBox(ForceInit);
};
struct FIslandTraveller
{
    int Trip=0,Art=0,Index=0,Task=0;
    int Home=0,Work=0,Destination=0,Purpose=0,Leg=0,Day=-1;
    double Drift=0,Departure=0,Arrival=0,NextEvent=0;
    bool Driving=false,OnDuty=false;
    double Replan=0,WalkSpeed=128,Wait=0;
    TArray<FIntPoint> Agenda;
    double Phase=0,Pause=0;
    float Facing=0,Cadence=0;
    FVector Feet=FVector::ZeroVector;
    TSharedPtr<struct FPineClerk> Figure;
    TWeakObjectPtr<class UProceduralMeshComponent> Vehicle;
    TWeakObjectPtr<class UBoxComponent> Hull;
    TWeakObjectPtr<class UPointLightComponent> Beacon;
    TWeakObjectPtr<class UTextRenderComponent> Markings[2];
    bool Police=false,Parked=false,Reserved=false;
    double Blocked=0,DriftTo=0,DriftLeft=0,GoUntil=0;
    FVector WalkAside=FVector::ZeroVector;
    double AsideLeft=0.;
    int32 Service=-1,Identity=-1;
    IslandActions::FDoor Leaves[2];
    double DoorPhase=0.;
    int32 PersonKey()const{return Identity<0?Index+100:Identity;}
    TSharedPtr<struct FRidgeVehicle> Gear;
    FVector CarFeet=FVector::ZeroVector;
    bool PatrolStop()const{return Police&&Home&&Service<0&&!Driving&&Leg>0&&Purpose==8;}
    FVector VehiclePoint()const{return Service>=0||(Home&&Police&&Parked)?CarFeet:Feet;}
    double LastShop=0;
    TSharedPtr<struct FPineClerk> Driver;
};
struct FIslandResponse
{
    // Retrace the ground actually walked to the scene when recalled.
    TArray<FVector> Backtrack;
    TSharedPtr<struct FPineClerk> Figure;
    FVector Feet=FVector::ZeroVector;
    double Strike=0;
    float Heading=0;
    TArray<FVector2D> Route;
    int Next=0;
    int Ammo=12;
    double ReloadUntil=0;
};

struct FPoliceUnit : FPoliceCall
{
    FIslandTraveller Car;
    FIslandResponse Officers[2];
    int FirstKey=0;
    int Bay=INDEX_NONE;
    FIslandTrip Exit;
    double ReportStop=0;
    double NextShot=0;
    double DismountAt=-1.;
    bool Arrived=false,Obstructed=false;
    double Along=0.,BoardTime=0.;
    bool Returning=false,Released=false;
    bool OnFoot()const{return Arrived&&!Returning&&!Released;}
    bool CanRetire(bool HasCar,bool RecentlySeen,double Distance)const
    {
        return !HasCar||(Distance>10000.&&!RecentlySeen);
    }
    double ReturnStep(double Dt,double Lead)const
    {
        const double Rate=Along<=Lead?450.:FMath::Min(950.,FMath::Sqrt(1250.*(Along-Lead)+450.*450.));
        return FMath::Max(0.,Along-FMath::Min(.1,Dt)*Rate);
    }
    int SirenKey() const {return -60000-FirstKey*2;}
};

struct FIslandPrecinct
{
    int Door=0,Yaw=0;
    FString Name;
    FVector Center=FVector::ZeroVector;
    FVector Point(double X,double Y,double Z)const
    {return Center+FRotator(0,Yaw,0).RotateVector(FVector(X,Y,Z));}
};

// One physical bed is leased to at most one resident. The motion is sampled
// from the island clock, so a streamed-out body needs no sleeping pawn tick.
struct FHomeTelevision
{
    FVector Screen=FVector::ZeroVector,Seat=FVector::ZeroVector;
    float Heading=0,Width=0;
    double RefreshAt=-1;
    TSharedPtr<struct FPineClerk> Viewer;
};

struct FIslandBed
{
    FHomeTelevision Television;
    int Address=0,Flat=-1,Room=-1,Kind=0,Mirror=0,GuestRoom=0;
    FVector Landing=FVector::ZeroVector;
    float Yaw=0,Mattress=142.7f;
    int LinenTone()const
    {
        return int((uint32(Address)*2654435761u+uint32(Room)*2246822519u)>>30);
    }
    TArray<FVector> Path;
    TArray<float> Arc;
    int Index=-1;
    FVector Feet=FVector::ZeroVector;
    float Angle=0;
    int Phase=-1,LastSound=-1;
    double Stamp=-1,Cadence=-1,AirAt=-1,NextStep=0;
    TSharedPtr<struct FPineClerk> Figure;
};

// Static indoor anchors never depend on the active roster, player or clock.
// The largest query is a business within 4150 cm horizontally and 450 cm
// vertically. Larger cells guarantee that 27 neighbours cover every query.
struct FRoomIndex
{
    TMap<FIntVector,TArray<int>> Cells;

    static FIntVector Cell(FVector P)
    {
        return FIntVector(FMath::FloorToInt(P.X/4400.),FMath::FloorToInt(P.Y/4400.),FMath::FloorToInt(P.Z/500.));
    }
    void Add(FVector P,int Value){Cells.FindOrAdd(Cell(P)).Add(Value);}
    void Nearby(FVector P,TFunctionRef<void(int)> Visit,int HorizontalCells=1)const
    {
        if(Cells.IsEmpty())return;
        const FIntVector Origin=Cell(P);
        for(int Z=-1;Z<=1;++Z)
        for(int Y=-HorizontalCells;Y<=HorizontalCells;++Y)
        for(int X=-HorizontalCells;X<=HorizontalCells;++X)
            if(const auto* Items=Cells.Find(Origin+FIntVector(X,Y,Z)))
                for(int Value:*Items)Visit(Value);
    }
};

struct FIslandBedrooms
{
    FRoomIndex Index;
    TArray<FIslandBed> Beds;
    TMap<int,int> Owners;
    TArray<int> Nearby;
    TArray<float> Poses;
    int Start[9]={},Frames[9]={};
    int Homes=-1;
    FVector Center=FVector(MAX_flt);
    void Load(const struct FLanwan&,class ARidgeIsland&);
};

struct FStudioPost
{
    FVector Feet=FVector::ZeroVector;
    float Heading=0;
    int Level=0,Style=0;
};

// Only the player-visible part of a job needs a pose. Actual progress
// lives on FPlan and never advances from this clock. Play the transition
// once, repeat the working part and stand back up when work stops.
struct FNeighbourHands
{
    float Frame=-1.f;
    bool Reverse=false;
    void Reset(){Frame=-1.f;Reverse=false;}
    int Tick(bool Working,float Dt,int Length)
    {
        if(Length<8||(!Working&&Frame<0))return -1;
        if(Frame<0){Frame=0;Reverse=false;}
        const float Time=FMath::Clamp(Dt,0.f,.1f)*30.f;
        const float First=Length*.185f,Last=Length*.73f;
        if(Working)
        {
            Frame+=Reverse?-Time:Time;
            if(Frame>=Last){Frame=Last;Reverse=true;}
            else if(Reverse&&Frame<=First){Frame=First;Reverse=false;}
        }
        else
        {
            Frame+=Frame<Length*.44f?-Time:Time;
            if(Frame<=0||Frame>=Length-1){Reset();return -1;}
        }
        return FMath::Clamp(int(Frame),0,Length-1);
    }
};
// Footways are measured once against the fitted map. All actor positions
// are sampled from the island clock, including when a floor streams back in.
struct FEntryWays
{
    enum EUse : int32 { House, Office, Counter, Arcade, Street, Foyer };
    struct FNode {FVector3f Point;float Arc;};
    struct FLeg
    {
        int Door=0,End=0,Use=0,First=0,Count=0;
        float Length=0;
        FVector Anchor=FVector::ZeroVector;
        bool Seat()const{return Use==Office||Use==Arcade;}
    };
    TArray<FNode> Nodes;
    TArray<FLeg> Legs;
    TMap<FIntVector,int> ByAnchor;
    TMap<int,int> ByRoom;
    TMap<FIntPoint,int> Roads;
    int Target(const FVector& Position,int Door,int Use)const;
    int Front(int Room,int Door)const;
    int Link(int A,int B)const;
    FVector Point(const FLeg& Leg,int Offset=0)const{return FVector(Nodes[Leg.First+Offset].Point);}
    int Effort(int Id)const;
    bool Read(TArray<uint8>& Bytes,uint32 Expected,const TArray<FVector>& Doors);
    void Load(uint32 Expected,const TArray<FVector>& Doors);
    void Connect(TArray<Neighbours::FVenue>& Town,const TMap<int,int>& Lookup)const;
    TArray<float> Motion;
    int Start[7]={};
    bool ReadMotion(TArray<uint8>& Bytes);
    void LoadMotion();
};

struct FPassageSample
{
    // Stage is zero outdoors. Three is reserved for lowering into a chair.
    int Stage=0,Leg=-1,Door=0,Clip=-1;
    float Phase=0,Heading=0;
    bool Entering=false;
    FVector Direction=FVector::ZeroVector;
};

struct FNeighbourBody
{
    FFootBypass Bypass;
    int Stage=0;
    int Destination=0;
    int LeavingDoor=0;
    FNeighbourHands Hands;
    int Kind=0;
    TSharedPtr<struct FPineClerk> Figure;
    FVector Feet=FVector::ZeroVector;
    float Facing=0,Cadence=0;
    int Leg=-1,Plan=-1,Date=-1,From=0,To=0,Depart=-1;
    TSharedPtr<struct FNeighbourSearch> Search;
    bool Fleeing=false;
    TArray<FVector2D> Walk;
    TArray<double> Arc;
    double Stamp=0,NextVoice=0;
    double EffectTime=0;
    int LastBite=-1;
    // Laps, a stroll or pacing about while waiting for somebody.
    FVector Lap=FVector::ZeroVector;
    double LapUntil=0;
    int Laps=0;
    bool LapRest=false;
    // Keep a passing side long enough to get clear of the other walker.
    double PassUntil=0.;
    int PassingSide=1;
    bool Sitting=false;
    // A guard's off-duty appearance belongs to the local guest, never the armed post.
    FString CasualSkin;
    int CasualArt=INDEX_NONE;
    bool OffDuty=false;
};

// Somebody between two controllers, still in sight of the player.
struct FResidentTrace
{
    FVector PastEntrance=FVector::ZeroVector;
    TSharedPtr<struct FPineClerk> Figure;
    FVector Feet=FVector::ZeroVector,Goal=FVector::ZeroVector,Planned=FVector(1.e8),Inward=FVector::ZeroVector;
    float Facing=0,Cadence=0;
    FString Skin;
    int Art=0,Door=0,Leg=0,Attempts=0,LobbyDoor=0;
    FNeighbourBody Route;
    double Since=0,Asked=0,Check=0,Hidden=0,Stuck=0,Replan=0;
    // Closest approach so far. Circling in front of an obstacle is no progress.
    double Best=1.e9,BestAt=0;
    FVector Heading=FVector(1.e8);
    bool Through=false,Knocked=false,NoDoor=false;
};

// A lift from a resident, keyed by their timetable. See Rideshare.inl.
struct FRide
{
    enum EPhase:uint8 {Hailed,Boarding,Choosing,Driving,Arrived,Alighting,Leaving};
    EPhase Phase=Hailed;
    int Plan=INDEX_NONE,Door=0,Quote=0;
    // Time counts real seconds in this phase. Since is the island time at
    // which the driver's own trip was put on hold.
    double Time=0,Since=0,Check=0;
    double Resume=0.;
    bool Joined=false;
    FVector At=FVector::ZeroVector,Home=FVector::ZeroVector,Exit=FVector::ZeroVector,Eye=FVector::ZeroVector;
    double Yaw=0,Pitch=0,Bank=0,Steer=0,Speed=0,Along=0,Driven=0,Marked=0,Turned=0,Pull=0,PullTo=0;
    RideRoads::FTrack Track;
    TFuture<RideRoads::FRoute> Pending;
    FVector2D Goal=FVector2D::ZeroVector,Asked=FVector2D::ZeroVector;
    TArray<FVector2D> Steps;
    FString Place;
    FRotator View=FRotator::ZeroRotator;
    double SeatLift=0;
    bool Stopping=false,Cabin=false,Latched=false,Closed=false;
    bool Seated()const{return Phase==Choosing||Phase==Driving||Phase==Arrived;}
};

struct FLanwan
{
    enum class ELoadIssue : uint8 { Other, ReadSave, WriteSave, Map };
    ELoadIssue LoadIssue=ELoadIssue::Other;
    TSharedPtr<RideRoads::FNetwork,ESPMode::ThreadSafe> RideNet;
    TMap<int32,FRide> Rides;
    int32 RideNow=INDEX_NONE;
    const FRide* Riding()const{return RideNow<0?nullptr:Rides.Find(RideNow);}
    // In a rented car or in somebody else's passenger seat.
    bool InCar()const{return World.Driver==Id||RideNow>=0;}
    void OfferRides(ARidgePawn&,IslandActions::FUseTarget&)const;
    void RideCar(ARidgePawn&,FIslandTraveller&,float,FCollisionQueryParams&);
    void RideTick(ARidgePawn&,APlayerController&,FLanRunner&,float,bool Use,int Index);
    void RideRoute(FRide&,const FVector2D& To);
    void RideTo(FVector2D To,int Door);
    void RideOut(ARidgePawn&,bool Place);
    void RideRelease(int Plan);
    FVector RideExit(ARidgePawn&,const FRide&)const;
    double RoadQueue(ARidgePawn&,FIslandTraveller&,IslandTransit::FSchedule&,float Dt,double Ahead,
                     const FCollisionQueryParams& RoadQuery);
    // See ResidentPresence.inl. All resident controllers share these rules.
    TMap<int,FResidentTrace> Traces;
    TMap<TWeakObjectPtr<class ARidgeDoor>,double> OpenedDoors;
    FRoomIndex DoorIndex;
    double PresenceGrace=0,PresenceTime=0;
    FVector PresenceAt=FVector(1.e8);
    bool Observed(const ARidgePawn&,const FVector& Feet,double Horizon=17100.)const;
    void PresenceClock(ARidgePawn&);
    FString HelpStatus(const ARidgePawn&,const Neighbours::FPlan&,bool& ReadyToHelp)const;
    void Leave(ARidgePawn&,int Key,TSharedPtr<FPineClerk>&,const FVector& Feet,float Facing,const FString& Skin,int Art);
    bool Enter(ARidgePawn&,int Key,TSharedPtr<FPineClerk>&,FVector& Feet,float& Facing,const FVector& Target,
               const FString& Skin,int Art,double Horizon=15200.,int SourceDoor=INDEX_NONE);
    int NearestDoor(const FVector& Feet,double Range);
    bool HasBody(int Key,const TSharedPtr<FPineClerk>& Except)const;
    void FollowThrough(ARidgePawn&,float Dt);
    void Lay(ARidgePawn&,int Key,TSharedPtr<FPineClerk>&,const FVector& Feet,float Facing,const FString& Skin,int Art);
    void RemainsTick(ARidgePawn&);
    // Traveller index to the traveller it is stopped behind.
    TMap<int,int> RoadWaits;
    // Ways around a wall the old street grid does not know about.
    TMap<int,FNeighbourBody> StreetDetours;
    bool LoadDistrictSurfaces(ARidgePawn&);
    void Resort48(ARidgePawn&);
    TArray<TSharedPtr<struct FPineClerk>> BeachGuests48;
    TArray<TWeakObjectPtr<class UProceduralMeshComponent>> BeachParts48[3];
    int BeachMode48=-1,LastBeachCount48=-1,LastFront48=-1,LastWind48=-2;
    double NextBeach48=0,NextMine48=0;
    void LoadCommuters(ARidgePawn&);
    FEntryWays EntryWays;
    TMap<int,int> LegacyDoors;
    void OpenCommunity(ARidgePawn&);
    void Gatherings(ARidgePawn&,float);
    FIslandBedrooms Bedrooms;
    bool CanUseBed(const ARidgePawn& P,int Index)const;
    IslandActions::FPlayer Motion;
    TArray<float> Cabin;
    TWeakObjectPtr<UProceduralMeshComponent> SaloonTemplate;
    void Swing(ARidgePawn&,UProceduralMeshComponent*,IslandActions::FDoor&,int,double);
    void Rider(ARidgePawn&,FIslandTraveller&,TSharedPtr<FPineClerk>&,const FString&,const FVector&,double,double,int,const FVector&);
    void StartPose(ARidgePawn&,int,double Seconds=0,int Bed=-1);
    void ShowLife(ARidgePawn&,APlayerController&,float);
    void PlayerFrame(ARidgePawn&,const float*,int,FVector,double,bool,bool bOperatorFrame=false);
    void LifeInput(ARidgePawn&,APlayerController&,const IslandActions::FUseTarget&);
    FRoomIndex RoomIndex,StudioIndex;
    TMap<int,FStudioPost> Studios;
    void FurnishOffices(uint32 Expected);
    int WaitingForDoor=-1;
    TArray<float> MealPoses;
    void AssignBeds(ARidgeIsland&);
    void RestTick(ARidgePawn&);
    void LivingRooms(ARidgePawn&,ARidgeIsland&);
    bool Watching(int Key)const;
    bool InBed(int Key)const;
    bool WakeResident(int J);
    void AnswerAfterWaking(ARidgePawn&);
    void Chat(ARidgePawn&,int);
    double SpeechStarted=-1;
    void EndConversation();
    bool Reply(ARidgePawn&,bool);
    void NeighbourInput(ARidgePawn&,APlayerController&,bool ConfirmOffer);
    void HelpTick(ARidgePawn&);
    void FollowNote();
    FString Notebook(int Line)const;
    FString SocialHint(int Key)const;
    FString Speech(int Line)const;
    void SocialSound(ARidgePawn&,const TCHAR*,int);
    TMap<int,FNeighbourBody> Guests;
    // Visible stationary guests only. Rebuilt in Gatherings before street
    // traffic moves. No world-wide search or persistent obstacle actors.
    TArray<FVector> MeetingFeet;
    TArray<int> Around;
    int LastPlanMinute=-1,LastWorkMinute=-1;
    FVector SocialCenter=FVector(1.e7);
    int TalkingTo=-1,ChatPage=0,Overheard=-1,SpeechTurn=0;
    double ChatEnd=0,NextExchange=0,HearUntil=0;
    bool Notes=false;
    int NoteIndex=0;
    TMap<TCHAR,int> LifeLetters;
    TStrongObjectPtr<class UTexture2D> LifeGlyphs;
    TStrongObjectPtr<class UTexture2D> IslesGlyphs;
    TMap<TCHAR,int32> IslesLetters;
    TWeakObjectPtr<class USpotLightComponent> Torch;
    TWeakObjectPtr<class UPointLightComponent> TorchFill;
    void SetTorchVisible(bool bEnabled);
    bool FarBeam=false;
    void BeamMode(ARidgePawn&);
    void AimTorch(ARidgePawn&);
    static constexpr int FindLimit=3;
    static constexpr float FindChance(bool Covered){return Covered?.03f:.01f;}
    void Scatter(ARidgePawn&);
    TArray<int> Finds;
    TArray<FString> Tales;
    TArray<FIslandRoom> Rooms;
    TArray<int> NearbyRooms,LocalTraffic;
    TArray<FIslandLocal> Locals;
    TMap<int,double> Fear,Hail,Cover,GuardFire;
    TMap<int,FVector> Threat;
    FVector Escape(int Key,FVector Feet,FVector DestinationPoint) const
    {
        const auto* ThreatPosition=Threat.Find(Key);
        if(!ThreatPosition||Fear.FindRef(Key)<=World.Time)return DestinationPoint;
        const FVector Away=(Feet-*ThreatPosition).GetSafeNormal2D();
        if(FVector::DistSquared2D(Feet,*ThreatPosition)>2450.*2450.||Away.IsNearlyZero())return DestinationPoint;
        const FVector PlannedDirection=(DestinationPoint-Feet).GetSafeNormal2D();
        if((PlannedDirection|Away)>.35)return DestinationPoint;
        const FVector Side(-Away.Y,Away.X,0);
        const double Sign=FMath::Abs(PlannedDirection|Side)>.1?FMath::Sign(PlannedDirection|Side):(Key%2?1.:-1.);
        return Feet+(Away+Side*Sign*.56)*170.;
    }
    float BanditYaw=0;
    FVector EscapeHeading=FVector::ZeroVector;
    double EscapeRemaining=0;
    TSharedPtr<struct FPineClerk> Bandit;
    double Punch=0;
    int Robbed=-1,Listener=-1,OfferFrom=-1,OfferBook=-1;
    double OfferEnd=0,SceneAt=0;
    FVector LastStreet=FVector(1.e7),LastHouse=FVector(1.e7);
    int ServiceKind(int)const;
    void CounterService(FLanRunner&,int);
    double NextTrip=0;
    TArray<FVector2D> Outing(ARidgePawn&,FVector,FVector);
    TMap<int,TWeakObjectPtr<class UCapsuleComponent>> PersonalSpace;
    TMap<int,double> LastDeathSound;
    int FallFrame(ARidgePawn& P,int Key,int Art,FVector Feet);
    double BodyDuration(int Key) const
    {
        // Somebody infected lies still for twenty real seconds, then rises.
        return World.Converted.Contains(Key)?480.:86400.;
    }
    void Separate(ARidgePawn&);
    void OpenLife();
    void OpenOffices(ARidgePawn& P);
    void OpenHomes(ARidgePawn& P);
    void OpenVillages(ARidgePawn& P);
    void MountDoor(ARidgePawn& P,class ARidgeDoor& Door,int Type);
    TSharedPtr<struct FApartmentDoors> HomeParts;
    TArray<float> OfficeMoves;
    int32 OfficeStart[16]={},OfficeLength[16]={};
    void Daily(ARidgePawn&,float);
    void Wave(ARidgePawn&);
    void Wound(ARidgePawn&,int,int);
    void AskResident(ARidgePawn&,int);
    void Inquiry(ARidgePawn&,int WitnessKey);
    void StartRequest(int,int,int);
    void Finish(int);
    int Book(int)const;
    FString Instruction(const FIslandRequest&)const;
    void Businesses(ARidgePawn&,float);
    TArray<FIslandTraveller> Travellers;
    TArray<FIslandTrip> Trips;
    TArray<int> Drivers,CloseWalkers;
    TArray<FIntPoint> RecentOffers;
    TMap<int,FVector> Passing;
    TMap<int,double> PassUntil;
    int NewOffer(int Resident);
    TMap<int,TArray<int>> OnFoot;
    void PlanWalks();
    TMap<int,int> Roads;
    double NextRoster=0;
    void LoadRoutes();
    IslandTransit::FServices Transit;
    TSharedPtr<struct FStreetFleet> StreetCars,TouringCars;
    TSharedPtr<struct FIslandStreets> Streets;
    void PrepareStreets(ARidgeIsland* District);
    void StreetScenery(ARidgePawn&,float,FCollisionQueryParams&);
    void StartServices(ARidgePawn&);
    void ServiceAt(int32 Index);
    void StreetService(ARidgePawn&,FIslandTraveller&,float,int&,int&,FCollisionQueryParams&,const FCollisionQueryParams&);
    FString JourneyName(int32 Key)const;
    void DriveDay(FIslandTraveller& A);
    void AdvanceTrips();
    FString DestinationText(int Key) const;

    FVector CabinFeet[6]={};
    FPoliceUnit Pursuit;
    double NextDiscovery=0.,DetainedUntil=0.;
    TFuture<TArray<FVector2D>> ChasePlan;
    bool CityResident(int Key)const;
    bool Sworn(int Key)const;
    void Investigate(ARidgePawn& P);
    void SendPatrol(const FVector& Destination);
    void Apprehend(ARidgePawn& P,FIslandResponse& Officer,float Dt);

    TArray<FIslandTrip> PoliceRoads;
    TArray<FIslandPrecinct> Stations;
    bool CoastPost(int Index)const{return Index>=2380&&Doors.IsValidIndex(Index);}
    bool IsPlannedLot(int Index)const{return Index>Built&&Stations.Num()>1&&Index<Stations[1].Door;}
    bool VisibleDoor(int Index) const
    {
        if(const int32* Key=SecretPin.Find(Index))
        {
            const auto* SurveyBook=World.Chronicle.Books.Find(Id);
            return SurveyBook&&SurveyBook->Visited.FindRef(*Key)!=0;
        }
        return Planned||Index<=Built||CoastPost(Index)||(Stations.Num()>1&&Index>=Stations[1].Door);
    }
    TArray<FPoliceUnit> Units;
    FIslandTraveller MotorPool[3];
    const FIslandPrecinct* MotorStation()const
    {return Stations.FindByPredicate([](const auto& S){return S.Door==2311;});}
    void Standby(ARidgePawn&);
    static int CarsFor(int Threats){return FMath::Clamp((Threats+1)/2,0,3);}
    void LoadPoliceRoads(ARidgePawn&);
    bool OpenBlocks(ARidgePawn&,FArchive&);
    void Dispatch(ARidgePawn* ListenerPawn=nullptr);
    void Reinforce(ARidgePawn&,float);
    void ClearUnits(ARidgePawn&);
    void HitInfected(ARidgePawn&,int,const FVector&,const struct FRidgeBallistics&,int,int Shooter=-1);
    void ShowCar(ARidgePawn&,FIslandTraveller&,bool);
    void HideCar(ARidgePawn&,FIslandTraveller&);
    bool CitizenHit(ARidgePawn&,FVector,FVector,double,float,float,bool);
    void Patrol(ARidgePawn&,float);
    void Commute(ARidgePawn&,float);
    bool TrafficLoaded=false;
    FLanWorld World;
    TArray<FLanBody> Bodies;
    float WildClock=0;
    TArray<FLanStreet> Street;
    TArray<uint8> StreetGrid;
    TArray<float> Moves,ZombieMoves[6];
    int32 ZombieStart[6][5]={},ZombieLength[6][5]={};
    struct FEmitter
    {
        TWeakObjectPtr<class UAudioComponent> Voice;
        FVector Last=FVector::ZeroVector;
        int Frame=-1,Clip=-1;
        double GaitFrame=0;
        ResidentPose::FStrideProgress StrideProgress;
        double Stamp=0,BrakeAt=0,Stalled=0,CallAt=0;
        float Level=0,Shade=0,Speed=0,Distance=0;
        bool Chasing=false;
        FString Sample;
    };
    TMap<int,FEmitter> Sources;
    TMap<FString,TArray<uint8>> Samples;
    TSharedPtr<struct FPlaceSounds> PlaceSounds;
    using FPlaceMixer=TFunctionRef<void(int,const FString&,FVector,float,float,float,float)>;
    void MixPlaces(ARidgePawn&,FVector,double,float,FPlaceMixer);
    TSet<FString> MaleOperators;
    TMap<int,double> NextPain;
    void OperatorVoice(ARidgePawn&,int,bool);
    void PeerGunSound(ARidgePawn&,FVector,int,bool,bool);
    float Enclosure=0,StreetLevel=0,SoundClock=0;
    double MurmurAt=0,AcousticProbeAt=0,HornAt=0,NatureAt=0,ThunderAt=0,RoomAt=0,ScuffAt=0,GrowlAt=0,ReportAt=0;
    float Shelter=0,Facades=0;
    FVector StreetDirection=FVector::ZeroVector;
    void GunReflection(ARidgePawn&,float);
    void Soundscape(ARidgePawn&,float);
    int StyleStart[ResidentPose::Styles]={},StyleLength[ResidentPose::Styles]={};
    int StrideFrame(ARidgePawn&,int Key,int Art,FVector Feet,int Clip,int Frame);
    void StepSound(ARidgePawn&,int,FVector,int,int);
    void CueAt(ARidgePawn&,FString,FVector,float,float=1,float Range=3100);
    TMap<int,TWeakObjectPtr<class ARidgeDoor>> Flats;
    TMap<int,double> VisitUntil;
    int Guest=-1;
    double AnswerBy=0;
    void Visit(ARidgePawn&,bool,bool,bool);
    void ReachDoor(ARidgePawn&,class ARidgeDoor&,IslandActions::EHands);
    bool AtHome(int J)const;
    bool Invite(int J,int Who);
    void FlatsTick(ARidgePawn&);
    void Populate(ARidgePawn&);
    void AssignInfestedYard(ARidgePawn& Pawn);
    void YardTick(ARidgePawn& Pawn,APlayerController& Controller);
    bool HelpYard(ARidgePawn& Pawn);
    TWeakObjectPtr<class UPointLightComponent> YardLamps[6];
    TSharedPtr<FPineClerk> MineWorker;
    FString YardHint;
    int32 YardContact=0;
    void Type(FLanInfected&,int);

    int ClipStart[ResidentPose::Count]={},ClipCount[ResidentPose::Count]={},FocusTown=-1;
    // Shared in-between poses for the fitted walk and run loops.
    static constexpr int GaitSlices=8;
    int GaitStart[2]={INDEX_NONE,INDEX_NONE};
    void OpenStreet();
    TMap<int,FNeighbourBody> PeerWalks;
    TSharedPtr<struct FAdventurerPaths> PeerPaths;
    void BindPeerPaths(ARidgePawn& P);
    int32 PeerRegion(const FVector& Feet)const;
    bool PeerAccess(int32 Region,const FVector& SitePoint,double Range=4.5)const;
    TMap<int,FIslandRoomSearch> RoomSearches;
    bool ChooseAction(ARidgePawn&,int,float,bool,bool,const FCollisionQueryParams&);
    void PlacePeers(ARidgePawn&);
    bool PeerBridgeFloor(FVector& Feet)const;
    void StepPeer(ARidgePawn&,int,float,bool,bool,int&,const FCollisionQueryParams&);
    int AdvancePeerSearches();
    int NextPeerSearch=0,NextVisibleSearch=0;
    void TownTick(ARidgePawn& P,float Dt);
    void Converse(ARidgePawn& P,FLanRunner& R,int I);
    void InitWild(ARidgePawn& P);
    void WildTick(ARidgePawn& P,float Dt);
    bool Shot(ARidgePawn& P,const FHitResult& Hit,FVector Direction,float Distance,float Power,bool Melee);
    FString Id,Notice,Filter;
    int64 ActiveGun=0;
    bool Playing=false,Blocked=false,Armed=false;
    TMap<int,float> ReactionUntil;
    FVector HitPose(int Key,FVector Feet,float Facing,float Now) const
    {
        const float Remaining=ReactionUntil.FindRef(Key)-Now;
        if(Remaining<=0)return Feet;
        const float Pulse=FMath::Sin(PI*FMath::Min(1.f,Remaining/.24f));
        return Feet-(FRotator(0,Facing,0).Vector()*5.+FVector(0,0,3))*Pulse;
    }
    TMap<int32,Isles::FCarView> LocalCars;
    void ShoreTraffic(ARidgePawn& Pawn,float Delta);
    Isles::FStreetScene CoastLife;
    void StreetLocals(ARidgePawn& Visitor,APlayerController& Input,float StepSeconds);
    bool ShoreImpact(ARidgePawn& Visitor,int32 LocalId,const FVector& Point,const FVector& Ray,
                     int32 Injury,bool HeadStrike);
    bool ShoreSight(ARidgePawn& Visitor,const FVector& FeetCm,const Isles::FStreetAlarm& Alarm) const;
    void ShoreResponse(ARidgePawn& Visitor,float StepSeconds);
    void StreetCase(ARidgePawn& Visitor,APlayerController& Input,const Isles::FDirectory& Atlas);
    TMap<int32,Isles::FWorkerView> Employees;
    Isles::FWindowView AtWindow;
    void ShoreEmployees(ARidgePawn& Visitor,float StepSeconds,int32 GreetAtCounter);
    void ShoreFront(ARidgePawn& Visitor,APlayerController& Input,float StepSeconds);
    void OfferServices(const Isles::FDirectory& Borough,int32 WindowNumber);
    bool OrderHere(ARidgePawn& Visitor,int32 WindowNumber,int32 Option);
    int32 ParcelPin(const Isles::FDirectory& Borough)const;
    Isles::FPractice Training;
    Isles::FReception Reception;
    void LodgeTick(ARidgePawn& Visitor,APlayerController& PC);
    bool RegisterGuest(int32 Hotel,int32 RoomKey,const Isles::FDirectory& Booklet);
    bool CheckBag(int32 Hotel,int32 BagIndex);
    bool CheckOut(int32 Hotel);
    bool CounterTrade(FLanRunner& Runner,int32 StoreId,int32 ItemCode,bool Exchange);
    void Sports(ARidgePawn& Pawn,APlayerController& PC,float Delta);
    bool Borrow(ARidgePawn& Pawn,const Isles::FSite& Centre);
    void ReturnLoan(ARidgePawn& Pawn,bool Scored);
    bool PracticeAim(ARidgePawn& Pawn) const;
    void MarkTarget(ARidgePawn& Pawn,FVector Origin,FVector Direction);
    void SyncGun(ARidgePawn& P);
    void Encounter(ARidgePawn& P);
    bool Inspect=false,RestoreTorch=false;
    int InspectWeapon=-1;
    bool CanFire() const {return World.Time>=DetainedUntil&&!Motion.Busy()&&!Inspect && Armed && !Panel && !Blocked;}
    TWeakObjectPtr<class UProceduralMeshComponent> CarModel, Tourer, DeliveryVan;
    TArray<TWeakObjectPtr<class UPointLightComponent>> Lamps;
    bool CarTried=false;
    float CarSpeed=0,WheelAngle=0,MirrorClock=0,DriveBlocked=0;
    int MirrorIndex=0;
    double LastScare=-100.;
    TWeakObjectPtr<class USceneCaptureComponent2D> Mirrors[2];

    void RearView(ARidgePawn&,float);
    void Fright(ARidgePawn&,float);
    void Car(ARidgePawn& P,APlayerController& PC,float Dt,bool Use);
    FVector2D Center={102400,102400},Mouse={-1,-1},DragFrom,Anchor;
    double MapRadius=204800;
    double AtlasRadius=204800.;
    int32 DistrictStart=INDEX_NONE;
    bool ChartWeather=false;
    // One snapshot per operator. Monotonic deadlines are local to this session.
    struct FPeerSignal
    {
        FString Skin;
        FVector Point=FVector::ZeroVector;
        double Ready=0,Consider=0,VisitUntil=0;
    };
    TMap<FString,FPeerSignal> PeerSignals;
    bool ScanPeers(const FString& Observer,const FVector& ScanOrigin,const FVector* PlayerFeet,double Seconds);
    bool ConsiderSignal(int I,const FVector* PlayerFeet,bool Panic,double Seconds);
    bool PeerFinder=false;
    float Sensitivity=1;
    bool Dragging=false,ShowMeters=true,Planned=false;
    TWeakObjectPtr<class ARidgeLobby> Stand;
    int DisplaySlot=-2;
    bool Workshop=false;
    float DropTime=0;
    TWeakObjectPtr<class UPointLightComponent> PickupLight;
    void RefreshDrops(ARidgePawn& P);
    bool Discard(ARidgePawn& P,FLanRunner& R,int Index);
    static bool ScannedMesh(UProceduralMeshComponent* Component,int Kind);
    IslandActions::FUseTarget Interaction(ARidgePawn& P)const;
    bool Recover(FLanRunner& R,int Index,int64 PickedId=0,bool OneOnly=false);
    int FilterShop=0,PageShop=0,Offer=0,Recipient=0;
    int PendingPart=0,PendingProduct=0;
    double PartClickedAt=0.;
    bool ShopLinkClick(int Product,FVector2D At,double Now);
    bool Locker=false;
    bool FromLoadout=false;
    void SetLoadoutPage(bool OpenVault);
    TMap<FString,FString> Names;
    TArray<int> Listing() const;
    void MarketInput(ARidgePawn& P,APlayerController& PC);
    int ExitAtPosition(FVector Position) const;
    bool Extract(ARidgePawn& P);
    bool Depart(FLanRunner& R,FVector Location);
    int Meet(FVector Position) const;
    bool Befriend(FLanRunner& R,int Peer);
    void ChooseExits(ARidgePawn& P);
    FVector Marker(int Key) const;
    FString MarkerName(int Key) const;
    void OperatorTick(ARidgePawn& P);
    void ReportOperator(int Slot,bool Dead);
    TMap<FString,TSharedPtr<FPineClerk>> FallenMeshes;
    struct FReport { FString Text; bool Dead; float Seconds; };
    TArray<FReport> ReportsHUD;
    double NextRosterCheck=0;
    TArray<FVector> OutdoorSites(ARidgePawn& P,FRandomStream& Draw,int Stride,int Margin) const;
    bool IsOpen(const FString& Skin) const {return World.CanChoose(Skin);}
    int Grab=-1;
    FLanItem Ghost;
    FIntPoint Grip;
    TMap<int,TStrongObjectPtr<class UTexture2D>> Tiles;
    TArray<TStrongObjectPtr<class UTexture2D>> Sheets;
    TStrongObjectPtr<class UTexture2D> LoadoutIcons;
    TStrongObjectPtr<class UTexture2D> DailyIcons;
    TStrongObjectPtr<class UTexture2D> MarketGlyphs;
    struct FMapBlock
    {
        TArray<FVector2D> Outline;
        TArray<uint8> Indices;
        FVector2D Center=FVector2D::ZeroVector;
        double Radius=0;
        int Height=0;
    };
    TArray<FMapBlock> Blocks;
    bool LoadShoreFronts();
    static FVector2D ChartTileOrigin(int32 TileKey);
    void CacheChartTiles(const FVector2D& FocusCM,double RangeCM,bool UseShores,bool IncludeCore);
    struct FContourRun
    {
        FBox2D Bounds=FBox2D(ForceInit);
        TArray<FVector2D> Path;
        int Kind=0;
    };
    TArray<FContourRun> Contours;
    TArray<uint8> Roof;
    float ScreenYaw=0;
    bool HeadingSet=false,Indoors=false,HasExit=false;
    double ExitAt=0;
    FVector2D ExitDoor=FVector2D::ZeroVector,ExitRoad=FVector2D::ZeroVector;
    int TargetDoor=0;
    FVector2D Goal,From;
    bool Navigating=false;
    TSharedPtr<TArray<uint8>,ESPMode::ThreadSafe> Cost;
    Isles::FPlanRef Itinerary;
    int32 EmbarkLine=INDEX_NONE;
    bool CarDirections=false;
    bool LandOnly=true;
    int32 RegionalStart=INDEX_NONE;
    TMap<int32,int32> SitePin;
    TSet<int32> WardsWithLandmarkDoors;
    TMap<int32,FString> SiteKeywords;
    TMap<int32,int32> SecretPin;
    int32 CurrentCellar=INDEX_NONE;
    bool LocalChart=true;
    void ExploreCellars(ARidgePawn& Pawn);
    void Directions(FVector2D StartCm);
    TArray<FVector2D> Journey(FVector2D StartCm,FVector2D EndCm,bool Motor) const;
    TFuture<TArray<FVector2D>> PendingPath;
    TArray<FVector2D> Path;
    int StepIndex=0,Generation=0,Requested=0;
    double RetryAt=0;
    void Navigate(FVector2D To,int Door);
    FVector2D Steering=FVector2D::ZeroVector;
    double ProbeAt=0;
    void Guide(ARidgePawn& P);
    void Menu(ARidgePawn& P,APlayerController& PC,int Next);
    int HoverDoor() const;
    bool Pickup121=false;
    FVector2D Badge(int I)const;
    int PostStory(int Slot,int Serial)const;
    double NextHunt=0;
    int ChartTab=0,PageStart=0,ChosenJob=0,JobRoute=-1;
    int OfferSlot=-1,OfferSerial=0;
    bool ConfirmDrop=false;
    TArray<int> Personal;
    int OfferedFight()const{return OfferSlot>=384?OfferSlot-383:0;}
    int ConversationTask(int Key)const;
    int PendingTask=-1;
    void OfferTask();
    void AcceptTask();
    void RefreshJournal();
    void TrackPersonal(int Index);
    void EndPersonal(int Index);
    void ExpirePersonal(FVector Here);
    int Reward(int Kind,int Story)const;
    FString Brief(int Key,int Story,int Kind)const;
    void ChartInput(ARidgePawn&,APlayerController& PC);
    void Land(ARidgePawn&,FLanRunner&);
    void TrackLesson(ARidgePawn&,int);
    void Practice(ARidgePawn&,bool);
    int PostOwner(int Slot)const;
    int Issue(int Slot)const;
    bool Available(int Slot,int Edition,bool OperatorRequest=false)const;
    bool Take(int Who,int Slot,int Edition);
    int Specialty(int Key)const;
    FString Resident(int Key)const;
    int Narrative(int Key)const;
    int Method(int Key,int Fallback)const;
    FString Title121(int Key,int Story)const;
    FString Aftermath(int Key,bool Done)const;
    FString History(int Key,int Story)const;
    void ResolveFight(int Kind);
    bool BulletinInput(ARidgePawn&,bool Click,bool Released);
    static constexpr int Built=243;

    int Panel=0,Cursor=0,Mark=0;
    static constexpr int ProfilePanel=9;
    static constexpr int LootPanel=11;
    int64 LootDropId=0,LootSelectionId=0;
    FString LootOwnerId;
    TArray<FLanItem>* LootItems(const FVector& Here);
    bool TakeLoot(FLanRunner& RecipientKit,const FVector& Here,int64 SelectedId,bool OneOnly);
    // Lobby: read-only view of every adventurer's warehouse.
    static constexpr int StashPanel=10;
    FString StashSkin;
    int StashList=0,StashPage=0;
    bool InventoryOpen()const{return Panel==1||Panel==ProfilePanel;}
    struct FPublicPhone
    {
        FVector Feet;
        TWeakObjectPtr<class UProceduralMeshComponent> Mesh;
        TWeakObjectPtr<class UProceduralMeshComponent> Receiver;
        int DisplayCode=INDEX_NONE;
    };
    TArray<FPublicPhone> Booths;
    TArray<int> Cards;
    int PublicPhone=-1,CardIndex=0;
    float DialTime=-1,HangUpTime=0;
    FString CallStatus;
    bool HasPhone()const;
    void GiveCard(int Source);
    void PlacePhones(ARidgePawn& P);
    void OpenContacts(ARidgePawn& P,APlayerController& PC,int Booth);
    void PhoneInput(ARidgePawn& P,APlayerController& PC,float Dt,bool Click);
    bool Dial(ARidgePawn& P,bool VisitHome);
    int PhoneRoom(int Person)const;
    FString PhoneAddress(int Key)const;
    float Interval=0,MessageTime=0,RestTime=0;
    TMap<TCHAR,int> Font;
    TStrongObjectPtr<class UTexture2D> PrecinctGlyphs;
    TArray<FString> Addresses;
    TArray<FVector> Doors;
    struct FMapRow
    {
        int Door=0,Contract=0;
        FString Caption;
        bool Recent=false;
    };
    TArray<FMapRow> Results;
    TArray<int> RecentDoors;
    TSharedPtr<class SEditableText> AddressEdit;
    TSharedPtr<class SWidget> AddressLayer;
    TWeakObjectPtr<class UGameViewportClient> AddressViewport;
    int FirstAddress=0,LastAddressClick=-1;
    double AddressClickTime=0;
    bool AddressMouseDown=false;
    void BeginAddressEdit(ARidgePawn& P);
    void EndAddressEdit();
    void ReadAddresses();
    void SelectAddress(ARidgePawn& P,int RowIndex);
    void ClickAddress(ARidgePawn& P,int RowIndex,double Seconds);
    void Open(ARidgePawn& P);
    void Enter(ARidgePawn& P);
    void Update(ARidgePawn& P,APlayerController& PC,float Dt);
    void Paint(ARidgePawn& P,UCanvas* C);
    bool Store(ARidgePawn& P,bool Background=false);
    bool LeaveAfterLoss(ARidgePawn& P);
    void Hurt(ARidgePawn& P,int Damage,bool Head=false,bool Front=false,bool PlayVoice=true);
    void Say(const FString& S){Notice=S;MessageTime=5;}
    void Action(FLanRunner& R,int Key);
    int64 ConfirmReturnId=-1;
    bool ReturnDelivery(FLanRunner& R,int Index);
    bool ExchangeArm(FLanRunner& R,int Kind,bool CashPurchase=false);
    struct FRewardPin
    {
        int Slot=-1,Serial=0,Issuer=-1,Story=-1,Item=0;
        FVector Feet=FVector::ZeroVector;
        double Range=0;
    };
    TArray<FRewardPin> RewardPins;
    FRewardPin FollowIssuer;
    FString IssuerLabel(const FRewardPin& Pin)const;
    FString IssuerFloor(const FRewardPin& Pin)const;
    FString IssuerDirection(const FRewardPin& Pin,const FVector& PlayerFeet,float HeadingDegrees)const;
    int IssuerDoor(const FRewardPin& Pin)const;
    void RouteToIssuer(const FRewardPin& Pin);
    bool IssuerNearby=false;
    int IssuerRoute=-1;
    double NextPinCheck=0,NextIssuerCheck=0;
    bool ItemSearch=false,CommitSearch=false;
    bool RoomOpen(int J)const;
    bool IssuerPoint(int Key,FVector& Point)const;
    bool CurrentIssuer(FRewardPin& Pin)const;
    bool FindRewards(FVector Here,bool Frame);
    void FollowReward(int RowIndex);
    void UpdateIssuer();
    TArray<FVector2D> PinLayout()const;
    int PinAt(FVector2D Pos)const;
    void Search();
};
