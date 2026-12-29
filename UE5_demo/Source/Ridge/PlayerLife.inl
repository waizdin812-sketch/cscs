// These action clocks use real elapsed time. Sleeping advances the shared island
// only after lying down, never on cancellation or again during the rise.
void FLanwan::StartPose(ARidgePawn& P,int Action,double Seconds,int Bed)
{
    auto& S=Motion;
    if(S.Busy()||!P.Health||World.Driver==Id||Moves.IsEmpty())return;
    S.Hotel=false;S.Action=Action;S.Time=0;S.Committed=false;S.Slept=0;S.RestSeconds=Seconds;
    S.Bed=Bed;S.DamageMark=P.Health;
    S.Origin=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    S.Facing=P.GetActorRotation().Yaw;
    P.GetCharacterMovement()->StopMovementImmediately();
    P.StopJumping();P.ConsumeMovementInputVector();
    if(Seconds>0)CueAt(P,TEXT("Bedding"),S.Origin,.46f);
}
void FLanwan::PlayerFrame(ARidgePawn& P,const float* Data,int Frame,FVector At,double Yaw,bool bAnchorPose)
{
    auto& S=Motion;
    if(!Stand.IsValid())return;
    if(!Data)
    {
        if(S.Visible)Stand->IslandPose(nullptr,0,At,Yaw,false);
        S.Visible=false;
        return;
    }
    const double Now=P.GetWorld()->GetTimeSeconds();
    const bool Refresh=!S.Visible||Now>=S.ShowAt||Now<S.ShowAt-1.;
    S.Visible=true;
    S.Focus=At+FVector(0,0,S.RestSeconds>0?62.:86.);
    S.Look=Yaw+(S.Action>=0?54.:164.);
    if(Refresh)
    {
        S.ShowAt=Now+.026;
        Stand->IslandPose(Data,Frame,At,Yaw,bAnchorPose);
    }
    else Stand->AddActorWorldOffset(At-S.LastFeet);
    S.LastFeet=At;
}
void FLanwan::ShowLife(ARidgePawn& P,APlayerController& PC,float Dt)
{
    auto& S=Motion;
    auto Clear=[&](){PlayerFrame(P,nullptr,0,FVector::ZeroVector,0,false);};
    if(Playing&&!P.Health&&S.Follow&&P.Island.IsValid()&&!Moves.IsEmpty())
    {
        S.RestSeconds=0;S.Action=-1;S.Transfer=0;
        const FVector Ground=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
        PlayerFrame(P,Moves.GetData(),ClipStart[ResidentPose::Dead]+ClipCount[ResidentPose::Dead]-1,Ground,P.GetActorRotation().Yaw,false);
        return;
    }
    if(!Playing||!P.Health||!P.Island.IsValid()||Moves.IsEmpty())
    {
        Clear();S.Action=-1;S.Transfer=0;S.Follow=false;S.RestSeconds=0;return;
    }
    if(Inspect)return;
    if(World.Driver==Id||S.Transfer)return;
    const bool Move=P.GetVelocity().Size2D()>10;
    if(S.Action>=0)
    {
        const bool HurtNow=P.Health<S.DamageMark;
        const bool Cancel=S.Time>0&&(PC.WasInputKeyJustPressed(EKeys::H)||PC.WasInputKeyJustPressed(EKeys::X)
            ||PC.WasInputKeyJustPressed(EKeys::Escape));
        S.Time+=Dt;
        int Clip=S.Action,Frame=0;
        double Duration=0,CommitAt=0;
        FVector At=S.Origin;
        double Direction=S.Facing;
        const float* Data=Moves.GetData();
        bool Anchored=false;
        if(S.RestSeconds>0&&Bedrooms.Beds.IsValidIndex(S.Bed)&&!Bedrooms.Poses.IsEmpty())
        {
            const auto& B=Bedrooms.Beds[S.Bed];
            const int Base=B.Mirror*3;
            At=B.Path.Last();Direction=B.Yaw;Anchored=true;
            const double Down=Bedrooms.Frames[Base]/30.;
            CommitAt=Down+2.;
            Duration=CommitAt+Bedrooms.Frames[Base+2]/30.;
            const int Part=S.Time<Down?0:S.Time<CommitAt?1:2;
            Frame=Bedrooms.Start[Base+Part]+FMath::Clamp(int((S.Time-(Part==0?0.:Part==1?Down:CommitAt))*30.),0,Bedrooms.Frames[Base+Part]-1);
            Data=Bedrooms.Poses.GetData();
        }
        else if(Clip==ResidentPose::Bread&&!MealPoses.IsEmpty())
        {
            Data=MealPoses.GetData();
            const int N=MealPoses.Num()/ResidentPose::Width;
            Frame=FMath::Min(N-1,int(S.Time*30));
            Duration=N/30.;
            if(S.Time-Dt<70./30&&S.Time>=70./30)CueAt(P,TEXT("Bite"),S.Origin,.34f);
        }
        else if(Clip>=100&&Clip<116&&OfficeLength[Clip-100]>0&&!OfficeMoves.IsEmpty())
        {
            Data=OfficeMoves.GetData();
            const int Slot=Clip-100;
            Frame=OfficeStart[Slot]+int(S.Time*16)%OfficeLength[Slot];
            Duration=FMath::Max(4.,OfficeLength[Slot]/16.);
            if(int(S.Time*2)!=int((S.Time-Dt)*2))CueAt(P,Slot?TEXT("Click"):TEXT("HomeType"),At,.14f);
        }
        else
        {
            if(Clip>=ResidentPose::Count)Clip=ResidentPose::Reach;
            const int N=ClipCount[Clip];
            Duration=N/30.;
            CommitAt=Duration*.55;
            Frame=ClipStart[Clip]+FMath::Min(N-1,int(S.Time*30));
        }
        if(!Cancel&&!HurtNow&&!Move&&!S.Committed&&S.RestSeconds>0&&CommitAt>0)
        {
            // Only advance time actually slept. Apply in quarter-hour steps while lying still.
            const double Window=FMath::Min(2.,CommitAt*.45);
            const double Progress=FMath::Clamp((S.Time-CommitAt+Window)/Window,0.,1.);
            const double Total=S.Time>=CommitAt?S.RestSeconds:900.*FMath::FloorToDouble(Progress*S.RestSeconds/900.);
            if(Total>S.Slept)
            {
                const double Span=Total-S.Slept;
                World.Advance(Span);
                auto& R=World.People.FindChecked(Id);
                if(S.Hotel&&S.Slept==0)R.Cash=FMath::Max(0,R.Cash-10);
                R.Energy=IslandActions::Restored(R.Energy,Span/3600.);
                IslandVitals::Sleep(R,float(Span/3600.));
                S.Slept=Total;S.Committed=Total>=S.RestSeconds;
                P.Atmosphere.Simulate(float(Span/24.),R.Position.Z*.01f,true);
                if(S.Committed)
                {
                    CueAt(P,TEXT("RiseBeep"),At,.19f);Store(P);
                    Say(TEXT("睡醒了，体力和精神已恢复"));
                }
            }
        }
        if((Cancel||HurtNow||Move)&&!S.Committed&&S.Slept>0&&S.RestSeconds>0)Store(P);
        if(Cancel||HurtNow||Move||S.Time>=Duration)
        {
            if(S.RestSeconds>0)CueAt(P,TEXT("Bedding"),At,.33f);
            S.RestSeconds=0;S.Bed=-1;S.Action=-1;Clear();
        }
        else PlayerFrame(P,Data,Frame,At,Direction,Anchored);
        return;
    }
    if(!S.Follow||Armed||Panel){Clear();return;}
    const FVector Feet=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    const int Clip=P.bIsCrouched?(Move?ResidentPose::CrouchWalk:ResidentPose::Crouch):
        Move?(S.Run?(P.GetVelocity().Size2D()>570?ResidentPose::Sprint:ResidentPose::Run):ResidentPose::Walk):ResidentPose::Idle;
    const double Pace=Clip==ResidentPose::Sprint?18.:Clip==ResidentPose::Run?8.8455:Clip==ResidentPose::Walk?5.2585:3.;
    S.Stride=FMath::Fmod(S.Stride+Dt*(Move?P.GetVelocity().Size2D()/Pace:30.),double(ClipCount[Clip]));
    PlayerFrame(P,Moves.GetData(),ClipStart[Clip]+int(S.Stride),Feet,P.GetActorRotation().Yaw,false);
}
void FLanwan::LifeInput(ARidgePawn& P,APlayerController& PC)
{
    auto& S=Motion;
    if(S.Busy()||Panel||!P.Health||Inspect||World.Driver==Id)return;
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(Press(EKeys::O))
    {
        S.Follow=!S.Follow;
        Say(S.Follow?TEXT("空手第三人称   O 返回"):TEXT("第一人称"));
    }
    constexpr int Clips[]={ResidentPose::Talk,ResidentPose::Reach,ResidentPose::Pickup,ResidentPose::Repair,
        ResidentPose::SquatCycle,ResidentPose::SeatConversation,ResidentPose::SeatRest,ResidentPose::Cover,
        ResidentPose::RestCycle,100,101,112,ResidentPose::Strike,ResidentPose::Seated,ResidentPose::SeatChat};
    const TCHAR* Labels[]={TEXT("交谈"),TEXT("伸手"),TEXT("拾取"),TEXT("检修"),TEXT("蹲下起身"),TEXT("入座交谈"),
        TEXT("坐下休息"),TEXT("掩护"),TEXT("躺下休息"),TEXT("键盘办公"),TEXT("使用电脑"),TEXT("坐姿交谈"),TEXT("挥拳"),TEXT("坐下"),TEXT("坐着聊天")};
    if(Press(EKeys::Z))
    {
        S.Selected=(S.Selected+1)%UE_ARRAY_COUNT(Clips);
        Say(FString::Printf(TEXT("%s    X 执行或停止    Z 切换"),Labels[S.Selected]));
    }
    if(!Press(EKeys::H)&&!Press(EKeys::X))return;
    if(Armed||P.bIsCrouched||!P.GetCharacterMovement()->IsMovingOnGround())
    {Say(TEXT("请先收起武器并站稳"));return;}
    if(Press(EKeys::X))
    {
        const int Clip=Clips[S.Selected];
        StartPose(P,Clip);
        if(Clip>=100)
        {
            double Best=150.;
            StudioIndex.Nearby(S.Origin,[&](int J){
                const auto* Post=Studios.Find(J);
                if(!Post)return;
                const double Range=FVector::Dist(Post->Feet,S.Origin);
                if(Range>=Best)return;
                if(Rooms.IsValidIndex(J)&&Rooms[J].Figure)return;
                Best=Range;S.Origin=Post->Feet;S.Facing=Post->Heading;
            });
        }
        CueAt(P,Clip==ResidentPose::Repair?TEXT("Clatter0"):Clip==ResidentPose::RestCycle?TEXT("Bedding"):
            Clip==ResidentPose::SeatRest||Clip==ResidentPose::SeatConversation?TEXT("Caster"):TEXT("ZipBag"),S.Origin,.18f);
        return;
    }
    auto& R=World.People.FindChecked(Id);
    int Bed=-1;
    double Best=160.;
    const FVector Feet=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    for(int I:Bedrooms.Nearby)
    {
        const auto& B=Bedrooms.Beds[I];
        if(B.Figure||B.Path.IsEmpty())continue;
        const double Dist=FVector::Dist(B.Path.Last(),Feet);
        if(Dist>=Best||FMath::Abs(B.Path.Last().Z-Feet.Z)>70.)continue;
        FCollisionQueryParams Check(NAME_None,false,&P);
        if(P.GetWorld()->LineTraceTestByChannel(Feet+FVector(0,0,100),B.Path.Last()+FVector(0,0,100),ECC_WorldStatic,Check))continue;
        Best=Dist;Bed=I;
    }
    const bool Hotel=Bed<0&&Doors.IsValidIndex(1)&&FVector::Dist2D(Feet,Doors[1])<1150;
    if(Hotel&&R.Cash<10){Say(TEXT("云顶大厦休息需要 10 岛元"));return;}

    StartPose(P,ResidentPose::RestCycle,Bed>=0?6.*3600.:Hotel?7200.:3600.,Bed);
    S.Hotel=Hotel;
    Say(Bed>=0?TEXT("睡 6 小时   H 取消"):Hotel?TEXT("云顶休息 2 小时   H 取消"):TEXT("就地休息 1 小时   H 取消"));
}

