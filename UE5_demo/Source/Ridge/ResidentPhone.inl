// Resident slots survive actor streaming and changes of address. Adventurer
// passes have their own inventory, trust and extraction rules.
namespace IslandPhone
{
static FString Number(int Person){return FString::FromInt(NumberValue(Person));}
static bool Handset(int Kind)
{
    if(Kind<0||Kind>=Lan::Products)return false;
    const FStringView Name(Lan::Catalog[Kind].Name);
    return Name==TEXT("按键手机")||Name==TEXT("智能手机")||Name==TEXT("折叠手机")||Name==TEXT("翻盖手机");
}
}
bool FLanwan::HasPhone()const
{
    const auto* Account=World.People.Find(Id);
    return Account&&Account->Bag.ContainsByPredicate([](const FLanItem& Item)
        {return Item.Count>0&&Item.Durability>0&&IslandPhone::Handset(Item.Kind);});
}
void FLanwan::GiveCard(int Source)
{
    const int I=World.Community.Index(Source);
    if(!World.Community.Alive(I))return;
    int& Count=World.AddressBooks.FindOrAdd(Id).Completed.FindOrAdd(I);
    if(Count>=IslandPhone::Threshold)return;
    ++Count;
    if(Count==IslandPhone::Threshold)
    {
        Motion.Hands.Play(IslandActions::EHands::Card,2.35,I);
        Say(Notice+TEXT("   /   ")+Resident(Source)+TEXT(" 给了你一张名片   T 查看"));
        MessageTime=10;
    }
}
int FLanwan::PhoneRoom(int Person)const
{
    const auto& Life=World.Community;
    if(!Life.People.IsValidIndex(Person))return INDEX_NONE;
    const int Room=Life.Key(Person)-20000;
    return Rooms.IsValidIndex(Room)&&Rooms[Room].Role==0&&Rooms[Room].Door==Life.People[Person].Home?Room:INDEX_NONE;
}
FString FLanwan::PhoneAddress(int I)const
{
    const auto& Life=World.Community;
    const auto* Site=Life.People.IsValidIndex(I)?Life.Site(Life.People[I].Home):nullptr;
    if(!Site)return TEXT("暂无住址");
    FString Address=Site->Door>0&&Addresses.IsValidIndex(Site->Door)?Addresses[Site->Door]:
        Site->DistrictName+TEXT(" ")+Site->Name;
    const int Room=PhoneRoom(I);
    if(Room>=0&&Rooms[Room].UnitNumber)Address+=TEXT("  ")+Rooms[Room].UnitLabel();
    return Address;
}
void FLanwan::OpenContacts(ARidgePawn& P,APlayerController& PC,int Booth)
{
    Menu(P,PC,8);
    PublicPhone=Booth;DialTime=-1;HangUpTime=0;CardIndex=0;CallStatus.Reset();Cards.Reset();
    if(Booth<0&&!HasPhone())CallStatus=TEXT("J  补给站购买手机，或使用公用电话。");
    if(const auto* Book=World.AddressBooks.Find(Id))
        for(const auto& Pair:Book->Completed)
            if(Pair.Value>=IslandPhone::Threshold&&World.Community.People.IsValidIndex(Pair.Key))Cards.Add(Pair.Key);
    Cards.Sort();
    P.GetCharacterMovement()->StopMovementImmediately();
}
bool FLanwan::Dial(ARidgePawn& P,bool VisitHome)
{
    if(!Cards.IsValidIndex(CardIndex)||DialTime>=0)return false;
    auto& Life=World.Community;
    const int I=Cards[CardIndex];
    const auto* Book=World.AddressBooks.Find(Id);
    if(!Book||Book->Completed.FindRef(I)<IslandPhone::Threshold)return false;
    auto Fail=[&](const TCHAR* Why){CallStatus=Why;return false;};
    if(!Life.Alive(I)||Life.Key(I)<0||World.Injuries.FindRef(Life.Key(I))>=100||World.Converted.Contains(Life.Key(I)))
        return Fail(TEXT("对方无法接听"));
    auto& R=World.People.FindChecked(Id);
    if(PublicPhone>=0)
    {
        if(!Booths.IsValidIndex(PublicPhone)||FVector::Dist(P.GetActorLocation(),Booths[PublicPhone].Feet)>360.)
            return Fail(TEXT("请靠近公用电话"));
        if(R.Cash<1)return Fail(TEXT("现金不足   需要 1 岛元"));
    }
    else if(!HasPhone())return Fail(TEXT("请先获得手机，或使用公用电话"));
    if(Life.CallFor(Id))return Fail(TEXT("已有约定，请稍后再打"));
    if(Life.CallWith(I,World.Time))return Fail(TEXT("对方暂时无法接听"));
    const auto& Person=Life.People[I];
    const auto* Home=Life.Site(Person.Home);
    if(!Home||Person.Hurt>=55||Fear.FindRef(Life.Key(I))>World.Time)return Fail(TEXT("对方暂时无法接听"));
    const int OriginId=Person.AtWork(Life.Minute)?Person.Work:Person.Home;
    const auto* OriginSite=Life.Site(OriginId);
    if(!OriginSite)return Fail(TEXT("对方暂时无法接听"));
    FVector Destination=P.GetActorLocation()-FVector(0,0,P.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const int Room=PhoneRoom(I);
    // Interior doors stream in only when the player reaches that floor.
    const bool Flat=VisitHome&&Room>=0;
    if(VisitHome)Destination=Flat?Rooms[Room].A:Home->Bays.IsEmpty()?Home->Point:Home->Bays[0];
    else
    {
        FCollisionQueryParams Probe(NAME_None,false,&P);
        for(int J=0;J<8;++J)
        {
            const FVector Candidate=Destination+FRotator(0,P.GetControlRotation().Yaw+J*45.,0).Vector()*158.;
            FHitResult Hit;
            if(P.GetWorld()->LineTraceSingleByChannel(Hit,Candidate+FVector(0,0,80),Candidate-FVector(0,0,95),ECC_Visibility,Probe)&&
                Hit.ImpactNormal.Z>.73&&!P.GetWorld()->OverlapBlockingTestByChannel(Hit.ImpactPoint+FVector(0,0,91),FQuat::Identity,
                    ECC_Pawn,FCollisionShape::MakeCapsule(32,85),Probe))
            {Destination=Hit.ImpactPoint;break;}
        }
    }
    const int Minutes=VisitHome&&OriginId==Person.Home?0:FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(OriginSite->Point,Destination)/4200.),1,45);
    auto& Trip=Life.PhoneVisits.FindOrAdd(Id);
    Trip.Person=I;Trip.From=OriginId;Trip.Depart=Life.Minute;Trip.Arrive=Life.Minute+Minutes;
    Trip.Until=Trip.Arrive+(VisitHome?240:90);Trip.Feet=Destination;Trip.AtHouse=VisitHome;Trip.Inside=Flat;
    LastPlanMinute=-1;
    if(PublicPhone>=0)--R.Cash;
    DialTime=0;
    CallStatus=VisitHome?(Flat?TEXT("好，来我家做客吧。到门口按 F 敲门。"):TEXT("好，我在家门口等你。")):
        FString::Printf(TEXT("我这就过来，约 %d 分钟后到。"),Minutes);
    if(VisitHome)Navigate(FVector2D(Home->Point),Home->Door>0&&Doors.IsValidIndex(Home->Door)?Home->Door:0);
    Store(P);
    return true;
}
void FLanwan::PhoneInput(ARidgePawn& P,APlayerController& PC,float Dt,bool Click)
{
    auto Key=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    auto Hit=[&](int X,int Y,int W,int H){return Click&&Lan::In(Mouse,X,Y,W,H);};
    const bool Close=Key(EKeys::Escape)||Key(EKeys::T)||Key(EKeys::N)||
        (DialTime>=0?Hit(574,90,60,54):Hit(752,132,70,62));
    if(!P.Health||(Close&&(DialTime<0||PublicPhone<0))){Menu(P,PC,0);return;}
    if(Close||HangUpTime>0)
    {
        // Leave time to return the receiver even when the caller closes
        // in the middle of a number. Never charge again on this branch.
        HangUpTime+=Dt;
        if(HangUpTime>=.48f){Menu(P,PC,0);}
        return;
    }
    if(DialTime>=0)
    {
        DialTime+=Dt;
        if(DialTime>IslandPhone::End){Say(CallStatus);Menu(P,PC,0);}
        return;
    }
    if(Key(EKeys::J)&&PublicPhone<0&&!HasPhone())
    {
        Menu(P,PC,5);
        for(int Kind=0;Kind<Lan::Products;++Kind)
            if(IslandPhone::Handset(Kind)){Cursor=Kind;break;}
        return;
    }
    if(Hit(142,820,680,64))
    {
        double Best=DBL_MAX;
        for(const auto& B:Booths)
        {
            const double Dist=FVector::DistSquared2D(P.GetActorLocation(),B.Feet);
            if(Dist<Best){Best=Dist;Navigate(FVector2D(B.Feet),0);}
        }
        if(Best<DBL_MAX){Menu(P,PC,0);Say(TEXT("已导航至最近的公用电话"));}
        return;
    }
    if(World.Community.CallFor(Id)&&Hit(542,196,280,48))
    {
        World.Community.PhoneVisits.Remove(Id);LastPlanMinute=-1;CallStatus=TEXT("已结束约定");Store(P);return;
    }
    if(Cards.IsEmpty())return;
    const int Step=Key(EKeys::Left)||Hit(142,250,72,64)?-1:Key(EKeys::Right)||Hit(750,250,72,64)?1:0;
    if(Step){CardIndex=(CardIndex+Cards.Num()+Step)%Cards.Num();CallStatus.Reset();}
    if(Key(EKeys::F)||Hit(142,624,326,72))Dial(P,false);
    else if(Key(EKeys::Y)||Hit(496,624,326,72))Dial(P,true);
    else if(Hit(142,720,680,64))
    {
        const auto& Life=World.Community;
        if(const auto* Home=Life.Site(Life.People[Cards[CardIndex]].Home))
        {
            Navigate(FVector2D(Home->Point),Home->Door>0&&Doors.IsValidIndex(Home->Door)?Home->Door:0);
            Menu(P,PC,0);Say(TEXT("已导航至住址"));
        }
    }
}
