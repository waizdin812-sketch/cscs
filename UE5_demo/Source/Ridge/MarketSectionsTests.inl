IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandShopSectionsTest,"Ridge.Survival.MarketSections",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandShopSectionsTest::RunTest(const FString&)
{
    namespace Shop=MarketSections;
    auto Game=MakeUnique<FLanwan>();
    auto& Account=Game->World.People.FindOrAdd(Game->World.Owner);
    auto List=[&](int Section)
    {
        Game->FilterShop=Section;
        return Game->Listing();
    };
    const TArray<int> Medicines={2,5,30};
    TArray<int> Ammunition={7,8};
    for(int K=IslandGear::Para;K<=IslandGear::Universal;++K)Ammunition.Add(K);
    const TArray<int> Parts={13,14,15,28};
    auto AllMedicine=Medicines;
    for(int K=IslandGear::FirstAid;K<=IslandGear::LastAid;++K)AllMedicine.Add(K);
    TestTrue(TEXT("Only usable healing items"),List(Shop::Medical)==AllMedicine);
    TestTrue(TEXT("All dedicated and universal packs"),List(Shop::Ammo)==Ammunition);
    TestEqual(TEXT("Helmets"),List(Shop::Helmets).Num(),5);
    TestEqual(TEXT("Vests"),List(Shop::Vests).Num(),4);
    TestEqual(TEXT("Six optional packs"),List(Shop::Packs).Num(),6);
    TestTrue(TEXT("No cash sale of alloy plates"),List(Shop::Materials)==Parts);
    TestTrue(TEXT("Meals"),List(Shop::Food).Contains(1));
    const auto Drinks=List(Shop::Drinks);
    TestTrue(TEXT("Drinks restore energy"),Drinks.Num()==20&&!Drinks.ContainsByPredicate(
        [](int K){return !Lan::Catalog[K].Energy;}));
    TestEqual(TEXT("Usable phones"),List(Shop::Phones).Num(),4);
    const auto AllCodes=List(Shop::All);
    TSet<int> Seen;
    for(int Section=Shop::Food;Section<Shop::Pistols;++Section)
    {
        for(int K:List(Section))
        {
            if(Seen.Contains(K)||!AllCodes.Contains(K)){AddError(TEXT("Invalid category partition"));return false;}
            Seen.Add(K);
        }
    }
    TestEqual(TEXT("Every listing appears once"),Seen.Num(),AllCodes.Num());
    TestEqual(TEXT("Four main groups only"),Shop::Sidebar(Shop::All).Num(),4);
    for(int Filter=Shop::Food;Filter<Shop::Count;++Filter)
    {
        const auto Rows=Shop::Sidebar(Filter);
        TestTrue(TEXT("Fits and shows current selection"),Rows.Last().Y+Rows.Last().Height<=970&&
            Rows.ContainsByPredicate([Filter](const auto& Row){return Row.Section==Filter;}));
        for(const auto& Row:Rows)if(Row.Section>=Shop::Pistols)
            TestTrue(TEXT("Only one branch visible"),Shop::Parent(Row.Section)==Filter||Shop::Parent(Row.Section)==Shop::Parent(Filter));
    }
    TestTrue(TEXT("Shared 9x19"),List(Shop::PistolAmmo).Contains(IslandGear::Para)&&List(Shop::SubmachineAmmo).Contains(IslandGear::Para));
    TestFalse(TEXT("No 12 GA in pistol ammunition"),List(Shop::PistolAmmo).Contains(IslandGear::Shell));
    TestEqual(TEXT("Universal pack only"),List(Shop::UniversalAmmo).Num(),1);
    TSet<int> Covered;
    for(int Filter=Shop::PistolAmmo;Filter<Shop::Count;++Filter)
        for(int Code:List(Filter))Covered.Add(Code);
    TestEqual(TEXT("All ammo has a category"),Covered.Num(),Ammunition.Num());
    TSet<int> Grouped;
    for(int Group=Shop::Life;Group<=Shop::Items;++Group)
    {
        const auto Codes=List(Group);
        const auto Rows=Shop::Sidebar(Group);
        int Bottom=0,SubCount=0;
        for(const auto& Row:Rows)
        {
            TestTrue(TEXT("Sidebar fits without overlap"),Row.Y>=Bottom&&Row.Y+Row.Height<=970);
            Bottom=Row.Y+Row.Height;
            if(!Row.Child())continue;
            TestEqual(TEXT("Only active children"),Shop::Parent(Row.Section),Group);
            const auto Children=List(Row.Section);
            SubCount+=Children.Num();
            for(int Code:Children)if(!Codes.Contains(Code)){AddError(TEXT("Missing item in group"));return false;}
        }
        TestEqual(TEXT("Exact union of child categories"),Codes.Num(),SubCount);
        for(int Code:Codes)Grouped.Add(Code);
    }
    TestEqual(TEXT("No missing products"),Grouped.Num(),AllCodes.Num());
    Account.Cash=139;
    Account.Vault.Add({++Game->World.Serial,27});
    for(int K:Medicines)
        TestTrue(TEXT("Cash purchase"),Lan::Trade(Game->World,Account.Vault,Account.Cash,K,false));
    TestEqual(TEXT("Healing prices with markup"),Account.Cash,0);
    Game->Locker=true;
    const TArray<int> Slots={1,2,3};
    TestTrue(TEXT("Vault returns original slot indices"),List(Shop::Medical)==Slots);
    TestTrue(TEXT("Owned alloy plate visible"),List(Shop::Materials).Contains(0));
    TestTrue(TEXT("Locker group keeps source index"),List(Shop::Items).Contains(0)&&List(Shop::Life)==Slots);
    TestTrue(TEXT("No medicines in miscellaneous"),List(Shop::Other).IsEmpty());
    Account.Vault.Add({++Game->World.Serial,IslandGear::Para});
    const TArray<int> SharedSlot={4};
    TestTrue(TEXT("Shared pack has a single vault slot"),List(Shop::Equipment)==SharedSlot&&List(Shop::PistolAmmo)==SharedSlot&&List(Shop::SubmachineAmmo)==SharedSlot);
    Game->SetLoadoutPage(false);
    TestTrue(TEXT("Lobby opens configuration first"),Game->Panel==4&&!Game->FromLoadout&&!Game->Locker);
    const int VaultCount=Account.Vault.Num();
    Game->SetLoadoutPage(true);
    TestTrue(TEXT("Configuration opens a full vault grid"),Game->Panel==7&&Game->FromLoadout&&Game->Locker&&
        Game->Listing().Num()==VaultCount&&Game->FilterShop==0&&Game->Offer==0&&Game->PageShop==0);
    Game->SetLoadoutPage(false);
    TestTrue(TEXT("Returning keeps contents and clears trade mode"),Game->Panel==4&&!Game->Locker&&!Game->FromLoadout&&
        Account.Vault.Num()==VaultCount);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FMarketQuotesTest,"Ridge.Survival.MarketQuotes",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FMarketQuotesTest::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& W=Game->World;
    auto& Account=W.People.FindOrAdd(W.Owner);
    int Checked=0;
    for(int K:Game->Listing())
    {
        if(Lan::IsArm(K))continue;
        const auto& Q=Lan::Quote(K);
        if(Q.Parts.IsEmpty())
        {
            TestTrue(TEXT("Only raw inputs have no barter"),K==13||K==14||K==15||K==28);
            continue;
        }
        int Sum=0;
        TArray<FLanItem> Inventory;
        for(const auto& Part:Q.Parts)
        {
            const int Cost=Lan::Price(Part.K);
            TestTrue(TEXT("Each link points down in price"),Cost>0&&Cost<Q.Cash&&Part.Units>0);
            Sum+=Cost*Part.Units;
            FLanItem Item{++W.Serial,Part.K};Item.Count=Part.Units;
            Inventory.Add(Item);
        }
        TestTrue(TEXT("Exact sum, markup and safe resale"),Q.Total==Sum&&Q.Cash==(13*Sum+9)/10&&Lan::Refund(K)<=Q.FloorCost);
        int Money=Q.Cash-1;
        TestFalse(TEXT("Insufficient funds"),Lan::Trade(W,Inventory,Money,K,false));
        TestTrue(TEXT("Exact barter"),Lan::Trade(W,Inventory,Money,K,true)&&Inventory.Num()==1&&Inventory[0].Kind==K&&Money==Q.Cash-1);
        ++Money;
        TestTrue(TEXT("Displayed cash price"),Lan::Trade(W,Inventory,Money,K,false)&&Money==0);
        ++Checked;
    }
    TestTrue(TEXT("Payouts bounded"),Lan::Quote(3).FloorCost>=30&&Lan::Quote(16).FloorCost>=50&&Lan::Quote(17).FloorCost>=105);
    TestEqual(TEXT("Universal exchange"),Lan::Quote(IslandGear::Universal).Total,150);
    TestEqual(TEXT("Universal retail"),Lan::Price(IslandGear::Universal),195);
    for(const TArray<int>& Line:TArray<TArray<int>>{{5,30,2},{19,20,21,22,23,24},{87,IslandGear::Light,9,10,IslandGear::Heavy},{IslandGear::SoftVest,11,12,IslandGear::HeavyVest},{614,608,612,613}})
        for(int J=1;J<Line.Num();++J)TestTrue(TEXT("Higher tiers cost more"),Lan::Price(Line[J])>Lan::Price(Line[J-1]));
    Game->FilterShop=MarketSections::Ammo;
    const FVector2D Link(1340,688);
    Game->ShopLinkClick(IslandGear::Para,Link,1.);
    Game->ShopLinkClick(IslandGear::Para,Link,2.);
    TestTrue(TEXT("Single clicks never buy or navigate"),Game->FilterShop==MarketSections::Ammo&&Account.Vault.IsEmpty());
    Game->ShopLinkClick(IslandGear::Para,Link,2.2);
    const auto Items=Game->Listing();
    TestTrue(TEXT("Open multimeter on its actual page"),Items.IsValidIndex(Game->Offer)&&Items[Game->Offer]==165&&Game->PageShop==Game->Offer/20&&Lan::Label(165)==TEXT("万用表"));
    UE_LOG(LogTemp,Display,TEXT("MARKET190 checked %d offers"),Checked);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FMarketAmmoLinkTest,"Ridge.Survival.MarketAmmoLink",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FMarketAmmoLinkTest::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& Account=Game->World.People.FindOrAdd(Game->World.Owner);
    Account.Cash=319;
    const FVector2D At(1450,588);
    int Guns=0,SecondPage=0;
    for(int I=0;I<RidgeArmory().Num();++I)
    {
        const int Model=-1-I;
        Game->FilterShop=MarketSections::ForCode(Model);
        Game->Offer=Game->Listing().Find(Model);
        Game->PageShop=Game->Offer/20;
        const int Before=Game->Offer;
        if(RidgeArmory()[I].Group>=6)
        {
            TestFalse(TEXT("No links on melee or throwables"),Game->ShopLinkClick(Model,At,1.));
            continue;
        }
        const int Pack=Lan::PackFor(Model);
        const auto& Parts=Lan::Quote(Model).Parts;
        const auto Layout=MarketSections::PartLayout(Parts.Num());
        TestTrue(TEXT("Recipe stays above payment"),Layout.Row(Parts.Num()-1)+Layout.Height<=799);
        for(int J=1;J<Parts.Num();++J)
        {
            const FVector2D Link(1340,Layout.Row(J)+Layout.Height/2);
            Game->ShopLinkClick(Model,Link,0.);
            Game->ShopLinkClick(Model,Link,.1);
            const auto Products=Game->Listing();
            TestTrue(TEXT("Open the ingredient on that row"),Products.IsValidIndex(Game->Offer)&&Products[Game->Offer]==Parts[J].K);
            Game->FilterShop=MarketSections::ForCode(Model);
            Game->Offer=Before;
            Game->PageShop=Before/20;
        }
        TestTrue(TEXT("First click stays on gun"),Game->ShopLinkClick(Model,At,1.)&&Game->Offer==Before&&Game->FilterShop!=MarketSections::Ammo);
        Game->ShopLinkClick(Model,At,1.2);
        const auto Ammo=Game->Listing();
        TestTrue(TEXT("Direct jump expands weapons"),MarketSections::Sidebar(Game->FilterShop).ContainsByPredicate(
            [](const auto& Row){return Row.Section==MarketSections::Ammo;}));
        TestTrue(TEXT("Correct pack and page"),Game->FilterShop==MarketSections::PistolAmmo+RidgeArmory()[I].Group&&Ammo.IsValidIndex(Game->Offer)&&
            Ammo[Game->Offer]==Pack&&Game->PageShop==Game->Offer/20);
        if(Game->PageShop==1)++SecondPage;
        ++Guns;
    }
    Game->Locker=true;
    Game->ShopLinkClick(4,At,3.);
    Game->ShopLinkClick(4,At,3.6);
    TestTrue(TEXT("Slow clicks stay in locker"),Game->Locker);
    Game->ShopLinkClick(4,At,3.8);
    TestTrue(TEXT("Open catalogue from locker"),!Game->Locker&&Game->FilterShop==MarketSections::PistolAmmo&&Game->Offer==0);
    TestTrue(TEXT("No purchase"),Account.Vault.IsEmpty()&&Account.Cash==319);
    TestTrue(TEXT("All ammo remains pageable"),MarketSections::Sidebar(MarketSections::Ammo).Num()>4&&Guns>0);
    UE_LOG(LogTemp,Display,TEXT("SHOP191 guns=%d page2=%d"),Guns,SecondPage);
    return true;
}
