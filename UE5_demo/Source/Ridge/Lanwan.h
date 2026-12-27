#pragma once
#include "CoreMinimal.h"
#include "ResidentPose.h"
#include "Async/Async.h"
#include "UObject/StrongObjectPtr.h"

class ARidgePawn;
class UCanvas;

// Time is measured in island seconds. Never use the host clock for deadlines.
struct FLanItem
{
    int64 Id=0;
    int Kind=0,Cell=0;
    int Loaded=0,Spare=0,Count=1,Durability=100;
    bool Vertical=false;
    friend FArchive& operator<<(FArchive& A,FLanItem& I){return A<<I.Id<<I.Kind<<I.Cell<<I.Vertical<<I.Loaded<<I.Spare<<I.Count<<I.Durability;}
};
struct FLanRunner
{
    FVector Position=FVector::ZeroVector;
    FRotator Face=FRotator::ZeroRotator;
    int Cash=0,Bank=0,Hp=100,Trust=0,Done=0,Spawn=-1,Size=0;
    float Food=88,Rest=95,Energy=100,Cold=0;
    double Due=0,Down=0,Return=0;
    int Destination=0;
    int64 Equipped=0,PackId=0,Armor=0,Helmet=0;
    int Mass() const;
    bool SwapPack(int Index);
    TArray<FLanItem> Bag,Vault,Remains;
    bool Put(FLanItem Item);
    int Find(int Kind) const {return Bag.IndexOfByPredicate([Kind](auto& I){return I.Kind==Kind;});}
    friend FArchive& operator<<(FArchive& A,FLanRunner& R)
    {
        return A<<R.Position<<R.Face<<R.Cash<<R.Bank<<R.Hp<<R.Trust<<R.Done<<R.Spawn<<R.Size
          <<R.Food<<R.Rest<<R.Energy<<R.Cold<<R.Due<<R.Down<<R.Return<<R.Destination<<R.Equipped<<R.PackId<<R.Armor<<R.Helmet<<R.Bag<<R.Vault<<R.Remains;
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
};

struct FLanDrop
{
    FLanItem Item;
    FVector Pos=FVector::ZeroVector;
    float Yaw=0;
    TWeakObjectPtr<class UProceduralMeshComponent> Mesh;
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
    int Peer=-1;
    double PlanAt=0,ChatUntil=0;
    float Phase=0,DisplayAt=0;
    bool Walking=false,Running=false;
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
struct FLanWorld
{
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
    TMap<int,int> Injuries;
    TMap<int,double> FatalAt;
    FVector LastCrime=FVector::ZeroVector;
    double WantedUntil=0,CallAt=0,OutbreakAt=0,OutbreakStart=0;
    int Fatalities=0;
    void Crime(FArchive& A){A<<Injuries<<FatalAt<<LastCrime<<WantedUntil<<CallAt<<Fatalities<<OutbreakAt;}
    // One human profile regardless of chosen skin. Never copied into the AI roster.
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
    int Agents=40,Edition=0,Wave=0;
    TMap<int,FIslandRequest> Contracts;
    TMap<int,int> Memories;
    TSet<int64> Taken;
    TMap<int,int> Purses;
    TMap<int,double> Meals;
    void Life(FArchive& A){A<<Agents<<Edition<<Wave<<Contracts<<Memories<<Taken<<Purses<<Meals;}
    TArray<FLanPeer> Peers;
    TArray<FLanDrop> Drops;
    TArray<FLanInfected> Wild;
    static constexpr int WaveSize=20,WildLimit=24;
    static constexpr double SpawnClearance=18000.;
    void ScheduleOutbreak()
    {
        // One random instant in the third island day, independent of task or lobby activity.
        FRandomStream Rng(HashCombineFast(Seed,Wave));
        OutbreakAt=Time+Rng.RandRange(2*86400,3*86400-1);
    }
    void Incident(FArchive& A)
    {
        A<<OutbreakStart;
        for(auto& Z:Wild)A<<Z.DispatchRoute<<Z.RiseAt;
    }
    TSet<int> Converted;
    TMap<int,double> Hosted;
    void Outbreak(FArchive& A)
    {
        for(auto& Z:Wild)A<<Z.Kind<<Z.Carrier<<Z.Resting<<Z.Decide;
        A<<Converted<<Hosted;
    }
    // One local account, keyed by its current appearance for legacy island code.
    FString Owner;
    TArray<FString> Unlocked;
    TMap<int64,FString> Models,Contacts;
    TArray<int> Exits;
    bool InRaid() const {return Exits.Num()==10;}
    bool FinishLoss();
    void Extra(FArchive& A){A<<Owner<<Unlocked<<Models<<Contacts<<Exits;}
    bool Snapshot() const;
    FLanRunner& Account(const FString& Skin);
    bool CanChoose(const FString& Skin) const;
    void Roster(const TArray<FString>& Names);
    void ShopAI(FLanPeer& Peer);
    void Advance(double Seconds);
    void Archive(FArchive& A);
    bool Save();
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
    bool Police=false,Parked=false;
    double LastShop=0;
    TSharedPtr<struct FPineClerk> Driver;
};
struct FIslandResponse
{
    TSharedPtr<struct FPineClerk> Figure;
    FVector Feet=FVector::ZeroVector;
    double Strike=0;
    float Heading=0;
    TArray<FVector2D> Route;
    int Next=0;
    int Ammo=12;
    double ReloadUntil=0;
};

struct FPoliceUnit
{
    FIslandTraveller Car;
    FIslandResponse Officers[2];
    int Route=INDEX_NONE,Order=0,FirstKey=0,Crew=1;
    double Depart=0,Delay=0,NextShot=0;
    bool Arrived=false;
};

struct FLanwan
{
    TWeakObjectPtr<class USpotLightComponent> Torch;
    bool FarBeam=false;
    void BeamMode(ARidgePawn&,bool);
    void Scatter(ARidgePawn&);
    TArray<int> Finds;
    TArray<FString> Tales;
    TArray<FIslandRoom> Rooms;
    TArray<int> NearbyRooms,LocalTraffic;
    TArray<FIslandLocal> Locals;
    TMap<int,double> Fear,Hail,Cover,GuardFire;
    TMap<int,FVector> Threat;
    FVector Escape(int Key,FVector Feet,FVector Goal) const
    {
        const auto* From=Threat.Find(Key);
        if(!From||Fear.FindRef(Key)<=World.Time)return Goal;
        const FVector Away=(Feet-*From).GetSafeNormal2D();
        if(FVector::DistSquared2D(Feet,*From)>1000.*1000.||Away.IsNearlyZero())return Goal;
        const FVector Planned=(Goal-Feet).GetSafeNormal2D();
        if((Planned|Away)>.35)return Goal;
        const FVector Side(-Away.Y,Away.X,0);
        const double Sign=FMath::Abs(Planned|Side)>.1?FMath::Sign(Planned|Side):(Key%2?1.:-1.);
        return Feet+(Away+Side*Sign*.56)*170.;
    }
    float BanditYaw=0;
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
        return World.Converted.Contains(Key)?FMath::Max(36.,ClipCount[ResidentPose::Dead]*.8):480.;
    }
    void Separate(ARidgePawn&);
    void OpenLife();
    void Daily(ARidgePawn&,float);
    void Wave(ARidgePawn&);
    void Wound(int,int);
    void AskResident(ARidgePawn&,int);
    void Inquiry(ARidgePawn&);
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
    void DriveDay(FIslandTraveller& A);
    void AdvanceTrips();
    FString DestinationText(int Key) const;

