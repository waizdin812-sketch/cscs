// Keep the central aiming picture and the gun/ammo readout clear.
if(Playing&&!Panel&&!InCar()&&P.Health>0&&P.Island.IsValid()&&(Training.Shop||Training.AtLine||Training.Active()))
{
    const auto* Display=P.Island->Shores.Directory.Find(Training.Shop?Training.Shop:Training.Place);
    const int32 Ticket=Isles::RetailChoice(Training.Choice);
    if(Display&&Ticket)
    {
        const auto& Unit=RidgeArmory()[-1-Ticket];
        const auto& Journal=World.Chronicle;
        const auto* Record=Journal.Books.Find(Id);
        const int32 BestScore=Record?Record->Best.FindRef(Training.Card()):0;
        const Color LineAccent(.93f,.62f,.176f);
        const double PanelX=1388.,PanelY=212.;
        const bool OnLoan=Training.Active()||Training.Reel>=0.;
        const double Tall=Training.Shop?438.:OnLoan?294.:321.;
        Box(PanelX,PanelY,494,Tall,Color(.004f,.013f,.018f,.93f));
        Box(PanelX,PanelY,5,Tall,LineAccent);
        Text(Display->Title,1416,235,29,White,351);
        Text(Training.Open?TEXT("营业中"):TEXT("休息中"),1773,242,19,Training.Open?Lime:Red,87);
        Box(1416,287,430,1,Rule);
        Text(Isles::RangeLabel(Training.Choice),1416,308,26,LineAccent,421);
        if(Training.Shop)
        {
            const auto* PlayerRecord=World.People.Find(Id);
            const int32 Pack=Lan::PackFor(Ticket);
            const int32 Left=Isles::CountOnHand(Journal,Training.Shop,Ticket,World.Time);
            Text(FString::Printf(TEXT("%d 发    间隔  %.2f 秒    存货 %d"),Unit.Rounds,Unit.Interval,Left),1416,352,21,White,425);
            Text(FString::Printf(TEXT("随身现金   %d     售价   %d"),PlayerRecord?PlayerRecord->Cash:0,Lan::Price(Ticket)),1416,391,23,White,424);
            Text(TEXT("兑换材料"),1416,435,19,Grey);
            Text(Lan::PartsList(Ticket),1416,462,21,White,439);
            Text(Lan::Label(Pack)+FString::Printf(TEXT("    %d 岛元"),Lan::Price(Pack)),1416,508,20,Sky,429);
            Box(1416,547,430,1,Rule);
            Text(TEXT("左右键比较    Y 购买    U 兑换"),1416,565,22,Training.Open?Lime:Grey,423);
            Text(FString::Printf(TEXT("I 购买弹药    营业 %02d - %02d"),int32(Display->Opens),int32(Display->Closes)),1416,604,20,Grey,425);
        }
        else
        {
            Text(FString(Isles::Drills[Training.Mode])+FString::Printf(TEXT("     个人最佳  %d 环"),BestScore),1416,350,22,White,419);
            if(OnLoan)
            {
                Text(FString::Printf(TEXT("%d / 10 发      合计 %d 环"),Training.Shots,Training.Score),1416,393,27,Lime,422);
                if(Training.Active())
                {
                    Text(FString::Printf(TEXT("上发  %d 环     剩余  %.1f 秒"),Training.Last,Training.Remaining),1416,436,21,White,420);
                    Text(TEXT("Y 结束并归还     R 换弹"),1416,470,18,Grey);
                }
                else Text(Training.NewRecord?TEXT("新纪录     正在收靶"):TEXT("正在收靶     装备已归还"),1416,448,23,LineAccent);
            }
            else
            {
                Text(TEXT("左右键选枪    U 切换项目"),1416,402,22,Sky,424);
                Text(TEXT("Y 免费试用    离开自动归还"),1416,448,22,Training.Open?Lime:Grey,427);
                Text(FString::Printf(TEXT("二号道    营业 %02d - %02d"),int32(Display->Opens),int32(Display->Closes)),1416,493,19,Grey);
            }
        }
    }
}
