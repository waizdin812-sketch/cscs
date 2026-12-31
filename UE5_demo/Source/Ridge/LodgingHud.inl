if(Playing&&!Panel&&P.Island.IsValid()&&P.Health>0&&!InCar()&&!Motion.Busy())
{
    const auto& Inns=P.Island->Shores.Directory;
    const auto* Claim=World.Reservations.Find(Id);
    const auto* MySuite=Claim&&Claim->Holds(Claim->Chamber,World.Time)?Inns.Find(Claim->Chamber):nullptr;
    if(Reception.Desk)
    {
        const auto* Front=Inns.Find(Reception.Desk);
        const auto* Suite=Inns.Find(Reception.Choice);
        const auto* Holder=World.People.Find(Id);
        const auto* BedsHere=Inns.GuestRooms.Find(Reception.Desk);
        if(Front&&Suite&&Holder&&BedsHere)
        {
            const Color Trim(.916f,.724f,.406f);
            Box(1364,191,519,388,Color(.009f,.026f,.032f,.933f));
            Box(1364,191,6,388,Trim);
            Text(Front->Title,1394,215,27,White,365);
            Text(Reception.Open?TEXT("登记处"):TEXT("暂停入住"),1762,221,18,Reception.Open?Trim:Red,91);
            Box(1394,262,449,1,Rule);
            Text(Suite->Title,1395,283,25,Trim,306);
            Text(FString::Printf(TEXT("%d / %d"),Reception.Selection+1,BedsHere->Num()),1746,286,20,Grey,105);
            Text(FString::Printf(TEXT("房费  %d     现金  %d     %s"),Reception.Rate,Holder->Cash,
                Reception.Available?TEXT("可登记"):MySuite==Suite?TEXT("已入住"):TEXT("已订出")),1395,327,21,White,457);
            if(MySuite)
            {
                const auto* SignedAt=Inns.Find(FCString::Atoi(*MySuite->Tags));
                if(SignedAt)Text(SignedAt->Title+TEXT("   ")+MySuite->Title,1395,364,20,Lime,459);
                Text(FString::Printf(TEXT("剩余 %d 分钟    中午退房"),FMath::CeilToInt32((Claim->Departure-World.Time)/60.)),1395,393,19,White,446);
            }
            else Text(TEXT("凌晨五点前登记，当天中午退房"),1395,371,19,Grey,446);
            Box(1395,438,449,1,Rule);
            Text(TEXT("左右键选房    Y 登记    U 退房"),1395,459,21,Reception.Open?Lime:Grey,456);
            const auto* Boxed=Claim?Claim->Baggage.Find(Reception.Desk):nullptr;
            const auto* Pack=Holder->Bag.IsValidIndex(Reception.Luggage)?&Holder->Bag[Reception.Luggage]:nullptr;
            if(Boxed)Text(FString(TEXT("I 取回   "))+Lan::Label(Boxed->Kind)+FString::Printf(TEXT("  × %d"),Boxed->Count),1395,501,22,Sky,456);
            else if(Pack)Text(FString(TEXT("I 寄存   "))+Lan::Label(Pack->Kind)+FString::Printf(TEXT("  × %d"),Pack->Count),1395,501,22,Sky,456);
            else Text(TEXT("入住后可在前台寄存行李"),1395,501,20,Grey,453);
            Text(TEXT("行李仅可在原前台领取"),1395,539,17,Grey,439);
        }
    }
    else if(MySuite&&!Training.Shop&&!Training.AtLine)
    {
        const FVector FromBed=MySuite->Door-P.GetActorLocation()*.01;
        if(FromBed.SizeSquared2D()<58.*58.&&FMath::Abs(FromBed.Z)<54.)
        {
            const double Rise=FromBed.Z+P.GetSimpleCollisionHalfHeight()*.01;
            const TCHAR* Hint=Rise>1.46?TEXT("向上"):Rise< -1.46?TEXT("向下"):TEXT("同层");
            Box(1469,203,408,92,Color(.009f,.027f,.038f,.88f));
            Text(MySuite->Title,1493,215,23,Lime,344);
            Text(FString::Printf(TEXT("%s    距床位 %d 米    床边 F 休息"),Hint,FMath::RoundToInt32(FromBed.Size2D())),1493,255,19,White,362);
        }
    }
}
