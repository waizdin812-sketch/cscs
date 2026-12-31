// Conversations and the player's address book only expose direct conversations,
// witnessed meetings and personal invitations. No global job or reputation feed.
void FLanwan::SocialSound(ARidgePawn& P,const TCHAR* Sound,int I)
{
    FVector At=P.Eye->GetComponentLocation();
    const int Key=World.Community.Key(I);
    if(I>=0)
        if(const auto* Voice=Locals.FindByPredicate([Key](const FIslandLocal& A){return A.Key==Key;}))
            At=Voice->Feet+FVector(0,0,138);
    CueAt(P,Sound,At,I<0?.36f:.43f,1.f,1170.f);
}

void FLanwan::Chat(ARidgePawn& P,int Key)
{
    auto& Life=World.Community;
    const int I=Life.Index(Key);
    if(!Life.Alive(I)||Fear.FindRef(Key)>World.Time)return;
    ChatPage=TalkingTo==I&&World.Time<ChatEnd?(ChatPage+1)%6:0;
    PendingTask=ChatPage==0?ConversationTask(Key):-1;
    TalkingTo=I;SpeechStarted=World.Time;ChatEnd=World.Time+305;
    Notes=false;OfferEnd=0;Guest=-1;AnswerBy=0;
    Hail.Add(Key,ChatEnd);
    if(Street.IsValidIndex(Key))Street[Key].ChatUntil=ChatEnd;
    Life.Know(I);
    NoteIndex=0;
    const auto* Meeting=Life.Booking(I);
    SocialSound(P,*FString::Printf(TEXT("Talk%d"),(Key+ChatPage)%4),I);
    if(Meeting&&Meeting->Requester==I&&Meeting->Open(Life.Minute)&&Life.CanAsk(I)&&!ChatPage)
    {
        PendingTask=-1;
        SocialSound(P,TEXT("LifeNote"),-1);
    }
}

bool FLanwan::Reply(ARidgePawn& P,bool Yes)
{
    auto& Life=World.Community;
    int I=TalkingTo;
    const auto* Booking=Life.Booking(I);
    if(!Booking||ChatEnd<=World.Time||Life.Key(I)!=Listener||!Life.CanAsk(I)||
       Booking->Reply!=Neighbours::EReply::Offered||Fear.FindRef(Listener)>World.Time)return false;
    auto& Account=World.People.FindChecked(Id);
    if(!Life.Answer(I,Yes,Account.Cash))
    {
        Say(Booking->Need==Neighbours::ENeed::FareMoney?TEXT("随身的岛元不够"):TEXT("现在答应也赶不上了"));
        SocialSound(P,TEXT("LifeDecline"),-1);
        return true;
    }
    if(!Yes)Say(TEXT("已经婉拒，对方会另想办法。"));
    else if(Booking->Reply==Neighbours::EReply::Done)
        Say(FString::Printf(TEXT("已垫车费。%s请你第%d天吃饭，按 I 看地址。"),*Life.Name(I),Life.People[I].NextSupper+1));
    else
    {
        Say(TEXT("已答应。到约定地点，留在对方身边一起干活。"));
        if(Booking->Need==Neighbours::ENeed::ExtraHands&&
           FVector::DistSquared(P.GetActorLocation(),Life.HelpPoint(*Booking))>=405.*405.)
            Navigate(FVector2D(Life.HelpPoint(*Booking)),0);
    }
    SocialSound(P,Yes?TEXT("LifeAgree"):TEXT("LifeDecline"),-1);
    if(Yes&&Booking->Reply==Neighbours::EReply::Done)GiveCard(Life.Key(I));
    ChatEnd=0;NoteIndex=0;Store(P);
    return true;
}

