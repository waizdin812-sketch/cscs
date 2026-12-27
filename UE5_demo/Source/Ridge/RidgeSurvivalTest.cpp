#include "Lanwan.h"
#include "RidgeBallistics.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"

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
    const auto USP=FRidgeBallistics::For(TEXT("usp"),0);
    const auto Rifle=FRidgeBallistics::For(TEXT("uni_m4a1"),3);
    const auto AWP=FRidgeBallistics::For(TEXT("awp"),4);
    TestTrue(TEXT("Weapon force"),USP.ImpactSpeed(1)<Rifle.ImpactSpeed(1)&&Rifle.ImpactSpeed(1)<AWP.ImpactSpeed(1));
    TestTrue(TEXT("Class multiplier"),USP.ImpactSpeed(1)<USP.ImpactSpeed(6));
    TestTrue(TEXT("Different stagger times"),USP.ImpactTime(USP.ImpactSpeed(1))<AWP.ImpactTime(AWP.ImpactSpeed(1)));
    TestEqual(TEXT("Speed cap"),AWP.ImpactSpeed(6),550.f);
    TestEqual(TEXT("Stun cap"),AWP.ImpactTime(550),.19f);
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
            TestEqual(TEXT("Shared account after changing appearance"),World.Account(Id).Bank,374);
        }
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
        TestEqual(TEXT("Complete selection pool"),Pool.Num(),Clip==0?3:4);
    }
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
