#include "RideRoads.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "FiveIsles.h"
#include "StreetFollowing.h"
#include "StreetCrossing.h"
#include "StreetContact.h"
#include "IslandActions.h"
#include "ShoreCars.h"
#include "ResidentLife.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeStreetPreview,"Ridge.Neighbours.StreetPreview",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeStreetPreview::RunTest(const FString&)
{
    {
        using namespace StreetYield;
        const FVector Lane=FVector::ForwardVector;
        const FVector Side=FVector::RightVector;
        auto Observe=[&](FVector At,FVector Axis,double Speed,bool PullingOut=false)
        {
            return FDriveGap(FProjection(FVector::ZeroVector,Lane,At),Axis,Speed,245.,98.,
                             250.,104.,PullingOut,840.);
        };
        const auto Lead=Observe(FVector(1400.,0.,0.),Lane,612.);
        TestTrue(TEXT("Follow the private car in our lane"),Lead.Occupied&&Lead.LeaderSpeed==612.&&
            Lead.Clearance>810.&&Lead.Clearance<860.);
        TestFalse(TEXT("Opposite lane has room"),Observe(FVector(800.,-353.,0.),-Lane,612.).Occupied);
        TestFalse(TEXT("Underpass is independent"),Observe(FVector(800.,11.,-520.),Lane,612.).Occupied);
        TestFalse(TEXT("Do not wait for a following car"),Observe(FVector(-840.,0.,0.),Lane,842.).Occupied);
        const auto Backing=Observe(FVector(480.,30.,0.),Lane,-242.);
        TestTrue(TEXT("Allow a car to back into a bay"),Backing.Occupied&&Backing.Clearance<0.&&
            Backing.LeaderSpeed==0.);
        const FVector Junction(1020.,-1240.,0.);
        TestTrue(TEXT("Wait to leave a driveway"),Observe(Junction,Side,997.,true).Occupied);
        TestFalse(TEXT("Main lane has priority before an entry"),Observe(Junction,Side,997.).Occupied);
        TestFalse(TEXT("No wait when cross traffic recedes"),Observe(Junction,-Side,997.,true).Occupied);
        TestTrue(TEXT("Long car crossing our path"),Observe(FVector(430.,319.,0.),Side,446.).Occupied);
    }
    {
        using namespace StreetYield;
        const auto Street=[](const FVector& At,const FVector& Along)
        {
            FStreetPath Path;
            const FVehicleSize Body{232.,296.,94.};
            Path.Begin(Body);
            for(int32 I=0;I<=48;++I)
                Path.Point(At+Along*(80.*I),Along,Body.Offset(),80.*I,.08*I);
            return Path;
        };
        const auto MainRoad=Street(FVector(-1260.,0.,0.),FVector::ForwardVector);
        const auto Crossing=Street(FVector(0.,-1260.,0.),FVector::RightVector);
        const auto Below=Street(FVector(0.,-1260.,-535.),FVector::RightVector);
        const auto Oncoming=Street(FVector(1670.,-304.,0.),-FVector::ForwardVector);
        const auto Preceding=Street(FVector(0.,0.,0.),FVector::ForwardVector);
        // The rear of this parked van sticks out 81 cm farther than its
        // nose. Turning it around should clear the approaching car.
        const FVehicleSize LongTail{194.,275.,102.};
        const FVector KerbSpace(40.,335.,0.);
        const double Overhang=MainRoad.ParkedDistance(KerbSpace,FVector::RightVector,LongTail);
        TestTrue(TEXT("Parked rear overhang blocks this side"),Overhang>866.&&Overhang<1080.);
        TestTrue(TEXT("The shorter nose fits the angled bay"),
            MainRoad.ParkedDistance(KerbSpace,-FVector::RightVector,LongTail)==MAX_dbl);
        TestTrue(TEXT("An occupied space above the street stays clear"),
            Below.ParkedDistance(KerbSpace,FVector::RightVector,LongTail)==MAX_dbl);
        FStreetMeeting East,North,Overpass,Opposite,Behind;
        East.Find(MainRoad,Crossing);
        North.Find(Crossing,MainRoad);
        Overpass.Find(MainRoad,Below);
        Opposite.Find(MainRoad,Oncoming);
        Behind.Find(MainRoad,Preceding);
        TestTrue(TEXT("Both approaches see the same crossing"),East.Entry>0&&East.Entry==North.PeerEntry&&
                 North.Entry==East.PeerEntry);
        TestTrue(TEXT("Do not queue at an overpass or on a separate lane"),
                 Overpass.Entry==INDEX_NONE&&Opposite.Entry==INDEX_NONE);
        TestTrue(TEXT("Leader occupies the same street"),Behind.Entry>0&&Behind.PeerEntry==0);
        const double ContactAt=1260.-MainRoad.HalfLength-Preceding.HalfLength;
        TestTrue(TEXT("Use first contact between the sampled car bodies"),
            Behind.ClearDistance<=ContactAt&&Behind.ClearDistance>=ContactAt-1.26);
        const auto Closer=Street(FVector(-37.,0.,0.),FVector::ForwardVector);
        FStreetMeeting CloserLeader;
        CloserLeader.Find(MainRoad,Closer);
        TestTrue(TEXT("A small change in gap does not apply a full sample of braking"),
            FMath::Abs(Behind.ClearDistance-CloserLeader.ClearDistance-37.)<1.26);
        IslandTransit::FSchedule A,B;
        A.Car=40;B.Car=41;A.Key=401;B.Key=402;
        A.Now.Speed=B.Now.Speed=1000.f;
        A.Now.Step=FVector::ForwardVector;B.Now.Step=FVector::RightVector;
        {
            // A car leaving the adjacent bay can be inside the usual
            // passing margin for one frame without blocking this lane.
            const auto Adjacent=Street(FVector(-1060.,208.,0.),FVector::ForwardVector);
            const auto InLane=Street(FVector(-742.,0.,0.),FVector::ForwardVector);
            FStreetMeeting SideBySide,BlockedLane;
            SideBySide.Find(MainRoad,Adjacent);
            BlockedLane.Find(MainRoad,InLane);
            FDriverMotion Leading(B);
            Leading.Step=FVector::ForwardVector;
            Leading.Speed=0.;
            const double SlowPass=SideBySide.Allowed(MainRoad,Adjacent,A,Leading,1./30.,false);
            TestTrue(TEXT("Brake progressively when the adjacent body stays clear"),
                SideBySide.Entry==0&&SlowPass>.94&&SlowPass<1.);
            TestEqual(TEXT("An immediate obstruction still stops the driver"),
                BlockedLane.Allowed(MainRoad,InLane,A,Leading,1./30.,false),0.);
        }
        TestTrue(TEXT("Only one driver has priority at a tie"),
            East.Allowed(MainRoad,Crossing,A,B,.033,false)==1.&&
            North.Allowed(Crossing,MainRoad,B,A,.033,false)<1.);
        // Each driver can see a slightly older frame of the other car.
        // Pressing the accelerator in both directions would leave no
        // stopping room when the predicted arrival order changes.
        auto DelayedMain=MainRoad;
        auto DelayedCrossing=Crossing;
        DelayedMain.Trace[East.Entry].Seconds+=.359;
        DelayedCrossing.Trace[North.Entry].Seconds-=.32;
        TestTrue(TEXT("Near-simultaneous arrivals never both claim the turn"),
            East.Allowed(MainRoad,DelayedCrossing,A,B,.033,false)<1.||
            North.Allowed(Crossing,DelayedMain,B,A,.033,false)<1.);
        DelayedMain.BayMove=FStreetPath::EBayMove::Leaving;
        DelayedCrossing.BayMove=FStreetPath::EBayMove::Arriving;
        DelayedCrossing.Trace[North.Entry].Seconds+=4.62;
        TestTrue(TEXT("Keep a reversing arrival's aisle free during the gear change"),
            East.Allowed(DelayedMain,DelayedCrossing,A,B,.033,false)<1.&&
            North.Allowed(DelayedCrossing,DelayedMain,B,A,.033,false)==1.);
        B.Blocker=A.Car;
        TestTrue(TEXT("A car already yielding cannot reclaim the parking aisle"),
            East.Allowed(DelayedMain,DelayedCrossing,A,B,.033,false)==1.&&
            North.Allowed(DelayedCrossing,DelayedMain,B,A,.033,false)<1.);
        B.Blocker=INDEX_NONE;
        RideRoads::FTrack Hire;
        const TArray<FVector> NewFare={FVector(0.,-1260.,0.),FVector(0.,0.,0.),FVector(0.,2640.,0.)};
        Hire.Build(NewFare);
        B.Now.At=FVector(0.,-1260.,0.);
        B.Now.Yaw=FRotator(0.,90.,0.);
        FStreetPath PassengerTurn;
        PassengerTurn.Passenger(Hire,0.,B.Now,FVehicleSize{});
        FStreetMeeting TurnAcross;
        TurnAcross.Find(MainRoad,PassengerTurn);
        TestTrue(TEXT("The new fare turns across an approaching lane"),TurnAcross.Entry>0&&
            TurnAcross.PeerEntry>0);
        A.Blocker=B.Car;
        TestTrue(TEXT("Finish a yield already in progress"),
            East.Allowed(MainRoad,Crossing,A,B,.033,false)<1.&&
            North.Allowed(Crossing,MainRoad,B,A,.033,false)==1.);
    }
    {
        // A short shared approach is followed by an uphill turn into
        // a parking court. Stopping the westbound car on that second
        // crossing would put it directly in the path of the arrival.
        using namespace StreetYield;
        IslandTransit::FServices BendTown;
        BendTown.Links.SetNum(2);
        auto& WestLane=BendTown.Links[0].Curve;
        WestLane.Add({FVector3f(7800.f,0.f,0.f),0.f,180.f,0.f,0.f,0.f});
        WestLane.Add({FVector3f(-1200.f,0.f,0.f),6.25f,180.f,0.f,0.f,0.f});
        auto& IntoCourt=BendTown.Links[1].Curve;
        IntoCourt.Add({FVector3f(0.f,-386.f,0.f),0.f,0.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(1300.f,-386.f,0.f),.9f,8.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(2400.f,0.f,0.f),1.71f,7.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(3300.f,0.f,0.f),2.36f,-7.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(4550.f,-386.f,0.f),3.45f,-9.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(6550.f,-386.f,0.f),6.78f,1.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(7550.f,0.f,18.f),8.97f,27.f,0.f,0.f,0.f});
        IntoCourt.Add({FVector3f(8370.f,617.f,32.f),11.82f,46.f,0.f,0.f,0.f});
        IslandTransit::FSchedule GoingWest,Parking;
        GoingWest.Key=27;GoingWest.Car=7;GoingWest.Leg=0;
        GoingWest.Legs.AddDefaulted_GetRef().Drive=0;
        GoingWest.Now.At=FVector(7800.,0.,0.);
        GoingWest.Now.Yaw=FRotator(0.,180.,0.);
        GoingWest.Now.Step=-FVector::ForwardVector;
        GoingWest.Now.Speed=1440.f;
        Parking.Key=16;Parking.Car=6;Parking.Leg=0;
        Parking.Legs.AddDefaulted_GetRef().Drive=1;
        Parking.Now.At=FVector(0.,-386.,0.);
        Parking.Now.Step=FVector::ForwardVector;
        Parking.Now.Speed=1444.f;
        FStreetPath DepartingLane,ArrivalLane;
        DepartingLane.Predict(BendTown,GoingWest,FVehicleSize{});
        ArrivalLane.Predict(BendTown,Parking,FVehicleSize{});
        FStreetMeeting Outbound,Inbound;
        Outbound.Find(DepartingLane,ArrivalLane);
        Inbound.Find(ArrivalLane,DepartingLane);
        TestTrue(TEXT("See the far driveway before committing to the shared lane"),
            Outbound.Entry==0&&Inbound.Entry>0&&Inbound.PeerEntry==0);
        TestTrue(TEXT("Passing a nearby parking bay at speed does not reserve it"),
            DepartingLane.BayMove==FStreetPath::EBayMove::Through&&
            ArrivalLane.BayMove==FStreetPath::EBayMove::Through);
        TestTrue(TEXT("Keep the driveway clear while the arrival yields"),
            Outbound.Allowed(DepartingLane,ArrivalLane,GoingWest,Parking,1./30.,false)==1.&&
            Inbound.Allowed(ArrivalLane,DepartingLane,Parking,GoingWest,1./30.,false)<1.);
    }
    {
        StreetContact::FPatch Tires;
        const FVector BasePoint(433.,201.,79.);
        const FRotator OnRamp(0.,90.,0.);
        auto Driveway=[&](const FVector& Point,double& Height)
        {
            Height=BasePoint.Z+12.+(Point.Y-BasePoint.Y)*.04-(Point.X-BasePoint.X)*.026;
            return true;
        };
        TestTrue(TEXT("Driveway has four supports"),Tires.Measure(BasePoint,OnRamp,137.,-172.,84.,Driveway));
        TestTrue(TEXT("Body height uses both axles"),FMath::IsNearlyEqual(Tires.Lift,12.,.001));
        TestTrue(TEXT("Nose rises over the ramp"),Tires.Pitch>2.2&&Tires.Pitch<2.4);
        TestTrue(TEXT("Right wheels climb the crossfall"),Tires.Roll< -1.4&&Tires.Roll> -1.6);
        const FQuat Chassis=FRotator(Tires.Pitch,OnRamp.Yaw,Tires.Roll).Quaternion();
        for(int32 I=0;I<4;++I)
            TestTrue(TEXT("Planar road needs no spring extension"),
                FMath::Abs(Tires.Travel(I,BasePoint+FVector(0.,0.,Tires.Lift),Chassis))<.03);
        auto Grating=[](const FVector&,double& Height){Height=96.;return true;};
        TestTrue(TEXT("Axles straddle a drain"),
            Tires.Measure(BasePoint,OnRamp,137.,-172.,84.,Grating)&&Tires.Lift==17.);
        auto Missing=[](const FVector&,double&){return false;};
        TestFalse(TEXT("Unsupported tyre retains surveyed pose"),Tires.Measure(BasePoint,OnRamp,137.,-172.,84.,Missing));
        auto Overpass=[](const FVector&,double& Height){Height=639.;return true;};
        TestFalse(TEXT("Do not tilt towards a different deck"),Tires.Measure(BasePoint,OnRamp,137.,-172.,84.,Overpass));
    }
    int32 CalendarErrors=0;
    for(int32 Rota=0;Rota<7;++Rota)
        for(int32 Pattern=1;Pattern<=3;++Pattern)
            for(int32 WeekMask=0;WeekMask<128;++WeekMask)
            {
                IslandTransit::FAppointment Trip;
                Trip.Days=Pattern;
                Trip.Week=WeekMask;
                Neighbours::FReceipt Bill;
                Bill.Calendar=Trip.Calendar(Rota);
                for(int32 Date=0;Date<14;++Date)
                    CalendarErrors+=Bill.Due(Date)!=Trip.Due((Date+Rota)%7);
            }
    TestEqual(TEXT("Only visits on the current rota are billed"),CalendarErrors,0);
    {
        const StreetYield::FVehicleSize WagonBody{221.,236.,96.};
        const StreetYield::FVehicleSize VanBody{263.,307.,106.};
        const FVector Eastbound=FVector::ForwardVector;
        const FVector Southbound=FVector::RightVector;
        const FVector Origin=FVector::ZeroVector;
        const FVector BayAt(165.,349.,0.);
        TestTrue(TEXT("The tail of a turning van still crosses the arriving car"),
            WagonBody.Occupied(Origin,Eastbound,VanBody,BayAt,Southbound));
        TestTrue(TEXT("The same encounter is seen from the other driver"),
            VanBody.Occupied(BayAt,Southbound,WagonBody,Origin,Eastbound));
        TestTrue(TEXT("Reserve the actual rear overhang for cars in line"),
            WagonBody.Occupied(Origin,Eastbound,VanBody,FVector(515.,0.,0.),Eastbound));
        TestFalse(TEXT("Parallel traffic stays clear"),
            WagonBody.Occupied(Origin,Eastbound,VanBody,FVector(65.,268.,0.),-Eastbound));
        TestFalse(TEXT("The road on the other deck stays usable"),
            WagonBody.Occupied(Origin,Eastbound,VanBody,FVector(0.,0.,467.),Southbound));
        Isles::FDrive SpurRoad;
        SpurRoad.Nodes={{Origin,0.,0.},{FVector(-2.,0.,0.),2.,0.},{FVector(-4.,0.,0.),4.,0.},
                        {Origin,8.,0.},{FVector(5.,0.,0.),13.,0.}};
        Isles::FFleetMotion SpurClock;
        SpurClock.Build(SpurRoad,5.);
        if(!TestEqual(TEXT("Time the private reversing move"),SpurClock.Times.Num(),5))return false;
        Isles::FCoach PrivateCar;
        PrivateCar.Nose=2.32;PrivateCar.Tail=-2.62;PrivateCar.Side=.912;
        Isles::FCarPose BackingOut;
        BackingOut.Course=102;
        StreetYield::FDrivewayTraffic Departing;
        Departing.Predict(SpurRoad,SpurClock,BackingOut,PrivateCar,145.);
        TestTrue(TEXT("The car reverses while its front still faces east"),
            Departing.Motion.Step.X<-.99&&Departing.Approach.Trace[0].Forward.X>.99&&
            FMath::Abs(Departing.Approach.Trace[0].Centre.X+15.)<.01);
        BackingOut.DriveTime=SpurClock.Times[2].At+.32;
        BackingOut.Travel=4.;
        BackingOut.Feet=FVector(-4.,0.,0.);
        Departing.Predict(SpurRoad,SpurClock,BackingOut,PrivateCar,0.);
        TestTrue(TEXT("A new forecast discards the old path and observes the shift pause"),
            Departing.Motion.Step.X>.99&&Departing.Approach.Trace.Num()>1&&
            Departing.Approach.Trace[1].Seconds>.31&&
            FMath::Abs(Departing.Approach.Trace[0].Centre.X+415.)<.01);
    }
    IslandTransit::FFrame Current;
    Current.At=FVector(0.,0.,746.);
    Current.Step=FVector::ForwardVector;
    StreetYield::FPreview Bend;
    Bend.Add(Current.At,FVector(1300.,0.,616.));
    Bend.Add(FVector(1300.,0.,616.),FVector(2500.,900.,466.));
    Bend.Add(FVector(2500.,900.,466.),FVector(2500.,2300.,326.));
    const auto Ahead=Bend.At(Current,FVector(2500.,1700.,386.));
    TestTrue(TEXT("Queue is visible downhill after a turn"),
        FMath::IsNearlyEqual(Ahead.Ahead,3600.,.01)&&FMath::Abs(Ahead.Across)<.01&&FMath::Abs(Ahead.Above)<.01);
    FVector Shoulder,Heading;
    TestTrue(TEXT("Passing lane follows the curve and elevation"),
        Bend.Sample(3600.,-207.,Shoulder,Heading)&&
        Shoulder.Equals(FVector(2707.,1700.,386.),.01)&&Heading.Equals(FVector::RightVector,.01));
    TestFalse(TEXT("Do not leave the surveyed surface"),Bend.Sample(4400.,0.,Shoulder,Heading));
    const auto Next=Bend.At(Current,FVector(2140.,1700.,386.));
    TestTrue(TEXT("Adjacent lane remains clear"),FMath::Abs(Next.Across)>350.);
    const auto Below=Bend.At(Current,FVector(2500.,1700.,-230.));
    TestTrue(TEXT("Underpass stays on its own deck"),FMath::Abs(Below.Above)>600.);
    TestTrue(TEXT("No queuing behind a car that has passed"),
        Bend.At(Current,FVector(-155.,0.,756.)).Ahead<0.);
    IslandTransit::FServices HighwayClock;
    IslandTransit::FSchedule Traveller;
    Traveller.Stage=IslandTransit::EStage::Road;
    Traveller.Leg=0;Traveller.Legs.AddDefaulted_GetRef().Drive=0;
    auto& Course=HighwayClock.Links.AddDefaulted_GetRef().Course;
    for(int32 I=0;I<5;++I)
    {
        const float X=I==0?0.f:I==1?500.f:I==2?1660.f:I==3?1990.f:1830.f;
        HighwayClock.Highway.Add({FVector3f(X,0.f,0.f),0.f,0.f,0.f,0.f,I==3?1.f:0.f});
        Course.Add({I,float(I)});
    }
    const auto Outgoing=HighwayClock.Sample(Traveller,1.-.0001);
    const auto Incoming=HighwayClock.Sample(Traveller,1.+.0001);
    TestTrue(TEXT("Speed is continuous across the change of limit"),FMath::Abs(Outgoing.Speed-Incoming.Speed)<1.f);
    TestTrue(TEXT("Keep an exact surveyed waypoint"),HighwayClock.Sample(Traveller,2.).At.X==1660.);
    TestTrue(TEXT("Stop before reversing into the bay"),HighwayClock.Sample(Traveller,3.).Speed<.01f);
    TestTrue(TEXT("End inside the space"),HighwayClock.Sample(Traveller,4.).At.X==1830.);
    IslandTransit::FSchedule Overtake;
    Overtake.PassLength=2960.;
    Overtake.ShiftTo=-226.;
    Overtake.ShiftLeft=Overtake.PassLength;
    TestEqual(TEXT("Signal left when going around a stopped car"),StreetYield::PassSignal(Overtake,6),10);
    Overtake.ShiftLeft=1530.;
    TestEqual(TEXT("Brake lights stay on while alongside"),StreetYield::PassSignal(Overtake,14),2);
    Overtake.ShiftLeft=1150.;
    TestEqual(TEXT("Announce return before lateral movement"),StreetYield::PassSignal(Overtake,10),6);
    Overtake.PassLength=0.;
    TestEqual(TEXT("Junction indicators resume after the manoeuvre"),StreetYield::PassSignal(Overtake,8),8);
    const double Approach=StreetYield::FollowSpeed(801.,1539.,0.,1816.,1./30.);
    TestTrue(TEXT("Brake within the available distance"),Approach>1512.&&Approach<1539.);
    TestTrue(TEXT("Prevent coasting into a cut-in"),StreetYield::FollowSpeed(0.,1539.,0.,90.,1./30.)<365.);
    TestEqual(TEXT("Stop at the standstill margin"),StreetYield::FollowSpeed(0.,73.,0.,0.,1./30.),0.);
    TestTrue(TEXT("A slowing car warrants a longer gap"),
        StreetYield::Headway(1810.,213.)>StreetYield::Headway(1810.,1782.));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeRideRoads,"Ridge.Neighbours.RideRoads",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeRideRoads::RunTest(const FString&)
{
    using namespace RideRoads;
    // A north road and an east road, each with two lanes. Residents only ever
    // drove parts of them, so any longer trip has to join several drives.
    TArray<IslandTransit::FLink> Links;
    auto Drive=[&](std::initializer_list<FVector2D> Points,bool Reverse=false)
    {
        auto& Link=Links.AddDefaulted_GetRef();
        float At=0;
        for(const auto& P:Points)
        {
            IslandTransit::FPoint K;
            K.Position=FVector3f(float(P.X),float(P.Y),800.f);
            K.At=At;K.Yaw=K.Pitch=K.Roll=0;K.Flags=Reverse?1.f:0.f;
            At+=10.f;Link.Curve.Add(K);
        }
    };
    Drive({{0,0},{20000,0}});Drive({{14000,30},{40000,30}});       // East, keeping right.
    Drive({{40000,-520},{22000,-520}});Drive({{25000,-500},{0,-500}});  // And back.
    Drive({{30000,30},{30400,60},{30700,180},{30880,420},{30960,800},{30960,20000}}); // Right turn, eased like the survey.
    Drive({{5000,900},{5000,60}},true);                               // Backing out of a bay.
    FNetwork Net;
    Net.Build(Links);
    for(const auto& Node:Net.Nodes)
        if(FMath::Abs(Node.At.X-5000.)<10.&&Node.At.Y>100.){AddError(TEXT("A private bay became a road"));return false;}
    const FVector Start(1000,0,800);
    // One side of a divided street is marginally closer to the pin.
    // Reaching it in the opposite direction requires the whole return loop.
    FNetwork Loop;
    Loop.Nodes={{FVector(400.,0.,800.),0.f,true,true},{FVector(120000.,0.,800.),0.f,true,true},
                {FVector(280000.,0.,800.),0.f,true,true},{FVector(120000.,418.,800.),180.f,true,true}};
    Loop.Cells.FindOrAdd(FIntPoint(0,0)).Add(0);
    Loop.First={0,1,2,3,3};
    Loop.Edges={{1,119600.f},{2,160000.f},{3,160005.f}};
    const auto NearSide=Loop.Plan(FVector(0.,0.,800.),0.,FVector2D(120000.,232.));
    TestTrue(TEXT("Avoid a long loop to save 46 cm on foot"),
        NearSide.Length<121000.&&NearSide.Short==232.);
    const auto Far=Net.Plan(Start,0.,FVector2D(30960,18000));
    TestTrue(TEXT("Joins separate drives"),Far.Points.Num()>10&&Far.Short<450.);
    TestTrue(TEXT("By a sensible distance"),Far.Length>44000.&&Far.Length<50000.);
    const auto Behind=Net.Plan(FVector(21000,30,800),0.,FVector2D(3000,-500));
    TestTrue(TEXT("Turns round for something behind"),Behind.Points.Num()>10&&Behind.Short<450.);
    const auto Lost=Net.Plan(FVector(90000,90000,800),0.,FVector2D(0,0));
    TestTrue(TEXT("No route from off the road"),Lost.Points.IsEmpty());
    const auto Sea=Net.Plan(Start,0.,FVector2D(20000,90000));
    TestTrue(TEXT("Admits how far short it stops"),Sea.Short>50000.);
    FTrack Track;
    Track.Build(Far.Points);
    TestTrue(TEXT("Keeps the ends"),Track.Points[0].Equals(Far.Points[0],1.)&&Track.Points.Last().Equals(Far.Points.Last(),1.));
    int Bad=0;
    double Slowest=1.e9;
    auto Check=[&]()
    {
        for(int I=0;I+1<Track.Points.Num();++I)
        {
            const double A=Track.Limit[I],B=Track.Limit[I+1];
            // Never needs harder braking than planned, and never leaves a gap.
            Bad+=A*A>B*B+2.*FTrack::Brake*FTrack::Step+1.;
            Bad+=FVector::Dist2D(Track.Points[I],Track.Points[I+1])>FTrack::Step*1.25;
            const double X=Track.Points[I].X;
            if(X>29800.&&X<30950.)Slowest=FMath::Min(Slowest,A);
        }
        Bad+=Track.Limit.Last()!=0.f;
    };
    Check();
    TestEqual(TEXT("Speed profile can always be followed"),Bad,0);
    TestTrue(TEXT("Slows for the corner"),Slowest<900.);
    const double Before=Track.Length();
    Track.StopAt(12000.);Check();
    TestTrue(TEXT("Stops early when asked"),Track.Length()<Before&&FMath::Abs(Track.Length()-12000.)<=FTrack::Step);
    TestEqual(TEXT("Early stop is still smooth"),Bad,0);
    TestTrue(TEXT("Fare grows with distance"),Fare(0.)==4&&Fare(230000.)==14&&Fare(460000.)==24);
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIntercity,"Ridge.Neighbours.Intercity",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIntercity::RunTest(const FString&)
{
    using namespace RideRoads;
    TArray<IslandTransit::FLink> Streets,Islands;
    auto Strip=[](TArray<IslandTransit::FLink>& Groups,std::initializer_list<FVector2D> Bends)
    {
        auto& Line=Groups.AddDefaulted_GetRef().Curve;
        for(const auto& P:Bends)
        {
            auto& K=Line.AddDefaulted_GetRef();
            K.Position=FVector3f(float(P.X),float(P.Y),800.f);
            K.At=K.Pitch=K.Yaw=K.Roll=K.Flags=0.f;
        }
    };
    Strip(Streets,{{-22000,0},{3100,0}});
    Strip(Streets,{{3100,-560},{-22000,-560}});
    Strip(Islands,{{0,0},{185000,0}});
    Strip(Islands,{{185000,0},{225000,0}});
    Strip(Islands,{{225000,-560},{0,-560}});
    FNetwork Net;
    Net.Build(Streets,Islands);
    const auto Town=Net.Plan(FVector(-10000,0,800),0.,FVector2D(221000,0));
    TestTrue(TEXT("The bridge leads through to the next street"),Town.Short<420.&&Town.Length>229000.);
    const auto City=Net.Plan(FVector(204000,-560,800),180.,FVector2D(-14000,-560));
    TestTrue(TEXT("The returning lane enters the city"),City.Short<420.&&City.Length>216000.);
    {
        // A passenger got out on the far half of a bridge. Continuing
        // toward work is possible here, returning to the pickup is not.
        IslandTransit::FServices Timetable;
        IslandTransit::FSchedule Owner;
        Owner.Leg=0;
        Owner.Legs.AddDefaulted_GetRef().Drive=0;
        Owner.Stage=IslandTransit::EStage::Road;
        Owner.Travel=40.;
        auto& Times=Timetable.Links.AddDefaulted_GetRef().Course;
        for(int32 J=0;J<=120;++J)
        {
            Timetable.Highway.Add({FVector3f(2000.f*J,0.f,800.f),0.f,0.f,0.f,0.f,J>=110?1.f:0.f});
            Times.Add({J,float(2*J)});
        }
        auto Choices=RemainingLanes(Timetable,Owner);
        TestTrue(TEXT("No earlier point or reverse stall is eligible"),!Choices.IsEmpty()&&
            Choices[0].Advance>0.&&Choices.Last().At.X<220000.);
        const FVector Release(119000.,0.,800.);
        const FVector2D Wave(40000.,0.);
        const auto Meet=Net.Plan(Release,0.,Wave,Choices,92.);
        TestTrue(TEXT("Rejoin the same appointment ahead"),Meet.Advance>79.&&Meet.Length<16000.&&
            Meet.Points.Num()>3&&Meet.Points.Last().X>Release.X&&Meet.ExitSpeed>900.);
        if(Meet.Advance>0.&&Meet.Points.Num()>3)
        {
            FTrack Driving;
            Driving.Build(Meet.Points,Meet.Survey,Meet.ExitSpeed);
            const FVector Point=Driving.At(Driving.Length());
            const auto Resumed=Timetable.Sample(Owner,Owner.Travel+Meet.Advance);
            TestTrue(TEXT("Handoff preserves the physical car position"),Resumed.At.Equals(Point,.5));
            TestTrue(TEXT("Keep rolling at the merge"),Driving.Limit.Last()>800.f);
        }
        // A distant point after a winding residential street can look
        // cheaper by motorway. The car is already back on its street.
        auto Bends=Choices;
        for(auto& Option:Bends)if(Option.At.X>155000.)Option.Distance+=54000.;
        const auto ContinueHere=Net.Plan(Release,0.,Wave,Bends,92.);
        TestTrue(TEXT("Stay on the street after a drop on the owner's route"),
            ContinueHere.Length<4201.&&ContinueHere.Advance>79.&&ContinueHere.Advance<85.);
        const auto Early=Net.Plan(Release,0.,Wave,Choices,1.);
        TestTrue(TEXT("Cannot claim mileage before it is driven"),Early.Advance==0.);
        const auto Quicker=Net.Plan(Release,0.,Wave,Choices,61.);
        TestTrue(TEXT("An early arrival continues forward instead of revisiting the pickup"),
            Quicker.Advance>79.&&Quicker.Length<16000.);
        // Simulate a release 21.5 s ahead of the timetable, a reload in
        // motion, a stationary visit and the next unaltered departure.
        {
            using namespace IslandTransit;
            Timetable.Stops.SetNum(2);
            Timetable.Stops[1].At=FVector(240000.,0.,800.);
            Timetable.Links[0].End=1;
            Owner.Key=0;
            Owner.Date=0;
            Owner.Legs[0].Begin=3600.f;
            Owner.Legs[0].Days=3;
            Owner.Legs[0].EndDrive=240.+Board;
            Owner.Legs[0].Total=240.+Board*2.;
            auto& NextVisit=Owner.Legs.AddDefaulted_GetRef();
            NextVisit=Owner.Legs[0];
            NextVisit.Begin=16000.f;
            Owner.Delay=-21.5;
            Owner.EarlyLeg=0;
            const int32 Memory=Owner.SaveDelay();
            const double Roll=3600.-128.; // Key, seed and calendar day are zero.
            Owner.Delay=0.;
            Owner.EarlyLeg=INDEX_NONE;
            Owner.RestoreDelay(Memory);
            Timetable.Seek(Owner,Roll+(Board+99.)*Rate,0);
            TestTrue(TEXT("Save preserves an early rejoin on the same lane"),
                Owner.Leg==0&&Owner.Active()&&FMath::IsNearlyEqual(Owner.Travel,120.5,.001));
            Timetable.Seek(Owner,Roll+234.*Rate,0);
            TestTrue(TEXT("Early driver is at the destination"),Owner.Where==1&&Owner.Stage==EStage::Visit);
            Timetable.Seek(Owner,Roll+239.*Rate,0);
            TestTrue(TEXT("No rewind at the bay"),Owner.Where==1&&!Owner.Active());
            Owner.RestoreDelay(Memory);
            Timetable.Seek(Owner,16000.-128.-.5,0);
            TestTrue(TEXT("A later load consumes the lead but never departs early"),Owner.Leg==0&&Owner.Delay==0.);
            Timetable.Seek(Owner,16000.-128.+(Board+1.)*Rate,0);
            TestTrue(TEXT("The next departure follows its original time"),Owner.Leg==1&&
                FMath::IsNearlyEqual(Owner.Travel,1.,.001));
            Owner.RestoreDelay(23946);
            TestEqual(TEXT("Previously saved positive milliseconds round-trip"),Owner.SaveDelay(),23946);
            Owner.RestoreDelay(MIN_int32);
            TestEqual(TEXT("Ignore invalid time advances"),Owner.SaveDelay(),0);
        }
        for(auto& Choice:Choices)Choice.At.Z-=640.;
        TestTrue(TEXT("Never rejoin the road underneath the deck"),Net.Plan(Release,0.,Wave,Choices,92.).Advance==0.);
        for(auto& Choice:Choices){Choice.At.Z+=640.;Choice.Yaw+=180.;}
        TestTrue(TEXT("Never rejoin facing oncoming traffic"),Net.Plan(Release,0.,Wave,Choices,92.).Advance==0.);
    }
    const auto Back=Net.Plan(FVector(119000,0,800),0.,FVector2D(72000,-560));
    TestTrue(TEXT("Cannot jump the median on an open span"),Back.Short>46000.);
    // The street starts before the first surveyed point. It must not
    // create a synthetic U-turn at the toll apron, either.
    const auto Near=Net.Plan(FVector(-5900,0,800),0.,FVector2D(-14800,-560));
    TestTrue(TEXT("Keep the approach clear of automatic turns"),Near.Short>8600.);
    // The only legal turn is inside the town beyond the end of the bridge.
    Strip(Islands,{{225000,0},{225140,-38},{225243,-140},{225280,-280},
                   {225243,-420},{225140,-522},{225000,-560}});
    Net.Build(Streets,Islands);
    const auto Around=Net.Plan(FVector(119000,0,800),0.,FVector2D(72000,-560));
    TestTrue(TEXT("Return by the surveyed town turn"),Around.Short<420.&&Around.Length>258000.);
    const auto Connected=Net.Plan(FVector(-5900,0,800),0.,FVector2D(-14800,-560));
    TestTrue(TEXT("Take the through route as far as the legal turn"),Connected.Short<425.&&Connected.Length>456000.);
    // Another road below the viaduct runs alongside it for a block.
    // Almost matching a position and heading is not an interchange.
    Strip(Islands,{{66820,58},{91600,58},{93000,290},{93500,2270},{93500,28800}});
    Net.Build(Streets,Islands);
    const auto Below=Net.Plan(FVector(37800,0,800),0.,FVector2D(93500,26300));
    TestTrue(TEXT("No ramp inferred on a span"),Below.Short>26000.);
    const auto Access=Net.Plan(FVector(70600,58,800),0.,FVector2D(93500,26300));
    TestTrue(TEXT("The independent service road remains open"),Access.Points.Num()>30&&Access.Short<450.);
    TestTrue(TEXT("Survey applies to the actual points"),Access.Survey.Num()==Access.Points.Num()&&Access.Survey.Contains(1));
    // In the centre a taxi may join the surveyed arterial at any
    // forward overlap. An unmarked or stacked road stays separate.
    Streets.Reset();
    Islands.Reset();
    Strip(Streets,{{20000,-900},{25000,-900},{32000,0},{45000,0},{48000,1200},{48000,13500}});
    Strip(Islands,{{-12000,0},{99000,0}});
    const FVector Pickup(20600.,-900.,800.);
    const FVector2D Beyond(86400.,0.);
    Net.Build(Streets,Islands);
    TestTrue(TEXT("A parallel bridge cannot be entered mid-span"),Net.Plan(Pickup,0.,Beyond).Short>30000.);
    for(auto& Knot:Islands[0].Curve)Knot.Flags=32.f;
    Net.Build(Streets,Islands);
    const auto Outbound=Net.Plan(Pickup,0.,Beyond);
    TestTrue(TEXT("A local street feeds the through lane"),Outbound.Short<300.&&Outbound.Survey.Contains(1));
    const auto Drop=Net.Plan(FVector(-4000.,0.,800.),0.,FVector2D(48000.,12500.));
    TestTrue(TEXT("The driver can turn off for a city address"),Drop.Short<300.&&Drop.Survey.Contains(0));
    for(auto& Knot:Islands[0].Curve)Knot.Position.Z+=400.f;
    Net.Build(Streets,Islands);
    TestTrue(TEXT("An overpass is not an access point"),Net.Plan(Pickup,0.,Beyond).Short>30000.);
    // A local drive sinks into a parking court. Only charge for a
    // private cut-through when both sides have stalls on this floor.
    Streets.Reset();
    Strip(Streets,{{0,0},{400,0},{650,0},{900,0},{2000,0}});
    for(auto& Knot:Streets[0].Curve)if(Knot.Position.X>=650.f)Knot.Position.Z=782.f;
    TArray<IslandTransit::FStop> Bays;
    Bays.SetNum(2);
    Bays[0].At=FVector(650.,-550.,782.);
    Bays[1].At=FVector(650.,630.,782.);
    auto EntrancePrice=[&]()
    {
        Net.Build(Streets,Islands,Bays);
        for(int32 I=0;I<Net.Nodes.Num();++I)
        {
            if(!Net.Nodes[I].At.Equals(FVector(400.,0.,800.),.1))continue;
            for(int32 E=Net.First[I];E<Net.First[I+1];++E)
                if(Net.Nodes[Net.Edges[E].To].At.Equals(FVector(650.,0.,782.),.1))return Net.Edges[E].Cost;
        }
        return -1.f;
    };
    TestTrue(TEXT("Only access to a court stays open at manoeuvring speed"),EntrancePrice()>21000.f);
    Bays[1].At.Z+=300.;
    const float RampCost=EntrancePrice();
    TestTrue(TEXT("A stall on the next floor does not slow the street"),RampCost>0.f&&RampCost<500.f);
    TArray<FVector> Arc;
    for(int32 N=0;N<=48;++N)
    {
        const double Angle=UE_DOUBLE_PI*N/48.;
        Arc.Emplace(610.*FMath::Sin(Angle),610.*FMath::Cos(Angle),0.);
    }
    TArray<uint8> Pavement;
    Pavement.Init(1,Arc.Num());
    FTrack Curve;
    Curve.Build(Arc,Pavement);
    double Radius=610.;
    for(int32 N=4;N+4<Curve.Points.Num();++N)Radius=FMath::Min(Radius,Curve.Points[N].Size2D());
    TestTrue(TEXT("A surveyed corner keeps the wheels clear of the central island"),Radius>=586.&&Curve.Points.Num()>18);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeMotorDoor,"Ridge.Neighbours.DriverDoor",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeMotorDoor::RunTest(const FString&)
{
    using namespace IslandActions;
    int32 Bad=0;
    for(const FVector& Bay:{FVector(28.,-154.,5.),FVector(0.,-168.3,0.)})
        for(const FVector& Hinge:{FVector(59.4,-88.9,0.),FVector(67.2,-99.9,0.),FVector(78.4,-99.,0.)})
        for(int32 Style=INDEX_NONE;Style<8;++Style)
        {
            FVector Previous=Bay;
            int32 Last=0;
            for(int32 I=0;I<=144;++I)
            {
                const double T=I/144.;
                const FTransfer Motion(T,-1);
                const FVector Step=FDriverDoor::Feet(Motion,Bay,Hinge,Style)+FVector(10.,-38.,24.)*Motion.Slide;
                const double Tilt=FDriverDoor::Lean(Motion,Style);
                Bad+=Tilt<0.||Tilt>.263||(T>=.24&&Tilt!=0.);
                const int32 Next=FDriverDoor::Sample(Motion);
                const double Open=FDriverDoor::Open(T);
                Bad+=Next<Last||Next>=Samples||Next-Last>2;
                Bad+=!I&&(!Step.Equals(Bay,.001)||Open!=0.||Next);
                Bad+=I==144&&(!Step.Equals(FVector(10.,-38.,24.),.001)||Open!=0.||Next!=Samples-1);
                Bad+=Motion.Slide>.11&&Motion.Slide<.999&&Open<.98;
                Bad+=FVector::Dist(Previous,Step)>8.6;
                Previous=Step;
                Last=Next;
            }
        }
    TestEqual(TEXT("Driver meets the walking and driving positions with the door closed"),Bad,0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeIslandJourney,"Ridge.Neighbours.IslandJourney",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeIslandJourney::RunTest(const FString&)
{
    using namespace IslandTransit;
    Isles::FDirectory Places;
    const FString Base=Isles::Root();
    if(!TestTrue(TEXT("Import regional directory"),Places.Import(Base/TEXT("Directory.tsv"))))return false;
    if(!Places.Find(11000)&&!FPaths::FileExists(Base/IslandLayout::Journeys()))return true;
    if(Places.Find(18425))
    {
        int32 TestedMotors=0,WrongBays=0,WrongPace=0;
        for(const auto& Course:Places.Drives)
        {
            const int32 Code=FMath::Abs(Course.Key);
            const auto* Schedule=Places.MotorTimes.Find(Course.Key);
            const auto& Track=Course.Value;
            if(!Schedule||Schedule->Times.Num()!=Track.Nodes.Num()||Track.Nodes.Num()<3)
            {
                ++WrongPace;
                continue;
            }
            const double Begin=Course.Key>0?Isles::Morning(Code):Isles::Evening(Code);
            int32 GearChanges=0;
            bool ReportedPose=false;
            for(int32 J=1;J<Track.Nodes.Num();++J)
            {
                const auto& Event=Schedule->Times[J];
                const auto& Prev=Schedule->Times[J-1];
                const double Span=Event.At-Prev.At-Prev.Hold;
                WrongPace+=Span<=0.||Event.Speed<0.||Event.Speed-Prev.Speed>2.15*Span||
                    Prev.Speed-Event.Speed>2.75*Span;
                if(Event.Hold>0.)++GearChanges;
                const double Station=Track.Nodes[J].Along;
                const double SampleTime=Event.At+Event.Hold*.5;
                WrongPace+=!FMath::IsNearlyEqual(Schedule->Distance(Track,SampleTime),Station,.00002);
                const auto Pose=Isles::Journey(Places,Code,Begin+24.*(2.43+SampleTime));
                if(!Pose.Driving||!Pose.Feet.Equals(Track.Nodes[J].Feet,.015))
                {
                    if(!ReportedPose)
                    {
                        AddError(FString::Printf(TEXT("Drive %d node %d at %.5f s on %.3f s run, driving=%d park=%d station %.5f of %.5f, got %s expected %s"),
                            Course.Key,J,SampleTime,Schedule->Times.Last().At,Pose.Driving,Pose.Park,Pose.Travel,Station,
                            *Pose.Feet.ToString(),*Track.Nodes[J].Feet.ToString()));
                        ReportedPose=true;
                    }
                    ++WrongBays;
                }
            }
            WrongPace+=GearChanges!=1;
            const auto LastPose=Isles::Journey(Places,Code,Begin+24.*(5.+Schedule->Times.Last().At));
            WrongBays+=LastPose.Driving||LastPose.Park!=(Course.Key>0?860000:850000)+Code;
            ++TestedMotors;
        }
        TestEqual(TEXT("Both runs for every resident in the four local motor pools"),TestedMotors,32);
        TestEqual(TEXT("Resident takes the whole curve and parks at the correct address"),WrongBays,0);
        TestEqual(TEXT("Driver stops before reversing and respects changes in speed"),WrongPace,0);
    }
    const FString Root=FPaths::ProjectContentDir()/TEXT("RidgeData");
    FServices City;
    // No village actors are instantiated by this data test. Use the two
    // address ranges here. StartServices checks the actual array lengths.
    if(!TestTrue(TEXT("Load original services"),City.Load(Root,Rural,10000)))return false;
    const int32 OldStops=City.Stops.Num(),OldOwners=City.Plans.Num(),OldDrives=City.Links.Num();
    TArray<FLink> Highroads;
    if(!TestTrue(TEXT("Read regional services"),City.Extend(Root,Places,Highroads)))return false;
    TestTrue(TEXT("New streets are available to passengers"),!Highroads.IsEmpty());
    if(Places.Find(18420))
    {
        // Scheduled drivers can stop inside the western harbour even when
        // the public through turn into town is missing. Start on the
        // westbound lane in ward 41, past the last alternative junction.
        RideRoads::FNetwork PassengerStreets;
        PassengerStreets.Build(City.Links,Highroads,City.Stops);
        const FVector WestboundPickup(26635.48,401418.7,703.9);
        const FVector2D CityCorner(235360.47,85475.06);
        const auto InboundFare=PassengerStreets.Plan(WestboundPickup,180.,CityCorner);
        TestTrue(TEXT("Leave the western harbour for the city after a ride from ward 41"),
            InboundFare.Points.Num()>2&&InboundFare.Length>430000.&&InboundFare.Short<650.);
        const auto ShoreFare=PassengerStreets.Plan(FVector(CityCorner.X,CityCorner.Y,749.2),86.298,
                                                    FVector2D(28800.,401600.));
        TestTrue(TEXT("Reach the southern junction from the city"),
            ShoreFare.Points.Num()>2&&ShoreFare.Length>360000.&&ShoreFare.Short<650.);

        // A district-level check misses an inaccessible approach on the
        // same road. Check both directions at every public survey sample.
        // Older private destination lanes need not have an onward exit.
        const int32 CentreNode=PassengerStreets.Nearest(FVector(CityCorner.X,CityCorner.Y,749.2),
                                                        86.298,1600.,48.);
        if(!TestTrue(TEXT("A city lane near the east shops"),CentreNode!=INDEX_NONE))return false;
        const int32 NodeCount=PassengerStreets.Nodes.Num();
        TArray<TArray<int32,TInlineAllocator<3>>> PrecedingNodes;
        PrecedingNodes.SetNum(NodeCount);
        for(int32 SourceNode=0;SourceNode<NodeCount;++SourceNode)
            for(int32 K=PassengerStreets.First[SourceNode];K<PassengerStreets.First[SourceNode+1];++K)
                PrecedingNodes[PassengerStreets.Edges[K].To].Add(SourceNode);
        for(const bool TowardCentre : {false,true})
        {
            TBitArray<> Seen(false,NodeCount);
            TArray<int32> Pending;
            auto VisitNode=[&](int32 DestinationNode)
            {
                if(Seen[DestinationNode])return;
                Seen[DestinationNode]=true;
                Pending.Add(DestinationNode);
            };
            VisitNode(CentreNode);
            for(int32 C=0;C<Pending.Num();++C)
            {
                const int32 SourceNode=Pending[C];
                if(TowardCentre)
                {
                    for(int32 PrevNode:PrecedingNodes[SourceNode])VisitNode(PrevNode);
                }
                else
                {
                    for(int32 K=PassengerStreets.First[SourceNode];K<PassengerStreets.First[SourceNode+1];++K)
                        VisitNode(PassengerStreets.Edges[K].To);
                }
            }
            int32 Unreachable=0;
            for(int32 N=0;N<NodeCount;++N)
            {
                if(!PassengerStreets.Nodes[N].Surveyed||Seen[N])continue;
                if(++Unreachable==1)
                    AddError(FString::Printf(TEXT("First disconnected lane %s city at %s, yaw %.2f"),
                        TowardCentre?TEXT("to"):TEXT("from"),*PassengerStreets.Nodes[N].At.ToString(),
                        PassengerStreets.Nodes[N].Yaw));
            }
            TestEqual(TowardCentre?TEXT("Every regional lane can reach the city"):
                                   TEXT("The city can reach every regional lane"),Unreachable,0);
        }
    }
    TSet<int32> Arrivals,Departures,Visiting,FromTown,ToTown;
    TSet<int32> StandIn,StandOut,CarBodies,Eastbound,Westbound;
    int32 IntoCentre=0,FromCentre=0;
    int32 InterIslandDates[4][4]={};
    const auto Mainland=[](int32 Ward)
    {
        return Ward<15||Ward>55?INDEX_NONE:Ward<23?0:Ward<31?1:Ward<41?2:3;
    };
    int32 Broken=0,Active=0,CityDrivers=0,StopsOnTheWay=0,Weekends=0;
    int32 BadStops=0,BadCrossings=0,BadCalendar=0,BadClock=0,MissingWards=0;
    TMap<int32,int32> ReservedBays;
    for(int32 I=0;I<City.Plans.Num();++I)
    {
        const auto& Plan=City.Plans[I];
        if(I>=OldOwners)Broken+=Plan.Start<OldStops;
        bool Moving=false;
        for(const auto& Visit:Plan.Legs)
        {
            if(Visit.Drive<OldDrives){Broken+=I>=OldOwners;continue;}
            const auto& Drive=City.Links[Visit.Drive];
            const auto& A=City.Stops[Drive.Start];
            const auto& B=City.Stops[Drive.End];
            const auto* First=Places.Find(A.Shore);
            const auto* Last=Places.Find(B.Shore);
            if(I<OldOwners)
            {
                Broken+=Visit.Days!=2;
                if(Last)Visiting.Add(I);
            }
            if(First)Departures.Add(First->Ward);
            if(Last)Arrivals.Add(Last->Ward);
            if(First&&!B.Shore)ToTown.Add(First->Ward);
            if(Last&&!A.Shore)FromTown.Add(Last->Ward);
            if(First&&Last)
            {
                const int32 OriginIsland=Mainland(First->Ward),GoalIsland=Mainland(Last->Ward);
                if(OriginIsland!=INDEX_NONE&&GoalIsland!=INDEX_NONE)
                    InterIslandDates[OriginIsland][GoalIsland]|=Visit.Calendar(Plan.Rota);
            }
            BadStops+=!Visit.Reason&&Drive.End!=Plan.Start;
            BadStops+=Drive.Course.Num()<2||Drive.Duration()<=0.;
            if(A.CounterStop)StandOut.Add(A.Shore);
            if(B.CounterStop)
            {
                StandIn.Add(B.Shore);
                BadStops+=B.Interior||B.Walk.IsEmpty()||B.Walk.Last()<600.f||B.Entrance<1;
            }
            CarBodies.Add(Plan.Vehicle);
            // The first six Chao Gate forecourts are between the eastern
            // abutment and the market. A visit there must finish in a bay
            // with a surveyed walk through the actual door.
            bool CentreSpan=false,AtMarket=false;
            int32 FirstBank=0,LastBank=0;
            float PreviousSpan=0.f;
            bool TowardCity=false,TowardIsland=false;
            for(const auto& Knot:Drive.Course)
            {
                const FVector3f& P=City.Highway[Knot.Point].Position;
                if(P.Y<85000.f||P.Y>94000.f)continue;
                if(P.X>308000.f&&P.X<319000.f)CentreSpan=true;
                if(P.X>258500.f&&P.X<344000.f)
                {
                    if(PreviousSpan>0.f)
                    {
                        TowardCity|=P.X<PreviousSpan-2.f;
                        TowardIsland|=P.X>PreviousSpan+2.f;
                    }
                    PreviousSpan=P.X;
                }
                if(P.X>237000.f&&P.X<246000.f)LastBank=-1;
                if(P.X>337000.f&&P.X<344000.f)LastBank=1;
                if(P.X>377000.f&&P.X<387000.f)AtMarket=true;
                if(!FirstBank)FirstBank=LastBank;
            }
            if(CentreSpan)
            {
                const int32 Direction=TowardIsland?1:-1;
                const FStop& NearStop=TowardIsland?B:A;
                const auto* Address=TowardIsland?Last:First;
                const bool AtDoor=Address&&Address->Ward==31&&NearStop.Interior&&
                    NearStop.At.X>344000.&&NearStop.At.X<=377000.&&
                    NearStop.At.Y>85000.&&NearStop.At.Y<94000.&&
                    NearStop.Entrance>0&&NearStop.Line.IsValidIndex(NearStop.Entrance+1)&&
                    FVector::DistSquared(NearStop.Threshold(),Address->At(-.912)*100.)<=1.5*1.5;
                if(FirstBank!=-Direction||LastBank!=Direction||TowardCity==TowardIsland||(!AtMarket&&!AtDoor))
                {
                    if(++BadCrossings<=3)
                        AddInfo(FString::Printf(TEXT("Check driver %d leg %d stops %d-%d banks %d to %d"),
                            I,Visit.Drive-OldDrives,Drive.Start,Drive.End,FirstBank,LastBank));
                }
                if(FirstBank<0){Eastbound.Add(Drive.End);FromCentre+=!A.Shore;}
                if(FirstBank>0){Westbound.Add(Drive.End);IntoCentre+=!B.Shore;}
            }
            Moving=true;
        }
        Broken+=Moving!=Plan.Intercity;
        if(!Moving)continue;
        if(I>=OldOwners)++Active;
        else ++CityDrivers;
        // Check real calendar dates, not just the number of shifts in
        // the file. The same owner must reach the same bay on foot each
        // time we reconstruct a journey after a seek or a save load.
        TSet<int32> RestStops;
        for(int32 Date=0;Date<7;++Date)
        {
            const int32 Slot=(Date+Plan.Rota)%7;
            int32 Previous=Plan.Start;
            double Available=-1.;
            for(int32 Part=0;Part<Plan.Legs.Num();++Part)
            {
                const auto& Visit=Plan.Legs[Part];
                if(!Visit.Due(Slot))continue;
                const auto& Drive=City.Links[Visit.Drive];
                BadCalendar+=Visit.Begin<=Available||Previous!=Drive.Start;
                Previous=Drive.End;
                Available=Visit.Begin+Visit.Total*Rate;
                if(Visit.Drive<OldDrives)continue;
                if(Visit.Week!=0&&Slot<5&&Visit.Reason!=0)++StopsOnTheWay;
                if(Slot>=5&&Visit.Reason!=0)RestStops.Add(Drive.End);
                const int32 Bay=Drive.End*7+Date;
                if(const auto* Other=ReservedBays.Find(Bay))BadCalendar+=*Other!=I;
                else ReservedBays.Add(Bay,I);
                auto Copy=Plan;
                Copy.Key=I+11483;
                constexpr int32 SampleSeed=132;
                const uint32 Mix=uint32(Copy.Key)*2654435761u^uint32(SampleSeed)^uint32(Date)*732487u;
                const double Begin=Date*Day+Visit.Begin+int32((Mix^(Mix>>13))%257u)-128;
                City.Seek(Copy,Begin+(Visit.Walk+Board+Drive.Duration()*.5)*Rate,SampleSeed);
                BadClock+=Copy.Leg!=Part||!Copy.Active()||Copy.Goal!=Drive.End||Copy.Activity!=Visit.Reason;
                City.Seek(Copy,Begin+(Visit.Total+.002)*Rate,SampleSeed);
                BadClock+=Copy.Where!=Drive.End||Copy.Active();
            }
            BadCalendar+=Previous!=Plan.Start;
        }
        Weekends+=RestStops.Num()>1;
    }
    TestEqual(TEXT("All added cars have owners and journeys"),Active,City.Plans.Num()-OldOwners);
    if(StopsOnTheWay||Weekends)
    {
        TestTrue(TEXT("Occasional stops after work"),StopsOnTheWay>0);
        TestTrue(TEXT("Different destinations on days off"),Weekends>0);
    }
    TestTrue(TEXT("Original residents also visit the islands"),Visiting.Num()>0);
    TestTrue(TEXT("Regional departures and arrivals in the city"),ToTown.Num()>0&&FromTown.Num()>0);
    if(Places.Find(18420))
    {
        TestEqual(TEXT("Every stand receives an employee"),StandIn.Num(),15);
        TestEqual(TEXT("Every employee leaves by car"),StandOut.Num(),15);
        TestEqual(TEXT("Scheduled users of all touring bodies"),CarBodies.Num(),8);
        TestEqual(TEXT("Direct journeys from the city to every civilian ward"),FromTown.Num(),50);
        TestEqual(TEXT("Direct journeys to the city from every civilian ward"),ToTown.Num(),50);
        // A transfer onto a corner islet does not complete the long trip
        // to the northern range or the southern chain.
        for(int32 OriginIsland=0;OriginIsland<4;++OriginIsland)
            for(int32 GoalIsland=0;GoalIsland<4;++GoalIsland)
                if(OriginIsland!=GoalIsland)
                    TestEqual(*FString::Printf(TEXT("All seven days from coast %d to %d"),OriginIsland,GoalIsland),
                              InterIslandDates[OriginIsland][GoalIsland],127);
        TestTrue(TEXT("East bridge carries drivers to multiple addresses on both sides"),
            Eastbound.Num()>1&&Westbound.Num()>1&&IntoCentre>0&&FromCentre>0);
    }
    TestEqual(TEXT("Old and new owner ranges"),Broken,0);
    TestEqual(TEXT("Home legs, driving times and counter stops"),BadStops,0);
    TestEqual(TEXT("Each crossing visits both banks and follows one direction"),BadCrossings,0);
    TestEqual(TEXT("Consecutive appointments and reserved bays"),BadCalendar,0);
    TestEqual(TEXT("Seek to a drive and to its destination"),BadClock,0);
    for(int32 Ward=15;Ward<65;++Ward)MissingWards+=!Arrivals.Contains(Ward)||!Departures.Contains(Ward);
    TestFalse(TEXT("No civilian road to the airfield"),Arrivals.Contains(65)||Departures.Contains(65));
    TestEqual(TEXT("Every civilian district can send and receive residents"),MissingWards,0);
    if(!IslandLayout::Expanded())
    {
        City.KeepClassicVisits();
        // Some city owners only cross town on the S1. Visiting includes
        // only those who actually come ashore in an outer district.
        TestEqual(TEXT("Classic retains every active household"),City.Plans.Num(),Active+CityDrivers);
        int32 CityHomes=0;
        int32 Misplaced=0;
        for(const auto& Owner:City.Plans)
        {
            Misplaced+=!Owner.Intercity||Owner.Order>=0||Owner.Flat>=0||Owner.Legs.IsEmpty();
            CityHomes+=!City.Stops[Owner.Start].Shore;
            for(const auto& Visit:Owner.Legs)
                Misplaced+=Visit.Drive<OldDrives||City.Links[Visit.Drive].Course.IsEmpty();
        }
        TestEqual(TEXT("Classic retains every active city home"),CityHomes,CityDrivers);
        TestEqual(TEXT("No borrowed Classic duty or commute"),Misplaced,0);
    }
    return true;
}
#endif
