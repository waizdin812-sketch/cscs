// Show the driver's own destination before the player asks for a lift.
{
    const auto* Ride=Riding();
    if(!Ride&&ContactTarget.Kind==ContactKind::Ride&&!HandsInUse&&OfferEnd<=World.Time&&Travellers.IsValidIndex(ContactTarget.Index))
    {
        const auto& Car=Travellers[ContactTarget.Index];
        if(Transit.Plans.IsValidIndex(Car.Service)&&Transit.Plans[Car.Service].Active()&&Car.Vehicle.IsValid())
        {
            const auto& Driver=Transit.Plans[Car.Service];
            const int Who=World.Community.Index(Driver.Key);
            const FVector At=Rideshare::Body(Car.Vehicle->GetComponentLocation(),Car.Vehicle->GetComponentRotation().Yaw,P.GetActorLocation());
            const bool Close=FVector::Dist2D(At,P.GetActorLocation())<Rideshare::Reach-190.&&Driver.Progress<.07;
            const FString DriverItinerary=JourneyName(Driver.Key);
            const FString DriverCaption=World.Community.Name(Who)+TEXT("   /   ")+(World.Community.People.IsValidIndex(Who)?
                World.Community.People[Who].Origin.Job:FString(TEXT("司机")));
            Box(612,686,696,98,Dark);Box(612,686,4,98,Sky);
            Text(DriverCaption,634,699,24,White,410);
            Text(Close?TEXT("F   上车"):TEXT("F   招手停车"),1083,701,22,Lime,202);
            Text(FString::Printf(TEXT("车牌 %05d"),Car.Index),634,744,20,Sky,132);
            Text(DriverItinerary,788,744,20,White,495);
        }
    }
    if(Ride&&Ride->Seated())
    {
        FString RideStatus,Keys;
        if(Ride->Phase==FRide::Driving)
        {
            const double Left=FMath::Max(0.,Ride->Track.Length()-Ride->Along)*.01;
            RideStatus=Ride->Stopping?FString(TEXT("正在停车")):Ride->Place+(Left>=950.?FString::Printf(TEXT("   还有 %.1f 公里   %d 元"),Left*.001,Ride->Quote):
                FString::Printf(TEXT("   还有 %d 米   %d 元"),FMath::RoundToInt(Left/10.)*10,Ride->Quote));
            Keys=TEXT("M  换目的地     F  停车");
        }
        else
        {
            RideStatus=Ride->Pending.IsValid()?TEXT("司机在看路线"):Ride->Phase==FRide::Arrived?TEXT("车已停稳"):TEXT("还没选目的地");
            Keys=TEXT("M  选目的地     F  下车");
        }
        Box(560,957,800,66,Dark);Box(560,957,4,66,Sky);
        Text(RideStatus,582,975,24,White,470);
        Text(Keys,1078,976,21,Lime,270);
    }
}
