#include "Lanwan.h"
#include "IslandClimate.h"
#include "RidgeBallistics.h"
#include "IslandDirectory.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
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
        if(Duplicate)Site(920001,42,TEXT("shifts"),TEXT("704270"));
        return DistrictBook;
    };
    for(bool FullCode:{false,true})
    {
        auto Book=Roster(FullCode,false,false);
        if(!TestTrue(TEXT("Read stall or counter number"),Book.LinkCounters()))return false;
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
    Loaded.Settle(A,Ground,FVector::ZeroVector,true);
    Loaded.Settle(A,Ground,FVector::ZeroVector,true);
    TestTrue(TEXT("Exactly one gun after reload and extraction"),A.Collection.Num()==1&&A.Collection[0].Id==17);
    Loaded.Start(A,42);
    A.Cash=90;
    Loaded.Settle(A,Ground,FVector::ZeroVector,false);
    Loaded.Settle(A,Ground,FVector::ZeroVector,false);
    Two.Start(A,99);
    TestTrue(TEXT("No resurrection"),Ground.Num()==1&&Ground[0].Item.Id==17&&Two.Kit.Bag.IsEmpty()&&!A.Cash);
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
    Next.Settle(Peer,W.Drops,FVector::ZeroVector,true);
    Next.Settle(Peer,W.Drops,FVector::ZeroVector,true);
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
        Next.Settle(Peer,W.Drops,FVector::ZeroVector,true);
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
    FLanRunner Normal,Hot,Cold,Storm;
    for(int I=0;I<120;++I)
    {
        IslandVitals::Tick(Normal,1,false,20,0,0,1,Debt);
        IslandVitals::Tick(Hot,1,false,40,0,0,1,Debt);
        IslandVitals::Tick(Cold,1,false,-10,1,17,1,Debt);
        IslandVitals::Tick(Storm,1,false,20,1,34,1,Debt);
    }
    TestTrue(TEXT("Weather"),Cold.BodyC<36&&Cold.Illness>0&&Hot.BodyC>38&&Normal.BodyC==37);
    TestTrue(TEXT("Stress"),Storm.Rest<Normal.Rest&&Hot.Rest<Normal.Rest&&Cold.Rest<Normal.Rest);
    Sleep(Cold,6);TestTrue(TEXT("Sleep"),Cold.BodyC==37&&Cold.Illness==0&&Cold.Rest==100);
    return true;
}
#endif
