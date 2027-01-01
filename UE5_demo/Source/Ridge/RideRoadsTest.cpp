#include "RideRoads.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"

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
    const auto Back=Net.Plan(FVector(119000,0,800),0.,FVector2D(72000,-560));
    TestTrue(TEXT("Cannot jump the median on an open span"),Back.Short>46000.);
    // The only legal turn is inside the town beyond the end of the bridge.
    Strip(Islands,{{225000,0},{225140,-38},{225243,-140},{225280,-280},
                   {225243,-420},{225140,-522},{225000,-560}});
    Net.Build(Streets,Islands);
    const auto Around=Net.Plan(FVector(119000,0,800),0.,FVector2D(72000,-560));
    TestTrue(TEXT("Return by the surveyed town turn"),Around.Short<420.&&Around.Length>258000.);
    return true;
}
#endif
