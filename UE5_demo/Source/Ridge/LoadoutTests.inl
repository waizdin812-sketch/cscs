IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandLootBagTest,"Ridge.Survival.LootBag",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandLootBagTest::RunTest(const FString&)
{
    auto Session=MakeUnique<FLanwan>();
    auto& State=Session->World;
    State.Serial=500;
    FLanPeer Adventurer;
    FIslandRun Sortie;
    Sortie.Kit.Size=1;Sortie.Kit.PackId=100;
    FLanItem Pistol{101,4};Pistol.Loaded=7;Pistol.Spare=23;
    FLanItem Meals{102,1};Meals.Count=5;
    if(!TestTrue(TEXT("Equip adventurer"),Sortie.Kit.Put(Pistol)&&Sortie.Kit.Put(Meals)))return false;
    State.Drops.AddDefaulted_GetRef().Item={99,5};
    const FVector Site=FVector::ZeroVector;
    Sortie.Settle(Adventurer,State.Drops,Site,false,State.Serial);
    Sortie.Settle(Adventurer,State.Drops,Site,false,State.Serial);
    if(!TestTrue(TEXT("One searchable bag, no loose duplicates"),State.Drops.Num()==2&&State.Drops[1].Contents.Num()==3))return false;
    Session->LootDropId=State.Drops[1].Item.Id;
    FLanRunner VisitorKit;
    TestFalse(TEXT("No direct pickup of container"),Session->Recover(VisitorKit,1));
    TestFalse(TEXT("Cannot loot remotely"),Session->TakeLoot(VisitorKit,FVector(500,0,0),102,false));
    State.Drops.RemoveAt(0);
    if(!TestTrue(TEXT("Select one meal after index change"),Session->TakeLoot(VisitorKit,Site,102,true)&&
        VisitorKit.Bag.Num()==1&&VisitorKit.Bag[0].Count==1&&VisitorKit.Bag[0].Id!=102&&
        State.Drops[0].Contents[1].Count==4))return false;
    TestTrue(TEXT("Take empty pack without taking gun"),Session->TakeLoot(VisitorKit,Site,100,false)&&
        VisitorKit.Find(19)>=0&&VisitorKit.Find(4)<0);
    TestFalse(TEXT("Cannot take the same pack twice"),Session->TakeLoot(VisitorKit,Site,100,false));
    TArray<uint8> Saved;
    FMemoryWriter Writer(Saved);
    Writer<<State.Drops;ArchiveLootBags(Writer,State.Drops);
    State.Drops.Reset();
    FMemoryReader Reader(Saved);
    Reader<<State.Drops;ArchiveLootBags(Reader,State.Drops);
    if(!TestTrue(TEXT("Partial loot survives reload"),!Reader.IsError()&&Reader.Tell()==Saved.Num()&&
        State.Drops.Num()==1&&State.Drops[0].Contents.Num()==2&&State.Drops[0].Contents[1].Count==4))return false;
    FLanRunner NoRoom;
    for(int N=0;N<4;++N)NoRoom.Bag.Add({200+N,3,N});
    TestTrue(TEXT("Full bag leaves contents untouched"),!Session->TakeLoot(NoRoom,Site,102,false)&&
        State.Drops[0].Contents.Num()==2&&State.Drops[0].Contents[1].Count==4);
    TestTrue(TEXT("Remaining meals stack"),Session->TakeLoot(VisitorKit,Site,102,false)&&VisitorKit.Bag[0].Count==5);
    TestTrue(TEXT("Last transfer removes container, preserves gun state"),Session->TakeLoot(VisitorKit,Site,101,false)&&
        State.Drops.IsEmpty()&&VisitorKit.Bag.Last().Id==101&&VisitorKit.Bag.Last().Loaded==7&&VisitorKit.Bag.Last().Spare==23);
    TestFalse(TEXT("No duplicate on stale input"),Session->TakeLoot(VisitorKit,Site,101,false));
    Session->LootDropId=0;Session->LootOwnerId=TEXT("Other");
    auto& LostRunner=State.People.FindOrAdd(Session->LootOwnerId);
    LostRunner.Return=900;LostRunner.Remains={{301,5},{302,7}};
    TestTrue(TEXT("Select a specific item from player remains"),Session->TakeLoot(VisitorKit,Site,301,false)&&
        LostRunner.Remains.Num()==1&&LostRunner.Remains[0].Id==302);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandInventoryStacksTest,"Ridge.Survival.InventoryStacks",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandInventoryStacksTest::RunTest(const FString&)
{
    auto StackWorld=MakeUnique<FLanWorld>();
    FLanRunner Shopper;
    Shopper.Cash=5*Lan::Price(1);
    for(int Purchase=0;Purchase<5;++Purchase)
        TestTrue(TEXT("Buy hot meal"),Lan::Trade(*StackWorld,Shopper.Vault,Shopper.Cash,1,false));
    if(!TestTrue(TEXT("Five purchases use one slot"),Shopper.Cash==0&&Shopper.Vault.Num()==1&&Shopper.Vault[0].Count==5))return false;
    const int EmptyMass=Shopper.Mass();
    if(!TestTrue(TEXT("Split one"),Lan::Withdraw(Shopper,0,true,StackWorld->Serial)&&Shopper.Vault[0].Count==4&&
        Shopper.Bag.Num()==1&&Shopper.Bag[0].Id!=Shopper.Vault[0].Id))return false;
    const int64 FirstId=Shopper.Bag[0].Id;
    if(!TestTrue(TEXT("Withdraw remainder"),Lan::Withdraw(Shopper,0,false,StackWorld->Serial)&&Shopper.Vault.IsEmpty()&&
        Shopper.Bag.Num()==1&&Shopper.Bag[0].Count==5&&Shopper.Bag[0].Id==FirstId&&Shopper.Mass()==EmptyMass+1750))return false;
    Lan::ConsumeOne(Shopper.Bag,0);
    TestTrue(TEXT("Eat one"),Shopper.Bag.Num()==1&&Shopper.Bag[0].Count==4);
    FLanRunner OldKit;
    for(int Piece=0;Piece<5;++Piece)OldKit.Vault.Add({100+Piece,1});
    Lan::CompactStacks(OldKit.Vault);
    Lan::CompactStacks(OldKit.Vault);
    TestTrue(TEXT("Old saves compact once"),OldKit.Vault.Num()==1&&OldKit.Vault[0].Count==5&&OldKit.Vault[0].Id==100);
    for(int Piece=0;Piece<9;++Piece)TestTrue(TEXT("Repeated purchase in bag"),OldKit.Put({110+Piece,1}));
    if(!TestTrue(TEXT("Fill remaining cells"),OldKit.Put({130,5})&&OldKit.Put({131,7})&&OldKit.Put({132,8})&&OldKit.Bag.Num()==4))return false;
    TestTrue(TEXT("Failed withdrawal is atomic"),!Lan::Withdraw(OldKit,0,false,StackWorld->Serial)&&
        OldKit.Bag[0].Count==9&&OldKit.Vault.Num()==1&&OldKit.Vault[0].Count==5);
    OldKit.Bag.Pop();
    TestTrue(TEXT("Fill first and place overflow"),Lan::Withdraw(OldKit,0,false,StackWorld->Serial)&&
        OldKit.Bag.Num()==4&&OldKit.Bag[0].Count==10&&OldKit.Bag.Last().Count==4);
    TArray<FLanItem> Separate;
    for(int KindId:{0,4,9,19,Lan::Pass})
    {
        Lan::AddStack(Separate,{++StackWorld->Serial,KindId});
        Lan::AddStack(Separate,{++StackWorld->Serial,KindId});
    }
    TestEqual(TEXT("Cargo, weapons, gear, packs and cards stay separate"),Separate.Num(),10);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandLobbyPackTest,"Ridge.Survival.LobbyPack",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandLobbyPackTest::RunTest(const FString&)
{
    auto State=MakeUnique<FLanWorld>();
    FLanRunner PlayerKit;
    PlayerKit.Vault.Add({101,22});
    TestTrue(TEXT("Equip directly from vault"),Lan::EquipLobbyPack(PlayerKit,0,true)&&
        PlayerKit.Size==4&&PlayerKit.PackId==101&&PlayerKit.Bag.IsEmpty()&&PlayerKit.Vault.IsEmpty());
    TestTrue(TEXT("Equip a gun"),PlayerKit.Put({102,4}));
    PlayerKit.Equipped=102;
    PlayerKit.Vault.Add({103,24});
    if(!TestTrue(TEXT("Change packs"),Lan::EquipLobbyPack(PlayerKit,0,true)))return false;
    TestTrue(TEXT("Old pack returns to vault once"),PlayerKit.Size==6&&PlayerKit.PackId==103&&
        PlayerKit.Vault.Num()==1&&PlayerKit.Vault[0].Id==101&&PlayerKit.Vault[0].Kind==22&&
        PlayerKit.Bag.Num()==1&&PlayerKit.Bag[0].Cell<0&&PlayerKit.Equipped==102);
    FLanRunner Legacy;
    TestTrue(TEXT("Previously withdrawn pack"),Legacy.Put({104,22})&&Lan::EquipLobbyPack(Legacy,0,false)&&
        Legacy.PackId==104&&Legacy.Size==4&&Legacy.Bag.IsEmpty()&&Legacy.Vault.IsEmpty());
    FLanRunner Full;
    Full.Size=6;Full.PackId=105;Full.Vault.Add({106,19});
    const int Cells=Lan::Width[1]*Lan::Height[1];
    for(int N=0;N<=Cells;++N)Full.Bag.Add({200+N,5,N});
    TestFalse(TEXT("Reject undersized replacement"),Lan::EquipLobbyPack(Full,0,true));
    TestTrue(TEXT("No partial transfer"),Full.PackId==105&&Full.Size==6&&Full.Vault.Num()==1&&
        Full.Vault[0].Id==106&&Full.Bag.Num()==Cells+1&&Full.Bag.Last().Cell==Cells);
    FLanPeer RecipientPeer;
    RecipientPeer.Collection.Add({107,19});
    if(!TestTrue(TEXT("Gift transfers ownership"),Lan::GiveOrSell(PlayerKit,0,&RecipientPeer,*State)&&
        PlayerKit.Vault.IsEmpty()&&PlayerKit.PackId==103&&RecipientPeer.Collection.Num()==2))return false;
    FIslandRun Trip;
    Trip.Start(RecipientPeer,0.);
    TestTrue(TEXT("Recipient wears newest pack"),Trip.Kit.PackId==101&&Trip.Kit.Size==4&&
        RecipientPeer.Collection.Num()==1&&RecipientPeer.Collection[0].Id==107);
    Trip.Settle(RecipientPeer,State->Drops,FVector::ZeroVector,true,State->Serial);
    TestTrue(TEXT("Extraction returns the gift"),RecipientPeer.Collection.Num()==2&&RecipientPeer.Collection.Last().Id==101);
    Trip.Start(RecipientPeer,1.);
    Trip.Settle(RecipientPeer,State->Drops,FVector::ZeroVector,false,State->Serial);
    TestTrue(TEXT("Death drops the pack"),State->Drops.Num()==1&&State->Drops[0].Contents.Num()==1&&State->Drops[0].Contents[0].Id==101&&RecipientPeer.Collection.Num()==1);
    return true;
}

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
