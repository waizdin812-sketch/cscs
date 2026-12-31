#include "ResidentLife.h"

namespace Neighbours
{
namespace
{
const TCHAR* Interest(EInterest I)
{
    const TCHAR* Words[]={TEXT("画街景"),TEXT("看老电影"),TEXT("试新菜"),TEXT("徒步"),TEXT("听现场乐队"),TEXT("修旧物"),TEXT("和人联机玩游戏")};
    static_assert(UE_ARRAY_COUNT(Words)==int(EInterest::Count));
    return Words[int(I)];
}
const TCHAR* Goal(EWish W)
{
    const TCHAR* Words[]={TEXT("租个摊位自己做生意"),TEXT("考个证换一档工资"),TEXT("把工具换成自己的"),
        TEXT("换间租金低的房子"),TEXT("凑齐家人团聚的开销"),TEXT("办个周末兴趣小组")};
    return Words[int(W)];
}
const TCHAR* Kin(EKin K)
{
    const TCHAR* Words[]={TEXT("亲戚"),TEXT("朋友"),TEXT("同事"),TEXT("邻居"),TEXT("老同学")};
    return Words[int(K)];
}
FString ClockText(int At)
{
    return FString::Printf(TEXT("%02d:%02d"),At%Day/60,At%60);
}
}
FString FCommunity::Name(int I)const
{
    if(I==Player)return TEXT("你");
    if(!People.IsValidIndex(I)||People[I].Origin.Name.IsEmpty())return TEXT("熟人");
    return People[I].Origin.Name;
}
FString FCommunity::PlaceName(int Id)const
{
    auto* V=Site(Id);
    return V&&!V->Name.IsEmpty()?V->Name:TEXT("街口");
}
FString FCommunity::DayTime(int At)
{
    return FString::Printf(TEXT("第%d天 %s"),At/Day+1,*ClockText(At));
}
FString FCommunity::ActivityText(EActivity What)
{
    const TCHAR* Words[]={TEXT("在家休息"),TEXT("上班"),TEXT("养伤"),TEXT("加班"),TEXT("试卖新菜"),TEXT("练习考证"),
        TEXT("修工具"),TEXT("搬家"),TEXT("上门探望"),TEXT("结伴出游"),TEXT("当面和好"),TEXT("请客吃饭"),TEXT("看房"),TEXT("休息时买面包"),TEXT("去网吧玩一会儿"),
        TEXT("去运动"),TEXT("去公园散步"),TEXT("去买东西"),TEXT("去看书学习")};
    static_assert(UE_ARRAY_COUNT(Words)==int(EActivity::Count));
    return Words[int(What)];
}
FString FCommunity::WhyText(EReason Why)
{
    const TCHAR* Words[]={TEXT("照常过日子"),TEXT("还没攒够这周的钱"),TEXT("想把计划往前推一步"),TEXT("答应过人家"),
        TEXT("看重这份交情"),TEXT("欠着人情"),TEXT("想歇一歇"),TEXT("手头有点紧"),TEXT("单位临时缺人"),
        TEXT("没借到车"),TEXT("上次白等了"),TEXT("时间撞上了"),TEXT("收尾耽搁了"),TEXT("原来的办法行不通"),
        TEXT("伤还没好"),TEXT("有人开口求助"),TEXT("两人有共同爱好"),TEXT("想谢谢你"),TEXT("路上有危险")};
    return Words[int(Why)];
}
FString FCommunity::ResultText(EOutcome Result)
{
    const TCHAR* Words[]={TEXT("已约好"),TEXT("如约碰面"),TEXT("迟到后赶上"),TEXT("当面和解"),
        TEXT("独自等候"),TEXT("改期"),TEXT("没办成"),TEXT("回避")};
    return Words[int(Result)];
}
FString FCommunity::MemoryText(EMemory What)
{
    const TCHAR* Words[]={TEXT("约好见面"),TEXT("答应赴约"),TEXT("婉拒了邀请"),TEXT("对方没答应"),
        TEXT("如约碰面"),TEXT("没能赴约"),TEXT("白等了一场"),TEXT("迟到了"),TEXT("拌了嘴"),TEXT("把话说开了"),
        TEXT("改约"),TEXT("另找了帮手"),TEXT("花钱请人"),TEXT("钱不够"),TEXT("借到了车"),TEXT("替我收了尾"),
        TEXT("出手帮了忙"),TEXT("婉拒了求助"),TEXT("答应了却没来"),TEXT("受了伤"),TEXT("目睹伤人"),
        TEXT("当面道谢"),TEXT("一起吃了饭"),TEXT("接了加班"),TEXT("完成阶段目标"),TEXT("接到消息"),TEXT("临时换地方"),TEXT("休息时吃面包"),TEXT("下班去了网吧"),TEXT("途中遇险")};
    static_assert(UE_ARRAY_COUNT(Words)==int(EMemory::Count));
    return Words[int(What)];
}
FString FCommunity::Want(int I)const
{
    if(!People.IsValidIndex(I))return {};
    const auto& C=People[I];
    if(C.Wish==EWish::Lease)
    {
        if(C.NextHome==C.Home&&C.MovedDay>=0)return TEXT("刚搬完家，这里一个月能省下一笔房租。");
        if(C.NextHome)return FString::Printf(TEXT("看中了%s，押金还差%d岛元。"),*PlaceName(C.NextHome),FMath::Max(0,C.Target-C.Deposit));
        if(C.MovedDay>=0)return TEXT("房子又快到期了。想再省点房租，这次也得离上班的地方近些。");
        return TEXT("我想找个租金低的住处，这周先去看房。");
    }
    if(C.Deposit>=C.WeeklyTarget)
        return FString::Printf(TEXT("我想%s。钱攒得顺，这周得多找人%s。"),
            Goal(C.Wish),*ActivityText(EActivity(int(EActivity::Trial)+int(C.Wish))));
    return FString::Printf(TEXT("我想%s。这周还得存%d岛元，已经攒了%d。"),
        Goal(C.Wish),C.WeeklyTarget-C.Deposit,C.Deposit);
}
FString FCommunity::AimText(int I)const
{
    if(!People.IsValidIndex(I))return {};
    const auto& C=People[I];
    if(C.Hurt>=55)return TEXT("伤没好，今天哪儿也不去了。");
    if(C.Lunch.Active(Minute))
    {
        const auto* Counter=Site(C.Lunch.Place);
        if(Counter&&Counter->LobbyBakery&&C.Lunch.Place==C.Work&&C.Origin.Work==C.Work&&C.Origin.WorkCm>0)
        {
            if(Minute<C.Lunch.Arrive)return TEXT("我去楼下买个面包，今天就不往外跑了。");
            if(Minute>=C.Lunch.Leave)return TEXT("吃好了，我先上楼。下午还有活儿。");
            return FString::Printf(TEXT("就在一楼吃点。%s得回楼上上班了。"),*ClockText(C.Lunch.End));
        }
        return Minute<C.Lunch.Arrive?FString::Printf(TEXT("我去%s买个面包，吃完还得回去。"),*PlaceName(C.Lunch.Place)):
            FString::Printf(TEXT("就买了个面包。%s还得回%s上班。"),*ClockText(C.Lunch.End),*PlaceName(C.Work));
    }
    if(C.Games.Active(Minute))
        return Minute<C.Games.Leave?FString::Printf(TEXT("今天空得早，去%s玩几局。%s就走。"),*PlaceName(C.Games.Place),*ClockText(C.Games.Leave)):
            TEXT("玩够了，得回家睡觉了。");
    for(const auto& F:C.Free)if(F.Place&&Minute>=F.Out&&Minute<F.End&&!C.OnCall(Minute))
        return Minute<F.Leave?FString::Printf(TEXT("现在有空，%s，地方在%s。"),*ActivityText(F.What),*PlaceName(F.Place)):
            TEXT("今天逛够了，正往家走。");
    const FPlan* P=Booking(I);
    if(C.OnCall(Minute))return FString::Printf(TEXT("临时多接了一班活，得忙到%s。"),*ClockText(C.ExtraTo));
    // A cancelled guest keeps their own plan reference even after someone
    // else takes their place. They cannot report the host's later outcome.
    if(P&&I!=P->Host&&P->Resolved&&C.ExtraFrom>=0&&
       (I!=P->Guest||!P->GuestComes))
        return Minute<P->Begin?TEXT("我把约推了，那笔加班钱实在舍不得。"):
            FString::Printf(TEXT("那班活我接了，没赶上和%s的约。"),*Name(P->Host));
    if(P&&(I==P->Host||I==P->Guest))
    {
        int J=P->Partner(I);
        if(P->Result==EOutcome::Postponed||P->Result==EOutcome::Failed)
        {
            if(C.RetryDay>=0)return FString::Printf(TEXT("%s。第%d天我再问问。"),*WhyText(C.Motive),C.RetryDay+1);
            return FString::Printf(TEXT("%s，今天%s的事搁下了。"),*WhyText(C.Motive),*ActivityText(P->What));
        }
        if(P->Result==EOutcome::Alone)
            return I==P->Host?TEXT("等到天都变了，也没见人来。"):TEXT("我没赶上，说起来挺过意不去。");
        if(P->Result!=EOutcome::Pending)
        {
            if(I==P->Guest&&!P->GuestComes)return TEXT("我没赶上，说起来挺过意不去。");
            if(P->Joined&&!P->GuestComes)
                return P->Reply==EReply::Done?TEXT("幸好有你搭手，事情办妥了。"):TEXT("花钱雇了人，总算办妥了。");
            return FString::Printf(TEXT("刚从%s回来。%s那件事，%s。"),
                *PlaceName(P->Place),*ActivityText(P->What),*ResultText(P->Result));
        }
        const FString At=PlaceName(P->Place);
        if(P->What==EActivity::Supper)
        {
            if(I!=P->Host)
                return Minute<P->Begin?FString::Printf(TEXT("%s请我去吃饭，%s得赶到%s。"),*Name(P->Host),*ClockText(P->Begin),*At):
                    FString::Printf(TEXT("是%s喊我来的。正好有些近况想聊聊。"),*Name(P->Host));
            if(P->PlayerArrived)return J>=0&&P->GuestComes?
                FString::Printf(TEXT("%s也来了，坐下来一起吃吧。"),*Name(J)):TEXT("你来得正好，这顿我请。");
            return FString::Printf(TEXT("说好请你吃饭的，%s在%s见。"),*ClockText(P->Begin),*At);
        }
        if(P->Resolved&&I==P->Guest&&!P->GuestComes)return TEXT("这次我去不了，回头再约。");
        if(P->Begin<=Minute)
        {
            if(I==P->Host&&(!P->GuestComes||Minute<P->Begin+P->Delay))
                return P->Announced?TEXT("刚来电话说有事，我再等等。"):
                    J>=0?FString::Printf(TEXT("我在等%s，约好的时间已经到了。"),*Name(J)):
                    TEXT("一个人忙不过来，想找人搭把手。");
            if(J>=0)return FString::Printf(TEXT("我跟%s约在这里%s。"),*Name(J),*ActivityText(P->What));
        }
        return FString::Printf(TEXT("%s要去%s%s。%s"),
            *ClockText(P->Begin+((P->Guest==I||P->Announced)?P->Delay:0)),*At,*ActivityText(P->What),
            J>=0?*FString::Printf(TEXT("约的是%s。"),*Name(J)):TEXT("还差个帮手。"));
    }
    if(C.AtWork(Minute))return FString::Printf(TEXT("我在%s当%s，%s交班。"),
        *PlaceName(C.Work),*C.Origin.Job,*ClockText(C.Origin.Begin+C.Origin.Duration));
    if(C.OnShift&&Minute%Day<C.Origin.Begin)
        return FString::Printf(TEXT("今天%s得去%s上班。"),*ClockText(C.Origin.Begin),*PlaceName(C.Work));
    if(C.RetryDay>=0)return FString::Printf(TEXT("今天没约成。第%d天我再去问问%s。"),C.RetryDay+1,*Name(C.RetryFriend));
    return FString::Printf(TEXT("今天有点空，正好%s。"),Interest(C.Interest));
}

FString FCommunity::BondText(int I,int J)const
{
    if(!People.IsValidIndex(I))return {};
    const auto* T=People[I].Tie(J);
    if(!T)return {};
    const FString Start=FString::Printf(TEXT("%s是我%s。"),*Name(J),Kin(T->Kind));
    if(T->Grudge)return Start+TEXT("上次的气还没消，这几天我不想见面。");
    if(T->Broken>0)return Start+TEXT("上回是我失约，这次可不能再迟到。");
    if(T->Repairs>0)return Start+TEXT("闹过别扭，坐下来谈过一回就好了。");
    if(T->Owed>0)return Start+TEXT("人家以前帮过我，这个人情我得还。");
    if(T->Owed<0)return Start+TEXT("我帮过忙，碰上难事愿意先问问这位。");
    const TCHAR* Past[]={TEXT("搬来那天，我们一起扛了半天箱子。"),TEXT("当年手紧时，我们互相垫过房租。"),
        TEXT("那年台风，我们两个连着守了两晚。"),TEXT("曾为一笔修理费吵过一架。"),
        TEXT("有次错过末班车，我俩一路走回家。"),TEXT("以前我们一起办过周末小展。")};
    return Start+Past[T->Story];
}

FString FCommunity::Explain(int I)const
{
    if(!People.IsValidIndex(I))return {};
    const auto& C=People[I];
    const FPlan* P=Booking(I);
    if(P&&I==P->Driver&&Alive(P->Guest))
        return FString::Printf(TEXT("%s要出门，我今天不用车，就把车借给对方了。"),*Name(P->Guest));
    if(P&&P->Prepared&&P->Overtime>0&&I!=P->Host&&
       (I==P->Guest||C.ExtraFrom>=0))
    {
        // Overtime was offered to the person who originally agreed, even
        // if the first invitee had declined and the host asked someone else.
        if(P->Resolved&&P->WantsShift&&!P->ShortShift&&P->GuestComes&&I==P->Guest&&
           P->Choice==EReason::Fallback)
            return FString::Printf(TEXT("%s说约好的人来不了。我正好有空，就来帮个忙。"),*Name(P->Host));
        if(P->Need==ENeed::ShiftCover&&P->Reply==EReply::Done)
            return TEXT("你帮我收了尾，答应人家的事这才没耽误。");
        if(P->Delay&&!P->WantsShift)
            return TEXT("说好要去的，店里收尾没赶上，晚到二十五分钟。");
        if(P->ShortShift)
            return TEXT("这班钱我想挣，约我也想去。只多留一会儿，晚到二十五分钟。");
        if(P->WantsShift)
        {
            if(C.Deposit>=C.Target||C.Arrears>0)
                return FString::Printf(TEXT("这几天手头紧，先接加班，回头给%s赔个不是。"),*Name(P->Host));
            return FString::Printf(TEXT("再攒%d岛元才够。只能先接加班，回头给%s赔个不是。"),
                C.Target-C.Deposit,*Name(P->Host));
        }
        if(auto* B=C.Tie(P->Host);B&&B->Broken>0)
            return FString::Printf(TEXT("少赚一班也认了。我已经让%s白等过了。"),*Name(P->Host));
        return FString::Printf(TEXT("有人叫我顶班，可我先答应了%s。"),*Name(P->Host));
    }
    if(P&&P->Host==I)
    {
        if(P->What==EActivity::Supper)return TEXT("上次是你替我解了围。今天我做东。");
        if(P->Guest>=0&&P->Guest!=P->Invited&&P->Invited>=0)
            return FString::Printf(TEXT("%s来不了。我又问了%s，这回约上了。"),*Name(P->Invited),*Name(P->Guest));
        if(P->What==EActivity::MakePeace)
        {
            if(P->Result==EOutcome::Reconciled)
                return FString::Printf(TEXT("刚跟%s把话说开了，心里轻松多了。"),*Name(P->Guest));
            if(const auto* Relation=C.Tie(P->Guest);Relation&&Relation->Broken>0)
                return FString::Printf(TEXT("上回让%s白等了，我得当面道个歉。"),*Name(P->Guest));
            return TEXT("再不见面，只怕这点误会要带到明年了。");
        }
        if(P->What==EActivity::Visit&&P->Why==EReason::Owes)
        {
            if(P->Result==EOutcome::Kept||P->Result==EOutcome::Late)
                return FString::Printf(TEXT("之前多亏%s照应，今天总算当面道了谢。"),*Name(P->Guest));
            return FString::Printf(TEXT("%s帮过我，今天想登门道谢。"),*Name(P->Guest));
        }
        if(P->Why==EReason::KeepWord)return TEXT("上回没约成。这次专门把这段时间留了出来。");
        if(P->What==EActivity::Trial&&C.Wish==EWish::Stall)return TEXT("想开自己的摊，得先听听熟客觉得这菜值多少钱。");
        if(P->What==EActivity::Move)return TEXT("新房的押金攒够了，就差把柜子搬过去。");
        if(P->What==EActivity::Viewing)return TEXT("想换间便宜的，我请熟人陪我看看屋子漏不漏雨。");
    }
    if(P&&P->Guest==I&&Alive(P->Driver))return FString::Printf(TEXT("%s肯借车，今天能去了。"),*Name(P->Driver));
    if(C.Arrears)return FString::Printf(TEXT("这几天还欠着%d岛元生活费。有活我就想接。"),C.Arrears);
    if(C.Motive==EReason::SharedInterest)return FString::Printf(TEXT("我一直喜欢%s。好不容易两个人都有空。"),Interest(C.Interest));
    if(C.Motive==EReason::Project||C.Motive==EReason::Routine)return Want(I);
    return WhyText(C.Motive)+TEXT("，我想先把今天过好。");
}

FString FCommunity::RecallText(int I,const FMemory& M)const
{
    if(!People.IsValidIndex(I))return {};
    const FString Who=Name(M.Other);
    const FString Where=PlaceName(M.Place);
    if(M.Other==Player)
    {
        switch(M.Event)
        {
        case EMemory::Helped:
            return M.Activity==EActivity::Outing?TEXT("那天要不是你垫了车费，我就赶不上了。"):
                FString::Printf(TEXT("上次在%s，多亏你过来搭手。"),*Where);
        case EMemory::Accepted:return TEXT("我把你的那份活留好了，说好要来的。");
        case EMemory::Covered:return TEXT("那天你帮我收了尾，我才有时间去见朋友。");
        case EMemory::TurnedDown:return TEXT("上回你也有事，我就另想办法了。");
        case EMemory::PlayerMissed:return TEXT("你说会来，我等到最后也没等到。这次我先问别人。");
        case EMemory::Injury:return TEXT("我记得是谁动的手。离我远一点。");
        case EMemory::Witness:return TEXT("那天你动手，我就在边上看着。别跟着我。");
        case EMemory::Shared:
            if(M.Why==EReason::Savings)return FString::Printf(TEXT("上回在%s请你那顿，我动了点存款。答应你的事总得算数。"),*Where);
            if(M.Why==EReason::ShortCash)return FString::Printf(TEXT("还记得在%s吃的那顿吗？那阵子手头紧，我先记了账。"),*Where);
            return FString::Printf(TEXT("上次在%s一起吃的那顿饭，还记得吧？"),*Where);
        case EMemory::Thanks:return TEXT("说好的这顿我来请，你可别抢着付钱。");
        default:break;
        }
    }
    switch(M.Event)
    {
    case EMemory::Dispute:return FString::Printf(TEXT("那天跟%s拌了嘴，还是不大想见面。"),*Who);
    case EMemory::Forgiven:return FString::Printf(TEXT("我和%s到%s把话说开了。"),*Who,*Where);
    case EMemory::Missed:return FString::Printf(TEXT("上次没赶到，欠%s一个解释。"),*Who);
    case EMemory::LeftWaiting:return FString::Printf(TEXT("那天在%s白等了%s一场。"),*Where,*Who);
    case EMemory::Late:return FString::Printf(TEXT("跟%s那次虽然晚了些，好歹见着了。"),*Who);
    case EMemory::Kept:return FString::Printf(TEXT("那天我和%s在%s碰了头。"),*Who,*Where);
    case EMemory::Replacement:return FString::Printf(TEXT("临时少个人，是%s来救的急。"),*Who);
    case EMemory::Declined:return FString::Printf(TEXT("%s找过我。%s，我推了。"),*Who,*WhyText(M.Why));
    case EMemory::Rebuffed:
        if(M.Activity==EActivity::MakePeace)return FString::Printf(TEXT("想和%s把话说开，没约上。再等等吧。"),*Who);
        if(M.Activity==EActivity::Visit)return FString::Printf(TEXT("那天问了%s，没约好上门的时间。"),*Who);
        return FString::Printf(TEXT("问过%s，没答应。我换个人问问。"),*Who);
    case EMemory::Hired:return TEXT("实在凑不齐人，最后只好出钱雇了人。");
    case EMemory::CouldNotPay:return TEXT("算了算钱，凑不齐，只能再等等。");
    case EMemory::Ride:
        return M.Why==EReason::Loyalty?FString::Printf(TEXT("上回%s出门，我把车借给了对方。"),*Who):
            FString::Printf(TEXT("上回没车出门，幸好%s把车借给我了。"),*Who);
    case EMemory::Postponed:
        if(M.Other>=0&&M.Activity==EActivity::MakePeace)
            return FString::Printf(TEXT("上次没和%s碰上，那件事我还想当面谈谈。"),*Who);
        if(M.Other>=0&&M.Activity==EActivity::Visit)
            return FString::Printf(TEXT("说好去串个门，和%s没凑上时间。"),*Who);
        return FString::Printf(TEXT("%s，上回%s只好改期。"),*WhyText(M.Why),*ActivityText(M.Activity));
    case EMemory::Milestone:return FString::Printf(TEXT("那阵子一直忙着%s，总算办成了。"),*ActivityText(M.Activity));
    case EMemory::TookShift:return TEXT("为了多攒点钱，前些天我还接了加班。");
    case EMemory::ChangedPlace:return FString::Printf(TEXT("出门没车，最后改在%s见面。"),*Where);
    case EMemory::Injury:return People[I].Hurt?TEXT("伤口还没好，我想先歇两天。"):TEXT("那阵子受了伤，好几天没法上班。");
    case EMemory::MealOut:
        if(const auto* Shop=Site(M.Place);Shop&&Shop->LobbyBakery)
            return FString::Printf(TEXT("上回午休，在%s一楼买了面包，省了一趟路。"),*Where);
        return FString::Printf(TEXT("上回趁休息去了%s，买了个面包就回工位了。"),*Where);
    case EMemory::Alarm:return FString::Printf(TEXT("上回去%s那趟，路上出了事。这几天我想避开那边。"),*Where);
    case EMemory::GameNight:return FString::Printf(TEXT("那天下了班，去%s玩了几局。今天得省着花。"),*Where);
    case EMemory::Told:return FString::Printf(TEXT("%s之前打过电话，说有事得安排一下。"),*Who);
    default:return FString::Printf(TEXT("和%s说好了，要一起%s。"),*Who,*ActivityText(M.Activity));
    }
}

FString FCommunity::Speak(int I,int Page)const
{
    if(!Alive(I))return {};
    const auto& C=People[I];
    const auto* P=Booking(I);
    if(C.LastPlayer>=0&&C.AvoidPlayerUntil>Minute)return RecallText(I,C.PlayerMemory);
    if(Page==0&&C.LastPlayer>=0&&C.LastPlayer<Minute&&Minute-C.LastPlayer<7*Day&&
       (C.PlayerMemory.Event!=EMemory::Accepted||Taken==C.Plan))return RecallText(I,C.PlayerMemory);
    if(Page==1)for(int J=C.Past.Num()-1;J>=0;--J)
    {
        const auto& Event=C.Past[J];
        if(Event.Event==EMemory::Alarm&&Minute/Day-Event.When/Day<3+int(C.Patient<45))return RecallText(I,Event);
    }
    if(Page==1&&C.KnockMinute>=0&&Minute-C.KnockMinute<Day)
        return C.Tired>58?TEXT("你敲门那会儿我刚睡熟。今天得早点收工，实在撑不住。"):
            TEXT("你来敲门的时候我还在睡，起来后就没睡回去。");
    if(Page==1&&C.HomeAfter>=0&&Minute>C.HomeAfter&&Minute-C.HomeAfter<18*60&&C.LostRest()>=45&&
       (!P||P->Result!=EOutcome::Pending))
    {
        const FString Arrival=ClockText(C.HomeAfter);
        if(C.LastArcade==C.HomeAfter/Day)
            return FString::Printf(TEXT("在网吧多玩了几局，%s才回去。没睡够，今天得早点走。"),*Arrival);
        return FString::Printf(TEXT("%s才到家，没睡够。今天想早点回去补觉。"),*Arrival);
    }
    if(Page==1)return Explain(I);
    if(Page==2)
    {
        if(C.LeadUntil>Minute&&Alive(C.Lead))
        {
            const auto* L=Booking(C.Lead);
            if(L&&L->Open(Minute))
            {
                // The caller can relay a planned time and address. The
                // requester may have already left their home or day job.
                if(L->Need==ENeed::ExtraHands)
                    return FString::Printf(TEXT("%s说%s缺个帮手，%s到%s在%s。"),*Name(C.Lead),
                        *ActivityText(L->What),*ClockText(L->Begin),*ClockText(L->Due()),*PlaceName(HelpPlace(*L)));
                const auto& R=People[C.Lead];
                const int Place=L->Need==ENeed::ShiftCover||R.AtWork(Minute)?R.Work:R.Home;
                return FString::Printf(TEXT("%s来过电话，%s缺人帮忙。你可以去%s问问。"),
                    *Name(C.Lead),*ActivityText(L->What),*PlaceName(Place));
            }
        }
        return Want(I);
    }
    if(Page==3)
    {
        for(int K=C.Past.Num()-1;K>=0;--K)
        {
            const auto& M=C.Past[K];
            if(M.When<Minute/Day*Day&&M.Other!=Player&&M.Event!=EMemory::Invite&&M.Event!=EMemory::Accepted)
                return RecallText(I,M);
        }
        return FString::Printf(TEXT("住在%s，平时喜欢%s。"),*PlaceName(C.Home),Interest(C.Interest));
    }
    if(Page==4)
    {
        int J=P&&(I==P->Host||I==P->Guest)?P->Partner(I):-1;
        if(!C.Tie(J)&&C.Ties.Num())J=C.Ties[(Minute/Day+I)%C.Ties.Num()].Other;
        if(C.Tie(J))return BondText(I,J);
    }
    if(Page==5)
        return FString::Printf(TEXT("我住%s，在%s做%s。空下来爱%s。"),*PlaceName(C.Home),
            *PlaceName(C.Work),*C.Origin.Job,Interest(C.Interest));
    return AimText(I);
}

FString FCommunity::Request(const FPlan& P)const
{
    if(!Alive(P.Requester))return {};
    const auto& C=People[P.Requester];
    FString Why=P.HeardAt>=0&&P.ToldPlayer&&People[P.HeardAt].LastTalk>=P.IssueAt()?
        Name(P.HeardAt)+TEXT("介绍你来的吧？"):
        C.Confidence>=10?TEXT("咱们是熟人了。"):C.Talks>=2?TEXT("又遇上你了。"):TEXT("正好你在这儿。");
    if(P.Need==ENeed::FareMoney)return Why+FString::Printf(TEXT("车没借到，去见%s还缺车费。能垫%d岛元吗？"),
        *Name(P.Host),Fare);
    if(P.Need==ENeed::ShiftCover)return Why+FString::Printf(TEXT("答应了%s要去%s，店里缺人收尾，能帮我一会儿吗？"),
        *Name(P.Host),*ActivityText(P.What));
    return Why+(P.What==EActivity::Move?TEXT("帮手来不了，柜子我一个人抬不动。能搭把手吗？"):
        TEXT("没人扶着，我没法把工具装回去。肯搭把手吗？"));
}
FString FCommunity::HelpText(const FPlan& P)const
{
    if(P.Need==ENeed::FareMoney)
        return FString::Printf(TEXT("在%s前当面垫付%d岛元"),*ClockText(P.Due()),Fare);
    const TCHAR* Job=P.Need==ENeed::ShiftCover?TEXT("帮忙收尾"):
        P.What==EActivity::Move?TEXT("帮忙搬家"):TEXT("帮忙维修");
    return FString::Printf(TEXT("%s  %s至%s  %s  还需%d分钟"),Job,
        *ClockText(P.StartHelp()),*ClockText(P.Due()),*PlaceName(HelpPlace(P)),
        FMath::Max(0,CoverMinutes-P.Effort));
}
FString FCommunity::Exchange(const FPlan& P,bool Second)const
{
    if(P.Delay>0)return Second?TEXT("收尾拖得久了，怕你白等，我一路跑来的。"):
        P.Announced?TEXT("还好你先来过电话。我留着位子呢。"):TEXT("总算来了。我差点就回去了。");
    if(P.What==EActivity::MakePeace)return Second?TEXT("话说清就好，下次先跟我说一声。"):TEXT("前些天话说重了，对不住。");
    if(P.What==EActivity::Supper)
        return Second?TEXT("那我也沾光了，今天多坐会儿。"):
            P.PlayerArrived?TEXT("说好请你的，今天想吃什么就点。"):TEXT("我还约了那位帮过我的朋友。");
    if(P.What==EActivity::Viewing)return Second?TEXT("窗边还有水印，签之前得让房东修好。"):TEXT("租金比现在便宜，你也帮我看看。");
    if(P.What==EActivity::Move)return Second?TEXT("一二三，先往你那边挪。"):TEXT("幸好你能来，这柜子一个人可搬不动。");
    if(P.What==EActivity::Trial)return Second?TEXT("再少一点盐。要是真开张，我来捧场。"):TEXT("尝一口？这道我想放在招牌上。");
    if(P.What==EActivity::Repair)return Second?TEXT("扶好了，你慢慢来。"):TEXT("劳驾，替我扶住这头。");
    if(P.What==EActivity::Lesson)return Second?TEXT("先做会的，难的留到最后。"):TEXT("下次去考试，这道题得拿下。");
    if(P.What==EActivity::Visit)
    {
        if(P.Why==EReason::Owes)return Second?TEXT("这点忙还惦记着？快进来坐。"):TEXT("一直没顾上来看你，前阵子真是多亏你。");
        if(P.Need==ENeed::FareMoney&&P.Choice==EReason::Fallback)
            return Second?TEXT("走过来也挺快的，改在你家见正好。"):TEXT("车的事先放一放，来，坐会儿吧。");
        return Second?TEXT("进来歇会儿，下回我去找你。"):TEXT("最近还好吗？一直想来看看你。");
    }
    if(P.Driver>=0||P.PaidRide)return Second?TEXT("差点没车，好在还是赶上了。"):TEXT("车的事解决了？那就出发吧。");
    return Second?TEXT("难得都休息，今天不赶时间。"):TEXT("往哪儿走？要不先逛一圈？");
}

FString FCommunity::Report(int I)const
{
    if(!People.IsValidIndex(I))return {};
    const auto& C=People[I];
    return FString::Printf(TEXT("%s · %s　%s　%s　%s"),*Name(I),*C.Origin.Job,
        *Want(I),*AimText(I),*Explain(I));
}
}