void FLanwan::HelpTick(ARidgePawn& P)
{
    using Neighbours::EActivity;
    auto& Life=World.Community;
    int Passed=Life.Minute-LastWorkMinute;
    LastWorkMinute=Life.Minute;
    const bool CanMove=!Panel&&!InCar()&&P.Health>0;
    if(!CanMove)return;
    auto Close=[&](FVector Feet)
    {
        if(FVector::DistSquared(P.GetActorLocation(),Feet)>405.*405.)return false;
        return !P.GetWorld()->LineTraceTestByChannel(P.Eye->GetComponentLocation(),
            Feet+FVector(0,0,122),ECC_Visibility,FCollisionQueryParams(NAME_None,false,&P));
    };
    for(const auto& Entry:Guests)
    {
        if(!Entry.Value.Figure)continue;
        int I=Life.Index(Entry.Key);
        const auto* Plan=Life.Booking(I);
        if(!Plan||Plan->Host!=I||Plan->What!=EActivity::Supper||Plan->PlayerArrived)continue;
        if(Close(Entry.Value.Feet)&&Life.Attend(I))
        {
            Say(Life.Name(I)+TEXT("   你来了，今天我请客。"));
            SocialSound(P,TEXT("Crockery"),I);
            ChatPage=0;PendingTask=-1;TalkingTo=I;SpeechStarted=World.Time;ChatEnd=World.Time+218;
        }
    }
    if(Passed!=1||!Life.Plans.IsValidIndex(Life.Taken))return;
    const auto& Plan=Life.Plans[Life.Taken];
    if(!Life.NeedsHands(Plan))return;
    const int I=Plan.Requester;
    const int Key=Life.Key(I);
    if(Fear.FindRef(Key)>World.Time)return;
    for(const auto& NearbyPerson:Locals)
    {
        if(NearbyPerson.Key!=Key||!Close(NearbyPerson.Feet))continue;
        if(Plan.Need==Neighbours::ENeed::ExtraHands)
        {
            if(!Guests.Contains(Key)||FVector::Dist2D(NearbyPerson.Feet,Life.HelpPoint(Plan))>430)continue;
        }
        else if(!Life.CanServe(Key))continue;
        if(Navigating&&Plan.Need==Neighbours::ENeed::ExtraHands&&!TargetDoor&&
           FVector2D::DistSquared(Goal,FVector2D(Life.HelpPoint(Plan)))<1.)
        {
            Navigating=false;Path.Reset();++Generation;
        }
        if(Plan.Effort%4==0)
        {
            const TCHAR* Action=Plan.Need==Neighbours::ENeed::ShiftCover?TEXT("Keys"):
                Plan.What==EActivity::Move?(Plan.Effort==0?TEXT("BagDrop"):TEXT("PaperSlide")):TEXT("Tools");
            SocialSound(P,Action,I);
        }
        if(Life.WorkWithPlayer(true,Passed))
        {
            Say(FString::Printf(TEXT("%s   这回多亏你了。第%d天我请客，按 I 看地址。"),
                *Life.Name(I),Life.People[I].NextSupper+1));
            GiveCard(Key);
            NoteIndex=0;SocialSound(P,TEXT("LifeAgree"),-1);
            Store(P);
        }
        break;
    }
}

void FLanwan::FollowNote()
{
    const auto& Life=World.Community;
    if(!Life.Mail.IsValidIndex(NoteIndex))return;
    const auto& N=Life.Mail[Life.Mail.Num()-1-NoteIndex];
    const auto* V=Life.Site(N.Place);
    if(!V)return;
    FVector Target=V->Point;
    if(auto* Plan=Life.Booking(N.Person);Plan&&Plan->Place==N.Place&&N.Begin==Plan->Begin)
        Target=Life.Spot(*Plan);
    Navigate(FVector2D(Target),V->Door);
    Notes=false;
    Say(TEXT("已标记   ")+V->Name);
}

void FLanwan::EndConversation()
{
    Hail.Remove(Listener);
    if(Street.IsValidIndex(Listener))Street[Listener].ChatUntil=World.Time+24;
    PendingTask=-1;TalkingTo=-1;ChatEnd=0;ChatPage=0;OfferEnd=0;SpeechStarted=-1;
}

