// Guest bookings belong to the adventurer. Reception, the foot of a
// particular bed and the map all resolve through the same door number.
namespace Isles
{
    static int32 NightRate(const FSite& Office,const FSite& Chamber)
    {
        int32 Fare=Office.Code==2240?0:Office.Code==1840?12:Office.Code==2540?34:23;
        static const TCHAR* Categories[]={TEXT("一星级"),TEXT("二星级"),TEXT("三星级"),TEXT("四星级"),TEXT("五星级")};
        static constexpr int32 Tariffs[]={27,48,86,154,296};
        for(int32 Row=0;Row<5;++Row)if(Office.Tags.Contains(Categories[Row]))Fare=Tariffs[Row];
        if(Chamber.Title.Contains(TEXT("套房")))Fare+=Fare/2;
        if(Chamber.Title.Contains(TEXT("家庭")))Fare+=Fare/4;
        if(Chamber.Title.Contains(TEXT("多人间")))Fare=Fare*2/3;
        if(Chamber.Title.Contains(TEXT("睡眠舱")))Fare=Fare*3/4;
        return Fare;
    }
    static bool Vacant(const FLanWorld& Ledger,int32 RoomKey)
    {
        for(const auto& Entry:Ledger.Reservations)
            if(Entry.Value.Holds(RoomKey,Ledger.Time))return false;
        return true;
    }
    static bool CanCheck(const FLanRunner& Owner,const FLanItem& Piece)
    {
        return Piece.Cell>=0&&Piece.Id>0&&Piece.Id!=Owner.Equipped&&Piece.Id!=Owner.Armor&&
            Piece.Id!=Owner.Helmet&&Piece.Id!=Owner.PackId&&Piece.Kind>0&&Piece.Kind<Lan::Products&&
            Piece.Kind!=18&&Piece.Kind!=Lan::Pass&&Lan::Weapon(Piece.Kind)<0&&!IslandGear::Gear(Piece.Kind);
    }
}
bool FLanwan::RegisterGuest(int32 Hotel,int32 RoomKey,const Isles::FDirectory& Booklet)
{
    const auto* Office=Booklet.Find(Hotel);
    const auto* Chamber=Booklet.Find(RoomKey);
    const auto* Pool=Booklet.GuestRooms.Find(Hotel);
    auto* Holder=World.People.Find(Id);
    if(!Holder||!Office||!Chamber||!Pool||!Pool->Contains(RoomKey)||!Office->Open(World.Time)||
        World.Chronicle.Closed.FindRef(Hotel)>World.Time||!Isles::Vacant(World,RoomKey))return false;
    const int32 RoomCost=Isles::NightRate(*Office,*Chamber);
    if(Holder->Cash<RoomCost)return false;
    auto& Card=World.Reservations.FindOrAdd(Id);
    if(Card.Chamber&&Card.Departure>World.Time)return false;
    Holder->Cash-=RoomCost;
    Card.Chamber=RoomKey;
    // A late-night arrival still gets until noon. Before 05:00 belongs
    // to the previous hotel day. All calculations use the island clock.
    const double Night=FMath::FloorToDouble((World.Time+19.*3600.)/86400.);
    Card.Departure=Night*86400.+43200.;
    return true;
}
bool FLanwan::CheckOut(int32 Hotel)
{
    auto* Card=World.Reservations.Find(Id);
    if(!Card||!Card->Chamber||(Card->Chamber-1000000)/10000!=Hotel)return false;
    Card->Chamber=0;Card->Departure=0.;
    return true;
}
bool FLanwan::CheckBag(int32 Hotel,int32 BagIndex)
{
    auto* Card=World.Reservations.Find(Id);
    auto* Owner=World.People.Find(Id);
    if(!Card||!Owner)return false;
    if(const auto* Receipt=Card->Baggage.Find(Hotel))
    {
        if(!Owner->Put(*Receipt))return false;
        Card->Baggage.Remove(Hotel);
        return true;
    }
    if(Card->Departure<=World.Time||(Card->Chamber-1000000)/10000!=Hotel||!Owner->Bag.IsValidIndex(BagIndex))return false;
    const auto& Parcel=Owner->Bag[BagIndex];
    if(!Isles::CanCheck(*Owner,Parcel))return false;
    Card->Baggage.Add(Hotel,Parcel);
    Owner->Bag.RemoveAt(BagIndex);
    return true;
}

