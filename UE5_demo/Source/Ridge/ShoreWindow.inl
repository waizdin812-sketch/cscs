if(Playing&&!Panel&&!InCar()&&!Inspect&&P.Island.IsValid()&&P.Health>0&&
   !Reception.Desk&&!Training.Shop&&!Training.AtLine&&!YardContact)
{
    const auto& ShoreBook=P.Island->Shores.Directory;
    const auto* ShoreTicket=World.Chronicle.Books.Find(Id);
    const auto* ShoreWindow=ShoreBook.Find(AtWindow.Current);
    const auto* ShoreCustomer=World.People.Find(Id);
    const auto* ShorePort=ShoreBook.Services.Find(AtWindow.Current);
    const auto* ShoreOffice=ShorePort?ShoreBook.Find(Isles::PublicOffice(ShorePort->Office)):nullptr;
    const Color SeaGlass(.37f,.906f,.84f);
    const Color ShorePaper(.944f,.76f,.48f);
    if(ShoreWindow&&ShoreCustomer&&ShoreOffice&&AtWindow.Menu.IsValidIndex(AtWindow.Selection))
    {
        const auto& OfferHere=AtWindow.Menu[AtWindow.Selection];
        const bool LiveWindow=AtWindow.Open&&AtWindow.Attended;
        Box(1341,185,538,332,Color(.008f,.022f,.027f,.951f));
        Box(1341,185,5,332,LiveWindow?SeaGlass:ShorePaper);
        Text(ShoreOffice->Title,1373,204,21,Grey,300);
        Text(AtWindow.Status,1695,204,18,LiveWindow?SeaGlass:ShorePaper,170);
        Text(ShoreWindow->Title,1373,238,27,White,478);
        Text(AtWindow.Hint,1373,282,16,SeaGlass,479);
        Box(1373,314,476,1,Rule);
        if(AtWindow.Open)
        {
            Text(OfferHere.Label,1373,333,23,White,371);
            if(OfferHere.Fee)
                Text(FString::Printf(TEXT("%+d"),-OfferHere.Fee),1775,332,23,ShorePaper,78);
            FString ShoreCount=FString::Printf(TEXT("%d / %d     现金 %d"),AtWindow.Selection+1,AtWindow.Menu.Num(),ShoreCustomer->Cash);
            if(OfferHere.Use==Isles::ECounterUse::Goods)ShoreCount+=FString::Printf(TEXT("     库存 %d"),OfferHere.Amount);
            else if(OfferHere.Use==Isles::ECounterUse::Account)ShoreCount+=FString::Printf(TEXT("     账户 %d    每次 100"),ShoreCustomer->Bank);
            Text(ShoreCount,1373,374,19,Grey,472);
            Text(LiveWindow?TEXT("左右键  选择        Y  确认"):TEXT("请等待店员回到柜台"),1373,421,20,LiveWindow?SeaGlass:Grey,476);
        }
        else
        {
            Text(FString::Printf(TEXT("营业时间  %02d:00 至 %s%02d:00"),int32(ShoreOffice->Opens),
                 ShoreOffice->Closes<ShoreOffice->Opens?TEXT("次日 "):TEXT(""),int32(ShoreOffice->Closes)),1373,344,22,ShorePaper,468);
        }
        if(World.Time<AtWindow.Until)Text(AtWindow.Receipt,1373,467,20,ShorePaper,478);
    }
    if(const auto* ShoreDrop=Isles::DestinationWindow(ShoreBook,ShoreTicket))
    {
        const auto* ShoreDelivery=ShoreBook.Services.Find(ShoreDrop->Code);
        const auto* ShoreDestination=ShoreDelivery?ShoreBook.Find(ShoreDelivery->Office):nullptr;
        if(ShoreDestination)
        {
            const double ShoreLeft=ShoreTicket->Parcel.Due-World.Time;
            const double ShoreDistance=FVector::Dist2D(P.GetActorLocation()*.01,ShoreDrop->Door);
            Box(1341,542,538,100,Color(.012f,.022f,.031f,.907f));
            Text(ShoreDestination->Title+TEXT("   ")+ShoreDrop->Title,1373,557,19,ShorePaper,477);
            const FString ShoreDue=ShoreLeft<=0.?FString(TEXT("运单过期，请到服务点注销")):
                FString::Printf(TEXT("距柜台 %.0f 米    余 %d 小时 %02d 分    报酬 %d"),ShoreDistance,int32(ShoreLeft/3600.),
                                 int32(FMath::Fmod(ShoreLeft/60.,60.)),ShoreTicket->Parcel.Reward);
            Text(ShoreDue,1373,596,18,ShoreLeft>0.?White:Red,477);
        }
    }
}