void FLanwan::NeighbourInput(ARidgePawn& P,APlayerController& PC,bool ConfirmOffer)
{
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    if(OfferEnd>World.Time&&OfferFrom==Listener)
    {
        if(Press(EKeys::N)){EndConversation();Say(TEXT("已拒绝任务"));}
        else if(ConfirmOffer){AcceptTask();EndConversation();Store(P);}
        return;
    }
    if(Press(EKeys::N)&&ChatEnd>World.Time&&TalkingTo>=0&&World.Community.Key(TalkingTo)==Listener)
    {
        if(PendingTask<0&&Reply(P,false))return;
        EndConversation();
        return;
    }
    if(Press(EKeys::I))
    {
        Notes=!Notes;NoteIndex=0;ChatEnd=0;
        SocialSound(P,TEXT("LifePaper"),-1);
    }
    if(Notes)
    {
        if(Press(EKeys::Left)||Press(EKeys::Right))
        {
            NoteIndex=FMath::Clamp(NoteIndex+(Press(EKeys::Left)?1:-1),0,FMath::Max(0,World.Community.Mail.Num()-1));
            SocialSound(P,TEXT("LifePaper"),-1);
        }
        if(Press(EKeys::Enter))
        {
            FollowNote();
            SocialSound(P,TEXT("LifeNote"),-1);
        }
    }
    if((Press(EKeys::Y)||Press(EKeys::N))&&Reply(P,Press(EKeys::Y)))return;
    Visit(P,Press(EKeys::U),Press(EKeys::Y),Press(EKeys::N));
}

FString FLanwan::Notebook(int Line)const
{
    using Neighbours::EMemory;
    const auto& Life=World.Community;
    if(!Life.Mail.IsValidIndex(NoteIndex))
    {
        if(Line==0)return TEXT("街坊来信");
        if(Line==1)return TEXT("还没有约定。遇到熟人，按 F 停下来聊聊。");
        return {};
    }
    const auto& N=Life.Mail[Life.Mail.Num()-1-NoteIndex];
    FString Who=Life.Name(N.Person);
    const auto* P=Life.Booking(N.Person);
    const bool Current=P&&N.Begin==P->Begin;
    if(Line==0)return FString::Printf(TEXT("%s    %s   /   %d  共%d条"),
        *Who,*Life.DayTime(N.Sent),NoteIndex+1,Life.Mail.Num());
    if(Line==1)
    {
        if(N.What==EMemory::Told)return Life.Name(N.Other)+TEXT("介绍我去找")+Who+TEXT("，问问")+Life.ActivityText(N.Activity)+TEXT("的事。");
        if(N.What==EMemory::Helped)return Who+TEXT("想请我吃饭，谢谢我上次帮忙。");
        if(N.What==EMemory::Shared)return TEXT("我和")+Who+TEXT("一起吃了饭。");
        if(N.What==EMemory::PlayerMissed)return TEXT("我没赶上，答应的事没做到。");
        if(N.What==EMemory::Postponed)return TEXT("事情有变，这次约定取消了。");
        if(N.What==EMemory::TurnedDown)return TEXT("我婉拒了。对方打算另想办法。");
        if(N.What==EMemory::Accepted)return TEXT("我答应了帮忙。");
        if(N.Activity==Neighbours::EActivity::Supper)
            return N.Other>=0?Who+TEXT("约我吃饭，")+Life.Name(N.Other)+TEXT("也会来。"):Who+TEXT("约我吃饭。");
        return Who+TEXT("问我能不能帮忙")+Life.ActivityText(N.Activity)+TEXT("。");
    }
    if(Line==2)
    {
        if(Current&&P->Requester==N.Person&&(P->Open(Life.Minute)||P->Reply==Neighbours::EReply::Yes))
            return Life.HelpText(*P);
        return Life.DayTime(N.Begin)+TEXT("    ")+Life.PlaceName(N.Place);
    }
    if(Line==3)
    {
        if(N.What==EMemory::Helped&&Life.Minute>=N.Begin+70)return TEXT("这次饭局已经结束。");
        if(Current&&P->Requester==N.Person&&P->Reply==Neighbours::EReply::Done)return TEXT("已经帮上忙了。");
        if(N.What==EMemory::Told||N.What==EMemory::Accepted||
            (N.What==EMemory::Invite&&N.Activity!=Neighbours::EActivity::Supper))
        {
            if(!Current||Life.Minute>=P->Due())return TEXT("这件事的时间已经过了。");
            if(P->Reply==Neighbours::EReply::No)return TEXT("已经婉拒。");
            if(N.What==EMemory::Told)return TEXT("这是熟人告诉我的地址。");
            return TEXT("到场后靠近对方，别让人家白等。");
        }
    }
    return {};
}

