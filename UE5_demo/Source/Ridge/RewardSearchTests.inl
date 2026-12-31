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
    for(int Code=-1;Code>=-RidgeArmory().Num();--Code)
    {
        Player.Vault.Reset();
        TestFalse(TEXT("cash blocked"),Lan::Trade(W,Player.Vault,Player.Cash,Code,false));
        TestFalse(TEXT("parts required"),Lan::Trade(W,Player.Vault,Player.Cash,Code,true));
        Supply(Code);
        TestTrue(TEXT("barter"),Lan::Trade(W,Player.Vault,Player.Cash,Code,true));
        TestTrue(TEXT("exact model and cost"),Player.Vault.Num()==1&&W.Models.FindRef(Player.Vault[0].Id)==RidgeArmory()[-1-Code].Key.ToString());
    }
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
