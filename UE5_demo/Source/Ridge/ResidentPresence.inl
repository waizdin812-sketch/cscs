// One resident, one body. Beds, desks, meetings, streets and cars each have
// their own controller, and used to create and destroy bodies independently.
// Now a controller hands a body over when it is done with it. If somebody can
// see that body it walks to its next place, or in through a door, and is only
// put away once it is out of sight. Nobody is created in plain view either.
namespace Presence
{
constexpr double Adopt=48.;         // A controller takes over without a jump.
constexpr double RemainsKept=86400.;
constexpr int RemainsMost=96;
// Police and suspects reuse their slots, a resident's ID is for life.
static bool Reused(int Key){return Key>=10010&&Key<20000;}
}

bool FLanwan::Observed(const ARidgePawn& P,const FVector& Feet,double Horizon)const
{
    const auto* Scene=P.GetWorld();
    if(!Scene||!P.Eye||Scene->GetTimeSeconds()<PresenceGrace)return false;
    const FVector Eye=P.Eye->GetComponentLocation(),To=Feet+FVector(0,0,100)-Eye;
    const double Range=To.Size();
    if(Range>Horizon)return false;
    // Turning round for a moment does not give people leave to vanish.
    if(Range>4500.)
    {
        const double Half=FMath::DegreesToRadians(FMath::Min(85.,P.Eye->FieldOfView*.5+9.));
        if((To|P.GetControlRotation().Vector())<Range*FMath::Cos(Half))return false;
    }
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    for(double Height:{165.,95.,30.})
        if(!Scene->LineTraceTestByChannel(Eye,Feet+FVector(0,0,Height),ECC_Visibility,Query))return true;
    // A shoulder past the door frame is enough to notice somebody.
    const FVector Side=FVector(-To.Y,To.X,0).GetSafeNormal()*34.;
    for(double Sign:{1.,-1.})for(double Height:{135.,70.})
        if(!Scene->LineTraceTestByChannel(Eye,Feet+Side*Sign+FVector(0,0,Height),ECC_Visibility,Query))return true;
    return false;
}

// Called at the top of the frame. Travelling by metro, waking up or loading an
// island presents a new scene, which may be populated at once.
void FLanwan::PresenceClock(ARidgePawn& P)
{
    const FVector Here=P.GetActorLocation();
    const double Real=P.GetWorld()->GetTimeSeconds();
    const bool Jump=FVector::DistSquared(Here,PresenceAt)>3000.*3000.||
        FMath::Abs(World.Time-PresenceTime)>240.||Real<PresenceGrace-3.;
    PresenceAt=Here;PresenceTime=World.Time;
    if(!Jump)return;
    PresenceGrace=Real+2.4;
    for(auto& Row:Traces)if(Row.Value.Figure)
        P.Island->StreetPose(Row.Value.Figure,FString(),Row.Value.Feet,0,nullptr,0,false);
    Traces.Reset();
}

void FLanwan::Leave(ARidgePawn& P,int Key,TSharedPtr<FPineClerk>& Figure,const FVector& Feet,float Facing,
                    const FString& Skin,int Art)
{
    if(!Figure)return;
    const auto* Walker=Guests.Find(Key);
    const bool Crossing=Walker&& &Walker->Figure==&Figure&&Walker->Stage==1;
    const bool NearCrossing=Crossing&&FVector::DistSquared(P.GetActorLocation(),Feet)<4300.*4300.;
    if(Feet.IsZero()||Traces.Contains(Key)||(!NearCrossing&&!Observed(P,Feet)&&!P.Island->RecentlyVisible(Figure)))
    {
        P.Island->StreetPose(Figure,FString(),Feet,0,nullptr,0,false);
        return;
    }
    auto& T=Traces.Add(Key);
    T.Figure=MoveTemp(Figure);Figure.Reset();
    T.Feet=Feet;T.Facing=Facing;T.Skin=Skin;T.Art=Art;
    T.Since=World.Time;
    // A late arrival still belongs to the booked building. A neighbouring
    // address may have a closer entrance on the other side of the street.
    if(Walker&& &Walker->Figure==&Figure&&Walker->Destination>0)
    {
        if(const auto* Destination=World.Community.Site(Walker->Destination))
        {
            if(Destination->Door>0&&Doors.IsValidIndex(Destination->Door))T.Door=Destination->Door;
            else {T.NoDoor=true;T.PastEntrance=Destination->Point;}
        }
    }
    // A measured crossing ends inside the building. Continue into the
    // lobby while visible instead of turning back to the closest street door.
    const int PersonIndex=World.Community.Index(Key);
    if(Crossing&&PersonIndex>=0)
    {
        const auto& Citizen=World.Community.People[PersonIndex];
        const auto* HomeSite=World.Community.Site(Citizen.Home);
        const auto* JobSite=World.Community.Site(Citizen.Work);
        for(int PathIndex:{JobSite?JobSite->EntranceWay:INDEX_NONE,HomeSite?HomeSite->EntranceWay:INDEX_NONE})
        {
            if(!EntryWays.Legs.IsValidIndex(PathIndex))continue;
            const auto& FoyerLeg=EntryWays.Legs[PathIndex];
            if(FoyerLeg.Use!=FEntryWays::Foyer)continue;
            const FVector Threshold=EntryWays.Point(FoyerLeg,FoyerLeg.Count-2);
            const FVector Forward=(FoyerLeg.Anchor-Threshold).GetSafeNormal2D();
            if(FVector::DistSquared(Feet,Threshold)>330.*330.||((Feet-Threshold)|Forward)<=0.)continue;
            T.Door=0;T.NoDoor=true;
            T.PastEntrance=FoyerLeg.Anchor+Forward*275.+FVector(-Forward.Y,Forward.X,0.)*((Key%7-3)*65.);
            break;
        }
    }
}

