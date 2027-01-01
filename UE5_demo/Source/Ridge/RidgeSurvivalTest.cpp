#include "Lanwan.h"
#include "IslandClimate.h"
#include "CrowdPose.h"
#include "RentalDrive.h"
#include "RidgeBallistics.h"
#include "IslandDirectory.h"
#include "BridgeFootway.h"
#include "AdventurerPaths.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeRentalDriveTest,"Ridge.Survival.RentalDrive",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeRentalDriveTest::RunTest(const FString&)
{
    const FVector Slope=FVector(-.18,.09,1.).GetSafeNormal();
    const auto Body=RentalDrive::Chassis(FRotator(0,339.6,0),Slope);
    TestTrue(TEXT("Front and rear level with slope"),FMath::Abs(Body.GetAxisX()|Slope)<.0001);
    TestTrue(TEXT("Cross slope"),FMath::Abs(Body.GetAxisY()|Slope)<.0001);
    TestTrue(TEXT("Banked road allowed"),RentalDrive::Road(12.,Slope.Z));
    TestFalse(TEXT("Do not climb wall"),RentalDrive::Road(33.,1.)||RentalDrive::Road(2.,.4));
    TestTrue(TEXT("Reverse from existing front contact"),RentalDrive::Separating(FVector(-3,0,0),FVector(-1,0,0)));
    TestFalse(TEXT("No advancing through obstacle"),RentalDrive::Separating(FVector(3,0,0),FVector(-1,0,0)));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeCrowdWeatherTest,"Ridge.Survival.CrowdWeather",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeCrowdWeatherTest::RunTest(const FString&)
{
    FCrowdPoseBudget Budget;
    uint8 Delays[64]={};
    int32 Updated[64]={};
    for(uint64 Tick=1;Tick<=32;++Tick)
    {
        int32 Work=0;
        for(int32 I=0;I<64;++I)if(Budget.Allow(Tick,Delays[I],false)){++Work;++Updated[I];}
        TestEqual(TEXT("Bound the simultaneous refresh on a turn"),Work,FCrowdPoseBudget::Limit);
        uint8 CloseDelay=0;
        TestTrue(TEXT("Nearby or scoped figures bypass queue"),Budget.Allow(Tick,CloseDelay,true));
    }
    for(int32 Total:Updated)TestEqual(TEXT("Steady crowd shares updates"),Total,4);
    for(int32 Seed:{1,77,312,928})
    {
        int WetSamples=0,BreezySamples=0,Longest=0,Continuous=0;
        constexpr int Samples=7*24*12;
        for(int I=0;I<Samples;++I)
        {
            const auto Sky=IslandClimate::At(FVector::ZeroVector,I*300.,Seed);
            if(Sky.Rain+Sky.Snow>=.015f){++WetSamples;++Continuous;}
            else {Continuous=0;if(Sky.Wind>=7.f)++BreezySamples;}
            Longest=FMath::Max(Longest,Continuous);
        }
        AddInfo(FString::Printf(TEXT("seed %d, wet %d/%d, dry wind %d, longest wet spell %d game minutes"),
            Seed,WetSamples,Samples,BreezySamples,Longest*5));
        TestTrue(TEXT("Rain and dry wind both occur"),WetSamples>0&&WetSamples<Samples/4&&BreezySamples>Samples/10);
        TestTrue(TEXT("Dry break within three game hours"),Longest<=36);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgePoliceWitnessTest,"Ridge.Survival.PoliceWitness",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgePoliceWitnessTest::RunTest(const FString&)
{
    FLanwan City;
    City.Street.SetNum(124);
    TestFalse(TEXT("Adventurers outside city jurisdiction"),City.CityResident(24)||City.CityResident(123));
    TestTrue(TEXT("City resident protected"),City.CityResident(4));
    TestTrue(TEXT("Police and army distinguished"),City.Sworn(17)&&!City.Sworn(18));
    City.Rooms.SetNum(2);City.Rooms[1].Village=1;
    TestTrue(TEXT("City and village distinguished"),City.CityResident(20000)&&!City.CityResident(20001));
    auto& State=City.World;
    State.Time=86350.;
    State.Unreported.Add(FResidentCase{TEXT("A"),4,State.Time});
    FResidentRemains Body;
    Body.At=State.Time;Body.Slot=4;
    TestFalse(TEXT("Same day"),State.Unreported[0].Discoverable(Body,86399.));
    TArray<uint8> Bytes;
    FMemoryWriter Writer(Bytes);State.ArchiveCases(Writer);
    State.Unreported.Reset();
    FMemoryReader Reader(Bytes);State.ArchiveCases(Reader);
    if(!TestEqual(TEXT("Stored evidence"),State.Unreported.Num(),1))return false;
    State.Time+=86400.;
    TestTrue(TEXT("No automatic call at midnight"),State.Warrants.IsEmpty()&&State.Unreported[0].Discoverable(Body,State.Time));
    Body.At+=1.;
    TestFalse(TEXT("A different death in the same slot"),State.Unreported[0].Discoverable(Body,State.Time));
    State.ReportCrime(State.Unreported[0].Offender,FVector::ZeroVector,true);
    TestTrue(TEXT("Warrant follows offender"),State.Warrants.FindRef(TEXT("A"))>State.Time&&!State.Warrants.Contains(TEXT("B")));
    auto& Road=City.PoliceRoads.AddDefaulted_GetRef();
    Road.Start=44;
    Road.Points={FVector(0,0,0),FVector(4000,0,0),FVector(9000,0,0)};
    Road.Arc={0.f,4000.f,9000.f};
    City.SendPatrol(FVector(4000,120,0));
    TestTrue(TEXT("Board before driving from station"),City.Pursuit.Depart>State.Time&&!City.Pursuit.OnFoot()&&City.Pursuit.Along==0.);
    TestTrue(TEXT("Stop short of suspect on station route"),City.Pursuit.Route==0&&City.Pursuit.ReportStop==3480.);
    TestTrue(TEXT("Separate from outbreak"),City.Units.IsEmpty()&&State.Calls.IsEmpty());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandCharacterRangeTest,"Ridge.Survival.CharacterRange",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandCharacterRangeTest::RunTest(const FString&)
{
    for(const auto& Band:{CharacterRange::Adventurer,CharacterRange::Street,CharacterRange::Commuter,
        CharacterRange::Interior,CharacterRange::Guest,CharacterRange::IslandPost,CharacterRange::Shore,
        CharacterRange::Counter,CharacterRange::Beach,CharacterRange::Fallen,CharacterRange::Sleeper,
        CharacterRange::Motorist,CharacterRange::Infected})
    {
        TestTrue(TEXT("Preload before double distance"),Band.Cm(false)>Band.Original*200.);
        TestTrue(TEXT("Retain bodies while backing away"),Band.Cm(true)>Band.Cm(false)&&Band.Cm(true,true)>Band.Cm(true));
    }
    FRoomIndex RoomsByPosition;
    RoomsByPosition.Add(FVector(9700.,0.,0.),41);
    RoomsByPosition.Add(FVector(-10500.,0.,0.),42);
    TSet<int> FoundRooms;
    RoomsByPosition.Nearby(FVector::ZeroVector,[&](int RoomId){FoundRooms.Add(RoomId);},3);
    TestTrue(TEXT("Outer room cells are queried on both sides"),FoundRooms.Contains(41)&&FoundRooms.Contains(42));
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeOperatorTest,"Ridge.Survival.AdventurerActions",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeOperatorTest::RunTest(const FString&)
{
    FAdventurerPlayback State;
    using EEvent=FAdventurerPlayback::EEvent;
    auto Pose=[&](double Now,double Distance,int32 Weapon=INDEX_NONE,int32 Group=-1,FName Variant=NAME_None,
                   bool Run=false,bool Talk=false,bool Rest=false,bool Aim=false)
    {
        return State.Sample(Now,Now/24.,Weapon,Group,Variant,Distance,Run,Talk,Rest,Aim);
    };
    TestTrue(TEXT("Blocked operator returns to idle"),Pose(0.,0.).Action==TEXT("Unarmed.Idle"));
    const auto Walk=Pose(1.,112.);
    TestTrue(TEXT("Three strides per walk clip"),Walk.Action==TEXT("Unarmed.Walk")&&FMath::IsNearlyEqual(Walk.Phase,1./3.));
    const double Before=State.Stride;
    TestTrue(TEXT("Respawn does not trigger a step"),Pose(2.,500.).Action==TEXT("Unarmed.Idle")&&State.Stride==Before);
    TestTrue(TEXT("Conversation"),Pose(3.,0.,-1,-1,NAME_None,false,true).Action==TEXT("Unarmed.Talk"));
    const auto Rest=Pose(4.,0.,1,0,TEXT("usp"),false,false,true);
    TestTrue(TEXT("Rest holsters the gun"),Rest.Weapon==INDEX_NONE&&Rest.Action==TEXT("Unarmed.Crouch"));
    const auto Sidearm=Pose(5.,0.,1,0,TEXT("usp"),false,false,false,true);
    TestTrue(TEXT("Real sidearm"),Sidearm.Raised&&Sidearm.Action==TEXT("Pistol.Aim")&&Sidearm.Weapon==1);
    TestTrue(TEXT("M4 uses Carbine"),Pose(6.,12.,0,3,TEXT("m4a1")).Action==TEXT("Carbine.Walk"));
    TestTrue(TEXT("AK uses its own action"),Pose(7.,5.,11,3,TEXT("ak47"),true).Action==TEXT("Ak47.Run"));
    State.Begin(EEvent::Shoot,8.,4.);
    TestTrue(TEXT("Moving fire"),Pose(9.,5.,1,0).Action==TEXT("Pistol.WalkShoot"));
    TestTrue(TEXT("Running fire"),Pose(10.,5.,1,0,NAME_None,true).Action==TEXT("Pistol.RunShoot"));
    TestTrue(TEXT("Stationary fire"),Pose(11.,0.,1,0).Action==TEXT("Pistol.Shoot"));
    State.Begin(EEvent::Reload,12.,2.);
    const auto Magazine=Pose(13.,0.,0,3,TEXT("m4a1"));
    TestTrue(TEXT("Reload follows actual interval"),Magazine.Action==TEXT("Carbine.Reload")&&Magazine.Once&&
        Magazine.Reloading&&!Magazine.Raised&&FMath::IsNearlyEqual(Magazine.Phase,.5));
    TestTrue(TEXT("Idle after reload"),Pose(14.,0.,1,0).Action==TEXT("Pistol.Idle"));
    State.Begin(EEvent::Pickup,16.,4.);
    const auto Pickup=Pose(17.,0.,1,0);
    TestTrue(TEXT("Hands free during pickup"),State.UsingHands(17.)&&Pickup.Weapon==INDEX_NONE&&
        Pickup.Action==TEXT("Unarmed.Pickup")&&!State.UsingHands(20.));
    TestTrue(TEXT("Playback reset after clock rewind"),Pose(12.,0.,1,0).Weapon==1);
    State.Begin(EEvent::Use,21.,18.);
    const auto Supply=Pose(30.,0.,0,3,TEXT("m4a1"));
    TestTrue(TEXT("Supplies use a bounded interaction"),Supply.Action==TEXT("Unarmed.Interact")&&
        Supply.Weapon==INDEX_NONE&&State.UsingHands(30.)&&FMath::IsNearlyEqual(Supply.Phase,.5)&&
        !State.UsingHands(39.)&&Pose(39.,5.,0,3,TEXT("m4a1")).Action==TEXT("Carbine.Walk"));
    const auto Seated=FAdventurerPose::Driver(1.5);
    TestTrue(TEXT("Seated driver keeps animating"),Seated.Action==TEXT("Unarmed.SitIdle")&&
        Seated.InCar&&Seated.Seconds==1.5&&!Seated.Once&&Seated.Weapon==INDEX_NONE);
    const auto Down=FAdventurerPose::Fallen(8.);
    TestTrue(TEXT("Do not loop death"),Down.Once&&Down.Action==TEXT("Death.Default")&&Down.Weapon==INDEX_NONE);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeBridgeWalkTest,"Ridge.Survival.BridgeFootway",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeBridgeWalkTest::RunTest(const FString&)
{
    FBridgeFootway Deck;
    FVector Ground;
    int32 Bank=0;
    TestFalse(TEXT("Older maps need no bridge data"),Deck.Project(FVector2D(0.,0.),Bank,Ground));
    TArray<FBridgeFootway::FSample> Survey;
    for(int32 K=0;K<=50;++K)
        Survey.Add({FVector(0.,2.*K,26.+.04*K),FVector(-1.,0.,.01),8.278,2.*K});
    Deck.Build(Survey);
    TestFalse(TEXT("Do not extend the bridge onto land"),Deck.Project(FVector2D(0.,-50.),Bank,Ground));
    TestFalse(TEXT("Do not pull in a nearby boat"),Deck.Project(FVector2D(1200.,5000.),Bank,Ground));
    TestTrue(TEXT("Project an outer grid cell onto the walkway"),
        Deck.Project(FVector2D(1100.,5000.),Bank,Ground)&&Bank==-1&&
        FMath::IsNearlyEqual(Ground.X,951.45,.01)&&FMath::IsNearlyEqual(Ground.Z,2702.6855,.01));
    TArray<FVector2D> Walk={{1060.,5000.},{50.,5100.},{-50.,5200.},{-650.,5300.}};
    TArray<double> Lengths;
    Deck.Align(Walk[0],Walk,Lengths);
    TestTrue(TEXT("Keep one walkway when the route crosses lane markings"),
        Lengths.Num()==4&&FMath::IsNearlyEqual(Lengths.Last(),300.,.01)&&
        Walk[0].X>950.&&Walk[1].X>950.&&Walk[2].X>950.&&Walk[3].X>950.);
    Deck.Align(FVector2D(-970.,5300.),Walk,Lengths);
    TestTrue(TEXT("Keep the opposite walkway when starting on that side"),
        Walk[0].X< -950.&&Walk.Last().X< -950.);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLongWalkTest,"Ridge.Survival.AdventurerPaths",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLongWalkTest::RunTest(const FString&)
{
    constexpr int32 Size=160;
    FAdventurerPaths Routes;
    TBitArray<> Pavement(false,Size*Size);
    for(int32 Y=3;Y<152;++Y)for(int32 X=4;X<150;++X)
        if(X!=80||Y<8)Pavement[Y*Size+X]=true;
    // Diagonally adjacent cells alone cannot connect the island.
    Pavement[152*Size+150]=true;
    Routes.Build(Size,[&](int32 K){return bool(Pavement[K]);});
    const int32 Start=140*Size+73,Finish=140*Size+84;
    TestTrue(TEXT("The far side of a long wall can still be reached"),
        Routes.Region(Start)==Routes.Main&&Routes.Region(Finish)==Routes.Main);
    TestTrue(TEXT("No diagonal island joins or out-of-bounds destinations"),
        Routes.Region(152*Size+150)!=Routes.Main&&Routes.At(-1)==INDEX_NONE&&
        Routes.Nearest(FVector2D(-200.,130.),4.5)==INDEX_NONE);
    TestEqual(TEXT("A target 4.68 metres behind a barrier is out of range"),
        Routes.Nearest(FVector2D(149.5,156.18),4.5,Routes.Main),INDEX_NONE);
    TestEqual(TEXT("A reachable pavement can be selected without changing the marker"),
        Routes.Nearest(FVector2D(149.5,155.89),4.5,Routes.Main),151*Size+149);
    TestEqual(TEXT("Never walk off a single isolated cell"),
        Routes.Explore(152*Size+150,1),INDEX_NONE);
    TestEqual(TEXT("An off-grid start does not create a route"),
        Routes.Explore(INDEX_NONE,1),INDEX_NONE);
    TSet<int32> Choices;
    for(int32 Pass=0;Pass<10;++Pass)
    {
        const int32 Next=Routes.Explore(Start,Pass);
        if(Next==Start||Routes.Region(Next)!=Routes.Main)
        {AddError(TEXT("Exploration escaped the original land mass"));return false;}
        Choices.Add(Next);
    }
    TestTrue(TEXT("A stranded traveller can explore more than one place"),Choices.Num()>1);
    FAdventurerPaths::FSearch Active;
    TArray<int32> Walk;
    int32 Left=0;
    TestFalse(TEXT("Enqueue with no allowance"),Routes.Advance(Active,Start,Finish,Left,Walk));
    bool Complete=false;
    for(int32 Turn=0;Turn<500&&!Complete;++Turn)
    {
        Left=3;
        Complete=Routes.Advance(Active,Start,Finish,Left,Walk);
        if(Left<0){AddError(TEXT("Overspent a search slice"));return false;}
    }
    if(!TestTrue(TEXT("A full detour, including a 132 metre retreat"),
        Complete&&Walk.Num()>264&&Walk[0]==Start&&Walk.Last()==Finish))return false;
    for(int32 J=1;J<Walk.Num();++J)
    {
        const int32 A=Walk[J-1],B=Walk[J];
        const int32 DX=B%Size-A%Size,DY=B/Size-A/Size;
        if(FMath::Abs(DX)>1||FMath::Abs(DY)>1||!Pavement[B]||!Pavement[A+DX]||!Pavement[A+DY*Size])
        {AddError(TEXT("Path left the survey or clipped a corner"));return false;}
    }
    FAdventurerPaths::FSearch Direct;
    TArray<int32> SameRow;
    Left=1;
    TestTrue(TEXT("A continuous horizontal street takes one expansion"),
        Routes.Advance(Direct,Start,Start-50,Left,SameRow)&&Left==0&&SameRow.Num()==51&&SameRow.Last()==Start-50);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeFootPathTest,"Ridge.Survival.FootBypass",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeFootPathTest::RunTest(const FString&)
{
    FFootBypass Detour;
    const FVector Start=FVector::ZeroVector,Goal(480.,0.,0.);
    Detour.Steps={FVector(0.,36.,0.),FVector(36.,36.,0.)};
    TestEqual(TEXT("Clear the planter corner before changing direction"),
        Detour.Next(FVector(0.,30.,0.),Goal,1.),FVector(0.,36.,0.));
    TestEqual(TEXT("Continue after reaching the tested turning point"),
        Detour.Next(FVector(0.,35.7,0.),Goal,1.),FVector(36.,36.,0.));
    auto Barrier=[](const FVector&,const FVector& Next)
    {
        return Next.X<95.||Next.X>225.||FMath::Abs(Next.Y)>105.;
    };
    TestTrue(TEXT("Walk around a blocked lane"),Detour.Plan(Start,Goal,Barrier));
    FVector Step=Start;
    int32 Advances=0;
    while(Detour.Active()&&Advances++<60)
    {
        const FVector Then=Detour.Next(Step,Goal);
        if(!Detour.Active())break;
        TestTrue(TEXT("Continuous free steps"),Barrier(Step,Then)&&FVector::Dist2D(Step,Then)<69.);
        Step=Then;
    }
    TestTrue(TEXT("End near the far side"),!Detour.Active()&&FVector::Dist2D(Step,Goal)<55.);
    // Two walkers meet on the centre line with no static obstacle.
    // A diagonal step still crowds the other walker, so start sideways.
    const FVector Waiting(110.,0.,0.);
    auto PassWalker=[&](const FVector& From,const FVector& Next)
    {
        return FMath::PointDistToSegment(Waiting,From,Next)>=110.;
    };
    TestTrue(TEXT("Bypass the person on a clear pavement"),Detour.Plan(Start,Goal,PassWalker));
    Step=Start;Advances=0;
    while(Detour.Active()&&Advances++<60)
    {
        const FVector Then=Detour.Next(Step,Goal);
        if(!Detour.Active())break;
        if(Advances==1)TestTrue(TEXT("First step leaves the queue"),Then.X<=0.&&FMath::Abs(Then.Y)>10.);
        TestTrue(TEXT("Maintain separation between points"),PassWalker(Step,Then));
        Step=Then;
    }
    TestTrue(TEXT("Rejoin the pavement"),!Detour.Active()&&FVector::Dist2D(Step,Goal)<55.);
    // A worker heading to an interior aisle must go around reception
    // without backing through the door or skipping a blocked segment.
    const FVector LobbyEnd(840.,0.,0.),Reception(434.,0.,0.);
    auto ClearDesk=[&](const FVector& Foot,const FVector& Target)
    {
        return Target.X>=-42.&&FMath::PointDistToSegment(Reception,Foot,Target)>=178.;
    };
    TestTrue(TEXT("Plan the longer indoor route"),Detour.Plan(Start,LobbyEnd,ClearDesk,84.));
    Step=Start;
    for(const auto& Point:Detour.Steps)
    {
        TestTrue(TEXT("Keep the crossing walkable"),ClearDesk(Step,Point)&&FVector::Dist2D(Step,Point)<119.);
        Step=Point;
    }
    TestTrue(TEXT("Reach the aisle behind reception"),FVector::Dist2D(Step,LobbyEnd)<55.);
    // Open on the back only. Walking towards the entrance must begin
    // by leaving the booth, even though that increases the distance.
    auto Booth=[](const FVector& Foot,const FVector& Target)
    {
        for(double Part:{.25,.5,.75,1.})
        {
            const FVector P=FMath::Lerp(Foot,Target,Part);
            const double Across=FMath::Abs(P.Y);
            if(P.X>=-75.&&P.X<72.&&Across<70.&&(P.X>27.||Across>29.))return false;
        }
        return true;
    };
    TestTrue(TEXT("Back out of a recess"),Detour.Plan(Start,Goal,Booth,36.));
    TestTrue(TEXT("Exit is behind"),Detour.Active()&&Detour.Steps[0].X<0.);
    Step=Start;
    for(const auto& Point:Detour.Steps)
    {
        TestTrue(TEXT("Stay outside the walls"),Booth(Step,Point)&&FVector::Dist2D(Step,Point)<51.);
        Step=Point;
    }
    TestTrue(TEXT("Resume travel after leaving the recess"),Step.X>300.);
    TestFalse(TEXT("Sealed cell has no bypass"),Detour.Plan(Start,Goal,[](const FVector&,const FVector&){return false;}));
    TestFalse(TEXT("No stale path"),Detour.Active());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeMarketShifts,"Ridge.Survival.MarketShifts",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeMarketShifts::RunTest(const FString&)
{
    auto Roster=[](bool FullCode,bool WrongWard,bool Duplicate)
    {
        Isles::FDirectory DistrictBook;
        auto Site=[&](int32 Code,int32 Ward,const TCHAR* Use,FString Tags)
        {
            DistrictBook.Index.Add(Code,DistrictBook.Addresses.Num());
            auto& Record=DistrictBook.Addresses.AddDefaulted_GetRef();
            Record.Code=Code;Record.Ward=Ward;Record.Use=Use;Record.Tags=MoveTemp(Tags);
        };
        for(int32 Stall=4270;Stall<=4281;++Stall)
        {
            Site(900000+Stall,WrongWard?41:42,TEXT("shifts"),FString::FromInt((FullCode?700000:0)+Stall));
            Site(Stall,42,TEXT("market"),FString());
            Site(700000+Stall,42,TEXT("desk"),FString());
        }
        // A later survey may number a market outside the original twelve.
        Site(4579,45,TEXT("market"),FString());
        Site(704579,45,TEXT("desk"),FString());
        Site(904579,45,TEXT("shifts"),TEXT("4579"));
        if(Duplicate)Site(920001,42,TEXT("shifts"),TEXT("704270"));
        return DistrictBook;
    };
    for(bool FullCode:{false,true})
    {
        auto Book=Roster(FullCode,false,false);
        if(!TestTrue(TEXT("Read stall or counter number"),Book.LinkCounters()))return false;
        const auto* NewShift=Book.Duties.Find(904579);
        TestTrue(TEXT("Resolve from the address book without a fixed range"),NewShift&&
            NewShift->Customer==704579&&NewShift->Workplace==4579);
        for(int32 Stall=4270;Stall<=4281;++Stall)
        {
            const auto* Shift=Book.Duties.Find(900000+Stall);
            const auto* Counter=Book.Services.Find(700000+Stall);
            TestTrue(TEXT("Both directions point to the same seller and workplace"),Shift&&Counter&&
                Shift->Workplace==Stall&&Shift->Customer==700000+Stall&&Counter->Office==Stall&&Counter->Staff==900000+Stall);
        }
    }
    TestFalse(TEXT("A counter cannot be in another district"),Roster(false,true,false).LinkCounters());
    TestFalse(TEXT("A counter cannot have two owners"),Roster(false,false,true).LinkCounters());
    auto Missing=Roster(false,false,false);
    Missing.Addresses[Missing.Index.FindChecked(704579)].Use=TEXT("park");
    TestFalse(TEXT("A market cannot serve as its own missing counter"),Missing.LinkCounters());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandEveningTest,"Ridge.Survival.EveningAndStride",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandEveningTest::RunTest(const FString&)
{
    ResidentPose::FStrideProgress MotionProbe;
    for(int32 Tick203=0;Tick203<60;++Tick203)
    {
        const bool Waiting203=MotionProbe.Stationary(FVector(Tick203%2?3.:-3.,0.,Tick203%3),Tick203/60.);
        if(Tick203>16)TestTrue(TEXT("Small collision corrections settle to idle"),Waiting203);
    }
    TestFalse(TEXT("Resume after clearing obstacle"),MotionProbe.Stationary(FVector(28.,0.,0.),1.));
    for(int32 Tick203=1;Tick203<80;++Tick203)
        TestFalse(TEXT("Continuous walking"),MotionProbe.Stationary(FVector(28.+Tick203*2.,0.,0.),1.+Tick203/60.));
    for(int Hz:{20,30,60,120})
    {
        ResidentPose::FStrideProgress AtWall;
        for(int Step=0;Step<Hz;++Step)
        {
            const double Elapsed=double(Step)/Hz;
            const bool Waiting=AtWall.Stationary(FVector(Step%2?7.:-7.,0.,Step%3),Elapsed);
            if(Elapsed>.32)TestTrue(TEXT("Repeated 14 cm reversals are not running"),Waiting);
        }
        TestFalse(TEXT("A committed step resumes the gait"),AtWall.Stationary(FVector(30.,0.,0.),1.));
        TestFalse(TEXT("A streamed figure starts a fresh sample"),AtWall.Stationary(FVector(30.,0.,0.),2.));
    }
    int32 AtNine203=0,Midnight203=0;
    for(int32 Circuit203=0;Circuit203<16;++Circuit203)
    {
        TestEqual(TEXT("Morning power restored"),IslandClimate::RoomPower(Circuit203,8.),1.f);
        TestEqual(TEXT("No midnight flash"),IslandClimate::RoomPower(Circuit203,23.99),IslandClimate::RoomPower(Circuit203,0.));
        AtNine203+=IslandClimate::RoomPower(Circuit203,21.)>0.f?1:0;
        Midnight203+=IslandClimate::RoomPower(Circuit203,0.)>0.f?1:0;
    }
    TestTrue(TEXT("Staggered lights out"),AtNine203<16&&AtNine203>Midnight203&&Midnight203==2);
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandKitTest,"Ridge.Survival.Expedition",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandKitTest::RunTest(const FString&)
{
    FLanPeer A,B;
    A.Id=TEXT("AnRen");B.Id=TEXT("Empty");
    FLanWorld Directory;
    Directory.Peers={A,B};
    TestTrue(TEXT("Assign codes"),Directory.RegisterOperators());
    Directory.Peers.Swap(0,1);
    TestTrue(TEXT("Changing order does not move profiles"),Directory.RegisterOperators()&&
        Directory.OperatorCode(A.Id)==TEXT("CC001")&&Directory.OperatorCode(B.Id)==TEXT("CC002"));
    Directory.OperatorCodes[B.Id]=TEXT("CC001");
    TestFalse(TEXT("Reject duplicate codes"),Directory.RegisterOperators());
    A.Collection.Add({17,4});A.Collection[0].Loaded=12;
    FIslandRun One,Two;
    One.Start(A,0);Two.Start(B,0);
    TestTrue(TEXT("No borrowed guns"),Two.Kit.Bag.IsEmpty()&&A.Collection.IsEmpty()&&One.Kit.Equipped==17);
    TArray<uint8> Bytes;
    FMemoryWriter Write(Bytes);Write<<One;
    FMemoryReader Read(Bytes);FIslandRun Loaded;Read<<Loaded;
    TArray<FLanDrop> Ground;
    Loaded.Settle(A,Ground,FVector::ZeroVector,true,Directory.Serial);
    Loaded.Settle(A,Ground,FVector::ZeroVector,true,Directory.Serial);
    TestTrue(TEXT("Exactly one gun after reload and extraction"),A.Collection.Num()==1&&A.Collection[0].Id==17);
    Loaded.Start(A,42);
    A.Cash=90;
    Loaded.Settle(A,Ground,FVector::ZeroVector,false,Directory.Serial);
    Loaded.Settle(A,Ground,FVector::ZeroVector,false,Directory.Serial);
    Two.Start(A,99);
    TestTrue(TEXT("No resurrection"),Ground.Num()==1&&Ground[0].Contents.Num()==1&&Ground[0].Contents[0].Id==17&&Two.Kit.Bag.IsEmpty()&&!A.Cash);
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandReturnTest,"Ridge.Survival.OperatorReturn",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandReturnTest::RunTest(const FString&)
{
    FLanWorld W;
    auto& Peer=W.Peers.AddDefaulted_GetRef();
    Peer.Id=TEXT("Traveller");
    if(!W.RegisterOperators())return false;
    auto& Run=W.Runs.Add(W.OperatorCode(Peer.Id));
    Peer.Collection.Add({++W.Serial,31});
    Peer.Collection.Last().Count=2;
    Run.Start(Peer,0);
    Run.Kit.Food=15;
    TestTrue(TEXT("Eat one pie"),Run.Eat()&&Run.Kit.Food==45&&Run.Kit.Bag.Num()==1&&Run.Kit.Bag[0].Count==1);
    Run.Kit.Food=95;
    TestFalse(TEXT("Save supplies when full"),Run.Eat());
    Run.Kit.Hp=30;
    TestTrue(TEXT("Prefer medicine over loot"),Run.LootScore({7,2},120)>Run.LootScore({8,17},120));
    TestEqual(TEXT("Skip incompatible ammunition"),Run.LootScore({9,7},20),0);
    TestFalse(TEXT("No profit from issued food"),Run.HasProfit(0));
    FLanItem Gun{++W.Serial,6};
    Gun.Loaded=12;
    TestTrue(TEXT("Worth returning"),Run.Kit.Put(Gun)&&Run.HasProfit(99));
    W.Owner=TEXT("AnRen");W.Exits.SetNum(10);
    W.People.Add(W.Owner).Hp=0;
    TestTrue(TEXT("Only the player lost"),W.FinishLoss()&&W.HasIsland()&&!W.InRaid());
    TestFalse(TEXT("Player cannot force an early retreat"),Run.Leaving);
    Run.Leaving=true;Run.Goal=17;Run.Seen=55;Run.Rival=4;
    W.PlayerAway=false;
    W.People.FindChecked(W.Owner).Hp=0;
    W.FinishLoss();
    TestTrue(TEXT("No rewards on player departure"),Peer.Collection.IsEmpty()&&!Run.Exited&&Run.Leaving
        &&Run.Goal==17&&Run.Seen==55&&Run.Rival==4);
    TArray<uint8> Bytes;
    FMemoryWriter Out(Bytes);Out<<Run;
    FMemoryReader In(Bytes);FIslandRun Next;In<<Next;
    TestTrue(TEXT("Carry injuries and finds"),Next.Leaving&&Next.Kit.Hp==30&&Next.Kit.Find(6)>=0);
    Next.Settle(Peer,W.Drops,FVector::ZeroVector,true,W.Serial);
    Next.Settle(Peer,W.Drops,FVector::ZeroVector,true,W.Serial);
    TestEqual(TEXT("Only one extraction"),Peer.Collection.Num(),2);
    Peer.Cash=500;
    W.ShopAI(Peer);
    int Balance=Peer.Cash;
    W.ShopAI(Peer);
    TestTrue(TEXT("Buy missing supplies once"),Balance<500&&Balance>=0&&Balance==Peer.Cash);
    for(int Round=1;Round<=30;++Round)
    {
        Next.Start(Peer,Round*100);
        TestTrue(TEXT("Keep the same gun"),Next.Kit.Equipped==Gun.Id);
        Next.Settle(Peer,W.Drops,FVector::ZeroVector,true,W.Serial);
        W.ShopAI(Peer);
    }
    TestEqual(TEXT("No recurring purchase of owned gear"),Peer.Cash,Balance);
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandPauseTest,"Ridge.Survival.IslandPause",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandPauseTest::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& W=Game->World;
    W.Owner=Game->Id=TEXT("AnRen");
    auto& Player=W.People.Add(W.Owner);
    Player.Spawn=90;
    Game->Doors.SetNum(11);
    for(int I=1;I<=10;++I){W.Exits.Add(I);Game->Doors[I]=FVector(I*2000,0,0);}
    const auto Points=W.Exits;
    W.Time=360;W.Driver=TEXT("Other");
    W.Town.AddDefaulted_GetRef().Feet=FVector(110,220,330);
    W.Contracts.Add(24).Deadline=1500;
    W.Runs.Add(TEXT("CC001")).Rival=25;
    W.AlarmUntil.Add(24,420);
    W.Searches.Add(24).Aim=FVector(1,2,3);
    TestFalse(TEXT("Outside extraction zone"),Game->Depart(Player,FVector::ZeroVector));
    TestTrue(TEXT("Player extracts alone"),Game->Depart(Player,Game->Doors[3]));
    TestTrue(TEXT("World retained"),W.HasIsland()&&!W.InRaid()&&W.Exits==Points&&W.Time==360&&
        W.Contracts.FindChecked(24).Deadline==1500&&W.Driver==TEXT("Other")&&W.Town[0].Feet==FVector(110,220,330));
    TArray<uint8> Bytes;
    FMemoryWriter Out(Bytes);W.Checkpoint(Out);
    FLanWorld Copy;Copy.Runs.Add(TEXT("CC001"));
    FMemoryReader In(Bytes);Copy.Checkpoint(In);
    TestTrue(TEXT("Encounter and search"),Copy.PlayerAway&&Copy.Runs.FindChecked(TEXT("CC001")).Rival==25&&
        Copy.AlarmUntil.FindRef(24)==420&&Copy.Searches.FindChecked(24).Aim==FVector(1,2,3));
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeReturnToExit,"Ridge.Survival.ReturnToExit",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeReturnToExit::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& W=Game->World;
    W.Owner=Game->Id=TEXT("AnRen");
    auto& Runner=W.People.Add(W.Owner);
    Runner.Spawn=91;
    Runner.Position=FVector(400.,500.,600.);
    Runner.Face=FRotator(-4.,65.,0.);
    for(int J=1;J<=10;++J)
    {
        W.Exits.Add(-J);
        W.ExitSites.Emplace(J*3000.,2000.,730.);
    }
    const FVector ExitFeet=W.ExitSites[3]+FVector(318.,-201.,88.);
    TestFalse(TEXT("Outside exit"),Game->Depart(Runner,W.ExitSites[3]+FVector(601.,0.,88.)));
    TestTrue(TEXT("Failed attempt keeps current position"),Runner.Position==FVector(400.,500.,600.)&&W.InRaid());
    if(!TestTrue(TEXT("Successful extraction"),Game->Depart(Runner,ExitFeet)))return false;
    TArray<uint8> Data;
    FMemoryWriter Writer(Data);
    W.Archive(Writer);W.Extra(Writer);W.Checkpoint(Writer);
    FLanWorld Loaded;
    FMemoryReader Reader(Data);
    Loaded.Archive(Reader);Loaded.Extra(Reader);Loaded.Checkpoint(Reader);
    if(!TestTrue(TEXT("Lobby reload"),Reader.AtEnd()&&!Reader.IsError()&&Loaded.PlayerAway))return false;
    Loaded.ExitSites.Init(FVector(100.,100.,500.),10);
    TestEqual(TEXT("New operator has no previous landing"),Loaded.Account(TEXT("Gign")).Spawn,-1);
    auto& Returning=Loaded.Account(TEXT("AnRen"));
    TestTrue(TEXT("Old exit number may move without moving the player"),
        Returning.Spawn>=0&&Returning.Position==ExitFeet&&Returning.Face==Runner.Face);
    Loaded.PlayerAway=false;
    Returning.Hp=0;
    TestTrue(TEXT("Death does not record an extraction"),Loaded.FinishLoss()&&Returning.Spawn<0&&Returning.Position.IsZero());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeTravellerKeys,"Ridge.Survival.TravellerKeys",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeTravellerKeys::RunTest(const FString&)
{
    FLanWorld W;
    TestEqual(TEXT("Default AI population"),W.Agents,100);
    for(int Count:{5,40,60,75,76,77,80,100})
    {
        W.Agents=Count;
        for(int I=0;I<24+Count;++I)
            if(W.TravelSlot(I)>=0)return false;
        for(int I=0;I<9800;++I)
        {
            const int Key=W.TravelKey(I);
            if(Key<24+Count||Key>=10000||W.TravelSlot(Key)!=I)return false;
            if(Count<=76&&Key!=100+I)return false;
        }
    }
    return true;
}


IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeDispatchArchiveTest,"Ridge.Survival.DispatchArchive",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeDispatchArchiveTest::RunTest(const FString&)
{
    FLanWorld Saved,Restored;
    Saved.Incident=73;
    Saved.OutbreakStart=172810.;
    Saved.Wild.AddDefaulted_GetRef().DispatchRoute=8;
    Saved.Calls.AddDefaulted_GetRef().Route=8;

    TArray<uint8> Data;
    FMemoryWriter Writer(Data);
    Saved.Journal(Writer);
    Saved.ArchiveDispatch(Writer);
    Restored.Wild.SetNum(Saved.Wild.Num()); // The base archive restores the roster first.
    FMemoryReader Reader(Data);
    Restored.Journal(Reader);
    Restored.ArchiveDispatch(Reader,Data.Num());
    TestTrue(TEXT("Read complete journal and dispatch"),!Reader.IsError()&&Reader.AtEnd());
    TestEqual(TEXT("Journal incident ID"),Restored.Incident,73);
    TestEqual(TEXT("Dispatch time"),Restored.OutbreakStart,Saved.OutbreakStart);
    TestEqual(TEXT("Infected route"),Restored.Wild[0].DispatchRoute,8);
    TestTrue(TEXT("Responding unit"),Restored.Calls.Num()==1&&Restored.Calls[0].Route==8);

    // The 93377d9a build wrote the same version without an array of dispatched cars.
    TArray<uint8> Early;
    FMemoryWriter EarlyWriter(Early);
    EarlyWriter<<Saved.OutbreakStart<<Saved.Wild[0].DispatchRoute<<Saved.Wild[0].RiseAt;
    const int64 End=EarlyWriter.Tell();
    uint32 Trailer=1;
    EarlyWriter<<Trailer;
    FMemoryReader EarlyReader(Early);
    Restored.Wild[0].DispatchRoute=INDEX_NONE;
    Restored.ArchiveDispatch(EarlyReader,End);
    TestTrue(TEXT("Leave checksum unread"),!EarlyReader.IsError()&&EarlyReader.Tell()==End);
    TestTrue(TEXT("Legacy route without cars"),Restored.Wild[0].DispatchRoute==8&&Restored.Calls.IsEmpty());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeFindTest,"Ridge.Survival.SparseFinds",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeFindTest::RunTest(const FString&)
{
    FLanWorld W;
    W.Taken.Add(-6);
    for(int I=-22;I<=2;++I)W.Drops.AddDefaulted_GetRef().Item.Id=I;
    W.ForgetFinds();
    if(!TestEqual(TEXT("Keep only manual drops on resume"),W.Drops.Num(),3))return false;
    TestTrue(TEXT("Keep item IDs"),W.Drops[0].Item.Id==0&&W.Drops.Last().Item.Id==2);
    TestTrue(TEXT("Remember collected cells"),W.Taken.Contains(-6));
    TestEqual(TEXT("Local cap"),FLanwan::FindLimit,3);
    TestEqual(TEXT("Outdoors"),FLanwan::FindChance(false),.01f);
    TestEqual(TEXT("Inside"),FLanwan::FindChance(true),.03f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResponseSoundTest,"Ridge.Survival.ResponseSound",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResponseSoundTest::RunTest(const FString&)
{
    const FString Folder=FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens");
    TArray<uint8> First;
    for(const TCHAR* Name:{TEXT("SirenVan"),TEXT("SirenCar"),TEXT("Motor1"),TEXT("Motor2"),
        TEXT("Tread0"),TEXT("Tread1"),TEXT("Beep"),TEXT("Dispatch"),TEXT("Outbreak"),TEXT("Brake"),
        TEXT("CruiserDoor"),TEXT("UspReport"),TEXT("UspMagazine"),TEXT("Arcade"),TEXT("Projector"),
        TEXT("Register"),TEXT("Latch"),TEXT("Crockery"),TEXT("Keys"),TEXT("Tools")})
    {
        TArray<uint8> Data;
        const FString Key(Name);
        if(!TestTrue(Key,FFileHelper::LoadFileToArray(Data,*(Folder/(Key+TEXT(".pcm"))))&&
            Data.Num()>2400&&Data.Num()%2==0&&Data.ContainsByPredicate([](uint8 B){return B!=0;})))continue;
        if(Key.StartsWith(TEXT("Siren")))
        {
            TestTrue(TEXT("Loop holds at least one second"),Data.Num()>=48000);
            if(First.IsEmpty())First=MoveTemp(Data);
            else TestTrue(TEXT("Distinct slow and fast sweeps"),First!=Data);
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeArrivalTest,"Ridge.Survival.Arrival",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeArrivalTest::RunTest(const FString&)
{
    FLanWorld World;
    World.Time=86400.;
    TSet<int> Starts;
    for(int I=0;I<8;++I)
    {
        World.Wave=I;
        World.ScheduleOutbreak();
        const double Wait=World.OutbreakAt-World.Time;
        TestTrue(TEXT("Third day window"),Wait>=172800&&Wait<259200);
        Starts.Add(int(Wait));
        World.Time=World.OutbreakAt;
    }
    TestTrue(TEXT("Event time varies"),Starts.Num()>1);
    TestTrue(TEXT("Scheduling creates no infected"),World.Wild.IsEmpty());
    TestEqual(TEXT("No call"),FLanwan::CarsFor(0),0);
    TestEqual(TEXT("Single case"),FLanwan::CarsFor(1),1);
    TestEqual(TEXT("Two officers in van"),FLanwan::CarsFor(2),1);
    TestEqual(TEXT("Two responding vehicles"),FLanwan::CarsFor(3),2);
    TestEqual(TEXT("Maximum response"),FLanwan::CarsFor(8),3);
    FLanwan City;
    City.World.Time=180000;
    City.PoliceRoads.SetNum(2);
    City.PoliceRoads[0].Start=44;
    City.PoliceRoads[1].Start=2307;
    for(int I=0;I<4;++I)City.World.Wild.AddDefaulted_GetRef().DispatchRoute=I<3?0:1;
    City.Dispatch();
    if(!TestEqual(TEXT("Independent calls"),City.Units.Num(),3))return false;
    TestEqual(TEXT("Van crew"),City.Units[0].Crew,2);
    TestEqual(TEXT("Second car"),City.Units[1].Crew,1);
    TSet<int> Channels;
    for(const auto& U:City.Units)for(int I=0;I<3;++I)Channels.Add(U.SirenKey()-I);
    TestEqual(TEXT("Independent siren, engine and tread per response"),Channels.Num(),9);
    TestTrue(TEXT("Clear station exit"),City.Units[1].Depart>City.Units[0].Depart);
    TestEqual(TEXT("Stations can depart in parallel"),City.Units[2].Depart,City.Units[0].Depart);
    const double OriginalDeparture=City.Units[2].Depart;
    City.World.Wild[0].HP=0;
    City.World.Time+=600.;
    City.Units.Reset();
    City.Dispatch();
    if(!TestEqual(TEXT("Do not duplicate existing units"),City.Units.Num(),3))return false;
    TestEqual(TEXT("Reconstruct original trip"),City.Units[2].Depart,OriginalDeparture);
    FLanwan Yard;
    Yard.Stations.AddDefaulted_GetRef().Door=2311;
    auto& Lane=Yard.PoliceRoads.AddDefaulted_GetRef();
    Lane.Start=2311;
    Lane.Points={{1000,0,0},{1000,2000,0},{1000,8000,0}};
    Lane.Arc={0,2000,8000};
    auto& Case=Yard.World.Wild.AddDefaulted_GetRef();
    Case.DispatchRoute=0;Case.Position=Lane.Points[1];
    Yard.Dispatch();
    if(!TestEqual(TEXT("One yard response"),Yard.Units.Num(),1))return false;
    const auto& Car=Yard.Units[0];
    TestEqual(TEXT("First sedan leaves its stall"),Car.Bay,0);
    TestTrue(TEXT("Continuous garage to road connection"),Car.Exit.Points.Num()>2&&
        Car.Exit.Points[0].X>2000&&Car.Exit.Points.Last().Equals(Lane.Points[0]));
    TestEqual(TEXT("Stop before the witness"),Car.ReportStop,1250.);
    TestEqual(TEXT("Preserve complete route"),Lane.Arc.Last(),8000.f);
    TestFalse(TEXT("A close car stays when the call ends"),Car.CanRetire(true,false,1200.));
    TestFalse(TEXT("Keep visible cars beyond streaming edge"),Car.CanRetire(true,true,10500.));
    TestTrue(TEXT("Unseen distant car may retire"),Car.CanRetire(true,false,10500.));
    auto& Recall=Yard.Units[0];
    Recall.Returning=true;
    Recall.Along=Recall.ReportStop+Recall.Exit.Arc.Last();
    for(int TickIndex=0;TickIndex<900&&Recall.Along>0.;++TickIndex)
    {
        const double Previous=Recall.Along;
        Recall.Along=Recall.ReturnStep(1./30.,Recall.Exit.Arc.Last());
        TestTrue(TEXT("Approach station continuously"),Recall.Along<Previous&&Previous-Recall.Along<32.);
    }
    TestEqual(TEXT("Return stops exactly at stall"),Recall.Along,0.);
    Recall.Released=true;Recall.Bay=INDEX_NONE;
    Yard.World.Time+=500.;
    Yard.Dispatch();
    TestTrue(TEXT("New report reuses slot and leaves yard again"),Yard.World.Calls.Num()==1&&
        Yard.Units.Num()==1&&!Yard.Units[0].Released&&Yard.Units[0].Bay==0&&Yard.Units[0].Depart>Yard.World.Time);
    City.Fear.Add(7,City.World.Time+100);
    City.Threat.Add(7,FVector(1800,0,0));
    TestTrue(TEXT("Turn away from a visible threat"),City.Escape(7,FVector::ZeroVector,FVector(500,0,0)).X<0);
    City.World.Time+=101;
    TestTrue(TEXT("Resume after escape"),City.Escape(7,FVector::ZeroVector,FVector(500,0,0)).X>0);
    const auto USP=FRidgeBallistics::For(TEXT("usp"),0);
    const auto Rifle=FRidgeBallistics::For(TEXT("uni_m4a1"),3);
    const auto AWP=FRidgeBallistics::For(TEXT("awp"),4);
    TestTrue(TEXT("Weapon force"),USP.ImpactSpeed(1)<Rifle.ImpactSpeed(1)&&Rifle.ImpactSpeed(1)<AWP.ImpactSpeed(1));
    TestTrue(TEXT("Class multiplier"),USP.ImpactSpeed(1)<USP.ImpactSpeed(6));
    TestTrue(TEXT("Different stagger times"),USP.ImpactTime(USP.ImpactSpeed(1))<AWP.ImpactTime(AWP.ImpactSpeed(1)));
    const float Speed=USP.ImpactSpeed(6);
    TestTrue(TEXT("Even a light infected moves under 7 cm per pistol impulse"),Speed*USP.ImpactTime(Speed)<7.f);
    TestEqual(TEXT("Speed cap"),AWP.ImpactSpeed(6),143.f);
    TestEqual(TEXT("Stun cap"),AWP.ImpactTime(550),.09f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLossTest,"Ridge.Survival.Lobby",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLossTest::RunTest(const FString&)
{
    for(int State=0;State<4;++State)
    {
        FLanWorld World;
        World.Owner=TEXT("AnRen");
        World.Exits.SetNum(10);
        World.Driver=World.Owner;
        auto& Local=World.People.Add(World.Owner);
        Local.Bank=374;
        Local.Vault.AddDefaulted_GetRef().Id=12;
        Local.Bag.AddDefaulted_GetRef().Id=15;
        Local.Spawn=90;
        if(State==1)Local.Down=720;
        if(State==2)Local.Return=259200;
        if(State==3)Local.Hp=0;
        TestEqual(TEXT("Loss condition"),World.FinishLoss(),State!=0);
        TestFalse(TEXT("Only settle once"),World.FinishLoss());
        TestEqual(TEXT("Continue live raid only"),World.InRaid(),State==0);
        TestEqual(TEXT("Keep deposit"),Local.Bank,374);
        TestTrue(TEXT("Keep vault"),Local.Vault.Num()==1&&Local.Vault[0].Id==12);
        TestEqual(TEXT("Field inventory"),Local.Bag.Num(),State?0:1);
        if(!State)
        {
            TestFalse(TEXT("Live raid locks selection"),World.CanChoose(TEXT("Gign")));
            continue;
        }
        TestTrue(TEXT("Ready for new run"),Local.Hp==100&&!Local.Return&&!Local.Down&&Local.Spawn==-1&&World.Driver.IsEmpty());
        for(const TCHAR* Id:{TEXT("Gign"),TEXT("Gsg9"),TEXT("HarperLane"),TEXT("AnRen")})
        {
            TestTrue(TEXT("Base appearance"),World.CanChoose(Id));
            TestEqual(TEXT("Independent deposits"),World.Account(Id).Bank,FString(Id)==TEXT("AnRen")?374:0);
            TestEqual(TEXT("Independent vault"),World.Account(Id).Vault.Num(),FString(Id)==TEXT("AnRen")?1:0);
        }
        TestFalse(TEXT("Fallen skin must wait"),World.CanDeploy(TEXT("AnRen")));
        TestTrue(TEXT("Different operator can deploy"),World.CanDeploy(TEXT("Gign")));
        World.Time+=FLanWorld::Recovery;
        TestTrue(TEXT("Return on day three"),World.CanDeploy(TEXT("AnRen")));
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeMotionTest,"Ridge.Survival.ResidentMotion",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeMotionTest::RunTest(const FString&)
{
    TArray<float> Poses;
    int Starts[ResidentPose::Count]={},Lengths[ResidentPose::Count]={};
    if(!TestTrue(TEXT("Load resident motion"),ResidentPose::Load(Poses,Starts,Lengths)))return false;
    int Extras[ResidentPose::Styles]={},Counts[ResidentPose::Styles]={};
    if(!TestTrue(TEXT("Resident styles"),ResidentPose::AppendStyles(Poses,Extras,Counts)))return false;
    for(int Clip=0;Clip<3;++Clip)
    {
        TSet<int> Pool;
        for(int Key=0;Key<512;++Key)
        {
            const int Pick=ResidentPose::Style(37,Key,Clip);
            TestEqual(TEXT("Stable style"),ResidentPose::Style(37,Key,Clip),Pick);
            Pool.Add(Pick);
            if(Pick!=INDEX_NONE)
                TestEqual(TEXT("Matching action"),int(Poses[Extras[Pick]*ResidentPose::Width+63*12+3]),Clip);
        }
        TestEqual(TEXT("Gesture variants only while idle"),Pool.Num(),Clip==0?3:1);
        if(Clip>0)TestTrue(TEXT("Always play the fitted daily gait"),Pool.Contains(INDEX_NONE));
    }
    // Compare the pelvis and the two ankle rotations at opposite phases.
    // Translation varies with shoe geometry and is checked in the mesh bake.
    const int WalkFrames=Lengths[ResidentPose::Walk];
    if(!TestEqual(TEXT("F2357 balanced walk period"),WalkFrames,30))return false;
    for(int Body=0;Body<ResidentPose::Models;++Body)
    {
        const float* WalkData=Poses.GetData()+Starts[ResidentPose::Walk]*ResidentPose::Width+Body*ResidentPose::Palette;
        float MaxError=0.f;
        for(int Frame=0;Frame<WalkFrames;++Frame)
        {
            const int Opposite=(Frame+WalkFrames/2)%WalkFrames;
            for(int Bone:{0,5})
            {
                const float* A=WalkData+Frame*ResidentPose::Width+Bone*12;
                const float* B=WalkData+Opposite*ResidentPose::Width+(Bone==0?0:11)*12;
                for(int Row=0;Row<3;++Row)
                    for(int Col=0;Col<3;++Col)
                    {
                        const float Sign=(Row==0)!=(Col==0)?-1.f:1.f;
                        MaxError=FMath::Max(MaxError,FMath::Abs(A[Row*4+Col]-Sign*B[Row*4+Col]));
                    }
            }
        }
        TestTrue(TEXT("Balanced resident walk across both support phases"),MaxError<.001f);
    }
    TestEqual(TEXT("Fitted run period"),Lengths[ResidentPose::Run],24);
    for(int Clip:{ResidentPose::Walk,ResidentPose::Run,ResidentPose::Dead})
    {
        TestTrue(TEXT("Motion duration"),Lengths[Clip]>=12);
        for(int Body=0;Body<ResidentPose::Models;++Body)
        {
            int Changed=0;
            const float* Pose=Poses.GetData()+Starts[Clip]*ResidentPose::Width+Body*ResidentPose::Palette;
            for(int Frame=1;Frame<Lengths[Clip];++Frame,Pose+=ResidentPose::Width)
                if(FMemory::Memcmp(Pose,Pose+ResidentPose::Width,52*12*sizeof(float)))++Changed;
            TestTrue(TEXT("Animated bone palettes"),Changed>=10);
        }
    }
    return true;
}
#endif
#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLifeActionTest,"Ridge.Survival.SharedActions",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLifeActionTest::RunTest(const FString&)
{
    using namespace IslandActions;
    TestTrue(TEXT("Default run"),RunRequested(false,false,false,false));
    FPlayer View;
    TestEqual(TEXT("Every life choice has an arm track"),int(UE_ARRAY_COUNT(LifeChoices)),15);
    for(const auto& Choice:LifeChoices)
    {
        View.Action=Choice.Clip;
        TestTrue(Choice.Label,View.FirstPerson()&&LifeGesture(Choice.Clip)==Choice.Gesture);
        View.Follow=true;
        TestFalse(TEXT("Explicit follow takes priority"),View.FirstPerson());
        View.Follow=false;
    }
    View.Action=ResidentPose::Bread;
    TestTrue(TEXT("Eating uses both rigs"),View.FirstPerson()&&LifeGesture(View.Action)==EHands::Eat);
    View.Action=115;
    TestFalse(TEXT("Unmapped full body clips keep their camera"),View.FirstPerson());
    for(int Mirror:{0,1,2})
    {
        FBedTrack Bed;
        Bed.Sample(4.4,4.4,6.4,11.5,Mirror);
        TestTrue(TEXT("Rest begins on the pillow"),Bed.Recline()==1.&&Bed.Turn()==1.&&
            Bed.Side==(Mirror==2?0:Mirror==0?1:-1));
        Bed.Sample(6.4,4.4,6.4,11.5,Mirror);
        TestTrue(TEXT("Rise starts on the same pose"),Bed.Recline()==1.&&Bed.Phase==2.);
        Bed.Sample(11.5,4.4,6.4,11.5,Mirror);
        TestTrue(TEXT("Stand faces the aisle"),Bed.Turn()==0.&&Bed.Recline()==0.);
    }
    TestTrue(TEXT("Seated dialogue does not type"),Strokes(LifeGesture(112)).IsEmpty());
    const FTransitView Platform{false,false,450.},Boarded{true,false,453.};
    TestTrue(TEXT("F away from a door does not board"),Platform.Change(Platform,true)==EHands::None);
    TestTrue(TEXT("Elevator button after transit"),Platform.Change({false,false,-1400.},true)==EHands::Button);
    TestTrue(TEXT("Board on entry only"),Platform.Change(Boarded,true)==EHands::Board);
    TestTrue(TEXT("Request a stop"),Boarded.Change({true,true,453.},true)==EHands::Button);
    TestTrue(TEXT("Automatic stop disembarks"),Boarded.Change(Platform,false)==EHands::Alight);
    for(const auto Gesture:{EHands::Type,EHands::Computer})
    {
        double Last=0;
        for(const auto& Key:Strokes(Gesture))
        {
            TestTrue(TEXT("Distinct finger contacts"),Key.Time>Last&&FMath::Abs(Key.Digit)>=1&&
                FMath::Abs(Key.Digit)<=4&&Pressure(Key.Time,Key.Time)==1.&&Pressure(Key.Time+.15,Key.Time)==0.);
            Last=Key.Time;
        }
        TestTrue(TEXT("Office gesture reaches the surface"),Last>0);
    }
    View.Action=-1;
    for(int Side:{-1,1})
    {
        View.Transfer=Side;
        TestTrue(TEXT("Entry and exit remain in first person"),View.FirstPerson());
    }
    View.Transfer=0;
    View.Hands.Carried=123;
    View.Hands.Play(EHands::Push,.79,INDEX_NONE,FVector(67,-15,0));
    TestTrue(TEXT("An interaction does not replace the held item"),View.Hands.Active()&&View.Hands.Carried==123&&!View.Busy());
    View.Hands.Elapsed=.79;
    TestFalse(TEXT("Hand gestures expire at duration"),View.Hands.Active());
    View.Hands.Play(EHands::Drink,2.25,614);
    TestTrue(TEXT("Interruptions reset the previous gesture"),View.Hands.Active()&&View.Hands.Item==614&&
        View.Hands.Elapsed==0.&&View.Hands.Target.IsZero());
    View.Hands.Clear();
    TestTrue(TEXT("Return to the same inventory slot by identity"),!View.Hands.Active()&&View.Hands.Carried==123);
    View.Hands.HandOverDelivery();
    View.Hands.FinishGesture();
    TestTrue(TEXT("Sign only after the parcel leaves the hands"),View.Hands.Cue==EHands::Give&&View.Hands.Item==0);
    View.Hands.Elapsed=View.Hands.Duration;
    View.Hands.FinishGesture();
    TestTrue(TEXT("Successful delivery shows a single signature"),View.Hands.Cue==EHands::Sign&&View.Hands.Active());
    View.Hands.Elapsed=View.Hands.Duration;
    View.Hands.FinishGesture();
    TestTrue(TEXT("The receipt ends without a second handoff"),!View.Hands.Active()&&View.Hands.Carried==123);
    View.Hands.HandOverDelivery();
    View.Hands.Play(EHands::Take,1.12,16);
    View.Hands.Elapsed=1.12;
    View.Hands.FinishGesture();
    TestTrue(TEXT("An interrupted receipt never resumes later"),View.Hands.Cue==EHands::None);
    const FTransform PickupOrigin(FRotator(0.,33.,0.),FVector(109.,-3.,19.));
    View.Hands.PickUp(614,PickupOrigin);
    TestTrue(TEXT("Pickup preserves the original world pose"),View.Hands.Cue==EHands::Take&&
        View.Hands.Item==614&&View.Hands.GroundPose.IsSet()&&View.Hands.GroundPose->Equals(PickupOrigin));
    View.Hands.Play(EHands::Take,1.12,16);
    TestFalse(TEXT("An unrelated item never starts on the floor"),View.Hands.GroundPose.IsSet());
    View.Hands.Clear();
    auto Counter=MakeUnique<FLanwan>();
    Counter->Doors.Init(FVector::ZeroVector,2);
    Counter->World.Stock=2;
    FLanRunner Shopper;
    Shopper.Position=FVector::ZeroVector;
    Shopper.Cash=0;
    Counter->Action(Shopper,2);
    TestTrue(TEXT("Rejected sale leaves hands and stock alone"),
        !Counter->Motion.Hands.Active()&&Counter->World.Stock==2&&Shopper.Find(1)<0);
    Shopper.Cash=116;
    Counter->Action(Shopper,2);
    TestTrue(TEXT("The purchased item determines the grip"),Counter->Motion.Hands.Cue==EHands::Take&&
        Counter->Motion.Hands.Item==1&&Counter->World.Stock==1&&Shopper.Find(1)>=0&&Shopper.Cash==100);
    Counter->Action(Shopper,4);
    TestTrue(TEXT("The terminal press replaces the previous gesture"),
        Counter->Motion.Hands.Cue==EHands::Button&&Counter->Motion.Hands.Item==INDEX_NONE&&Shopper.Cash==50);
    TestFalse(TEXT("Hold Shift to walk"),RunRequested(true,false,false,false));
    TestFalse(TEXT("No sprint while aiming, crouching or browsing"),RunRequested(false,false,true,false)||
        RunRequested(false,true,false,false)||RunRequested(false,false,false,true));
    TestTrue(TEXT("Flashlight cycle"),NextBeam(false,false)==EBeam::Near&&
        NextBeam(true,false)==EBeam::Far&&NextBeam(true,true)==EBeam::Off&&
        NextBeam(false,true)==EBeam::Near);
    FUseTarget Selected;
    Selected.Consider(IslandActions::EUse::Pickup,3,.5,100.);
    Selected.Consider(IslandActions::EUse::Resident,8,.99,210.);
    Selected.Consider(IslandActions::EUse::Car,-1,.62,150.);
    TestTrue(TEXT("Pick one aimed interaction"),Selected.Kind==IslandActions::EUse::Resident&&Selected.Index==8);
    auto City=MakeUnique<FLanwan>();
    City->Panel=FLanwan::ProfilePanel;
    TestTrue(TEXT("Tab uses inventory controls without the full menu"),City->InventoryOpen()&&City->Panel!=1);
    City->Panel=1;
    TestTrue(TEXT("B keeps inventory controls"),City->InventoryOpen());
    City->Panel=2;
    TestFalse(TEXT("Map ignores inventory controls"),City->InventoryOpen());
    City->Panel=0;
    auto& CommutePlan=City->Transit.Plans.AddDefaulted_GetRef();
    CommutePlan.Key=20123;CommutePlan.Car=14;
    TestFalse(TEXT("Missing vehicle binding"),City->Transit.Assigned(0,14,20123));
    City->Transit.ByKey.Add(20123,0);
    TestTrue(TEXT("Assigned commuter"),City->Transit.Assigned(0,14,20123));
    TestFalse(TEXT("Cannot drive a neighbour's car"),City->Transit.Assigned(0,15,20123));
    TestFalse(TEXT("Missing driver"),City->Transit.Assigned(0,14,20124));
    FIslandTraveller Pedestrian;
    Pedestrian.Home=19;
    City->DriveDay(Pedestrian);
    TestTrue(TEXT("No motor route means no driving"),!Pedestrian.Driving&&Pedestrian.Agenda.IsEmpty());
    City->Trips.SetNum(2);
    City->Trips[0].Arc={0.f,6450.f};
    City->Trips[1].Arc={0.f,6450.f};
    FIslandTraveller Patrol;
    Patrol.Police=true;Patrol.Home=19;Patrol.Day=0;
    Patrol.Agenda.Emplace(0,8);Patrol.Agenda.Emplace(1,0);
    City->World.Time=100.;Patrol.NextEvent=100.;
    City->DriveDay(Patrol);
    TestTrue(TEXT("Patrol departs"),Patrol.Driving&&!Patrol.PatrolStop());
    City->World.Time=Patrol.Arrival;
    City->DriveDay(Patrol);
    TestTrue(TEXT("Dismount keeps the incoming route"),Patrol.PatrolStop()&&Patrol.Trip==0);
    TestEqual(TEXT("Patrol visits last eight real seconds"),Patrol.NextEvent-Patrol.Arrival,192.);
    Patrol.Parked=true;Patrol.CarFeet=FVector(17,23,1);Patrol.Feet=FVector(27,-135,1);
    TestEqual(TEXT("Officer and parked hull have separate positions"),Patrol.VehiclePoint(),Patrol.CarFeet);
    City->World.Time=Patrol.NextEvent;
    City->DriveDay(Patrol);
    TestTrue(TEXT("Officer boards for next leg"),Patrol.Driving&&!Patrol.PatrolStop()&&Patrol.Trip==1);
    Patrol.NextEvent=Patrol.Arrival=86500.;
    City->World.Time=86401.;
    City->DriveDay(Patrol);
    TestTrue(TEXT("Midnight preserves current leg"),Patrol.Driving&&Patrol.Trip==1&&Patrol.Day==0);
    City->World.Time=Patrol.Arrival;
    City->DriveDay(Patrol);
    TestTrue(TEXT("Off duty is not a roadside stop"),!Patrol.Driving&&!Patrol.PatrolStop());
    for(int Rate:{30,60,144})
    {
        float Stamina=100.f;bool Empty=false;
        for(int J=0;J<Rate*10;++J)Exert(Stamina,Empty,false,true,1.f/Rate);
        TestEqual(TEXT("Walking costs nothing"),Stamina,100.f);
        int Steps=0;
        while(Exert(Stamina,Empty,true,true,1.f/Rate)&&Steps<Rate*60)++Steps;
        TestEqual(TEXT("Run to zero"),Stamina,0.f);
        TestTrue(TEXT("Consistent drain"),FMath::Abs(float(Steps)/Rate-50.f)<.04f);
        double RestElapsed=0.,ClockElapsed=0.;
        for(int FrameIndex=0;FrameIndex<90*Rate;++FrameIndex)
        {
            const double BaseStep=24./Rate;
            const double RestStep=SleepStep(BaseStep,21600.-RestElapsed,false);
            RestElapsed+=RestStep;
            ClockElapsed+=ClockStep(BaseStep,RestStep);
        }
        TestTrue(TEXT("Sleep lasts six island hours"),FMath::Abs(RestElapsed-21600.)<.001);
        TestTrue(TEXT("Clock advances once"),FMath::Abs(ClockElapsed-RestElapsed)<.001);
        TestFalse(TEXT("Cannot sprint through exhaustion"),Exert(Stamina,Empty,true,true,1.f/Rate));
        Stamina+=Nutrition(42,0);
        TestTrue(TEXT("Meal releases walk lock"),Exert(Stamina,Empty,true,true,1.f/Rate));
        TestEqual(TEXT("Rest capped"),Restored(Stamina,2),100.f);
    }
    IslandActions::FPlayer Sleeper;
    Sleeper.RestSeconds=21600.;
    Sleeper.BedTrack.Sample(.5,1.,3.,4.,0);
    TestFalse(TEXT("Entry stays at normal speed"),Sleeper.Asleep());
    Sleeper.BedTrack.Sample(1.,1.,3.,4.,0);
    TestTrue(TEXT("Reclined starts sleep"),Sleeper.Asleep());
    Sleeper.Committed=true;
    TestFalse(TEXT("Rise stays at normal speed"),Sleeper.Asleep());
    TestEqual(TEXT("F wakes immediately"),ClockStep(1.,SleepStep(1.,900.,true)),1.);
    TestEqual(TEXT("Cap splits final frame"),ClockStep(1.,SleepStep(1.,5.,false)),5.5);
    for(int Side:{-1,1})
    {
        FTransfer Start(0,Side),End(1,Side);
        TestTrue(TEXT("Closed at both ends"),Start.Open==0&&End.Open==0);
        for(int K=0;K<Samples;++K)
        {
            FTransfer Step(double(K)/(Samples-1),Side);
            TestEqual(TEXT("Door side and sample"),Step.Frame,K+(Side>0?Samples:0));
            if(Step.Slide>.01&&Step.Slide<.99)TestTrue(TEXT("Door clear before entry"),Step.Open>.98);
        }
    }
    TArray<uint8> Raw;
    if(!TestTrue(TEXT("Shared vehicle poses"),FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/Cabin.bin")))))return false;
    if(!TestEqual(TEXT("Full bank"),Raw.Num(),12+2*Samples*ResidentPose::Width*4))return false;
    const float* Values=reinterpret_cast<const float*>(Raw.GetData()+12);
    for(int K=0;K<2*Samples*4;++K)
    {
        const float* M=Values+K*ResidentPose::Palette;
        if(!FMath::IsFinite(M[11])||M[63*12+3]!=86){AddError(TEXT("Invalid cabin pose"));return false;}
    }
    return true;
}
#endif

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandVitalsTest,"Ridge.Survival.Vitals",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandVitalsTest::RunTest(const FString&)
{
    using namespace IslandVitals;
    TestTrue(TEXT("Threshold"),Pace(40)==1&&Pace(100)==1&&Pace(39)<1&&Pace(0)<Pace(20));
    TestTrue(TEXT("Legacy"),Legacy(0)==37&&Legacy(100)<35);
    FLanRunner R;
    float Debt=0;
    R.Food=0;
    TestEqual(TEXT("Starving"),IslandVitals::Tick(R,5,false,20,0,0,1,Debt),1);
    TestFalse(TEXT("Starvation is silent"),AudibleLoss(1,R.Food));
    R.Rest=0;
    TestEqual(TEXT("Combined"),IslandVitals::Tick(R,5,false,20,0,0,1,Debt),2);
    TestFalse(TEXT("No repeated voice while starving"),AudibleLoss(2,R.Food));
    R.Food=90;
    TestEqual(TEXT("Exhaustion"),IslandVitals::Tick(R,5,false,20,0,0,1,Debt),1);
    TestTrue(TEXT("Exhaustion alone still audible"),AudibleLoss(1,R.Food));
    FLanRunner Sleeper;
    Sleeper.Food=88;
    for(int Step=0;Step<24;++Step)
    {
        Sleep(Sleeper,.25f);
        IslandVitals::Tick(Sleeper,.1f,false,20,0,0,1,Debt,true);
        if(Step==11)TestEqual(TEXT("Wake halfway"),Sleeper.Food,73.f);
    }
    TestEqual(TEXT("One full sleep costs 30"),Sleeper.Food,58.f);
    Sleeper.Food=18;Sleep(Sleeper,SleepHours);
    TestEqual(TEXT("Never negative"),Sleeper.Food,0.f);
    Sleep(R,1);TestEqual(TEXT("Recover"),R.Rest,17.f);
    FLanRunner Normal,Hot,Cold,Storm,Passenger,Runner;
    Passenger.BodyC=34.f;
    const float StartingRest=Normal.Rest;
    for(int I=0;I<120;++I)
    {
        IslandVitals::Tick(Normal,1,false,20,0,0,1,Debt);
        IslandVitals::Tick(Hot,1,false,40,0,0,1,Debt);
        IslandVitals::Tick(Cold,1,false,-10,1,17,1,Debt);
        IslandVitals::Tick(Storm,1,false,20,1,34,1,Debt);
        IslandVitals::Tick(Passenger,1,true,-10,1,34,1,Debt,false,true);
        IslandVitals::Tick(Runner,1,true,20,0,0,1,Debt);
    }
    TestTrue(TEXT("Weather"),Cold.BodyC<36&&Cold.Illness>0&&Hot.BodyC>38&&Normal.BodyC==37);
    TestTrue(TEXT("Stress"),Storm.Rest<Normal.Rest&&Hot.Rest<Normal.Rest&&Cold.Rest<Normal.Rest);
    TestEqual(TEXT("Ordinary walking has no passive spirit drain"),Normal.Rest,StartingRest);
    TestTrue(TEXT("Running still costs spirit"),Runner.Rest<StartingRest);
    TestEqual(TEXT("Cold passenger sheltered from storms and residual strain"),Passenger.Rest,StartingRest);
    TestTrue(TEXT("Cabin warms passenger and hunger continues"),Passenger.BodyC>36.f&&Passenger.Food<88.f);
    IslandVitals::Tick(Passenger,1,false,20,1,0,1,Debt);
    TestTrue(TEXT("Rain outside matters again after exiting"),Passenger.Rest<StartingRest);
    Sleep(Cold,6);TestTrue(TEXT("Sleep"),Cold.BodyC==37&&Cold.Illness==0&&Cold.Rest==100);
    return true;
}
#endif
