IMPLEMENT_SIMPLE_AUTOMATION_TEST(FIslandDeliveryTest,"Ridge.Survival.Delivery",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FIslandDeliveryTest::RunTest(const FString&)
{
    auto Game=MakeUnique<FLanwan>();
    auto& W=Game->World;
    auto& R=W.People.FindOrAdd(Game->Id);
    Game->Doors.Init(FVector(8000,100,0),141);
    Game->Doors[1]=R.Position;
    W.Time=120;W.Next=180;W.Orders=3;
    R.Cash=Lan::Price(1)*5;
    for(int Purchase=0;Purchase<5;++Purchase)Game->Action(R,2);
    TestTrue(TEXT("Five hot meals from the counter occupy one cell"),
        R.Bag.Num()==1&&R.Bag[0].Kind==1&&R.Bag[0].Count==5&&R.Cash==0&&W.Stock==3);
    Game->Action(R,0);
    TestTrue(TEXT("no partial pickup with three cells free"),!R.Due&&R.Bag.Num()==1&&W.Orders==3);
    R.Bag.Reset();
    Game->Action(R,0);
    if(!TestTrue(TEXT("two boxes fit starter bag"),R.Due&&R.Bag.Num()==2&&R.Destination==39&&W.Orders==2))return false;
    Game->Action(R,0);
    TestTrue(TEXT("no duplicate"),W.Orders==2&&R.Bag.Num()==2);
    Game->Motion.Hands.Carried=R.Bag[1].Id;
    TestFalse(TEXT("confirm first"),Game->ReturnDelivery(R,0));
    TestFalse(TEXT("other box needs confirmation"),Game->ReturnDelivery(R,1));
    TestTrue(TEXT("no loss before confirmation"),R.Due&&R.Bag.Num()==2);
    TestTrue(TEXT("return both"),Game->ReturnDelivery(R,1));
    TestTrue(TEXT("free all slots without reward"),R.Bag.IsEmpty()&&!R.Due&&!R.Destination&&W.Orders==3&&
        !R.Cash&&!R.Trust&&!R.Done&&!Game->Motion.Hands.Carried);
    TestFalse(TEXT("no double refund"),Game->ReturnDelivery(R,1));
    R.Put({++W.Serial,1});R.Put({++W.Serial,0});
    TestFalse(TEXT("orphan confirmation"),Game->ReturnDelivery(R,1));
    TestTrue(TEXT("old save cleanup"),Game->ReturnDelivery(R,1)&&R.Find(1)>=0&&R.Find(0)<0&&W.Orders==3);
    R.Bag.Reset();Game->Action(R,0);
    R.Position=Game->Doors[39];
    const auto Missing=R.Bag.Pop();
    Game->Action(R,1);
    TestTrue(TEXT("one box cannot pay"),!R.Done&&R.Due&&!R.Cash);
    R.Bag.Add(Missing);Game->Action(R,1);Game->Action(R,1);
    TestTrue(TEXT("pay only once"),R.Cash==120&&R.Done==1&&R.Trust==1&&!R.Due&&R.Find(0)<0);
    R.Bag.Reset();Game->Action(R,0);
    R.Due=W.Time+1;W.Advance(2);
    TestTrue(TEXT("expired"),R.Bag.IsEmpty()&&!R.Due&&!R.Trust);
    Game->Action(R,0);R.Down=W.Time+1;W.Advance(2);
    TestTrue(TEXT("no boxes in remains"),R.Return&&!R.Due&&R.Remains.IsEmpty());
    return true;
}
