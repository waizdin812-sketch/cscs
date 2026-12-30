// Called immediately after Commute. Quotes belong to one driver, one date and one leg.
{
    auto& Quote48=Transit.Lift48;
    const double Now48=World.Time;
    const bool Dark48=FMath::Fmod(Now48,86400.)<18000.||FMath::Fmod(Now48,86400.)>=75600.;
    const bool Free48=!Motion.Busy()&&!Panel&&World.Driver!=Id&&!R.Down&&!R.Return&&Dark48;
    const bool Request48=Free48&&Key(EKeys::F7);
    const FVector Here48=P.GetActorLocation();
    auto Available48=[&](const IslandTransit::FSchedule& Plan48,double Limit48)
    {
        return Plan48.Active()&&Plan48.Legs.IsValidIndex(Plan48.Leg)&&
            Travellers.IsValidIndex(Plan48.Car)&&Travellers[Plan48.Car].Vehicle.IsValid()&&
            !Travellers[Plan48.Car].Police&&World.Injuries.FindRef(Plan48.Key)<100&&
            FMath::Abs(Plan48.Now.At.Z+88.-Here48.Z)<175.&&
            FVector::DistSquared2D(Plan48.Now.At,Here48)<Limit48*Limit48;
    };
    if(Quote48.Index>=0)
    {
        if(!Free48||!Transit.Plans.IsValidIndex(Quote48.Index)||Now48>Quote48.Until||Now48<Quote48.Created||Key(EKeys::F8))
            Quote48={};
        else
        {
            auto& Driver48=Transit.Plans[Quote48.Index];
            if(!Available48(Driver48,1600.)||Driver48.Date!=Quote48.Date||Driver48.Leg!=Quote48.Leg||Driver48.Key!=Quote48.Driver)
                Quote48={};
            else if(Request48)
            {
                if(!Available48(Driver48,650.)||Driver48.Progress>.16)
                    Say(TEXT("请等车停稳，走到车旁再按 F7"));
                else if(R.Cash<Quote48.Cost)
                {
                    Say(TEXT("现金不够，司机继续赶路"));Quote48={};
                }
                else
                {
                    const auto& Link48=Transit.Links[Driver48.Legs[Driver48.Leg].Drive];
                    const auto& Bay48=Transit.Stops[Link48.End];
                    // Use the pedestrian side of the destination bay. Never place the pawn
                    // in the traffic lane or at the vehicle origin. Charge only on success.
                    bool Landed48=false;
                    for(const auto& Node48:Bay48.Line)
                    {
                        const FVector Feet48(Node48);
                        const double Gap48=FVector::Dist2D(Feet48,Bay48.At);
                        if(Gap48<250.||Gap48>1050.||FMath::Abs(Feet48.Z-Bay48.At.Z)>145.)continue;
                        if(P.TeleportTo(Feet48+FVector(0,0,96),P.GetActorRotation(),false,false))
                        {
                            Landed48=true;
                            break;
                        }
                    }
                    if(Landed48)
                    {
                        const int Cost48=Quote48.Cost,Who48=Driver48.Key;
                        const double Jump48=FMath::Max(1.,(Link48.Duration()-Driver48.Travel+IslandTransit::Board)*IslandTransit::Rate);
                        P.GetCharacterMovement()->StopMovementImmediately();
                        CueAt(P,TEXT("Shut"),P.GetActorLocation(),.52f);
                        R.Cash-=Cost48;
                        Motion.Hands.Play(IslandActions::EHands::Give,1.18,16);
                        World.Purses.FindOrAdd(Who48)+=Cost48;
                        R.Position=P.GetActorLocation();
                        World.Advance(Jump48);
                        P.Atmosphere.Simulate(Jump48/24.,P.GetActorLocation().Z*.01f,true);
                        Say(FString::Printf(TEXT("已到达，支付车费 %d 元"),Cost48));
                        UE_LOG(LogTemp,Display,TEXT("RIDE48 driver=%d fare=%d elapsed=%.1f"),Who48,Cost48,Jump48);
                        Quote48={};
                        Store(P,true);
                        return;
                    }
                    Say(TEXT("下车点被挡住了，未收车费"));
                    Quote48={};
                }
            }
        }
    }
    else if(Request48)
    {
        double Best48=1450.;
        for(int I48=0;I48<Transit.Plans.Num();++I48)
        {
            const auto& Plan48=Transit.Plans[I48];
            if(!Available48(Plan48,Best48))continue;
            const auto& Link48=Transit.Links[Plan48.Legs[Plan48.Leg].Drive];
            const FVector Delta48=Here48-Plan48.Now.At;
            if((Delta48|Plan48.Now.Step)<-120.||Link48.Duration()-Plan48.Travel<6.)continue;
            FHitResult Hit48;
            FCollisionQueryParams Params48(NAME_None,true,&P);
            if(P.GetWorld()->LineTraceSingleByChannel(Hit48,Here48+FVector(0,0,55),Plan48.Now.At+FVector(0,0,110),ECC_WorldStatic,Params48)
                && Hit48.Distance+230.<Delta48.Size2D())continue;
            Best48=Delta48.Size2D();
            Quote48.Index=I48;
        }
        if(Quote48.Index<0)Say(TEXT("附近没有能停下的顺路车"));
        else
        {
            Motion.Hands.Play(IslandActions::EHands::Hail,1.62);
            const auto& Plan48=Transit.Plans[Quote48.Index];
            const uint32 Choice48=uint32(Plan48.Key)*7919u+uint32(Plan48.Date)*23u+uint32(Plan48.Leg);
            if(Plan48.Job!=6&&Choice48%4==0)
            {
                Say(TEXT("司机摆了摆手，今天不方便载客"));Quote48={};
            }
            else
            {
                const auto& Link48=Transit.Links[Plan48.Legs[Plan48.Leg].Drive];
                Quote48.Created=Now48;Quote48.Until=Now48+IslandTransit::Rate*9.;
                Quote48.Date=Plan48.Date;Quote48.Leg=Plan48.Leg;Quote48.Driver=Plan48.Key;
                double Metres48=0.;
                FVector Previous48=Plan48.Now.At;
                for(const auto& Point48:Link48.Curve)if(Point48.At>Plan48.Travel)
                {
                    Metres48+=FVector::Dist(Previous48,FVector(Point48.Position))*.01;
                    Previous48=FVector(Point48.Position);
                }
                Quote48.Cost=4+int(Choice48%4)+FMath::CeilToInt(Metres48/230.);
                Say(FString::Printf(TEXT("%s   顺路车 %d 元   车旁 F7 确认 / F8 放弃"),*JourneyName(Plan48.Key),Quote48.Cost));
            }
        }
    }
}
