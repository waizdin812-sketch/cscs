// Map queries use the same posting and conversation rules as the F prompt.
// A pin is a snapshot, never a reservation or an accepted contract.
bool FLanwan::IssuerPoint(int Key,FVector& Point)const
{
    const auto& Life=World.Community;
    const int Person=Life.Index(Key);
    if(!Life.Alive(Person)||Fear.FindRef(Key)>World.Time||ServiceKind(Key)>=0||
        InBed(Key)||Watching(Key))return false;
    const auto* Meeting=Life.Booking(Person);
    if(Meeting&&Meeting->Requester==Person&&Meeting->Open(Life.Minute)&&Life.CanAsk(Person))return false;
    if(Key<24&&(!Street.IsValidIndex(Key)||Quay::Posts[Key].Job!=Quay::EJob::Local))return false;
    if(const auto* GuestBody=Guests.Find(Key);GuestBody&&GuestBody->Figure)
        Point=GuestBody->Feet;
    else if(Life.Away(Key,World.Time))return false;
    else if(Key<24&&World.Town.IsValidIndex(Key))Point=World.Town[Key].Feet;
    else if(Rooms.IsValidIndex(Key-20000)&&RoomOpen(Key-20000))
    {
        const auto& Room=Rooms[Key-20000];
        // Distant interiors stream out. Use the scheduled station, never
        // the last feet of a hidden actor left over from an earlier visit.
        Point=Room.A;
        for(const auto& Local:Locals)if(Local.Key==Key){Point=Local.Feet;break;}
    }
    else return false;
    return !Point.IsZero()&&!Point.ContainsNaN();
}

bool FLanwan::CurrentIssuer(FRewardPin& Pin)const
{
    return Pin.Slot>=0&&Pin.Slot<384&&!Rooms.IsEmpty()&&Issue(Pin.Slot)==Pin.Serial&&
        PostOwner(Pin.Slot)==Pin.Issuer&&ConversationTask(Pin.Issuer)==Pin.Slot&&
        PostStory(Pin.Slot,Pin.Serial)==Pin.Story&&IssuerPoint(Pin.Issuer,Pin.Feet);
}

bool FLanwan::FindRewards(FVector Here,bool Frame)
{
    const FString Query=MapLookup::Fold(Filter).Replace(TEXT(" "),TEXT(""));
    if(Query.IsEmpty())return false;
    TSet<int> Matches;
    bool Exact=false;
    for(int K=1;K<Lan::Pass;++K)
    {
        if(K==16||(Lan::Type(K)!=14&&Lan::Type(K)!=16))continue;
        const FString Name=MapLookup::Fold(Lan::Label(K)).Replace(TEXT(" "),TEXT(""));
        if(Name==Query)
        {
            if(!Exact)Matches.Reset();
            Exact=true;Matches.Add(K);
        }
        else if(!Exact&&Name.Contains(Query))Matches.Add(K);
    }
    if(Matches.IsEmpty()||(!Exact&&!ItemSearch&&!Results.IsEmpty()))return false;
    RewardPins.Reset();Results.Reset();ItemSearch=true;
    NextPinCheck=World.Time+24.;
    if(Frame){Cursor=FirstAddress=0;LastAddressClick=-1;}
    if(Rooms.IsEmpty()||Tales.Num()<8192)return true;
    for(int Slot=0;Slot<384;++Slot)
    {
        const int Serial=Issue(Slot);
        if(!Available(Slot,Serial,true))continue;
        const int Story=PostStory(Slot,Serial),Item=Lan::TaskItem(Story);
        if(!Matches.Contains(Item))continue;
        const int Issuer=PostOwner(Slot);
        FRewardPin Candidate{Slot,Serial,Issuer,Story,Item};
        if(!CurrentIssuer(Candidate))continue;
        Candidate.Range=FVector::Dist2D(Here,Candidate.Feet);
        RewardPins.Add(Candidate);
    }
    RewardPins.Sort([](const FRewardPin& Left,const FRewardPin& Right)
    {return Left.Range==Right.Range?Left.Issuer<Right.Issuer:Left.Range<Right.Range;});
    if(RewardPins.Num()>10)RewardPins.SetNum(10);
    Cursor=FMath::Clamp(Cursor,0,FMath::Max(0,RewardPins.Num()-1));
    FVector2D Low(Here),High(Here);
    for(const auto& Pin:RewardPins)
    {
        Results.Add(FMapRow{0,0,Title121(Pin.Issuer,Pin.Story),false});
        Low.X=FMath::Min(Low.X,Pin.Feet.X);Low.Y=FMath::Min(Low.Y,Pin.Feet.Y);
        High.X=FMath::Max(High.X,Pin.Feet.X);High.Y=FMath::Max(High.Y,Pin.Feet.Y);
    }
    if(Frame&&!RewardPins.IsEmpty())
    {
        Center=(Low+High)*.5;
        MapRadius=FMath::Clamp(FMath::Max((High.X-Low.X)*.51,(High.Y-Low.Y)*.61),6500.,AtlasRadius);
    }
    return true;
}

