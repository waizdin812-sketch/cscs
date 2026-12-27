#include "Lanwan.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"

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
