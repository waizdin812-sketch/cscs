const auto& Life=World.Community;
const bool Booth=PublicPhone>=0;
const bool Mobile=HasPhone();
if(DialTime>=0&&Cards.IsValidIndex(CardIndex))
{
    const int Person=Cards[CardIndex];
    const bool Calling=DialTime>=IslandPhone::Connect;
    Box(64,68,596,Calling?207:151,Base);
    Box(64,68,5,Calling?207:151,Calling?Lime:Sky);
    Text(Life.Name(Person),98,90,34,White,283);
    Text(Calling?TEXT("通话中"):TEXT("正在拨号"),404,100,24,Calling?Lime:Sky);
    Text(IslandPhone::Number(Person).Left(IslandPhone::Digits(DialTime)),99,153,30,White);
    Text(Booth?TEXT("公用电话"):TEXT("手机"),404,158,22,Grey);
    Button(574,90,60,54,TEXT("X"));
    if(Calling)Text(CallStatus,98,211,22,Lime,534);
    return;
}
Box(98,98,766,870,Base);Box(98,98,766,4,Sky);
Text(Booth?TEXT("公用电话"):Mobile?TEXT("手机"):TEXT("名片"),142,136,38,White);
Text(Booth?TEXT("每通 1 岛元"):Mobile?TEXT("通话免费"):TEXT("未携带手机"),402,145,23,Sky);
Button(752,132,70,62,TEXT("X"));
Text(FString::Printf(TEXT("现金   %d 岛元"),World.People.FindChecked(Id).Cash),142,204,20,Grey);
if(const auto* ActiveCall=Life.CallFor(Id))
{
    const auto& Visit=*ActiveCall;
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
    Button(142,624,326,72,TEXT("F   邀请过来"),true);
    Button(496,624,326,72,TEXT("Y   去家里做客"));
    Button(142,720,680,64,TEXT("导航至住址"));
}
else
{
    Text(TEXT("还没有收到名片"),142,352,32,White);
    Text(TEXT("为同一位居民完成 3 次任务后获得名片。"),142,430,24,Sky);
}
Button(142,820,680,64,TEXT("导航至最近的公用电话"));
Text(CallStatus,142,902,23,Lime,678);
