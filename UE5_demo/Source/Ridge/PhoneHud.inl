const auto& Life=World.Community;
const bool Booth=PublicPhone>=0;
const bool Mobile=HasPhone();
Box(98,98,766,870,Base);Box(98,98,766,4,Sky);
Text(Booth?TEXT("公用电话"):Mobile?TEXT("手机"):TEXT("名片"),142,136,38,White);
Text(Booth?TEXT("每通 1 岛元"):Mobile?TEXT("通话免费"):TEXT("未携带手机"),402,145,23,Sky);
Button(752,132,70,62,TEXT("X"));
Text(FString::Printf(TEXT("现金   %d 岛元"),World.People.FindChecked(Id).Cash),142,204,20,Grey);
if(DialTime<0&&Life.PhoneVisit.Until>Life.Minute&&Life.Alive(Life.PhoneVisit.Person))
{
    const auto& Visit=Life.PhoneVisit;
    const bool Arrived=Life.Minute>=Visit.Arrive;
    const FString ETA=Arrived?FString::Printf(TEXT("  等待 %d 分钟"),Visit.Until-Life.Minute):
        FString::Printf(TEXT("  %d 分钟后到"),Visit.Arrive-Life.Minute);
    Text(Life.Name(Visit.Person)+ETA,324,204,18,Sky,214);
    Button(542,196,280,48,TEXT("结束约定"));
}
if(Cards.IsValidIndex(CardIndex))
{
    const int I=Cards[CardIndex];
    Button(142,250,72,64,TEXT("<"));Button(750,250,72,64,TEXT(">"));
    Text(FString::Printf(TEXT("居民名片     %d / %d"),CardIndex+1,Cards.Num()),352,267,24,White);
    Box(142,340,680,253,Card);Box(142,340,5,253,Lime);
    Text(Life.Name(I),172,364,39,White,610);
    Text(TEXT("电话    ")+IslandPhone::Number(I),172,440,28,Sky);
    Text(TEXT("住址    ")+PhoneAddress(I),172,510,25,White,630);
    if(DialTime<0)
    {
        Button(142,624,326,72,TEXT("F   邀请过来"),true);
        Button(496,624,326,72,TEXT("Y   去家里做客"));
        Button(142,720,680,64,TEXT("导航至住址"));
    }
    else
    {
        Text(DialTime<IslandPhone::Connect?TEXT("正在拨号"):TEXT("通话中"),142,640,29,Lime);
        Text(IslandPhone::Number(I).Left(IslandPhone::Digits(DialTime)),142,710,35,White);
    }
}
else
{
    Text(TEXT("还没有收到名片"),142,352,32,White);
    Text(TEXT("为同一位居民完成 3 次任务后获得名片。"),142,430,24,Sky);
}
if(DialTime<0)Button(142,820,680,64,TEXT("导航至最近的公用电话"));
if(DialTime<0||DialTime>=IslandPhone::Connect)Text(CallStatus,142,902,23,Lime,678);
