// These action clocks use real elapsed time. Sleeping advances the shared island
// only after lying down, never on cancellation or again during the rise.
bool FLanwan::CanUseBed(const ARidgePawn& P,int Index)const
{
    if(!Bedrooms.Beds.IsValidIndex(Index)||Bedrooms.Poses.IsEmpty())return false;
    const auto& Site=Bedrooms.Beds[Index];
    if(Site.Figure||Site.Phase>=0||Site.Path.IsEmpty())return false;
    const FVector Feet=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    const FVector Anchor=Site.Path.Last();
    if(FVector::DistSquared(Feet,Anchor)>=160.*160.||FMath::Abs(Anchor.Z-Feet.Z)>70.)return false;
    const FVector Lift(0,0,100);
    return !P.GetWorld()->LineTraceTestByChannel(Feet+Lift,Anchor+Lift,ECC_Visibility,
        FCollisionQueryParams(NAME_None,false,&P));
}

void FLanwan::StartPose(ARidgePawn& P,int Action,double Seconds,int Bed)
{
    auto& S=Motion;
    if(S.Busy()||!P.Health||World.Driver==Id||Moves.IsEmpty())return;
    if((Seconds>0||Action==ResidentPose::RestCycle)&&!CanUseBed(P,Bed))return;
    S.Action=Action;S.Time=0;S.Committed=false;S.Slept=0;S.RestSeconds=Seconds;
    S.AtDesk=false;S.BedTrack={};
    S.Bed=Bed;S.DamageMark=P.Health;
    S.Origin=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    S.Facing=P.GetActorRotation().Yaw;
    P.GetCharacterMovement()->StopMovementImmediately();
    P.StopJumping();P.ConsumeMovementInputVector();
    if(Seconds>0)CueAt(P,TEXT("Bedding"),S.Origin,.46f);
}

namespace IslandActions
{
// ResidentDaily, OfficeMotion and BedMotion store skinning matrices, so
// sample an eye point in bind space, not the translation of the head joint.
// The world meshes swap forward and lateral axes. The capsule stays put.
inline FVector LifeHead(const float* Data,int Frame)
{
    const float* Head=Data+Frame*ResidentPose::Width+2*12;
    auto Coordinate=[&](int Row){return 6.*Head[Row+1]+158.*Head[Row+2]+Head[Row+3];};
    return FVector(Coordinate(4),Coordinate(0),Coordinate(8));
}
inline void LifeView(UCameraComponent& Eye,const FPlayer& State,const FRotator& Control,
    const FVector& Base,double Heading,FVector Head)
{
    const EHands Cue=State.Hands.Cue;
    const bool Low=Cue==EHands::Squat;
    const bool Rest=Cue==EHands::Sleep;
    const bool Office=Cue==EHands::Type||Cue==EHands::Computer;
    const bool Chair=Cue==EHands::Sit||Cue==EHands::SeatedRest||Cue==EHands::SeatedTalk;
    if(!Low&&!Rest&&!Office&&!Chair)return;
    const double Span=State.Hands.Duration;
    const double Time=State.Time;
    const double Ramp=FMath::Min(Span*.27,Rest?.86:Office?.62:.49);
    const double Weight=FMath::SmoothStep(0.,Ramp,Time)*FMath::SmoothStep(0.,Ramp,Span-Time);
    double Pitch=Low?-23.:Office?-24.:Cue==EHands::SeatedTalk?-12.:-19.;
    double Yaw=Heading,Roll=0.;
    if(Rest)
    {
        const auto& Bed=State.BedTrack;
        const double Lying=Bed.Recline();
        Yaw-=90.*Bed.Side*Bed.Turn();
        Pitch=-20.+72.*Lying;
        Roll=Bed.Side*(2.6*Lying+4.5*FMath::Sin(PI*Lying));
    }
    else if(!State.AtDesk)
    {
        Head.X=Low?(Head.X-10.)*.7:Head.X*.25;
        Head.Y*=.38;
        Yaw=Control.Yaw;
    }
    const FVector Target=Base+FRotator(0,Heading,0).RotateVector(Head);
    const FQuat Look=FRotator(Pitch,Yaw,Roll).Quaternion();
    Eye.bUsePawnControlRotation=false;
    Eye.SetWorldLocationAndRotation(FMath::Lerp(Eye.GetComponentLocation(),Target,Weight),
        FQuat::Slerp(Control.Quaternion(),Look,Weight));
}
}

