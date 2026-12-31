if(OfferEnd<=World.Time&&!Panel&&Playing&&World.Community.Bound&&!InCar())
{
    const auto& Life=World.Community;
    // Street routing ends at the building entrance. Finish with a short
    // instruction for this appointment only, using the actual landing.
    if(const auto* VisitPlan=Life.CallFor(Id);VisitPlan&&VisitPlan->AtHouse&&VisitPlan->Inside&&
        !Notes&&ChatEnd<=World.Time&&!Motion.Busy()&&!Motion.Transfer&&!Motion.Hands.Active())
    {
        const int HomeSlot=PhoneRoom(VisitPlan->Person);
        if(HomeSlot>=0&&Rooms[HomeSlot].UnitNumber)
        {
            const auto& Apartment=Rooms[HomeSlot];
            const FVector Offset=Apartment.Landing-P.GetActorLocation();
            const auto* LeafDoor=Flats.FindRef(HomeSlot).Get();
            if(Offset.SizeSquared2D()<2400.*2400.&&(!LeafDoor||!LeafDoor->Opening))
            {
                const double HeightGap=Offset.Z+P.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
                const FVector Ahead=FRotator(0,P.GetControlRotation().Yaw,0).UnrotateVector(Offset);
                FString Guide;
                if(FMath::Abs(HeightGap)>190.)Guide=HeightGap>0?TEXT("上楼"):TEXT("下楼");
                else if(LeafDoor&&Offset.SizeSquared2D()<280.*280.&&
                    ARidgeDoor::Focus(Cast<APlayerController>(P.GetController()),false)==LeafDoor)
                    Guide=Life.Minute>=VisitPlan->Arrive?TEXT("F  敲门"):
                        FString::Printf(TEXT("%d 分钟后到"),VisitPlan->Arrive-Life.Minute);
                else
                {
                    Guide=Ahead.X<-.7*FMath::Abs(Ahead.Y)?TEXT("身后"):
                        FMath::Abs(Ahead.Y)<.4*Ahead.X?TEXT("前方"):Ahead.Y>0?TEXT("右侧"):TEXT("左侧");
                    Guide+=FString::Printf(TEXT("  %d 米"),FMath::Max(1,FMath::RoundToInt(Offset.Size2D()/100.)));
                }
                const FString AddressHint=Life.Name(VisitPlan->Person)+TEXT("   ")+Apartment.UnitLabel()+TEXT("   /   ")+Guide;
                Text(AddressHint,724,617,24,Dark,500);
                Text(AddressHint,723,615,24,White,500);
            }
        }
    }
    if(Notes)
    {
        Box(1000,292,859,293,Base);Box(1000,292,5,293,Sky);
        Text(Notebook(0),1027,313,25,Sky,797);
        Text(Notebook(1),1027,372,25,White,797);
        Text(Notebook(2),1027,416,24,Lime,797);
        Text(Notebook(3),1027,461,22,Grey,797);
        Box(1027,511,795,1,Rule);
        Text(TEXT("左右键   翻页        Enter   标出地点        I   收起"),1027,531,21,White,786);
    }
    else if(ChatEnd>World.Time&&TalkingTo>=0&&Life.Key(TalkingTo)==Listener&&Life.Alive(TalkingTo))
    {
        Box(356,616,1208,172,Dark);Box(356,616,5,172,Sky);
        Text(Speech(0),385,629,23,Sky,1143);
        Text(Speech(1),385,667,27,White,1143);
        FString Dialogue=Speech(2);
        if(PendingTask>=0)Dialogue+=TEXT("  我有件事想请你帮忙。");
        Text(Dialogue,385,711,24,White,1143);
        Text(Speech(3),385,751,21,Lime,1143);
    }
    else if(Listener<0&&!Motion.Hands.Active()&&!Motion.Transfer&&HearUntil>World.Time&&Life.Plans.IsValidIndex(Overheard))
    {
        const auto& Meeting=Life.Plans[Overheard];
        auto Who=SpeechTurn?Meeting.Guest:Meeting.Host;
        if(Life.Alive(Who)&&FVector::DistSquared(Life.Spot(Meeting),P.GetActorLocation())<880.*880.)
        {
            const int Top=Motion.Hands.Carried?151:714;
            Box(440,Top,1040,66,Dark);
            Text(Life.Name(Who),464,Top+19,24,Sky,140);
            Text(Life.Exchange(Meeting,SpeechTurn!=0),623,Top+17,26,White,825);
        }
    }
    if(Life.Plans.IsValidIndex(Life.Taken))
    {
        const auto& Promise=Life.Plans[Life.Taken];
        bool ReadyToHelp=false;
        const FString WorkHint=HelpStatus(P,Promise,ReadyToHelp);
        Box(625,107,670,137,Dark);Box(625,107,5,137,ReadyToHelp?Lime:Sky);
        Text(Life.Name(Promise.Requester)+TEXT("    /    完成后增加信任、对方请客"),648,115,21,Lime,624);
        Text(Life.HelpText(Promise),648,146,21,White,624);
        Text(WorkHint,648,177,22,ReadyToHelp?Lime:Sky,624);
        Text(FString::Printf(TEXT("已帮忙 %d / %d 分钟    I  街坊来信    Enter  标记地点"),
            Promise.Effort,Neighbours::CoverMinutes),648,208,19,Grey,624);
        Box(630,240,665.*Promise.Effort/Neighbours::CoverMinutes,4,Sky);
    }
}