bool FLanwan::Enter(ARidgePawn& P,int Key,TSharedPtr<FPineClerk>& Figure,FVector& Feet,float& Facing,
                    const FVector& Target,const FString& Skin,int Art,double Horizon,int SourceDoor)
{
    if(Figure)return true;
    if(auto* T=Traces.Find(Key))
    {
        // The first controller to ask this frame has the schedule on its side.
        if(T->Asked==World.Time&&FVector::DistSquared(T->Goal,Target)>30.*30.)return false;
        T->Goal=Target;T->Asked=World.Time;
        const double Gap=FVector::Dist2D(T->Feet,Target);
        if(FMath::Abs(T->Feet.Z-Target.Z)>130.||
           (Gap>Presence::Adopt&&(SourceDoor==0||Gap>190.||T->Stuck<2.5)))return false;
        Figure=MoveTemp(T->Figure);Feet=T->Feet;Facing=T->Facing;
        Traces.Remove(Key);
        return Figure.IsValid();
    }
    // Another controller still shows this person. It lets go later this frame.
    if(HasBody(Key,Figure))return false;
    if(!Observed(P,Target,Horizon))return true;
    // Expected in the open while someone is looking: come out of a building.
    // A scheduled commute can only emerge from its departure building.
    // Zero forbids a substitute entrance (e.g. a desk or an upstairs route).
    const int Door=SourceDoor==INDEX_NONE?NearestDoor(Target,3200.):SourceDoor;
    if(SourceDoor!=INDEX_NONE&&(!Doors.IsValidIndex(Door)||Door<=0||
        FVector::DistSquared(Doors[Door],Target)>1200.*1200.))return false;
    if(Door<=0||Traces.Num()>=40)return false;
    const FVector Out=(Target-Doors[Door]).GetSafeNormal2D();
    if(Out.IsNearlyZero())return false;
    const FVector Inside=Doors[Door]-Out*150.;
    if(Observed(P,Inside))return false;
    auto& T=Traces.Add(Key);
    T.Feet=Inside;T.Facing=Out.Rotation().Yaw;T.Skin=Skin;T.Art=Art;
    T.Goal=Target;T.Asked=T.Since=World.Time;T.Door=Door;T.Through=true;
    return false;
}

bool FLanwan::HasBody(int Key,const TSharedPtr<FPineClerk>& Except)const
{
    auto Holds=[&](const TSharedPtr<FPineClerk>& Body){return Body.IsValid()&& &Body!=&Except;};
    if(const auto* Visitor=Guests.Find(Key);Visitor&&Holds(Visitor->Figure))return true;
    if(Rooms.IsValidIndex(Key-20000)&&Holds(Rooms[Key-20000].Figure))return true;
    if(Key>=0&&Key<Quay::Count&&Street.IsValidIndex(Key)&&Holds(Street[Key].Performer))return true;
    if(const auto* Slot=Bedrooms.Owners.Find(Key))
    {
        const auto& Bed=Bedrooms.Beds[*Slot];
        if(Holds(Bed.Figure)||Holds(Bed.Television.Viewer))return true;
    }
    const int* Service=Transit.ByKey.Find(Key);
    const int Slot=Service?Transit.Plans[*Service].Car:Key<10000?World.TravelSlot(Key):INDEX_NONE;
    if(Travellers.IsValidIndex(Slot)&&Travellers[Slot].PersonKey()==Key&&
       (Holds(Travellers[Slot].Figure)||Holds(Travellers[Slot].Driver)))return true;
    return false;
}