FString FLanwan::SocialHint(int Key)const
{
    const auto& Life=World.Community;
    const int I=Life.Index(Key);
    auto* P=Life.Booking(I);
    if(P&&P->Requester==I&&P->Open(Life.Minute)&&Life.CanAsk(I))return TEXT("F   问问有什么难处");
    if(Life.Alive(I)&&Life.People[I].LeadUntil>Life.Minute)return TEXT("F   打听街坊的近况");
    return TEXT("F   交谈       I   街坊来信");
}

FString FLanwan::Speech(int Line)const
{
    using Neighbours::EReply;
    const auto& Life=World.Community;
    const int I=TalkingTo;
    if(!Life.Alive(I))return {};
    const auto& C=Life.People[I];
    const auto* P=Life.Booking(I);
    const bool Ask=P&&P->Requester==I&&P->Reply==EReply::Offered&&Life.CanAsk(I);
    if(Line==0)
    {
        const TCHAR* Topics[]={TEXT("今天"),TEXT("缘由"),TEXT("近况"),TEXT("上回的事"),TEXT("熟人"),TEXT("平日生活")};
        // The ID is for life. Beds, desks, schedules and saves all refer to it.
        return Life.Name(I)+FString::Printf(TEXT("  编号%06d    /    "),C.Persistent)+C.Origin.Job+TEXT("     ")+(Ask&&!ChatPage?TEXT("想请你帮忙"):Topics[ChatPage]);
    }
    if(Line==1)return Ask&&!ChatPage?Life.Request(*P):Life.Speak(I,ChatPage);
    if(Line==2)
    {
        if(Ask)return Life.HelpText(*P);
        if(C.AvoidPlayerUntil>Life.Minute)return {};
        if(ChatPage==5)return Life.DayPlan(I);
        if(!ChatPage&&P&&P->What==Neighbours::EActivity::Supper&&P->PlayerArrived)
            return Life.AimText(I);
        if(!ChatPage&&C.NextSupper>=0)return FString::Printf(TEXT("第%d天 19:30 在%s碰头，别忘了。"),
            C.NextSupper+1,*Life.PlaceName(C.SupperSite));
        if(!ChatPage&&C.LeadUntil>Life.Minute&&Life.Alive(C.Lead))
            return Life.Speak(I,2);
        if(!ChatPage&&C.LastPlayer>=0)return Life.AimText(I);
        if(!ChatPage)return Life.Explain(I);
        if(ChatPage==2&&C.LeadUntil<=Life.Minute)return Life.AimText(I);
        if(ChatPage==3&&C.LastPlayer>=0)return Life.RecallText(I,C.PlayerMemory);
    }
    if(Line==3&&PendingTask>=0)return TEXT("F   听任务        N   停止互动");
    if(Line==3)
        return Ask?TEXT("Y   答应      N   婉拒      F   继续聊"):TEXT("F   再聊几句        N   停止互动");
    return {};
}
