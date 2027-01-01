// These action clocks use real elapsed time. Sleeping advances the shared island
// only after lying down, never on cancellation or again during the rise.
bool FLanwan::CanUseBed(const ARidgePawn& P,int Index)const
{
    if(!Bedrooms.Beds.IsValidIndex(Index)||Bedrooms.Poses.IsEmpty())return false;
    const auto& Site=Bedrooms.Beds[Index];
    if(Site.Figure||Site.Phase>=0||Site.Path.IsEmpty())return false;
    if(Site.GuestRoom)
    {
        const auto* Booking=World.Reservations.Find(Id);
        if(!Booking||!Booking->Holds(Site.GuestRoom,World.Time))return false;
    }
    const FVector Feet=P.GetActorLocation()-FVector(0,0,P.GetSimpleCollisionHalfHeight());
    const FVector PathEnd=Site.Path.Last();
    if(FVector::DistSquared(Feet,PathEnd)>=160.*160.||FMath::Abs(PathEnd.Z-Feet.Z)>70.)return false;
    const FVector Lift(0,0,100);
    return !P.GetWorld()->LineTraceTestByChannel(Feet+Lift,PathEnd+Lift,ECC_Visibility,
        FCollisionQueryParams(NAME_None,false,&P));
}

void FLanwan::StartPose(ARidgePawn& P,int Action,double Seconds,int Bed)
{
    auto& S=Motion;
    if(S.Busy()||!P.Health||InCar()||Moves.IsEmpty())return;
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

void FLanwan::PlayerFrame(ARidgePawn& P,const float* Data,int Frame,FVector At,double Yaw,bool bAnchorPose,bool bOperatorFrame)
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
        Stand->IslandPose(Data,Frame,At,Yaw,bAnchorPose,bOperatorFrame);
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
        int32 DeadFrame=0;
        const float* Sample=P.Island->OperatorFrame(FAdventurerPose::Fallen(60.),DeadFrame);
        PlayerFrame(P,Sample,DeadFrame,Ground,P.GetActorRotation().Yaw,false,true);
        return;
    }
    if(!Playing||!P.Health||!P.Island.IsValid()||Moves.IsEmpty())
    {
        Clear();S.Action=-1;S.Transfer=0;S.Follow=false;S.RestSeconds=0;return;
    }
    if(Inspect)return;
    if(InCar()||S.Transfer)return;
    const bool Move=P.GetVelocity().Size2D()>10;
    if(S.Action>=0)
    {
        const bool HurtNow=S.RestSeconds<=0&&P.Health<S.DamageMark;
        // Update consumes F during sleep. A second press while lying down
        // can also cancel before the accelerated clock has started.
        const bool Cancel=S.RestSeconds>0?
            (!CanUseBed(P,S.Bed)||(S.Time>0&&!S.Committed&&PC.WasInputKeyJustPressed(EKeys::F))):
            (S.Time>0&&(PC.WasInputKeyJustPressed(EKeys::X)||PC.WasInputKeyJustPressed(EKeys::Escape)));
        S.Time+=Dt;
        int Clip=S.Action,Frame=0;
        double Duration=0;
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
            const double RiseAt=Down+2.;
            Duration=RiseAt+Bedrooms.Frames[Base+2]/30.;
            if(S.Committed&&S.Time<RiseAt)
            {
                S.Time=RiseAt;
                if(S.Slept>=S.RestSeconds)CueAt(P,TEXT("RiseBeep"),At,.19f);
                Store(P);
            }
            // Keep camera and hand clocks inside the reclined segment.
            // Play the breathing clip back and forth without replaying entry.
            if(!S.Committed)S.Time=FMath::Min(S.Time,Down+1.);
            const int Part=S.Time<Down?0:S.Committed?2:1;
            S.BedTrack.Sample(S.Time,Down,RiseAt,Duration,B.Mirror);
            const int Count=Bedrooms.Frames[Base+Part];
            const double Tick=Part==1?(Count-1)*(.5-.5*FMath::Cos(S.Slept*PI/480.)):
                (S.Time-(Part==0?0.:RiseAt))*30.;
            Sample(Tick,Bedrooms.Start[Base+Part],Count);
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
            Sample(S.Time*30.,ClipStart[Clip],N);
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
    const double Speed=P.GetVelocity().Size2D();
    const bool Sprinting=S.Run&&Speed>570.;
    FAdventurerPose NativePose;
    NativePose.Action=P.bIsCrouched?(Move?TEXT("Unarmed.CrouchWalk"):TEXT("Unarmed.Crouch")):
        Move?(S.Run?(Sprinting?TEXT("Unarmed.Sprint"):TEXT("Unarmed.Run")):TEXT("Unarmed.Walk")):TEXT("Unarmed.Idle");
    if(Move)
    {
        const double StepLength=FAdventurerPose::Travel(false,S.Run,Sprinting,P.bIsCrouched);
        S.Stride=FMath::Fmod(S.Stride+Dt*Speed/StepLength,1.);
        NativePose.Phase=S.Stride;
    }
    else NativePose.Seconds=P.GetWorld()->GetTimeSeconds();
    int32 NativeFrame=0;
    const float* Palette=P.Island->OperatorFrame(NativePose,NativeFrame);
    PlayerFrame(P,Palette,NativeFrame,Feet,P.GetActorRotation().Yaw,false,true);
}
void FLanwan::LifeInput(ARidgePawn& P,APlayerController& PC,const IslandActions::FUseTarget& Target)
{
    auto& S=Motion;
    if(S.Busy()||Panel||!P.Health||Inspect||InCar())return;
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
    double RestBudget=IslandVitals::SleepHours*3600.;
    if(Bedrooms.Beds.IsValidIndex(Bed)&&Bedrooms.Beds[Bed].GuestRoom)
    {
        const auto* Booking=World.Reservations.Find(Id);
        if(!Booking||Booking->Departure<=World.Time)return;
        RestBudget=FMath::Min(RestBudget,Booking->Departure-World.Time);
    }
    StartPose(P,ResidentPose::RestCycle,RestBudget,Bed);
    if(S.RestSeconds>0)Say(TEXT("睡觉   10x   F 起床"));
}