    FVector CabinFeet[6]={};
    FIslandResponse Responders[3];
    TArray<FIslandTrip> PoliceRoads;
    TArray<FPoliceUnit> Units;
    static int CarsFor(int Threats){return FMath::Clamp((Threats+1)/2,0,3);}
    void LoadPoliceRoads();
    void Dispatch();
    void Reinforce(ARidgePawn&,float);
    void ClearUnits(ARidgePawn&);
    void HitInfected(ARidgePawn&,int,const FVector&,const struct FRidgeBallistics&,int);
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
        double Stamp=0,BrakeAt=0,Stalled=0,CallAt=0;
        float Level=0,Shade=0,Speed=0,Distance=0;
        bool Chasing=false;
        FString Sample;
    };
    TMap<int,FEmitter> Sources;
    TMap<FString,TArray<uint8>> Samples;
    float Enclosure=0,StreetLevel=0,SoundClock=0;
    double MurmurAt=0,AcousticProbeAt=0,HornAt=0,NatureAt=0,ThunderAt=0,RoomAt=0,ScuffAt=0,GrowlAt=0,ReportAt=0;
    float Shelter=0,Facades=0;
    FVector StreetDirection=FVector::ZeroVector;
    void GunReflection(ARidgePawn&,float);
    void Soundscape(ARidgePawn&,float);
    int StyleStart[ResidentPose::Styles]={},StyleLength[ResidentPose::Styles]={};
    int StrideFrame(ARidgePawn&,int Key,int Art,FVector Feet,int Clip,int Frame);
    void StepSound(ARidgePawn&,int,FVector,int,int);
    void CueAt(ARidgePawn&,FString,FVector,float,float=1);
    TMap<int,TWeakObjectPtr<class ARidgeDoor>> Flats;
    TMap<int,double> VisitUntil;
    int Guest=-1;
    double AnswerBy=0;
    void Visit(ARidgePawn&,bool,bool,bool);
    bool AtHome(int J)const;
    bool Invite(int J,int Who);
    void FlatsTick(ARidgePawn&);
    void Populate(ARidgePawn&);
    void Type(FLanInfected&,int);

