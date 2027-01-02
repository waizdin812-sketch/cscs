#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeResidentRigLoad,"Ridge.Neighbours.RigLoad",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeResidentRigLoad::RunTest(const FString&)
{
    TArray<float> Bank;
    int Starts[ResidentPose::Count]{},Lengths[ResidentPose::Count]{};
    if(!TestTrue(TEXT("Resident motion bank"),ResidentPose::Load(Bank,Starts,Lengths)))return false;
    UWorld* TestWorld=UWorld::CreateWorld(EWorldType::Game,false);
    if(!TestWorld)return false;
    ARidgeIsland* TestIsland=TestWorld->SpawnActor<ARidgeIsland>();
    if(!TestIsland){TestWorld->DestroyWorld(false);return false;}
    for(int Detail=0;Detail<2;++Detail)
    {
        for(int Number=-3;Number<=ResidentPose::ExtraCount;++Number)
        {
            const FString Skin=Number<=0?FString::Printf(TEXT("Q%02d"),15+Number):
                ResidentPose::WithMesh(ResidentPose::ExtraPalette(Number)==3?TEXT("Q17"):TEXT("W00"),Number);
            FPineClerk Figure;
            if(!TestTrue(*FString::Printf(TEXT("Open %s LOD%d"),*Skin,Detail),
                         Figure.Open(TestIsland,Skin,FVector::ZeroVector,0,Detail)))continue;
            for(int Clip=0;Clip<ResidentPose::Count;++Clip)
            {
                Figure.Animate(Bank.GetData(),Starts[Clip]+Lengths[Clip]/2);
                const auto* BodySection=Figure.Body->GetProcMeshSection(0);
                TestTrue(TEXT("Skinned mesh"),BodySection&&BodySection->ProcVertexBuffer.Num()>0&&
                         BodySection->SectionLocalBox.IsValid&&!BodySection->SectionLocalBox.GetCenter().ContainsNaN());
            }
            if(Number<0)
            {
                for(TCHAR Mode:{TCHAR('W'),TCHAR('H')})
                {
                    FPineClerk Original;
                    const FString Context=FString::Printf(TEXT("%c%d0"),Mode,Number+3);
                    TestTrue(TEXT("Keep original mesh for desk and bed"),
                        Original.Open(TestIsland,Context,FVector::ZeroVector,0,Detail,true)&&Original.Rig==Figure.Rig);
                }
            }
            Figure.Close();
        }
    }
    // Compare the CPU work of a single turn into a crowd using the same
    // skinned meshes in both paths. This is not a rendered frame timing.
    TArray<TSharedPtr<FPineClerk>> Walkers;
    for(int I=0;I<64;++I)
    {
        auto WalkerBody=MakeShared<FPineClerk>();
        if(!WalkerBody->Open(TestIsland,FString::Printf(TEXT("Q%02d"),12+I%3),FVector(I*140.,0.,0.),0,1))break;
        WalkerBody->Animate(Bank.GetData(),Starts[ResidentPose::Walk]);
        Walkers.Add(WalkerBody);
    }
    TestEqual(TEXT("Crowd mesh count"),Walkers.Num(),64);
    double FullCost=0.,LimitedCost=0.;
    FCrowdPoseBudget PoseBudget;
    for(int Pass=0;Pass<8;++Pass)
    {
        const double Begin=FPlatformTime::Seconds();
        for(auto& Figure:Walkers)Figure->Animate(Bank.GetData(),Starts[ResidentPose::Walk]+1+Pass%2);
        const double Middle=FPlatformTime::Seconds();
        for(auto& Figure:Walkers)
            if(PoseBudget.Allow(Pass+1,Figure->PoseDelay,false))
                Figure->Animate(Bank.GetData(),Starts[ResidentPose::Walk]+3+Pass%2);
        const double End=FPlatformTime::Seconds();
        FullCost+=Middle-Begin;
        LimitedCost+=End-Middle;
    }
    AddInfo(FString::Printf(TEXT("Crowd CPU mesh update only, mean over 8 passes, full %.3f ms, scheduled %.3f ms"),
        FullCost*125.,LimitedCost*125.));
    for(auto& Figure:Walkers)Figure->Close();
    TestWorld->DestroyWorld(false);
    return true;
}
#endif