void FLanwan::LodgeTick(ARidgePawn& Visitor,APlayerController& PC)
{
    auto& Form=Reception;
    const auto& Booklet=Visitor.Island->Shores.Directory;
    const FVector VisitorFeet=(Visitor.GetActorLocation()-FVector(0,0,Visitor.GetSimpleCollisionHalfHeight()))*.01;
    if(const auto* Clockwork=Booklet.Find(3169))
    {
        const bool Visible=FVector::DistSquared(VisitorFeet,Clockwork->Door)<115.*115.;
        if(Visible&&!Form.Pendulum.IsValid())Form.Pendulum=Visitor.Island->MovingPart(670);
        if(auto* Tail=Form.Pendulum.Get())
        {
            if(Tail->IsVisible()!=Visible)Tail->SetVisibility(Visible);
            if(Visible)
            {
                const double Beat=FMath::Fmod(World.Time,3600.);
                const double Turn=Beat<98.?21.*FMath::Sin(Beat*.42)*FMath::Sin(Beat*PI/98.):0.;
                Tail->SetWorldLocationAndRotation(Clockwork->Door*100.,FRotator(5.*FMath::Sin(World.Time*.069)+Turn,Clockwork->Facing,.34*Turn));
            }
        }
    }
    const int32 Former=Form.Desk;
    Form.Desk=0;
    if(Panel||InCar()||Inspect||Visitor.Health<=0||Motion.Busy()||Training.Active()||Training.Shop||
        Training.AtLine||Visitor.Island->OnScenicRide()||Visitor.Island->OnBus()||Visitor.Island->OnTrain())return;
    for(int32 Key:Booklet.Lodges)
    {
        const auto* Doorway=Booklet.Find(Key);
        if(!Doorway||FVector::DistSquared(Doorway->Door,VisitorFeet)>14.*14.)continue;
        // The public marker is inside the front door. The check-in point
        // is on the lobby side of the actual counter, independent of yaw.
        const auto* Agent=Booklet.Find(700000+Key);
        const FVector Station=Agent?Agent->Door:Doorway->At(2.61,Key==3240||Key==4440||Key==1940||Key==3640?-6.317:-4.413);
        if(FMath::Abs(VisitorFeet.Z-Station.Z)>.71||FVector::DistSquared2D(VisitorFeet,Station)>2.12*2.12)continue;
        if(Visitor.GetWorld()->LineTraceTestByChannel(Visitor.Eye->GetComponentLocation(),Station*100.+FVector(0,0,136.),
            ECC_Visibility,FCollisionQueryParams(NAME_None,false,&Visitor)))continue;
        Form.Desk=Key;
        break;
    }
    const auto* Office=Booklet.Find(Form.Desk);
    const auto* Options=Booklet.GuestRooms.Find(Form.Desk);
    if(!Office||!Options||Options->IsEmpty()){Form.Desk=0;return;}
    auto& Customer=World.People.FindChecked(Id);
    const auto* Card=World.Reservations.Find(Id);
    auto Pressed=[&](FKey Button){return PC.WasInputKeyJustPressed(Button);};
    const bool Paid=Card&&Card->Chamber&&Card->Departure>World.Time;
    const int32 OnFile=Paid?Options->IndexOfByKey(Card->Chamber):INDEX_NONE;
    if(Former!=Form.Desk||!Options->IsValidIndex(Form.Selection))
        Form.Selection=OnFile>=0?OnFile:0;
    const int32 Count=Options->Num();
    if(Pressed(EKeys::Left)||Pressed(EKeys::Right))
        Form.Selection=(Form.Selection+Count+(Pressed(EKeys::Left)?-1:1))%Count;
    Form.Choice=(*Options)[Form.Selection];
    const auto* Chamber=Booklet.Find(Form.Choice);
    if(!Chamber){Form.Desk=0;return;}
    Form.Open=Office->Open(World.Time)&&World.Chronicle.Closed.FindRef(Form.Desk)<=World.Time;
    Form.Available=Isles::Vacant(World,Form.Choice);
    Form.Rate=Isles::NightRate(*Office,*Chamber);
    Form.Luggage=Customer.Bag.IndexOfByPredicate([&](const FLanItem& Piece){return Isles::CanCheck(Customer,Piece);});
    bool Changed=false;
    if(Pressed(EKeys::I))
    {
        const bool Collect=Card&&Card->Baggage.Contains(Form.Desk);
        Changed=CheckBag(Form.Desk,Form.Luggage);
        Say(Collect?(Changed?TEXT("已取回寄存行李"):TEXT("请给背包留出空间和负重")):
            (Changed?TEXT("行李已交给前台   凭登记记录领取"):TEXT("入住后可寄存一件未装备的普通物品")));
    }
    else if(Pressed(EKeys::U)&&OnFile>=0)
    {
        Changed=CheckOut(Form.Desk);
        if(Changed)Say(Card->Baggage.Contains(Form.Desk)?TEXT("已退房   请按 I 取回行李"):TEXT("已退房   祝旅途愉快"));
    }
    else if(Pressed(EKeys::Y)&&Form.Open)
    {
        if(Paid)Say(TEXT("已有有效登记   请先在原住处退房"));
        else if(!Form.Available)Say(TEXT("这间房有人住   请换一间"));
        else if(Customer.Cash<Form.Rate)Say(TEXT("随身现金不足"));
        else if(RegisterGuest(Form.Desk,Form.Choice,Booklet))
        {
            Changed=true;
            Say(Office->Title+TEXT("   ")+Chamber->Title+TEXT("   床边按 F 休息"));
        }
    }
    if(Changed)
    {
        Motion.Hands.Play(IslandActions::EHands::Sign,1.18);
        Store(Visitor);
    }
}

