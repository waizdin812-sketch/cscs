IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandRewardTest,"Ridge.Survival.Rewards",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandRewardTest::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& W=Game->World;
    auto& Player=W.People.FindOrAdd(Game->Id);
    Player.Cash=10000000;
    const int Initial=Player.Cash;
    auto Supply=[&](int Code)
    {
        for(const auto& Need:Lan::Recipe(Code))
            for(int I=0;I<Need.Units;++I)Player.Vault.Add(FLanItem{++W.Serial,Need.K});
    };
    TestTrue(TEXT("armory loaded"),RidgeArmory().Num()>0);
    TSet<int> RecipeSizes;
    TMap<FString,int> GunPrices;
    TSet<int> BladeValues;
    int LowestPistol=MAX_int32,HighestPistol=0,HighestBlade=0;
    for(int Code=-1;Code>=-RidgeArmory().Num();--Code)
    {
        Player.Vault.Reset();
        const auto& Gun=RidgeArmory()[-1-Code];
        const auto& Offer=Lan::Quote(Code);
        if(Gun.Group<6)
        {
            const auto& Ammo=Lan::Quote(Lan::PackFor(Code));
            int Sum=0;
            TSet<int> Required;
            for(const auto& Part:Offer.Parts)
            {
                Required.Add(Part.K);
                TestTrue(TEXT("Positive quantity"),Part.Units>0);
                Sum+=Lan::Price(Part.K)*Part.Units;
            }
            RecipeSizes.Add(Required.Num());
            TestTrue(TEXT("Two to five distinct ingredients"),Required.Num()==Offer.Parts.Num()&&Required.Num()>=2&&Required.Num()<=5);
            TestTrue(TEXT("Markup and resale"),Sum==Offer.Total&&Offer.Cash==(13*Sum+9)/10&&Lan::Refund(Code)<=Sum);
            TestTrue(TEXT("Both prices at least twenty packs"),Ammo.Cash>0&&Offer.Total>=20*Ammo.Total&&Offer.Cash>=20*Ammo.Cash);
            int Funds=Offer.Cash-1;
            TestFalse(TEXT("Insufficient cash"),Lan::Trade(W,Player.Vault,Funds,Code,false));
            TestTrue(TEXT("Rejected without debit"),Funds==Offer.Cash-1&&Player.Vault.IsEmpty());
            ++Funds;
            TestTrue(TEXT("Buy exact gun"),Lan::Trade(W,Player.Vault,Funds,Code,false)&&Funds==0&&Player.Vault.Num()==1&&
                W.Models.FindRef(Player.Vault[0].Id)==Gun.Key.ToString()&&Player.Vault[0].Loaded==Gun.Rounds&&Player.Vault[0].Spare==2*Gun.Rounds);
            const FString GunKey=Gun.Key.ToString().ToLower();
            FString Model=GunKey;
            Model.RemoveFromStart(TEXT("uni_"));
            const int Group=Lan::Type(Code);
            const auto Band=Lan::GunBand(Group,Lan::PackFor(Code),Model);
            GunPrices.Add(GunKey,Offer.Cash);
            if(Group==1&&Band.High==1200)
            {
                LowestPistol=FMath::Min(LowestPistol,Sum);
                HighestPistol=FMath::Max(HighestPistol,Sum);
            }
            TestTrue(TEXT("Price within band"),Offer.Cash>=Band.Low&&Offer.Cash<=Band.High);
            if(Group==2)TestTrue(TEXT("Shotgun cash"),Offer.Cash>=1500&&Offer.Cash<=3000);
            if(Group==3)TestTrue(TEXT("SMG cash"),Offer.Cash>=1200&&Offer.Cash<=2500);
            if(Group==4)TestTrue(TEXT("Rifle cash"),Offer.Cash>=2500&&Offer.Cash<=4000);
            UE_LOG(LogTemp,Display,TEXT("PRICE198 %s type=%d band=%d-%d parts=%d exchange=%d cash=%d ammo=%d/%d | %s"),
                *GunKey,Group,Band.Low,Band.High,Required.Num(),Sum,Offer.Cash,Ammo.Total,Ammo.Cash,*Lan::PartsList(Code));
            Player.Vault.Reset();
        }
        else
        {
            TestFalse(TEXT("Melee and thrown items require barter"),Lan::Trade(W,Player.Vault,Player.Cash,Code,false));
            if(Gun.Group==7)
            {
                int BladeSum=0;
                for(const auto& Part:Offer.Parts)BladeSum+=Lan::Price(Part.K)*Part.Units;
                TestTrue(TEXT("Melee barter value"),BladeSum==Offer.Total&&BladeSum>0&&Offer.Cash==0&&Lan::Refund(Code)<=BladeSum);
                TestFalse(TEXT("Each melee model has its own price"),BladeValues.Contains(BladeSum));
                BladeValues.Add(BladeSum);
                HighestBlade=FMath::Max(HighestBlade,BladeSum);
                if(Gun.Key==TEXT("knife"))TestEqual(TEXT("Station knife value"),Lan::Quote(25).Total,BladeSum);
                UE_LOG(LogTemp,Display,TEXT("BLADE198 %s exchange=%d | %s"),*Gun.Key.ToString(),BladeSum,*Lan::PartsList(Code));
            }
        }
        TestFalse(TEXT("parts required"),Lan::Trade(W,Player.Vault,Player.Cash,Code,true));
        Supply(Code);
        const auto Last=Player.Vault.Pop();
        const int Before=Player.Vault.Num();
        TestFalse(TEXT("Missing last ingredient"),Lan::Trade(W,Player.Vault,Player.Cash,Code,true));
        TestEqual(TEXT("No partial payment"),Player.Vault.Num(),Before);
        Player.Vault.Add(Last);
        TestTrue(TEXT("barter"),Lan::Trade(W,Player.Vault,Player.Cash,Code,true));
        TestTrue(TEXT("exact model and cost"),Player.Vault.Num()==1&&W.Models.FindRef(Player.Vault[0].Id)==RidgeArmory()[-1-Code].Key.ToString());
    }
    TestEqual(TEXT("All four sizes represented"),RecipeSizes.Num(),4);
    TestTrue(TEXT("Melee below and overlapping entry pistols"),BladeValues.Num()>=17&&
        Lan::Quote(25).Total<LowestPistol&&HighestBlade>LowestPistol&&HighestBlade<HighestPistol);
    TestTrue(TEXT("Counter and armory match"),Lan::Price(4)==GunPrices.FindRef(TEXT("usp"))&&Lan::Price(6)==GunPrices.FindRef(TEXT("m4a1")));
    TestTrue(TEXT("Tiered models"),GunPrices.FindRef(TEXT("mp5navy"))<GunPrices.FindRef(TEXT("p90"))&&
        GunPrices.FindRef(TEXT("m3"))<GunPrices.FindRef(TEXT("xm1014"))&&
        GunPrices.FindRef(TEXT("ak47"))!=GunPrices.FindRef(TEXT("m4a1"))&&
        GunPrices.FindRef(TEXT("scout"))<GunPrices.FindRef(TEXT("awp")));
    W.Stock=4;
    for(int Code:{4,6,25,26})
    {
        Player.Vault.Reset();Player.Bag.Reset();
        TestFalse(TEXT("station cash blocked"),Lan::Trade(W,Player.Vault,Player.Cash,Code,false));
        Player.Vault.Add(FLanItem{++W.Serial,27});
        TestFalse(TEXT("short"),Game->ExchangeArm(Player,Code));
        TestEqual(TEXT("no partial debit"),Player.Vault.Num(),1);
        Player.Vault.Reset();Supply(Code);
        TestTrue(TEXT("station barter"),Game->ExchangeArm(Player,Code));
        TestTrue(TEXT("all parts paid"),Player.Vault.IsEmpty());
    }
    TestEqual(TEXT("cash unchanged"),Player.Cash,Initial);
    TestEqual(TEXT("stock consumed once"),W.Stock,0);
    for(int Kind:{4,6,25,26})
    {
        FLanRunner Customer;
        W.Stock=1;
        const int Cost=Lan::Price(Kind);
        Customer.Cash=Cost?Cost-1:100000;
        TestFalse(TEXT("No station discount or cash for non-guns"),Game->ExchangeArm(Customer,Kind,true));
        TestTrue(TEXT("Stock intact"),W.Stock==1&&Customer.Bag.IsEmpty());
        if(Kind==4||Kind==6)
        {
            ++Customer.Cash;
            TestTrue(TEXT("Station cash purchase"),Game->ExchangeArm(Customer,Kind,true)&&Customer.Cash==0&&Customer.Find(Kind)>=0&&W.Stock==0);
        }
    }
    W.Seed=5321;W.Time=43200;
    Game->Tales.SetNum(8192);
    auto& Life=W.Community;
    Life.Minute=720;
    for(int I=0;I<600;++I)
    {
        auto& Room=Game->Rooms.AddDefaulted_GetRef();
        Room.A=FVector(100.*(600-I),10000.,100.);Room.Door=1;Room.Role=1;
        auto& Citizen=Life.People.AddDefaulted_GetRef();
        Citizen.Origin.Key=20000+I;Citizen.Origin.Begin=420;Citizen.Origin.Duration=540;
        Citizen.Origin.Weekend=2;Life.ByKey.Add(20000+I,I);
    }
    Game->Filter=TEXT("合金板");
    TestTrue(TEXT("recognized"),Game->FindRewards(Player.Position,true));
    if(!TestEqual(TEXT("ten nearest"),Game->RewardPins.Num(),10))return false;
    auto Points=Game->PinLayout();
    TArray<double> Distances;
    for(int Slot=24;Slot<384;++Slot)
    {
        const int Key=Game->PostOwner(Slot);
        if(Game->ConversationTask(Key)==Slot&&Lan::TaskItem(Game->PostStory(Slot,Game->Issue(Slot)))==27)
            Distances.Add(FVector::Dist2D(Player.Position,Game->Rooms[Key-20000].A));
    }
    Distances.Sort();
    if(!TestTrue(TEXT("more than ten candidates"),Distances.Num()>10))return false;
    for(int I=0;I<10;++I)
    {
        const auto& Pin=Game->RewardPins[I];
        TestEqual(TEXT("reward"),Pin.Item,27);
        TestEqual(TEXT("nearest subset"),Pin.Range,Distances[I]);
        TestEqual(TEXT("click"),Game->PinAt(Points[I]),I);
        TestTrue(TEXT("order"),I==0||Game->RewardPins[I-1].Range<=Pin.Range);
    }
    auto First=Game->RewardPins[0];
    Game->FollowReward(0);
    TestTrue(TEXT("guide only"),Game->Navigating&&Game->Goal==FVector2D(First.Feet)&&W.Contracts.IsEmpty());
    W.Claimed.Add(First.Slot,First.Serial);W.Time+=13;
    Game->UpdateIssuer();
    TestFalse(TEXT("stale guide"),Game->Navigating);
    Game->Doors.Init(FVector(8000.,100.,0.),244);
    Game->Doors[1]=FVector(230149.,91207.,750.);
    auto& UpperPost=Game->Rooms[First.Issuer-20000];
    const FVector OldStation=UpperPost.A;
    UpperPost.A=First.Feet=FVector(229564.,91895.,1510.);
    TestEqual(TEXT("Third floor relative to the building entry"),Game->IssuerFloor(First),FString(TEXT("3层")));
    Game->FollowIssuer=First;
    Game->RouteToIssuer(First);
    TestTrue(TEXT("Street route ends at building entrance"),Game->Goal==FVector2D(Game->Doors[1])&&Game->TargetDoor==1);
    TestTrue(TEXT("Same XY below target"),Game->IssuerDirection(First,First.Feet-FVector(0,0,760),0).Contains(TEXT("上楼")));
    TestTrue(TEXT("Above target"),Game->IssuerDirection(First,First.Feet+FVector(0,0,380),0).Contains(TEXT("下楼")));
    TestTrue(TEXT("Same level bearing"),Game->IssuerDirection(First,First.Feet-FVector(0,550,0),0).Contains(TEXT("右侧")));
    UpperPost.Landing=First.Feet;UpperPost.UnitNumber=302;
    TestEqual(TEXT("Apartment number available"),Game->IssuerFloor(First),FString(TEXT("3层 302室")));
    UpperPost.UnitNumber=0;UpperPost.A=OldStation;
    Game->Doors[1]=FVector(8000.,100.,0.);
    Game->Navigating=false;Game->IssuerRoute=-1;
    Game->FindRewards(Player.Position,true);
    if(!TestFalse(TEXT("other offers"),Game->RewardPins.IsEmpty()))return false;
    const auto Next=Game->RewardPins[0];
    Game->Listener=Next.Issuer;Game->PendingTask=Game->ConversationTask(Next.Issuer);
    Game->OfferTask();
    TestEqual(TEXT("offer matches search"),Game->OfferBook,Next.Story);
    Game->AcceptTask();
    if(!TestTrue(TEXT("accepted"),W.Contracts.Contains(-1)))return false;
    TestEqual(TEXT("accepted story"),W.Contracts.FindChecked(-1).Story,Next.Story);
    Player.Vault.Reset();Game->Finish(-1);
    TestEqual(TEXT("credited advertised item"),Lan::Have(Player.Vault,27),1);
    for(int I=0;I<2;++I)
    {
        Player.Vault.Reset();Supply(Lan::Recipes[I].Output);
        Player.Bag=MoveTemp(Player.Vault);
        TestTrue(TEXT("workbench uses same parts"),Lan::Assemble(Player,I,++W.Serial));
    }
    return true;
}
