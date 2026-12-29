if(OfferEnd<=World.Time&&!Panel&&Playing&&World.Community.Bound&&World.Driver!=Id)
{
    const auto& Life=World.Community;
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
    else if(Listener<0&&HearUntil>World.Time&&Life.Plans.IsValidIndex(Overheard))
    {
        const auto& Meeting=Life.Plans[Overheard];
        auto Who=SpeechTurn?Meeting.Guest:Meeting.Host;
        if(Life.Alive(Who)&&FVector::DistSquared(Life.Spot(Meeting),P.GetActorLocation())<880.*880.)
        {
            Box(440,714,1040,66,Dark);
            Text(Life.Name(Who),464,733,24,Sky,140);
            Text(Life.Exchange(Meeting,SpeechTurn!=0),623,731,26,White,825);
        }
    }
    if(Life.Plans.IsValidIndex(Life.Taken))
    {
        const auto& Promise=Life.Plans[Life.Taken];
        Box(60,324,675,95,Dark);Box(60,324,5,95,Lime);
        Text(TEXT("答应了")+Life.Name(Promise.Requester)+TEXT("    /    I  街坊来信"),84,333,22,Lime,620);
        Text(Life.HelpText(Promise),84,372,23,White,632);
        Box(65,415,670.*Promise.Effort/Neighbours::CoverMinutes,4,Sky);
    }
}
