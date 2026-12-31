IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandLoadoutTest,"Ridge.Survival.Loadout188",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandLoadoutTest::RunTest(const FString&)
{
    using namespace IslandGear;
    auto State=MakeUnique<FLanWorld>();
    FLanRunner Kit;
    TestTrue(TEXT("Stable legacy ids"),Lan::Label(Cap)==TEXT("棒球帽")&&Lan::Label(Card)==TEXT("好友卡"));
    Kit.Put({1,6});Kit.Put({2,6});Kit.Equipped=2;
    State->Models.Add(1,TEXT("ak47"));State->Models.Add(2,TEXT("m4a1"));
    TestEqual(TEXT("Specific secondary"),Lan::AmmoTarget(State.Get(),Kit,Soviet),0);
    TestEqual(TEXT("Specific active"),Lan::AmmoTarget(State.Get(),Kit,Nato556),1);
    TestEqual(TEXT("Universal active"),Lan::AmmoTarget(State.Get(),Kit,Universal),1);
    TestEqual(TEXT("Reject wrong caliber"),Lan::AmmoTarget(State.Get(),Kit,Para),INDEX_NONE);
    int Target=INDEX_NONE;
    TestEqual(TEXT("Wrong pack provides nothing"),Lan::Supply(*State,Kit,Para,Target),0);
    TestEqual(TEXT("Correct pack"),Lan::Supply(*State,Kit,Soviet,Target),150);
    TestTrue(TEXT("Only the matched gun changes"),Kit.Bag[0].Spare==150&&Kit.Bag[1].Spare==0);
    TestEqual(TEXT("Universal yield"),Lan::Supply(*State,Kit,Universal,Target),150);
    TestEqual(TEXT("Current gun gets universal"),Kit.Bag[1].Spare,150);
    TestEqual(TEXT("Card outside shop shelves"),Lan::ShelfEnd(920),921);
    TestEqual(TEXT("Legacy USP"),Lan::PackRounds(4),60);
    TestEqual(TEXT("Legacy M4"),Lan::PackRounds(6),150);
    for(int I=0;I<RidgeArmory().Num();++I)
    {
        const auto& Gun=RidgeArmory()[I];
        const int Match=Lan::PackFor(-1-I);
        if(Gun.Group>=6){TestEqual(TEXT("No ammunition for non-guns"),Match,0);continue;}
        const int Expected=5*Gun.Rounds;
        TestTrue(Gun.Key.ToString(),Lan::ModelPacks().Contains(Gun.Key)&&Expected>0);
        State->Models.Add(2,Gun.Key.ToString());
        Kit.Bag[1].Kind=Lan::Kind(-1-I);
        Kit.Bag[1].Spare=3;
        TestEqual(TEXT("Specific pack adds five magazines"),Lan::Supply(*State,Kit,Match,Target),Expected);
        TestEqual(TEXT("Every gun accepts universal"),Lan::Supply(*State,Kit,Universal,Target),Expected);
        TestEqual(TEXT("Two packs preserve prior reserve"),Kit.Bag[1].Spare,3+2*Expected);
        TestEqual(TEXT("Always prioritise active gun"),Target,1);
        UE_LOG(LogTemp,Display,TEXT("AMMO188 %s | %s | %d"),*Gun.Key.ToString(),*Lan::Label(Match),Lan::PackRounds(-1-I));
    }
    int Money=10000;
    for(const auto& Row:Lan::Packs)
    {
        TestTrue(TEXT("Pack available"),Lan::Trade(*State,Kit.Vault,Money,Row.Kind,false));
        if(Row.Kind!=Universal)TestTrue(TEXT("Premium"),Lan::Price(Row.Kind)<Lan::Price(Universal));
    }
    Kit.Rest=20;
    Lan::Drink(Kit,Lan::Catalog[608]);TestEqual(TEXT("Regular drink"),Kit.Rest,30.f);
    Lan::Drink(Kit,Lan::Catalog[613]);TestEqual(TEXT("Coffee"),Kit.Rest,50.f);
    Kit.Rest=98;Lan::Drink(Kit,Lan::Catalog[616]);TestEqual(TEXT("Cap"),Kit.Rest,100.f);
    for(int K=Cola;K<=LastAid;++K)
    {
        const auto& Spec=Lan::Catalog[K];
        Kit.Hp=0;Kit.Rest=Kit.Energy=0;
        if(Aid(K))
        {
            Lan::ApplyAid(Kit,Kit.Hp,K);
            TestTrue(TEXT("Medical effect"),Kit.Hp>0&&Kit.Hp==Spec.Heal&&Kit.Rest==Spec.Focus&&Kit.Energy==Spec.Boost);
            Kit.Hp=99;Kit.Rest=Kit.Energy=99;
            Lan::ApplyAid(Kit,Kit.Hp,K);
            TestTrue(TEXT("Medical limits"),Kit.Hp==100&&Kit.Rest<=100&&Kit.Energy<=100);
        }
        else
        {
            Lan::Drink(Kit,Spec);
            TestTrue(TEXT("New drink"),FIslandRun::IsFood(K)&&Kit.Rest>0&&Kit.Rest==Spirit(Spec.Energy));
        }
    }
    FIslandRun Run;
    TestTrue(TEXT("Wear both"),Run.Kit.Put({3,Heavy})&&Run.Kit.Put({4,HeavyVest}));
    TestEqual(TEXT("Head"),Run.Absorb(100,true),25);
    TestEqual(TEXT("Body"),Run.Absorb(100,false),40);
    TestTrue(TEXT("Wear weight"),Run.Kit.Mass()>10000);
    TestTrue(TEXT("Headgear swap"),Run.Kit.Put({5,Cap})&&Lan::Wear(Run.Kit,2)&&Run.Kit.Helmet==5&&Run.Kit.Armor==4);
    TestEqual(TEXT("Cap offers little protection"),Run.Absorb(100,true),95);
    FLanRunner Pack;
    TestTrue(TEXT("Swap"),Pack.Put({5,22})&&Pack.SwapPack(0)&&Pack.Size==4);
    TestFalse(TEXT("Cannot span pockets"),Lan::Fits(Pack,{6,9,10}));
    for(int N=1;N<=6;++N)TestTrue(TEXT("Capacity vs mobility"),Kg[N]>Kg[N-1]&&Pace(N)<Pace(N-1));
    return true;
}