void FLanwan::PlayerFrame(ARidgePawn& P,const float* Data,int Frame,FVector At,double Yaw,bool bAnchorPose)
{
    auto& S=Motion;
    if(!Stand.IsValid())return;
    if(!Data||S.FirstPerson())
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
    if(P.Island.IsValid()&&(P.Island->OnTrain()||P.Island->OnScenicRide())){Clear();return;}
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
        const bool Cancel=(S.RestSeconds>0&&!CanUseBed(P,S.Bed))||
            (S.Time>0&&((S.RestSeconds>0&&PC.WasInputKeyJustPressed(EKeys::F))||PC.WasInputKeyJustPressed(EKeys::X)
            ||PC.WasInputKeyJustPressed(EKeys::Escape)));
        S.Time+=Dt;
        int Clip=S.Action,Frame=0;
        double Duration=0,CommitAt=0;
        FVector At=S.Origin;
        double Direction=S.Facing;
        const float* Data=Moves.GetData();
        int NextFrame=0;
        double Subframe=0.;
        auto Sample=[&](double Tick,int Start,int Count)
        {
            const double Local=FMath::Clamp(Tick,0.,double(Count-1));
            Frame=Start+int(Local);
            NextFrame=FMath::Min(Frame+1,Start+Count-1);
            Subframe=FMath::Frac(Local);
        };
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
            S.BedTrack.Sample(S.Time,Down,CommitAt,Duration,B.Mirror);
            Sample((S.Time-(Part==0?0.:Part==1?Down:CommitAt))*30.,Bedrooms.Start[Base+Part],Bedrooms.Frames[Base+Part]);
            Data=Bedrooms.Poses.GetData();
        }
        else if(Clip==ResidentPose::Bread&&!MealPoses.IsEmpty())
        {
            Data=MealPoses.GetData();
            const int N=MealPoses.Num()/ResidentPose::Width;
            Sample(S.Time*30.,0,N);
            Duration=N/30.;
            if(S.Time-Dt<70./30&&S.Time>=70./30)CueAt(P,TEXT("Bite"),S.Origin,.34f);
        }
        else if(Clip>=100&&Clip<116&&OfficeLength[Clip-100]>0&&!OfficeMoves.IsEmpty())
        {
            Data=OfficeMoves.GetData();
            const int Slot=Clip-100;
            Sample(FMath::Fmod(S.Time*16.,double(OfficeLength[Slot])),OfficeStart[Slot],OfficeLength[Slot]);
            Duration=FMath::Max(4.,OfficeLength[Slot]/16.);
            if(!Cancel&&!HurtNow&&!Move)
                for(const auto& Stroke:IslandActions::Strokes(IslandActions::LifeGesture(Clip)))
                    if(S.Time-Dt<Stroke.Time&&S.Time>=Stroke.Time)
                    {
                        CueAt(P,TEXT("Click"),At+FVector(0,0,78),Slot?.14f:.10f,Slot?1.f:1.38f);
                        break;
                    }
        }
        else
        {
            if(Clip>=ResidentPose::Count)Clip=ResidentPose::Reach;
            const int N=ClipCount[Clip];
            Duration=N/30.;
            CommitAt=Duration*.55;
            Sample(S.Time*30.,ClipStart[Clip],N);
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
            if(S.FirstPerson())S.Hands.Clear();
            if(S.RestSeconds>0)CueAt(P,TEXT("Bedding"),At,.33f);
            S.RestSeconds=0;S.Bed=-1;S.Action=-1;Clear();
        }
        else
        {
            if(S.FirstPerson())
            {
                const auto Gesture=IslandActions::LifeGesture(S.Action);
                if(S.Time<=Dt||S.Hands.Cue!=Gesture)S.Hands.Play(Gesture,Duration,S.Action==ResidentPose::Bread?1:-1);
                S.Hands.Elapsed=S.Time;
                const FVector Head=FMath::Lerp(IslandActions::LifeHead(Data,Frame),
                    IslandActions::LifeHead(Data,NextFrame),Subframe);
                IslandActions::LifeView(*P.Eye,S,PC.GetControlRotation(),At,Direction,Head);
            }
            PlayerFrame(P,Data,Frame,At,Direction,Anchored);
        }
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
void FLanwan::LifeInput(ARidgePawn& P,APlayerController& PC,const IslandActions::FUseTarget& Target)
{
    auto& S=Motion;
    if(S.Busy()||Panel||!P.Health||Inspect||World.Driver==Id)return;
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(Press(EKeys::O))
    {
        S.Follow=!S.Follow;
        Say(S.Follow?TEXT("空手第三人称   O 返回"):TEXT("第一人称"));
    }
    using IslandActions::LifeChoices;
    if(Press(EKeys::Z))
    {
        S.Selected=(S.Selected+1)%UE_ARRAY_COUNT(LifeChoices);
        Say(FString::Printf(TEXT("%s    X 执行或停止    Z 切换"),LifeChoices[S.Selected].Label));
    }
    if(Target.Kind!=IslandActions::EUse::Rest&&!Press(EKeys::X))return;
    if(Armed||P.bIsCrouched||!P.GetCharacterMovement()->IsMovingOnGround())
    {Say(TEXT("请先收起武器并站稳"));return;}
    if(Target.Kind!=IslandActions::EUse::Rest)
    {
        const int Clip=LifeChoices[S.Selected].Clip;
        if(Clip==ResidentPose::RestCycle){Say(TEXT("请靠近空床，按 F 睡觉"));return;}
        StartPose(P,Clip);
        if(S.Action!=Clip)return;
        if(Clip>=100)
        {
            double Best=150.;
            const FVector Feet=S.Origin;
            auto TrySeat=[&](const FVector& Seat,float Yaw)
            {
                const double Range=FVector::Dist(Seat,Feet);
                if(Range>=Best||FMath::Abs(Seat.Z-Feet.Z)>55.)return;
                const FVector Lift(0,0,128);
                if(P.GetWorld()->LineTraceTestByChannel(Feet+Lift,Seat+Lift,ECC_Visibility,
                    FCollisionQueryParams(NAME_None,false,&P)))return;
                Best=Range;S.Origin=Seat;S.Facing=Yaw;S.AtDesk=true;
            };
            // Prefurnished maps keep keyboard and mouse stations in the
            // room directory. Ignore standing counters and non-computer jobs.
            RoomIndex.Nearby(Feet,[&](int J){
                if(!Rooms.IsValidIndex(J))return;
                const auto& Room=Rooms[J];
                if(Room.Role!=1||Room.Activity<0||Room.Activity>1||Room.OnGuard)return;
                if(Room.Figure&&(Room.AtDesk||FVector::DistSquared(Room.Feet,Room.A)<80.*80.))return;
                TrySeat(Room.A,Room.StationYaw);
            });
            StudioIndex.Nearby(Feet,[&](int J){
                const auto* Post=Studios.Find(J);
                if(!Post)return;
                // Studios are keyed by community person index. The visible
                // occupant is a guest at this second address, not Rooms[J].
                if(!World.Community.People.IsValidIndex(J))return;
                const auto* Occupant=Guests.Find(World.Community.People[J].Origin.Key);
                if(Occupant&&Occupant->Figure&&FVector::DistSquared(Occupant->Feet,Post->Feet)<80.*80.)return;
                TrySeat(Post->Feet,Post->Heading);
            });
        }
        CueAt(P,Clip==ResidentPose::Repair?TEXT("Clatter0"):
            S.AtDesk||Clip==ResidentPose::SeatRest||Clip==ResidentPose::SeatConversation?TEXT("Caster"):TEXT("ZipBag"),S.Origin,.18f);
        return;
    }
    const int Bed=Target.Index;
    StartPose(P,ResidentPose::RestCycle,6.*3600.,Bed);
    if(S.RestSeconds>0)Say(TEXT("睡 6 小时   F 起床"));
}

