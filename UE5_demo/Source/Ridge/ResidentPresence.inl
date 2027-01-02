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

// The map address is the hinge. The measured crossing runs through the
// middle of the opening and has an unambiguous inside even on a corner.
static const FEntryWays::FLeg* Entrance(const FLanwan& L,int Door)
{
    const auto* Place=Door>0?L.World.Community.Site(Door):nullptr;
    if(!Place||!L.EntryWays.Legs.IsValidIndex(Place->EntranceWay))return nullptr;
    const auto& Leg=L.EntryWays.Legs[Place->EntranceWay];
    return Leg.Use==FEntryWays::Foyer&&Leg.Door==Door&&Leg.Count>=2?&Leg:nullptr;
}

static void IntoLobby(const FLanwan& L,FResidentTrace& Trace,int Key,const FEntryWays::FLeg& Leg,
                      const FVector& Inward)
{
    Trace.Door=0;Trace.NoDoor=true;Trace.Through=false;
    Trace.LobbyDoor=Leg.Door;Trace.Inward=Inward;
    Trace.Route=FNeighbourBody();Trace.Leg=0;Trace.Attempts=0;Trace.Best=1.e9;
    const FVector Door=L.EntryWays.Point(Leg,Leg.Count-2);
    const FVector Side(-Inward.Y,Inward.X,0.);
    const auto& Life=L.World.Community;
    const auto* Site=Life.Site(Leg.Door);
    const FVector2D Span=Site?Site->InteriorSpan:FVector2D::ZeroVector;
    const uint32 Draw=HashCombineFast(uint32(Key),uint32(Leg.Door));
    double Hand=Draw&1u?1.:-1.;
    const int Person=Life.Index(Key);
    if(Person>=0)
    {
        const auto& Citizen=Life.People[Person];
        const auto& Job=Citizen.Origin;
        if(Job.FixedPost&&!Job.Station.IsZero()&&
            (Job.HomePost?Citizen.Home==Job.Home&&Job.Home==Leg.Door:Citizen.Work==Job.Work&&Job.Work==Leg.Door))
        {
            const FVector Relative=Job.Station-Door;
            if(FMath::Abs(Relative.Z)<100.&&(Relative|Inward)>180.)
            {
                // A real workstation on this floor takes priority.
                Trace.PastEntrance=Job.Station;return;
            }
            if(FMath::Abs(Relative|Side)>80.)Hand=(Relative|Side)>0.?1.:-1.;
        }
    }
    // A floor above cannot take over a visible body. Walk beyond reception
    // towards the building core on the resident's side, using the surveyed
    // footprint. Give successive arrivals different places in the aisles.
    const double Back=Span.X>0.?FMath::Clamp(Span.X,680.,2700.):1350.;
    const double Across=Span.Y>0.?FMath::Clamp(Span.Y,200.,1360.):570.;
    const double Depth=Back*(.53+.05*((Draw>>4)%6u));
    const double Lane=Across*(.40+.095*((Draw>>11)%6u));
    Trace.PastEntrance=Door+Inward*Depth+Side*(Hand*Lane);
}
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
            Presence::IntoLobby(*this,T,Key,FoyerLeg,Forward);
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
    const auto* Passage=Presence::Entrance(*this,Door);
    const FVector Threshold=Passage?EntryWays.Point(*Passage,Passage->Count-2):Doors[Door];
    const FVector Out=Passage?(Threshold-Passage->Anchor).GetSafeNormal2D():(Target-Threshold).GetSafeNormal2D();
    if(Out.IsNearlyZero())return false;
    const FVector Inside=Passage?Passage->Anchor:Threshold-Out*150.;
    if(Observed(P,Inside)||!ClearOfWalkers(Guests,Key,Inside)||!ClearOfDrivers(*this,Key,Inside))return false;
    for(const auto& Other:Traces)
        if(FVector::DistSquared(Other.Value.Feet,Inside)<106.*106.)return false;
    auto& T=Traces.Add(Key);
    T.Feet=Inside;T.Facing=Out.Rotation().Yaw;T.Skin=Skin;T.Art=Art;
    T.Inward=-Out;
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
    int RouteBudget=360,ShortPlans=1;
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
        // A corner can hide the body while its next few steps are in
        // plain view. Keep a live handover until the walker catches up.
        const bool CatchingUp=Wanted&&T.Attempts<3&&FVector::DistSquared2D(Here,T.Feet)<FMath::Square(CharacterRange::Commuter.Cm(true))&&
            (T.Through||FVector::DistSquared2D(T.Goal,T.Feet)<1850.*1850.);
        if(T.Hidden>.55&&!CatchingUp)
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
        const auto* Passage=Presence::Entrance(*this,T.Door);
        const FVector Threshold=Passage?EntryWays.Point(*Passage,Passage->Count-2):
            T.Door>0?Doors[T.Door]:FVector::ZeroVector;
        // A late walker can arrive here after the schedule has handed
        // them off outside. The door is a crossing, never a waiting spot.
        if(Passage&&!Wanted&&FVector::DistSquared(T.Feet,Threshold)<345.*345.)
        {
            const FVector Inward=(Passage->Anchor-Threshold).GetSafeNormal2D();
            if(((T.Feet-Threshold)|Inward)>84.)Presence::IntoLobby(*this,T,Key,*Passage,Inward);
        }
        FVector Where=T.Feet;
        bool Entering=false;
        if(Wanted)Where=T.Goal;
        else if(!T.PastEntrance.IsZero())Where=T.PastEntrance;
        else if(T.Door>0){Where=Threshold;Entering=true;}
        const double ToDoor=T.Door>0?FVector::Dist2D(T.Feet,Threshold):MAX_dbl;
        if(Entering&&Passage&&!T.Through&&ToDoor<330.)
        {
            const FVector Into=(Passage->Anchor-Threshold).GetSafeNormal2D();
            const FVector Side(-Into.Y,Into.X,0.);
            // Approach the opening from the front. A diagonal line to
            // the interior anchor clips the jamb when arriving sideways.
            if(FMath::Abs((T.Feet-Threshold)|Side)>38.)Where=Threshold-Into*110.;
        }
        if(Entering&&ToDoor<150.&&!T.Through&&Where.Equals(Threshold,1.))
        {
            T.Through=true;
            T.Inward=Passage?(Passage->Anchor-Threshold).GetSafeNormal2D():(Threshold-T.Feet).GetSafeNormal2D();
            if(T.Inward.IsNearlyZero())T.Inward=FRotator(0,T.Facing,0).Vector();
        }
        if(!Entering&&T.Through)
        {
            // Reach the pavement before turning down the street.
            if(Passage&&((T.Goal-Threshold)|T.Inward)<0.)
            {
                const double Outside=(Threshold-T.Feet)|T.Inward;
                if(Outside<70.)
                {
                    Where=Threshold-T.Inward*100.;
                    // Once clear of the jamb, peel away towards the street
                    // even if another walker is approaching head-on.
                    if(Outside>25.)
                    {
                        const FVector Side(-T.Inward.Y,T.Inward.X,0.);
                        const double Turn=(T.Goal-Threshold)|Side;
                        Where+=Side*(Turn<0.?-112.:112.);
                    }
                }
                else T.Through=false;
            }
            else if(ToDoor>125.&&((T.Goal-Threshold)|(T.Feet-Threshold))>0.)T.Through=false;
        }
        if((T.Through||(Entering&&Passage))&&ToDoor<285.&&Transit.Gates.FindRef(T.Door).IsValid())
            IndoorWays::Open(*this,Transit.Gates.FindRef(T.Door).Get(),T.Door);
        else if(T.Through&&ToDoor<240.&&!T.Knocked)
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
        bool CentreStep=false;
        if(Entering&&T.Through)
        {
            Where=Passage?Passage->Anchor:Threshold+T.Inward*230.;
            // Avoidance may have pushed us against the jamb after choosing
            // the door. Centre on the opening before aiming into the lobby.
            if(Passage)
            {
                const FVector Relative=T.Feet-Threshold;
                const double Outside=-(Relative|T.Inward);
                const double Offset=Relative|FVector(-T.Inward.Y,T.Inward.X,0.);
                if(Outside>5.&&FMath::Abs(Offset)>38.)
                {
                    // A narrow jamb can stop even a nearly centred
                    // walker. Correct the last few centimetres laterally
                    // before moving in, without backing into the queue.
                    Where=Threshold-T.Inward*Outside;
                    CentreStep=true;
                }
            }
        }
        const bool GivingWay=Entering&&Passage&&YieldAtEntrance(*this,*Passage,Key,T.Feet,Where);
        if(GivingWay)T.Through=false;
        const bool Yielding=GivingWay||(Passage&&(Entering||T.Through)&&
            IndoorWays::StandClear(*this,*Passage,Entering,T.Feet,Where));
        const double Tolerance=CentreStep&&!Yielding?2.:14.;
        const double Gap=FVector::Dist2D(T.Feet,Where);
        FVector Aim=Where;
        // The street grid ends at the door. Use short capsule-tested routes
        // between the reception desk, pillars and other lobby furniture.
        if(const auto* Inside=Presence::Entrance(*this,T.LobbyDoor))
        {
            const FVector Sill=EntryWays.Point(*Inside,Inside->Count-2);
            auto& Aisle=T.Route.Bypass;
            if(((Where-Sill)|T.Inward)<0.)Aisle.Clear();
            else if(((T.Feet-Sill)|T.Inward)<FMath::Min(128.,FVector::Dist2D(Inside->Anchor,Sill)-12.))Aim=Inside->Anchor;
            else if(Gap>18.)
            {
                if((T.Stuck>.65&&Now>=Aisle.Retry)||FVector::DistSquared2D(T.Planned,Where)>145.*145.)Aisle.Clear();
                Aim=Aisle.Next(T.Feet,Where);
                if(!Aisle.Active()&&Gap>140.&&Now>=Aisle.Retry&&ShortPlans>0)
                {
                    --ShortPlans;
                    T.Planned=Where;
                    OnTheWay::WalkAround(Aisle,Scene,Query,T.Feet,Where,Now,
                        [&](const FVector& OriginFeet,const FVector& NextFeet)
                        {
                            if(((NextFeet-Sill)|T.Inward)<75.||FMath::Abs(NextFeet.Z-Sill.Z)>55.)return false;
                            for(const auto& Row:Traces)
                            {
                                if(Row.Key==Key||!Row.Value.Figure)continue;
                                const FVector& Other=Row.Value.Feet;
                                if(FVector::DistSquared(Other,NextFeet)<80.*80.&&
                                   FVector::DistSquared(Other,NextFeet)<FVector::DistSquared(Other,OriginFeet))return false;
                            }
                            return true;
                        },84.);
                    Aim=Aisle.Next(T.Feet,Where);
                }
            }
        }
        // Use the street grid for anything beyond a few steps.
        if(Gap>420.&&!T.Through&&!Yielding&&T.PastEntrance.IsZero()&&!T.Route.Bypass.Active())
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
        // Plan with the same body, floor channel and personal space as
        // the real step. A wider planning capsule can already be inside a
        // wall when the actual walker has stopped right next to it.
        auto TryStride=[&](const FVector& OriginFeet,FVector& Next,bool Surveyed,bool InContact)
        {
            FHitResult Floor;
            if(!OnTheWay::Footing(Scene,Next,70.,150.,Query,Floor,Surveyed,ECC_Pawn,.70)||
               FMath::Abs(Floor.ImpactPoint.Z-OriginFeet.Z)>=38.)return false;
            Next.Z=Floor.ImpactPoint.Z+1.4;
            if(T.Through||Entering||!T.PastEntrance.IsZero())
            {
                if(!ClearOfWalkers(Traces,Key,Next,&OriginFeet)||!ClearOfDrivers(*this,Key,Next,&OriginFeet))return false;
            }
            else if(!PedestrianSpace(*this,Key,Next,&OriginFeet))return false;
            if(!ClearOfWalkers(Guests,Key,Next,&OriginFeet))return false;
            if(FVector::DistSquared2D(Next,Here)<72.*72.&&FMath::Abs(Next.Z+88.-Here.Z)<150.&&
               FVector::DistSquared2D(Next,Here)<FVector::DistSquared2D(OriginFeet,Here))return false;
            FVector StartProbe=OriginFeet+Lift;
            if(InContact)
            {
                // Exit a shallow initial overlap only towards free space.
                // Sweep the rest, even when testing a longer route link.
                StartProbe+=(Next-OriginFeet).GetClampedToMaxSize(3.);
                if(Scene->OverlapBlockingTestByChannel(StartProbe,FQuat::Identity,ECC_Pawn,Body,Query))return false;
            }
            return !Scene->SweepTestByChannel(StartProbe,Next+Lift,FQuat::Identity,ECC_Pawn,Body,Query);
        };
        // Street cells can lead into a recess while passing a queue. A
        // fan of forward probes cannot find the opening behind the walker.
        // Keep a short exit path through the handoff, including any steps
        // away from the destination. Do not detour around an opening door.
        if(T.PastEntrance.IsZero())
        {
            auto& SideRoute=T.Route.Bypass;
            if(T.Through||Yielding||Held||Panic||Gap<=155.)SideRoute.Clear();
            else
            {
                if(T.Stuck>.65&&Now>=SideRoute.Retry)SideRoute.Clear();
                if(T.Stuck>.38&&!SideRoute.Active()&&Now>=SideRoute.Retry&&ShortPlans>0)
                {
                    --ShortPlans;
                    const bool AtWall=Scene->OverlapBlockingTestByChannel(T.Feet+Lift,FQuat::Identity,ECC_Pawn,Body,Query);
                    SideRoute.Retry=Now+22.;
                    SideRoute.Plan(T.Feet,Where,
                        [&](const FVector& OriginFeet,FVector& NextFeet)
                        {
                            return TryStride(OriginFeet,NextFeet,true,AtWall&&OriginFeet.Equals(T.Feet,1.));
                        },T.Stuck>1.4?24.:36.);
                }
                if(SideRoute.Active())
                {
                    // A live timetable can move a few metres during a
                    // bypass. Follow the tested corner exactly and then
                    // rejoin from here, not via the old blocked waypoint.
                    Aim=SideRoute.Next(T.Feet,Aim,1.);
                    if(!SideRoute.Active())
                    {
                        T.Route.Walk.Reset();T.Route.Arc.Reset();T.Route.Search.Reset();
                        T.Leg=0;T.Planned=FVector(1.e8);T.Replan=0.;
                    }
                }
            }
        }
        const FVector Previous=T.Feet;
        const double Speed=Panic?334.:Wanted&&Gap>500.?236.:Wanted&&Gap>74.?208.:158.+Key%23;
        const double Length=FMath::Min(Speed*FMath::Min(Dt,.06f),FVector::Dist2D(T.Feet,Aim));
        const double DesiredYaw=(Aim-T.Feet).Rotation().Yaw;
        const bool PivotFirst=!Panic&&!Held&&Gap>Tolerance&&Length>.01&&
            FMath::Abs(FMath::FindDeltaAngleDegrees(double(T.Facing),DesiredYaw))>75.+Dt*300.;
        // Draw a new body at the tested, hidden point first. A first step
        // past the jamb can already put its shoulder in the player's view.
        if(T.Figure&&!Held&&!PivotFirst&&Gap>Tolerance&&Length>.01)
        {
            const FVector Dir=(Escape(Key,T.Feet,Aim)-T.Feet).GetSafeNormal2D();
            const bool Boxed=Scene->OverlapBlockingTestByChannel(T.Feet+Lift,FQuat::Identity,ECC_Pawn,Body,Query);
            for(double Angle:{0.,38.,-38.,76.,-76.})
            {
                FVector Next=T.Feet+Dir.RotateAngleAxis(Key%2?Angle:-Angle,FVector::UpVector)*Length;
                const bool OnRoute=T.Through||T.LobbyDoor>0||!T.Route.Walk.IsEmpty()||T.Route.Bypass.Active();
                if(!TryStride(T.Feet,Next,OnRoute,Boxed))continue;
                T.Feet=Next;break;
            }
        }
        const bool Moving=FVector::DistSquared2D(Previous,T.Feet)>.04;
        T.Stuck=Moving||Gap<=Tolerance||Held||PivotFirst?FMath::Max(0.,T.Stuck-Dt*2.):T.Stuck+Dt;
        if(Gap<T.Best-45.||Held||Gap<=Tolerance||FVector::DistSquared2D(T.Heading,Where)>240.*240.)
        {T.Best=Gap;T.BestAt=Real;T.Heading=Where;}
        if(Real-T.BestAt>4.5)
        {
            // Replan without relaxing collision. A blocked lobby is a
            // reason to wait, not a reason to oscillate against the wall.
            T.Stuck=0.;T.Planned=FVector(1.e8);T.Best=1.e9;T.BestAt=Real;
            if(++T.Attempts>=3&&Entering&&Passage)
            {
                T.Through=false;T.Knocked=false;T.Attempts=0;
            }
            else if(T.LobbyDoor>0&&!Wanted)
            {
                T.Route.Bypass.Clear();
                T.Attempts=0;
            }
            else if(T.Attempts>=3)
            {
                T.Door=0;T.NoDoor=true;T.Through=false;T.LobbyDoor=0;
                T.PastEntrance=FVector::ZeroVector;
            }
        }
        const double Look=Moving?(T.Feet-Previous).Rotation().Yaw:Held?(Here-T.Feet).Rotation().Yaw:PivotFirst?DesiredYaw:T.Facing;
        T.Facing=FMath::FixedTurn(T.Facing,Look,Dt*300.);
        const int Clip=Moving?(Panic||Speed>220.?ResidentPose::Run:ResidentPose::Walk):Held?ResidentPose::Talk:
            int(Now/170.+Key)%3?ResidentPose::Idle:ResidentPose::Reach;
        const int Frame=ClipStart[Clip]+int(Now*1.25+Key*7)%ClipCount[Clip];
        T.Cadence-=Dt;
        const bool Refresh=T.Cadence<=0||!T.Figure;
        // Enter reserved the hidden start earlier this frame. A scheduled
        // departure can have reached that same spot in the meantime.
        // Postpone only a new arrival, never remove a walker already shown.
        if(!T.Figure&&(!ClearOfWalkers(Guests,Key,T.Feet)||!ClearOfWalkers(Traces,Key,T.Feet)||
           !ClearOfDrivers(*this,Key,T.Feet)||Observed(P,T.Feet)))
        {
            It.RemoveCurrent();continue;
        }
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
        const bool Old=(World.Time-Body.At>Presence::RemainsKept||Extra>0)&&
            !World.Unreported.ContainsByPredicate([&](const FResidentCase& Entry){return Entry.Matches(Body);});
        if(Risen||(Old&&Range>6000.*6000.&&!Observed(P,Body.Feet,16000.)))
        {
            if(Body.Figure)Map->StreetPose(Body.Figure,FString(),Body.Feet,0,nullptr,0,false);
            It.RemoveCurrent();--Extra;continue;
        }
        if(Range>18200.*18200.)
        {
            if(Body.Figure)Map->StreetPose(Body.Figure,FString(),Body.Feet,0,nullptr,0,false);
            continue;
        }
        if(Range>17200.*17200.&&!Body.Figure)continue;
        const double Age=FMath::Max(0.,(World.Time-Body.At)/24.);
        const int Last=ClipCount[ResidentPose::Dead]-1,Frame=FMath::Min(Last,int(Age*30.));
        if(Age<.4)FallFrame(P,Body.Slot,Body.Art,Body.Feet);
        Map->StreetPose(Body.Figure,Body.Skin,Body.Feet,Body.Facing,Moves.GetData(),
            ClipStart[ResidentPose::Dead]+Frame,Frame<Last||!Body.Figure);
    }
}