    int ClipStart[ResidentPose::Count]={},ClipCount[ResidentPose::Count]={},FocusTown=-1;
    void OpenStreet();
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
    void SyncGun(ARidgePawn& P);
    void Encounter(ARidgePawn& P);
    bool Inspect=false,RestoreTorch=false;
    int InspectWeapon=-1;
    bool CanFire() const {return !Inspect && Armed && !Panel && !Blocked;}
    TWeakObjectPtr<class UProceduralMeshComponent> CarModel, Tourer, DeliveryVan;
    TArray<TWeakObjectPtr<class UPointLightComponent>> Lamps;
    bool CarTried=false;
    float CarSpeed=0;
    void Car(ARidgePawn& P,APlayerController& PC,float Dt);
    FVector2D Center={102400,102400},Mouse={-1,-1},DragFrom,Anchor;
    double MapRadius=204800;
    float Sensitivity=1;
    bool Dragging=false,ShowMeters=true,Planned=false;
    TWeakObjectPtr<class ARidgeLobby> Stand;
    int DisplaySlot=-2;
    bool Workshop=false;
    float DropTime=0;
    TWeakObjectPtr<class UPointLightComponent> PickupLight;
    void RefreshDrops(ARidgePawn& P);
    bool Discard(ARidgePawn& P,FLanRunner& R,int Index);
    int Nearby(ARidgePawn& P)const;
    bool Recover(FLanRunner& R,int Index);
    int FilterShop=0,PageShop=0,Offer=0,Recipient=0;
    bool Locker=false;
    TMap<FString,FString> Names;
    TArray<int> Listing() const;
    void MarketInput(ARidgePawn& P,APlayerController& PC);
    int ExitAtPosition(FVector Position) const;
    bool Extract(ARidgePawn& P);
    bool Depart(FLanRunner& R,FVector Location);
    int Meet(FVector Position) const;
    bool Befriend(FLanRunner& R,int Peer);
    void ChooseExits();
    bool IsOpen(const FString& Skin) const {return World.CanChoose(Skin);}
    int Grab=-1;
    FLanItem Ghost;
    FIntPoint Grip;
    TMap<int,TStrongObjectPtr<class UTexture2D>> Tiles;
    TArray<TStrongObjectPtr<class UTexture2D>> Sheets;
    struct FMapBlock
    {
        TArray<FVector2D> Outline;
        TArray<uint8> Indices;
        FVector2D Center=FVector2D::ZeroVector;
        double Radius=0;
        int Height=0;
    };
    TArray<FMapBlock> Blocks;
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
    void AskForWork();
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
    bool Available(int Slot,int Edition)const;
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
    float Interval=0,MessageTime=0,RestTime=0;
    TMap<TCHAR,int> Font;
    TArray<FString> Addresses;
    TArray<FVector> Doors;
    TArray<int> Results;
    void Open(ARidgePawn& P);
    void Enter(ARidgePawn& P);
    void Update(ARidgePawn& P,APlayerController& PC,float Dt);
    void Paint(ARidgePawn& P,UCanvas* C);
    bool Store(ARidgePawn& P);
    bool LeaveAfterLoss(ARidgePawn& P);
    void Hurt(ARidgePawn& P,int Damage,bool Head=false,bool Front=false);
    void Say(const FString& S){Notice=S;MessageTime=5;}
    void Action(FLanRunner& R,int Key);
    void Search();
};