void FLanwan::FollowReward(int RowIndex)
{
    if(!RewardPins.IsValidIndex(RowIndex))return;
    auto Pin=RewardPins[RowIndex];
    if(!CurrentIssuer(Pin))
    {
        FindRewards(World.People.FindChecked(Id).Position,false);
        Say(TEXT("任务已变化，请重新选择"));return;
    }
    Cursor=RowIndex;
    Navigate(FVector2D(Pin.Feet),0);
    FollowIssuer=Pin;IssuerRoute=Generation;NextIssuerCheck=World.Time+12.;
    Say(TEXT("前往 ")+IssuerLabel(Pin.Issuer)+TEXT("   面向居民按 F 接任务"));
}
FString FLanwan::IssuerLabel(int Key)const
{
    FString Name=Resident(Key);
    if(!Guests.Contains(Key)&&Rooms.IsValidIndex(Key-20000)&&Rooms[Key-20000].UnitNumber)
        Name+=TEXT(" ")+Rooms[Key-20000].UnitLabel();
    return Name;
}
void FLanwan::UpdateIssuer()
{
    if(IssuerRoute<0)return;
    if(!Navigating){IssuerRoute=-1;return;}
    // Guide can regenerate the path at an interior exit without a new goal.
    IssuerRoute=Generation;
    if(World.Time<NextIssuerCheck)return;
    NextIssuerCheck=World.Time+12.;
    if(!CurrentIssuer(FollowIssuer))
    {
        IssuerRoute=-1;Navigating=false;++Generation;Path.Reset();
        Say(TEXT("任务已变化，请重新搜索"));return;
    }
    const FVector2D Destination(FollowIssuer.Feet);
    if((Destination-Goal).Size()>220.)
    {Navigate(Destination,0);IssuerRoute=Generation;}
}

// Use one placement pass for painting and hit testing. Fan out co-located
// residents, keeping the leader line anchored at the real position.
TArray<FVector2D> FLanwan::PinLayout()const
{
    TArray<FVector2D> Points;
    for(const auto& Pin:RewardPins)
    {
        const FVector2D AnchorPoint=Lan::Middle+(FVector2D(Pin.Feet)-Center)*(Lan::MapHalfHeight/MapRadius);
        FVector2D At=AnchorPoint;
        if(Lan::In(At,0,0,1280,1080))
        {
            for(int Trial=0;Trial<80;++Trial)
            {
                At=AnchorPoint+FVector2D(Trial?40.*(1+(Trial-1)/12):0.,0.).GetRotated(Trial*30.);
                At.X=FMath::Clamp(At.X,20.,1260.);At.Y=FMath::Clamp(At.Y,86.,994.);
                if(!Points.ContainsByPredicate([&](FVector2D Other){return (Other-At).Size()<38.;}))break;
            }
        }
        Points.Add(At);
    }
    return Points;
}
int FLanwan::PinAt(FVector2D Pos)const
{
    if(ChartTab||!ItemSearch)return -1;
    return PinLayout().IndexOfByPredicate([&](FVector2D At)
    {return Lan::In(At,0,0,1280,1080)&&(Pos-At).Size()<=18.;});
}