int FLanwan::NearestDoor(const FVector& Feet,double Range)
{
    if(DoorIndex.Cells.IsEmpty())
        for(int I=1;I<Doors.Num();++I)if(VisibleDoor(I)&&!Doors[I].IsZero())DoorIndex.Add(Doors[I],I);
    int Best=0;
    double Gap=Range*Range;
    DoorIndex.Nearby(Feet,[&](int I)
    {
        const double D=FVector::DistSquared2D(Doors[I],Feet);
        if(D<Gap&&FMath::Abs(Doors[I].Z-Feet.Z)<260.){Gap=D;Best=I;}
    });
    return Best;
}

void FLanwan::FollowThrough(ARidgePawn& P,float Dt)
{
    auto* Map=P.Island.Get();
    auto* Scene=P.GetWorld();
    if(!Map||!Scene||Moves.IsEmpty())return;
    const double Now=World.Time,Real=Scene->GetTimeSeconds();
    const FVector Here=P.GetActorLocation(),Lift(0,0,92);
    FCollisionQueryParams Query(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Query.AddIgnoredComponent(Space.Value.Get());
    const FCollisionShape Body=FCollisionShape::MakeCapsule(23,74);
    for(auto It=OpenedDoors.CreateIterator();It;++It)
    {
        if(Now<It.Value())continue;
        if(auto* Door=It.Key().Get())if(Door->Opening)Door->Toggle();
        It.RemoveCurrent();
    }
    int RouteBudget=360;
    for(auto It=Traces.CreateIterator();It;++It)
    {
        const int Key=It.Key();
        auto& T=It.Value();
        if(World.Injuries.FindRef(Key)>=100&&T.Figure)
        {
            Lay(P,Key,T.Figure,T.Feet,T.Facing,T.Skin,T.Art);
            It.RemoveCurrent();continue;
        }
        // Upstairs is reached through the front door, not from the pavement.
        const bool Wanted=T.Asked>0.&&Now-T.Asked<36.&&FMath::Abs(T.Goal.Z-T.Feet.Z)<260.;
        if(Real>=T.Check)
        {
            T.Check=Real+.17+.01*(Key%7);
            if(Observed(P,T.Feet)||Map->RecentlyVisible(T.Figure))T.Hidden=0.;
            else T.Hidden+=.2;
        }
        // Out of sight for a moment: the schedule owns this person again.
        if(T.Hidden>.55&&!(Wanted&&T.Through&&Now-T.Since<220.))
        {
            if(T.Figure)Map->StreetPose(T.Figure,FString(),T.Feet,0,nullptr,0,false);
            It.RemoveCurrent();continue;
        }
        // The door may have been opened for somebody else in the meantime.
        if(!T.Figure&&Observed(P,T.Feet)){It.RemoveCurrent();continue;}
        const bool Panic=Fear.FindRef(Key)>Now;
        const bool Held=!Panic&&Hail.FindRef(Key)>Now;
        if(!T.Door&&!Wanted&&!T.NoDoor)
        {
            T.Door=NearestDoor(T.Feet,6200.);
            T.NoDoor=T.Door<=0;
        }
        FVector Where=T.Feet;
        bool Entering=false;
        if(Wanted)Where=T.Goal;
        else if(!T.PastEntrance.IsZero())Where=T.PastEntrance;
        else if(T.Door>0){Where=Doors[T.Door];Entering=true;}
        const double ToDoor=T.Door>0?FVector::Dist2D(T.Feet,Doors[T.Door]):MAX_dbl;
        if(Entering&&ToDoor<150.&&!T.Through)
        {
            T.Through=true;
            T.Inward=(Doors[T.Door]-T.Feet).GetSafeNormal2D();
            if(T.Inward.IsNearlyZero())T.Inward=FRotator(0,T.Facing,0).Vector();
        }
        if(!Entering&&T.Through&&ToDoor>125.&&(T.Goal-Doors[T.Door]|T.Feet-Doors[T.Door])>0.)T.Through=false;
        if(T.Through&&ToDoor<240.&&!T.Knocked)
        {
            T.Knocked=true;
            for(TActorIterator<ARidgeDoor> Gate(Scene);Gate;++Gate)
            {
                if(!Gate->Leaf||FVector::DistSquared(Gate->Leaf->Bounds.Origin,Doors[T.Door]+FVector(0,0,105))>210.*210.)continue;
                if(!Gate->Opening)Gate->Toggle();
                OpenedDoors.Add(*Gate,Now+100.);
                break;
            }
        }
        if(Entering&&T.Through)Where=Doors[T.Door]+T.Inward*230.;
        const double Gap=FVector::Dist2D(T.Feet,Where);
        FVector Aim=Where;
        // Use the street grid for anything beyond a few steps.
        if(Gap>420.&&!T.Through&&T.PastEntrance.IsZero())
        {
            if(FVector::DistSquared2D(T.Planned,Where)>260.*260.&&Now>=T.Replan)
            {
                T.Planned=Where;T.Replan=Now+34.;T.Route=FNeighbourBody();T.Leg=0;
                OnTheWay::Route(*this,T.Route,FVector2D(T.Feet),FVector2D(Where),RouteBudget);
            }
            else if(T.Route.Search.IsValid())
                OnTheWay::Route(*this,T.Route,FVector2D(T.Feet),FVector2D(Where),RouteBudget);
            while(T.Leg<T.Route.Walk.Num()&&(T.Route.Walk[T.Leg]-FVector2D(T.Feet)).Size()<75.)++T.Leg;
            if(T.Route.Walk.IsValidIndex(T.Leg))Aim=FVector(T.Route.Walk[T.Leg],T.Feet.Z);
        }
        const FVector Previous=T.Feet;
        const double Speed=Panic?334.:Wanted&&Gap>500.?236.:158.+Key%23;
        const double Length=FMath::Min(Speed*FMath::Min(Dt,.06f),FVector::Dist2D(T.Feet,Aim));
        if(!Held&&Gap>14.&&Length>.01)
        {
            const FVector Dir=(Escape(Key,T.Feet,Aim)-T.Feet).GetSafeNormal2D();
            const bool Boxed=Scene->OverlapBlockingTestByChannel(T.Feet+Lift,FQuat::Identity,ECC_Pawn,Body,Query);
            for(double Angle:{0.,38.,-38.,76.,-76.})
            {
                FVector Next=T.Feet+Dir.RotateAngleAxis(Key%2?Angle:-Angle,FVector::UpVector)*Length;
                FHitResult Floor;
                const bool Ground=Scene->LineTraceSingleByChannel(Floor,Next+FVector(0,0,70),Next-FVector(0,0,150),ECC_Pawn,Query)&&
                    Floor.ImpactNormal.Z>.7&&!ARidgeIsland::VehicleRoof(Floor)&&FMath::Abs(Floor.ImpactPoint.Z-T.Feet.Z)<38.;
                if(!Ground&&!T.Through)continue;
                bool Occupied=false;
                if(!T.PastEntrance.IsZero())for(const auto& Row:Traces)
                {
                    if(Row.Key==Key||!Row.Value.Figure)continue;
                    const double Separation=FVector::DistSquared(Row.Value.Feet,Next);
                    if(Separation<88.*88.&&Separation<=FVector::DistSquared(Row.Value.Feet,T.Feet))
                    {Occupied=true;break;}
                }
                if(Occupied)continue;
                if(Ground)Next.Z=Floor.ImpactPoint.Z+1.4;
                if(FVector::DistSquared2D(Next,Here)<72.*72.&&FMath::Abs(Next.Z+88.-Here.Z)<150.&&
                   FVector::DistSquared2D(Next,Here)<FVector::DistSquared2D(T.Feet,Here))continue;
                // A leaf still swinging must not trap somebody in the frame.
                if(!T.Through&&!Boxed&&
                   Scene->SweepTestByChannel(T.Feet+Lift,Next+Lift,FQuat::Identity,ECC_Pawn,Body,Query))continue;
                T.Feet=Next;break;
            }
        }
        const bool Moving=FVector::DistSquared2D(Previous,T.Feet)>.04;
        T.Stuck=Moving||Gap<=14.||Held?FMath::Max(0.,T.Stuck-Dt*2.):T.Stuck+Dt;
        if(Gap<T.Best-45.||Held||Gap<=14.||FVector::DistSquared2D(T.Heading,Where)>240.*240.)
        {T.Best=Gap;T.BestAt=Real;T.Heading=Where;}
        if(Real-T.BestAt>4.5)
        {
            // Replan without relaxing collision. A blocked lobby is a
            // reason to wait, not a reason to oscillate against the wall.
            T.Stuck=0.;T.Planned=FVector(1.e8);T.Best=1.e9;T.BestAt=Real;
            if(++T.Attempts>=3)
            {
                T.Door=0;T.NoDoor=true;T.Through=false;
                T.PastEntrance=FVector::ZeroVector;
            }
        }
        const double Look=Moving?(T.Feet-Previous).Rotation().Yaw:Held?(Here-T.Feet).Rotation().Yaw:T.Facing;
        T.Facing=FMath::FixedTurn(T.Facing,Look,Dt*300.);
        const int Clip=Moving?(Panic||Speed>220.?ResidentPose::Run:ResidentPose::Walk):Held?ResidentPose::Talk:
            int(Now/170.+Key)%3?ResidentPose::Idle:ResidentPose::Reach;
        const int Frame=ClipStart[Clip]+int(Now*1.25+Key*7)%ClipCount[Clip];
        T.Cadence-=Dt;
        const bool Refresh=T.Cadence<=0||!T.Figure;
        Map->StreetPose(T.Figure,T.Skin,HitPose(Key,T.Feet,T.Facing,Real),T.Facing,Moves.GetData(),
            StrideFrame(P,Key,T.Art,T.Feet,Clip,Frame),Refresh);
        if(Refresh)T.Cadence=FVector::DistSquared(T.Feet,Here)<1500.*1500.?.025f:.062f;
        if(!T.Figure){It.RemoveCurrent();continue;}
    }
    RemainsTick(P);
}

// The dead stay where they fell. The record is saved, so walking round the
// block or reloading does not clear the street.
void FLanwan::Lay(ARidgePawn& P,int Key,TSharedPtr<FPineClerk>& Figure,const FVector& Feet,float Facing,
                  const FString& Skin,int Art)
{
    if(!Figure)return;
    int Record=Key;
    const double Stamp=World.FatalAt.FindRef(Key);
    if(Presence::Reused(Key))
    {
        // Same slot, another person. Match the moment of death instead.
        for(const auto& Row:World.Remains)
            if(Row.Value.Slot==Key&&Row.Value.At==Stamp)
            {P.Island->StreetPose(Figure,FString(),Feet,0,nullptr,0,false);return;}
        for(Record=1000000;World.Remains.Contains(Record);)++Record;
    }
    else if(World.Remains.Contains(Record))
    {P.Island->StreetPose(Figure,FString(),Feet,0,nullptr,0,false);return;}
    auto& Body=World.Remains.Add(Record);
    Body.Slot=Key;Body.Feet=Feet;Body.Facing=Facing;Body.Skin=Skin;Body.Art=Art;
    Body.At=Stamp>0.?Stamp:World.Time;
    if(World.Converted.Contains(Key))Body.Rise=Body.At+BodyDuration(Key);
    Body.Figure=MoveTemp(Figure);Figure.Reset();
}

void FLanwan::RemainsTick(ARidgePawn& P)
{
    auto* Map=P.Island.Get();
    const FVector Here=P.GetActorLocation();
    int Extra=World.Remains.Num()-Presence::RemainsMost;
    for(auto It=World.Remains.CreateIterator();It;++It)
    {
        auto& Body=It.Value();
        const bool Risen=Body.Rise>0.&&World.Time>=Body.Rise;
        const double Range=FVector::DistSquared2D(Here,Body.Feet);
        const bool Old=World.Time-Body.At>Presence::RemainsKept||Extra>0;
        if(Risen||(Old&&Range>6000.*6000.&&!Observed(P,Body.Feet,12000.)))
        {
            if(Body.Figure)Map->StreetPose(Body.Figure,FString(),Body.Feet,0,nullptr,0,false);
            It.RemoveCurrent();--Extra;continue;
        }
        if(Range>8000.*8000.)
        {
            if(Body.Figure)Map->StreetPose(Body.Figure,FString(),Body.Feet,0,nullptr,0,false);
            continue;
        }
        if(Range>7600.*7600.&&!Body.Figure)continue;
        const double Age=FMath::Max(0.,(World.Time-Body.At)/24.);
        const int Last=ClipCount[ResidentPose::Dead]-1,Frame=FMath::Min(Last,int(Age*30.));
        if(Age<.4)FallFrame(P,Body.Slot,Body.Art,Body.Feet);
        Map->StreetPose(Body.Figure,Body.Skin,Body.Feet,Body.Facing,Moves.GetData(),
            ClipStart[ResidentPose::Dead]+Frame,Frame<Last||!Body.Figure);
    }
}
