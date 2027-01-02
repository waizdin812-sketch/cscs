// Materialise the authoritative trip, not a second population near the player.
// Short walks follow the metre grid. Cross-island travel only materialises its
// local access legs. Obstacles, slopes and people are checked again in world.
struct FNeighbourSearch
{
    struct FCell {int Cell,G,F;};
    TArray<FCell> Open;
    TMap<int,FIntPoint> Via;
    int Start=-1,End=-1;
    int Closest=INDEX_NONE,Remaining=MAX_int32;
    TUniquePtr<FAdventurerPaths::FSearch> Crossing;
};

namespace OnTheWay
{
static int StreetCell(const FLanwan& L,FVector2D Point)
{
    const int X=FMath::FloorToInt(Point.X*.01)+1024,Y=FMath::FloorToInt(Point.Y*.01)+1024;
    int Best=-1,Range=13*13;
    for(int J=-12;J<=12;++J)for(int I=-12;I<=12;++I)
    {
        const int K=X+I+(Y+J)*Lan::N;
        if(X+I<1||X+I>=Lan::N-1||Y+J<1||Y+J>=Lan::N-1||!L.Roof.IsValidIndex(K)||I*I+J*J>=Range)continue;
        if((*L.Cost)[K]&&!L.Roof[K]){Range=I*I+J*J;Best=K;}
    }
    return Best;
}

static bool OpenStep(const FLanwan& L,int Cell,int I,int J,bool Measure)
{
    const int K=Cell+I+J*Lan::N;
    if(!(*L.Cost)[K]||L.Roof[K])return false;
    return !I||!J||((*L.Cost)[Cell+I]&&(*L.Cost)[Cell+J*Lan::N]&&
        (!Measure||(!L.Roof[Cell+I]&&!L.Roof[Cell+J*Lan::N])));
}

// The closest village by straight-line distance can be on the wrong
// side of a ridge. Search once per isolated workplace, using the same
// legal steps as its commuters. Costs are in decimetres.
static void ReachableHomes(const FLanwan& L,const Neighbours::FVenue& Work,
    TConstArrayView<Neighbours::FVenue> Sites,TArray<FIntPoint>& Homes)
{
    if(!L.Cost||L.Cost->Num()!=Lan::N*Lan::N||L.Roof.Num()!=L.Cost->Num())return;
    auto AddressCell=[&](const Neighbours::FVenue& Site)
    {
        return StreetCell(L,FVector2D(Site.EntranceWay<0?Site.Point:L.EntryWays.Point(L.EntryWays.Legs[Site.EntranceWay])));
    };
    const int Start=AddressCell(Work);
    if(Start<0)return;
    TMap<int,int> Housing;
    for(const auto& Site:Sites)if(Site.Type==Neighbours::ESpot::Housing&&Site.Id!=Work.Id)
    {
        const int Cell=AddressCell(Site);
        if(Cell>=0)Housing.FindOrAdd(Cell,Site.Id);
    }
    if(Housing.IsEmpty())return;
    TArray<FIntPoint> Open;
    TMap<int,int> Best;
    auto Less=[](const FIntPoint& A,const FIntPoint& B){return A.Y==B.Y?A.X<B.X:A.Y<B.Y;};
    Open.Add(FIntPoint(Start,0));Best.Add(Start,0);
    while(!Open.IsEmpty()&&Best.Num()<360000)
    {
        FIntPoint Current;
        Open.HeapPop(Current,Less,EAllowShrinking::No);
        if(!Homes.IsEmpty()&&Current.Y>Homes[0].Y+250)break;
        if(Best.FindChecked(Current.X)!=Current.Y)continue;
        if(const int* Id=Housing.Find(Current.X))Homes.Add(FIntPoint(*Id,Current.Y));
        const int X=Current.X%Lan::N,Y=Current.X/Lan::N;
        if(X<1||Y<1||X>=Lan::N-1||Y>=Lan::N-1)continue;
        for(int J=-1;J<=1;++J)for(int I=-1;I<=1;++I)
        {
            if((!I&&!J)||!OpenStep(L,Current.X,I,J,true))continue;
            const int K=Current.X+I+J*Lan::N;
            const int Score=Current.Y+(I&&J?14:10);
            if(const auto* Value=Best.Find(K);Value&&*Value<=Score)continue;
            Best.Add(K,Score);Open.HeapPush(FIntPoint(K,Score),Less);
        }
    }
}

// One island-wide expansion limit for pedestrians. The open list only
// exists while a local search is unfinished, never in a resident save.
static void Route(const FLanwan& L,FNeighbourBody& Body,FVector2D From,FVector2D To,int& Budget,int Limit,bool AllowPartial=false)
{
    if(!Body.Search.IsValid())
    {
        Body.Walk.Reset();Body.Arc.Reset();
        const int A=StreetCell(L,From);
        int B=StreetCell(L,To);
        // A short intermediate target can land in the sea or on a roof.
        // It still supplies a bearing. Only reachable open cells get queued.
        if(AllowPartial&&B<0)
        {
            const int TX=FMath::Clamp(FMath::FloorToInt(To.X*.01)+1024,1,Lan::N-2);
            const int TY=FMath::Clamp(FMath::FloorToInt(To.Y*.01)+1024,1,Lan::N-2);
            B=TY*Lan::N+TX;
        }
        if(A<0||B<0)return;
        if(A==B)Body.Walk.Add(From);
        else
        {
            Body.Search=MakeShared<FNeighbourSearch>();
            Body.Search->Start=A;Body.Search->End=B;
            Body.Search->Via.Reserve(160);
            Body.Search->Via.Add(A,FIntPoint(A,0));
            Body.Search->Open.Add({A,0,0});
        }
    }
    if(Body.Search.IsValid())
    {
        using FPoint=FNeighbourSearch::FCell;
        const bool Measure=Limit>4700;
        auto Less=[Measure](const FPoint& U,const FPoint& V)
        {
            return Measure&&U.F==V.F?U.G>V.G:U.F<V.F;
        };
        auto& Open=Body.Search->Open;
        auto& Via=Body.Search->Via;
        const int A=Body.Search->Start,B=Body.Search->End;
        while(!Open.IsEmpty()&&Via.Num()<Limit)
        {
            if(Budget<=0)return;
            --Budget;
            FPoint Current;
            Open.HeapPop(Current,Less,EAllowShrinking::No);
            if(Current.Cell==B)break;
            auto& Best=Via.FindChecked(Current.Cell);
            if(Best.Y<Current.G)continue;
            // With the exact octile lower bound a settled grid cell cannot
            // improve. Keep its predecessor but never reopen it on a detour.
            if(Measure)Best.Y=INDEX_NONE;
            const int X=Current.Cell%Lan::N,Y=Current.Cell/Lan::N;
            if(X<1||Y<1||X>=Lan::N-1||Y>=Lan::N-1)continue;
            if(AllowPartial)
            {
                const int DX=X-B%Lan::N,DY=Y-B/Lan::N;
                const int Distance=DX*DX+DY*DY;
                if(Distance<Body.Search->Remaining)
                {
                    Body.Search->Closest=Current.Cell;
                    Body.Search->Remaining=Distance;
                }
            }
            for(int J=-1;J<=1;++J)for(int I=-1;I<=1;++I)
            {
                if(!I&&!J)continue;
                const int K=Current.Cell+I+J*Lan::N;
                if(!OpenStep(L,Current.Cell,I,J,Measure||AllowPartial))continue;
                int Score=Current.G+(I&&J?14:10);
                if(const auto* Previous=Via.Find(K);Previous&&Previous->Y<=Score)continue;
                const int DX=FMath::Abs(K%Lan::N-B%Lan::N),DY=FMath::Abs(K/Lan::N-B/Lan::N);
                Via.Add(K,FIntPoint(Current.Cell,Score));
                Open.HeapPush(FPoint{K,Score,Score+(Measure?10:12)*FMath::Max(DX,DY)+4*FMath::Min(DX,DY)},Less);
            }
        }
        int Finish=B;
        if(!Via.Contains(B))
        {
            Finish=Body.Search->Closest;
            // Don't make a tiny step to the same dead end every replan.
            if(!AllowPartial||Finish==INDEX_NONE||Finish==A||
                FVector2D::Distance(Lan::Point(Finish),To)+260.>=FVector2D::Distance(From,To))
            {
                Body.Search.Reset();return;
            }
        }
        for(int At=Finish;At!=A;At=Via.FindChecked(At).X)Body.Walk.Add(Lan::Point(At));
        Body.Walk.Add(Lan::Point(A));
        Algo::Reverse(Body.Walk);
        Body.Search.Reset();
    }
    if((Body.Walk.Last()-To).Size()<170.&&(!AllowPartial||StreetCell(L,To)==StreetCell(L,Body.Walk.Last())))Body.Walk.Add(To);
    Body.Arc.Add(0.);
    for(int J=1;J<Body.Walk.Num();++J)
        Body.Arc.Add(Body.Arc.Last()+(Body.Walk[J]-Body.Walk[J-1]).Size());
}


static void Route(const FLanwan& L,FNeighbourBody& Body,FVector2D From,FVector2D To,int& Budget)
{
    Route(L,Body,From,To,Budget,4700);
}

// Build each used street once at map binding, independent of the player's
// location. The two directions share the same geometry and the same clock.
static void ConnectShifts(FLanwan& L,const ARidgeIsland& Map,TConstArrayView<int> Commuters)
{
    auto& Life=L.World.Community;
    auto& Library=L.EntryWays;
    if(!L.Cost||L.Cost->Num()!=Lan::N*Lan::N||L.Roof.Num()!=L.Cost->Num())return;
    TSet<FIntPoint> Tried;
    for(int I:Commuters)
    {
        const auto& C=Life.People[I];
        const auto& O=C.Origin;
        if(!O.FixedPost||O.Transit)continue;
        for(int Home:{C.Home,O.Home})
        {
            const FIntPoint Pair=IndoorWays::Pair(Home,C.Work);
            if(Home==C.Work||Tried.Contains(Pair)||Library.Roads.Contains(Pair))continue;
            Tried.Add(Pair);
            auto* A=Life.Places.Find(Pair.X);
            auto* B=Life.Places.Find(Pair.Y);
            if(!A||!B)continue;
            // Village porches and older streets have a real outside
            // address even if the transit survey has no interior there.
            const FVector Start=A->EntranceWay>=0?Library.Point(Library.Legs[A->EntranceWay]):A->Point;
            const FVector End=B->EntranceWay>=0?Library.Point(Library.Legs[B->EntranceWay]):B->Point;
            const bool Distant=FVector::DistSquared2D(Start,End)>31000.*31000.;
            int Budget=Distant?900000:260000;
            FNeighbourBody Body;
            Route(L,Body,FVector2D(Start),FVector2D(End),Budget,Distant?460000:130000);
            if(Body.Arc.IsEmpty())continue;
            FEntryWays::FLeg Street;
            Street.Use=FEntryWays::Street;Street.Door=A->Id;Street.End=B->Id;
            Street.First=Library.Nodes.Num();
            auto Append=[&](const FVector& Point)
            {
                if(Street.Count)
                {
                    const double Cm=FVector::Dist(FVector(Library.Nodes.Last().Point),Point);
                    if(Cm<.5)return;
                    Street.Length+=float(Cm);
                }
                Library.Nodes.Add({FVector3f(Point),Street.Length});
                ++Street.Count;
            };
            Append(Start);
            for(int J=0;J<Body.Walk.Num();++J)
            {
                const double Part=Body.Arc[J]/FMath::Max(1.,Body.Arc.Last());
                const FVector2D XY=Body.Walk[J];
                // A doorway on a cell corner touches up to four cell
                // centres. Skip the whole half-diagonal, in either direction.
                if((J<4&&FVector2D::DistSquared(XY,FVector2D(Start))<=71.*71.)||
                   (J>=Body.Walk.Num()-5&&FVector2D::DistSquared(XY,FVector2D(End))<=71.*71.))continue;
                const double Height=Map.LandHeight(XY.X*.01,XY.Y*.01)*100.;
                const double Ground=FMath::Lerp(Start.Z,End.Z,Part);
                const double Edge=FMath::Min(Body.Arc[J],Body.Arc.Last()-Body.Arc[J]);
                // The road can crest a hill. Blend back to the surveyed
                // thresholds, and keep bridges above the sea floor.
                const double Z=Height>0.?FMath::Lerp(Ground,Height,FMath::SmoothStep(80.,620.,Edge)):Ground;
                Append(FVector(XY,Z));
            }
            Append(End);
            if(Street.Count<2)
            {
                Library.Nodes.SetNum(Street.First,EAllowShrinking::No);
                continue;
            }
            const int Index=Library.Legs.Add(Street);
            Library.Roads.Add(Pair,Index);
            A->StreetGrid=B->StreetGrid=true;
            A->Roads.Add(B->Id,Library.Effort(Index));
            B->Roads.Add(A->Id,Library.Effort(Index));
        }
    }
}

// A line can hit a vertical face on the seam between two floor
// triangles. Ask under both sides of a foot, not over a gap or a ledge.
// Only measured street paths can use the fallback.
static bool Footing(UWorld* Scene,const FVector& At,double Rise,double Drop,
                    const FCollisionQueryParams& Probe,FHitResult& Floor,bool Measured,
                    ECollisionChannel Channel,double MinNormalZ)
{
    auto Trace=[&](FVector From,FHitResult& Hit)
    {
        return Scene->LineTraceSingleByChannel(Hit,From+FVector(0,0,Rise),From-FVector(0,0,Drop),Channel,Probe)&&
            Hit.ImpactNormal.Z>=MinNormalZ&&!ARidgeIsland::VehicleRoof(Hit);
    };
    if(Trace(At,Floor))return true;
    if(Floor.bBlockingHit&&ARidgeIsland::VehicleRoof(Floor))return false;
    if(Measured)for(FVector Edge:{FVector(4.,2.,0),FVector(-2.,4.,0),
        FVector(12.,0.,0),FVector(0.,12.,0),FVector(9.,9.,0),FVector(-9.,9.,0)})
    {
        FHitResult Other;
        if(Trace(At+Edge,Floor)&&Trace(At-Edge,Other)&&FMath::Abs(Floor.ImpactPoint.Z-Other.ImpactPoint.Z)<21.&&
            FMath::Abs(Floor.ImpactPoint.Z-At.Z)<30.&&FMath::Abs(Other.ImpactPoint.Z-At.Z)<30.)
        {
            Floor.ImpactPoint.Z=FMath::Max(Floor.ImpactPoint.Z,Other.ImpactPoint.Z);
            return true;
        }
    }
    return false;
}

template<class FClear>
static bool WalkAround(FFootBypass& Path,UWorld* Scene,const FCollisionQueryParams& Probe,
    const FVector& Feet,const FVector& Aim,double Now,FClear&& Clear,double Pitch=48.)
{
    if(Now<Path.Retry)return false;
    Path.Retry=Now+22.;
    const FVector Lift(0,0,98);
    const FCollisionShape Body=FCollisionShape::MakeCapsule(24,74);
    return Path.Plan(Feet,Aim,[&](const FVector& From,FVector& To)
    {
        FHitResult Floor;
        if(!Footing(Scene,To,76.,110.,Probe,Floor,true)||FMath::Abs(Floor.ImpactPoint.Z-From.Z)>34.)return false;
        To.Z=Floor.ImpactPoint.Z+1.5;
        return Clear(From,To)&&!Scene->SweepTestByChannel(From+Lift,To+Lift,FQuat::Identity,ECC_Pawn,Body,Probe);
    },Pitch);
}

static bool WalkAround(FFootBypass& Path,UWorld* Scene,const FCollisionQueryParams& Probe,
    const FVector& Feet,const FVector& Aim,double Now)
{
    return WalkAround(Path,Scene,Probe,Feet,Aim,Now,[](const FVector&,const FVector&){return true;});
}

// Sample one of the shared access paths in either direction. The same
// arc-length parameter drives scheduling, presentation and tests after a skip.
static void Portion(const FEntryWays& Library,const FEntryWays::FLeg& Leg,double Along,
                    bool Enter,FVector& Goal,FPassageSample& Sample)
{
    const auto* Nodes=Library.Nodes.GetData()+Leg.First;
    int Lo=0,Hi=Leg.Count-1;
    while(Lo+1<Hi)
    {
        const int Mid=(Lo+Hi)/2;
        if(Nodes[Mid].Arc<Along)Lo=Mid;
        else Hi=Mid;
    }
    const FVector A(Nodes[Lo].Point),B(Nodes[Hi].Point);
    const double Ratio=FMath::Clamp((Along-Nodes[Lo].Arc)/(Nodes[Hi].Arc-Nodes[Lo].Arc),0.,1.);
    const bool Flight=B.Z>A.Z+90.;
    Goal=FMath::Lerp(A,B,Ratio);
    Sample.Direction=(Enter?B-A:A-B).GetSafeNormal2D();
    if(Leg.Use==FEntryWays::Street)return;
    if(Leg.Use==FEntryWays::Foyer)
    {
        const double UntilDoor=Nodes[Leg.Count-2].Arc-Along;
        if(UntilDoor<=425.)Sample.Door=Leg.Door;
        if(UntilDoor<=210.){Sample.Stage=1;Sample.Entering=Enter;}
        return;
    }
    // Keep right on the measured treads. Adjacent flats blend the offset
    // away before the landing turns. The longitudinal coordinate stays
    // locked to the same eleven risers in both directions.
    if(Flight)
    {
        Goal+=FVector(-Sample.Direction.Y,Sample.Direction.X,0.)*30.;
    }
    else
    {
        double Side=0.;
        FVector Rail;
        if(Lo>0&&A.Z>Nodes[Lo-1].Point.Z+90.)
        {
            Side=1.-Ratio;
            Rail=A-FVector(Nodes[Lo-1].Point);
        }
        else if(Hi+1<Leg.Count&&Nodes[Hi+1].Point.Z>B.Z+90.)
        {
            Side=Ratio;
            Rail=FVector(Nodes[Hi+1].Point)-B;
        }
        if(Side>0.)
        {
            Rail=Rail.GetSafeNormal2D();
            Goal+=FVector(-Rail.Y,Rail.X,0.)*((Enter?30.:-30.)*Side);
        }
    }
    // A lobby lunch can reverse direction at node three. Keep this
    // junction as well as each outside connection on the shared centre.
    if(Hi<=3)
    {
        const FVector Entry=(FVector(Nodes[3].Point)-FVector(Nodes[0].Point)).GetSafeNormal2D();
        const double Weight=Lo==0?Ratio:Hi==3?1.-Ratio:1.;
        Goal+=FVector(-Entry.Y,Entry.X,0.)*((Enter?28.:-28.)*Weight);
    }
    Sample.Stage=Flight?2:1;
    Sample.Entering=Enter;
    Sample.Phase=Enter?Ratio:1.-Ratio;
    if(Flight)Sample.Clip=Enter?0:1;
    if(Along<=465.)Sample.Door=Leg.Door;
}

static void Inside(const FLanwan& L,const Neighbours::FVisit& V,int Id,double Along,bool Enter,
                   FVector& Goal,FPassageSample& Step)
{
    const auto& Library=L.EntryWays;
    const auto& Leg=Library.Legs[Id];
    const bool Seat=Leg.Seat();
    Step.Leg=Id;
    Portion(Library,Leg,Along,Enter,Goal,Step);
    if(!Seat||Along<Leg.Length-65.)return;
    const auto& C=L.World.Community.People[V.Person];
    const bool Playing=Leg.Use==FEntryWays::Arcade;
    bool Keys=false;
    float Heading=0;
    if(Playing)Heading=V.Facing.Rotation().Yaw;
    else if(const auto* Studio=L.Studios.Find(V.Person))
    {
        Heading=Studio->Heading;
        Keys=C.Origin.Trade!=Neighbours::ETrade::Artist;
    }
    else if(L.Rooms.IsValidIndex(C.Origin.Key-20000))
    {
        const auto& Room=L.Rooms[C.Origin.Key-20000];
        Heading=Room.StationYaw;
        Keys=Room.Activity==0;
    }
    else return;
    const FVector Front=FRotator(0,Heading,0).Vector();
    if(Along<Leg.Length)
    {
        if(Enter)Step.Direction=FMath::Lerp(Step.Direction,Front,
            FMath::SmoothStep(-65.,0.,Along-Leg.Length)).GetSafeNormal2D();
        return;
    }
    const double T=FMath::Clamp((Along-Leg.Length)/IndoorWays::SeatTime,0.,1.);
    const FVector Offset=Library.Point(Leg,Leg.Count-1)-Leg.Anchor;
    const FVector Depth=Front*FVector::DotProduct(Offset,Front);
    const FVector Side=Offset-Depth;
    const bool Left=FVector::DotProduct(Side,FVector(Front.Y,-Front.X,0))>0.;
    // Match the root offsets removed by entry_motion.py. Both feet and
    // the camera finish in the same place even on a left-side approach.
    Goal=Leg.Anchor+Side*(1.-FMath::SmoothStep(.22,.66,T))+Depth*(1.-FMath::SmoothStep(.015,.53,T));
    Step.Stage=3;Step.Heading=Heading;
    Step.Clip=(Keys?2:4)+int(Left);
    Step.Direction=Front;
    Step.Phase=T;
}

struct FWalk
{
    FVector A,B;
    double Began=0,End=0;
    int First=-1,Last=-1,Road=-1;

    // Reconstruct only a visit's booked endpoints. For example, an evening
    // outing leaves from work but ends at home. A former flat is off limits.
    bool Prepare(const FLanwan& L,const Neighbours::FVisit& V)
    {
        using namespace Neighbours;
        const auto& Life=L.World.Community;
        const auto* Origin=Life.Site(V.From);
        if(!Origin)return false;
        Began=V.Depart;End=V.Arrive;
        A=Origin->Point;B=V.Seat;
        const auto& Library=L.EntryWays;
        if(!Library.Legs.IsEmpty())
        {
            const auto& C=Life.People[V.Person];
            const auto& O=C.Origin;
            const int Flat=C.Home==O.Home?O.HomeWay:-1,Desk=C.Work==O.Work?O.WorkWay:-1;
            const bool Game=V.What==EActivity::Internet;
            First=V.From==C.Work&&V.What!=EActivity::Duty?Desk:V.From==C.Home?Flat:-1;
            if(V.What==EActivity::Duty)
            {
                Last=Desk;
                if(!O.Transit)
                {
                    if(First<0)First=Origin->EntranceWay;
                    if(Last<0)if(const auto* Work=Life.Site(V.Place))Last=Work->EntranceWay;
                }
            }
            else if(Game||V.What==EActivity::Lunch)
            {
                if(const auto* Place=Life.Site(V.Place))
                {
                    const int Slot=Game?C.Games.Seat:C.Lunch.Seat;
                    const auto& Chairs=Game?Place->Computers:Place->Takeaway;
                    if(Chairs.IsValidIndex(Slot))Last=Chairs[Slot].Way;
                }
            }
            else if(Library.Effort(First)>(End-Began)*384.)First=-1;
            if(First>=0)A=Library.Point(Library.Legs[First]);
            if(Last>=0)B=Library.Point(Library.Legs[Last]);
            if((First>=0&&Last>=0)||(V.What==EActivity::Duty&&Origin->StreetGrid&&!O.Transit))
                Road=Library.Link(V.From,V.Place);
        }
        if(V.State==EPlaceState::Returning){Swap(First,Last);Swap(A,B);}
        return End>Began;
    }

    // If a route has an uncharted portion, leave FWalk clipped to just
    // that portion for the incremental street search. Cross-island transit
    // keeps the same local access legs.
    bool Locate(const FLanwan& L,const Neighbours::FVisit& V,FVector& Goal,FPassageSample& Step)
    {
        if(First<0&&Last<0&&Road<0)return false;
        const auto& Library=L.EntryWays;
        if(First>=0&&V.What==Neighbours::EActivity::Duty&&V.State==Neighbours::EPlaceState::Outward)
        {
            const int Ready=L.World.Community.People[V.Person].Preparing();
            if(Ready>0&&L.World.Time/60.<Began+Ready)
            {
                const auto& Home=Library.Legs[First];
                Step.Leg=First;
                Step.Direction=(Library.Point(Home,Home.Count-2)-Library.Point(Home,Home.Count-1)).GetSafeNormal2D();
                Goal=Library.Point(Home,Home.Count-1);
                Step.Stage=4;Step.Clip=6;
                Step.Phase=FMath::Clamp((L.World.Time/60.-Began)/Ready,0.,1.);
                return true;
            }
            Began+=Ready;
        }
        int Lobby=0;
        if(V.From==V.Place&&V.What==Neighbours::EActivity::Lunch&&First>=0&&Last>=0)
        {
            const auto& StartLeg=Library.Legs[First];
            const auto& EndLeg=Library.Legs[Last];
            if(StartLeg.Count>=4&&EndLeg.Count>=4&&StartLeg.Door==EndLeg.Door&&
               Library.Point(StartLeg,3).Equals(Library.Point(EndLeg,3),1.))
                Lobby=FMath::FloorToInt(Library.Nodes[StartLeg.First+3].Arc);
        }
        const double StartCost=Library.Effort(First)-Lobby,FinishCost=Library.Effort(Last)-Lobby;
        const bool Shared=Road>=0;
        const double Street=Shared?Library.Legs[Road].Length:
            V.From==V.Place?FVector::Dist2D(A,B):
            FMath::Min(FVector::Dist2D(A,B)*1.16,(End-Began)*425.-.70*(StartCost+FinishCost));
        const double Cost=StartCost+FinishCost+FMath::Max(0.,Street);
        if(Cost<1.)return false;
        const double Now=L.World.Time/60.;
        const double Unit=(End-Began)/Cost;
        const double At=FMath::Clamp((Now-Began)/Unit,0.,Cost);
        if(First>=0&&At<StartCost)
        {
            Inside(L,V,First,Lobby+StartCost-At,false,Goal,Step);
            if(Lobby)Step.Door=0;
            return true;
        }
        if(Last>=0&&At>=Cost-FinishCost)
        {
            Inside(L,V,Last,Lobby+At-(Cost-FinishCost),true,Goal,Step);
            if(Lobby)Step.Door=0;
            return true;
        }
        if(First>=0&&At<StartCost+205.&&Library.Legs[First].Use!=FEntryWays::Foyer)Step.Door=Library.Legs[First].Door;
        if(Last>=0&&At>Cost-FinishCost-205.&&Library.Legs[Last].Use!=FEntryWays::Foyer)Step.Door=Library.Legs[Last].Door;
        if(!Shared)
        {
            Began+=StartCost*Unit;
            End-=FinishCost*Unit;
            return false;
        }
        const auto& Outside=Library.Legs[Road];
        const bool Forward=(V.State==Neighbours::EPlaceState::Returning?V.Place:V.From)==Outside.Door;
        const double Distance=At-StartCost;
        Portion(Library,Outside,Forward?Distance:Street-Distance,Forward,Goal,Step);
        Step.Leg=Road;
        return true;
    }
};

static bool Walk(const FLanwan& L,const Neighbours::FVisit& V,FNeighbourBody& Body,FVector& Goal,
                 int& RouteBudget,bool MustSee,FPassageSample& Step)
{
    FWalk Path;
    if(!Path.Prepare(L,V))return false;
    if(V.What==Neighbours::EActivity::Recover&&L.World.Time<=Path.Began*60.)
    {Goal=V.Seat;Body.Leg=0;Body.Search.Reset();return true;}
    if(Path.Locate(L,V,Goal,Step))
    {
        Body.Search.Reset();
        Body.Leg=7;
        return true;
    }
    const auto& Life=L.World.Community;
    FVector A=Path.A,B=Path.B;
    double Began=Path.Began,End=Path.End;
    const double Now=L.World.Time/60.;
    int Leg=V.State==Neighbours::EPlaceState::Returning?2:1;
    const double Distance=FVector::Dist2D(A,B);
    if(V.What!=Neighbours::EActivity::Duty&&(Distance>25000.||Distance>510.*(End-Began)))
    {
        const double Window=FMath::Min(10.,(End-Began)*.32);
        if(Now<Began+Window)
        {
            End=Began+Window;
            B=A+(B-A).GetSafeNormal2D()*(Window*385.);
            Leg+=2;
        }
        else if(Now>=End-Window)
        {
            Began=End-Window;
            A=B+(A-B).GetSafeNormal2D()*(Window*385.);
            Leg+=4;
        }
        else return false;
    }
    const int Date=Life.Minute/Neighbours::Day;
    if(Body.Leg!=Leg||Body.Plan!=V.Plan||Body.Date!=Date||
       Body.From!=V.From||Body.To!=V.Place||Body.Depart!=V.Depart)
    {
        // A new street may expose dozens of morning commuters at once.
        // Spread new searches across frames. Visible walkers and a meeting
        // with the player always keep their turn. Never reuse the route
        // to work as the walk from work to lunch after a time skip.
        if(RouteBudget<=0&&!Body.Figure&&!MustSee)return false;
        Body.Search.Reset();
        Body.Leg=Leg;Body.Plan=V.Plan;Body.Date=Date;
        Body.From=V.From;Body.To=V.Place;Body.Depart=V.Depart;
        Route(L,Body,FVector2D(A),FVector2D(B),RouteBudget);
    }
    else if(Body.Search.IsValid())
        Route(L,Body,FVector2D(A),FVector2D(B),RouteBudget);
    if(Body.Arc.IsEmpty())
    {
        if(Body.Search.IsValid()&&Body.Figure&&FVector::DistSquared2D(Body.Feet,A)<350.*350.)
        {Goal=Body.Feet;return true;}
        return false;
    }
    const double Alpha=FMath::Clamp((Now-Began)/FMath::Max(1.,End-Began),0.,1.);
    const double Along=Body.Arc.Last()*Alpha;
    int Hi=1;
    while(Hi<Body.Arc.Num()&&Body.Arc[Hi]<Along)++Hi;
    const FVector2D XY=Hi<Body.Arc.Num()?FMath::Lerp(Body.Walk[Hi-1],Body.Walk[Hi],
        (Along-Body.Arc[Hi-1])/FMath::Max(1.,Body.Arc[Hi]-Body.Arc[Hi-1])):Body.Walk.Last();
    Goal=FVector(XY,FMath::Lerp(A.Z,B.Z,Alpha));
    return true;
}
}

// A door has just one clear walking lane. Keep the landing free for the
// person coming out. The person arriving uses normal swept steps to yield,
// including across the hand-off from a timed walk to the final approach.
static bool YieldAtEntrance(const FLanwan& L,const FEntryWays::FLeg& Passage,int Key,
                            const FVector& Feet,FVector& Goal)
{
    const FVector Sill=L.EntryWays.Point(Passage,Passage.Count-2);
    const FVector Forward=(Passage.Anchor-Sill).GetSafeNormal2D();
    const FVector Side(-Forward.Y,Forward.X,0.);
    const FVector Here=Feet-Sill;
    const double Depth=Here|Forward,Offset=Here|Side;
    if(Depth>0.||Depth< -365.||FMath::Abs(Offset)>265.||FMath::Abs(Here.Z)>70.)return false;
    auto Exiting=[&](const FVector& Other)
    {
        const FVector Delta=Other-Sill;
        const double Ahead=Delta|Forward;
        return Ahead>=-136.&&Ahead<=275.&&FMath::Abs(Delta|Side)<135.&&FMath::Abs(Delta.Z)<70.;
    };
    bool Busy=false;
    for(const auto& Row:L.Guests)
        if(Row.Value.Figure&&Row.Value.LeavingDoor==Passage.Door&&Exiting(Row.Value.Feet))
        {Busy=true;break;}
    if(!Busy)for(const auto& Row:L.Traces)
    {
        const auto& T=Row.Value;
        if(T.Figure&&T.Door==Passage.Door&&T.Through&&T.Asked>0.&&L.World.Time-T.Asked<36.&&
           ((T.Goal-Sill)|Forward)<0.&&Exiting(T.Feet)){Busy=true;break;}
    }
    if(!Busy)
    {
        // Two arrivals from opposite sides of the pavement must not
        // both try to centre themselves in the opening at the same time.
        // Prefer the walker already closest to the sill. Break exact
        // ties by identity, independently of controller iteration order.
        if(Here.SizeSquared2D()>215.*215.)return false;
        auto Ahead=[&](int OtherKey,const FVector& Other)
        {
            const FVector Relative=Other-Sill;
            const double Front=Relative|Forward;
            if(OtherKey==Key||Front< -159.||Front>48.||FMath::Abs(Relative|Side)>118.||
               FMath::Abs(Relative.Z)>70.)return false;
            if(Front>0.)return true;
            const double Difference=Relative.SizeSquared2D()-Here.SizeSquared2D();
            return Difference<0.||(Difference==0.&&OtherKey<Key);
        };
        for(const auto& Row:L.Traces)
        {
            const auto& T=Row.Value;
            if(T.Figure&&T.Door==Passage.Door&&(!T.Asked||L.World.Time-T.Asked>=36.)&&
               Ahead(Row.Key,T.Feet)){Busy=true;break;}
        }
        if(!Busy)for(const auto& Row:L.Guests)
        {
            const auto& B=Row.Value;
            if(B.Figure&&B.Destination==Passage.Door&&!B.LeavingDoor&&Ahead(Row.Key,B.Feet))
            {Busy=true;break;}
        }
        if(!Busy)return false;
        Goal=Feet;
        // Somebody who has already approached alongside the leader
        // makes space on their own side. Those behind simply wait.
        if(Depth> -140.&&FMath::Abs(Offset)>23.&&FMath::Abs(Offset)<96.)
            Goal+=Side*((Offset<0.?-112.:112.)-Offset);
        return true;
    }
    // Far enough from the sill, simply stop. Reversing a stride here
    // would send an arrival back along the pavement they just walked.
    if(Depth<=-180.){Goal=Feet;return true;}
    // Back away from the jamb first. Keep the side we approached on,
    // and wait clear of the opening until the pavement is free.
    const double Sign=Offset< -1.?-1.:1.;
    Goal=Sill-Forward*FMath::Max(98.,-Depth)+Side*(Depth> -48.?Offset:Sign*168.);
    if(FMath::Abs(Offset)>147.&&Depth<=-48.)Goal=Feet;
    return true;
}

void FLanwan::Gatherings(ARidgePawn& P,float Dt)
{
    using Neighbours::EPlaceState;
    using Neighbours::EActivity;
    auto& Life=World.Community;
    auto* Island=P.Island.Get();
    MeetingFeet.Reset();
    if(!Life.Bound||!Island||Moves.IsEmpty())return;
    // Plan at most one new home/work pair per frame. A midnight move
    // must not send a resident back to the old front door until a reload.
    if(!Life.NewCommutes.IsEmpty())
    {
        const int MoverIndex=Life.NewCommutes.Pop(EAllowShrinking::No);
        if(!Island->ClassicFittings&&Life.People.IsValidIndex(MoverIndex))
        {
            OnTheWay::ConnectShifts(*this,*Island,MakeArrayView(&MoverIndex,1));
            Life.RefreshJourney(MoverIndex);
            LastPlanMinute=-1;
        }
    }
    auto* Scene=P.GetWorld();
    const FVector Here=P.GetActorLocation(),Eye=P.Eye->GetComponentLocation(),Lift(0,0,88);
    FCollisionQueryParams Probe(NAME_None,false,&P);
    for(const auto& Space:PersonalSpace)if(Space.Value.IsValid())Probe.AddIgnoredComponent(Space.Value.Get());
    const double Now=World.Time;
    // Visits, overtime and the two legs of a lunch trip supersede a normal
    // shift. A studio is a permanent second address, never a second identity.
    auto Visit=[&](int I,Neighbours::FVisit& V)
    {
        const bool Trip=Life.VisitAt(I,Now,V);
        if(Trip&&V.State!=EPlaceState::Working)return true;
        const auto* Post=Studios.Find(I);
        if(!Post)return Trip;
        const auto& C=Life.People[I];
        if(C.Hurt>=55||!C.Alive()||!C.AtWork(Life.Minute)||InBed(C.Origin.Key))return false;
        if(!Trip)
        {
            V=Neighbours::FVisit{};
            V.What=EActivity::Duty;
            V.Person=I;V.From=C.Home;V.Place=C.Work;
            V.State=EPlaceState::Working;
            V.Arrive=Life.Minute/1440*1440+C.Origin.Begin;
            V.Depart=V.Arrive+C.Origin.Duration;
        }
        V.Indoor=true;
        V.Seat=Post->Feet;
        V.Facing=FRotator(0,Post->Heading,0).Vector();
        return true;
    };
    if(LastPlanMinute!=Life.Minute||FVector::DistSquared2D(Here,SocialCenter)>720.*720.||
       FMath::Abs(Here.Z-SocialCenter.Z)>142.)
    {
        LastPlanMinute=Life.Minute;SocialCenter=Here;Around.Reset();
        TArray<int> Departures;
        TMap<int,double> Rank;
        Life.FindTravellers(Departures);
        for(const auto& Booking:Life.PhoneVisits)
            if(Life.Alive(Booking.Value.Person)&&Life.Minute<Booking.Value.Until)
                Departures.AddUnique(Booking.Value.Person);
        StudioIndex.Nearby(Here,[&](int I)
        {
            const FVector& Seat=Studios.FindChecked(I).Feet;
            if(FVector::DistSquared2D(Here,Seat)<FMath::Square(CharacterRange::Guest.Cm(true)+750.)&&FMath::Abs(Here.Z-Seat.Z-88.)<365.)
                Departures.AddUnique(I);
        },3);
        for(int I:Departures)
        {
            const auto& C=Life.People[I];
            if(!C.Alive())continue;
            Neighbours::FVisit V;
            if(!Visit(I,V))continue;
            if(V.Indoor&&FMath::Abs(Here.Z-V.Seat.Z-88.)>365.)continue;
            // Fixed workers stay at their own counter or desk on overtime.
            if(V.State==EPlaceState::Working&&(C.Origin.HasStation()||!V.Indoor))continue;
            if(V.Enclosed&&(V.State==EPlaceState::Waiting||V.State==EPlaceState::Together))continue;
            FVector Target=V.Seat;
            const double SearchRadius=CharacterRange::Commuter.Cm(true)+1000.;
            bool Close=FVector::DistSquared2D(Target,Here)<FMath::Square(SearchRadius);
            if(V.State==EPlaceState::Outward||V.State==EPlaceState::Returning)
            {
                OnTheWay::FWalk GuestWalk;
                FPassageSample Sample;
                if(!GuestWalk.Prepare(*this,V))continue;
                if(GuestWalk.Locate(*this,V,Target,Sample))
                {
                    // A street can detour around a whole block. Admit by the
                    // actual path, including its floor, never the door chord.
                    Close=FVector::DistSquared2D(Target,Here)<FMath::Square(SearchRadius)&&
                        (!Sample.Stage||FMath::Abs(Target.Z+88.-Here.Z)<704.);
                }
                else
                {
                    const FVector A=GuestWalk.A,B=GuestWalk.B;
                    if(!Close)
                    {
                        if(V.What!=EActivity::Duty&&FVector::DistSquared2D(A,B)>25000.*25000.)
                            Close=FVector::DistSquared2D(A,Here)<FMath::Square(SearchRadius)||FVector::DistSquared2D(B,Here)<FMath::Square(SearchRadius);
                        else Close=FMath::PointDistToSegment(FVector(Here.X,Here.Y,A.Z),A,B)<SearchRadius;
                    }
                    const double Part=FMath::Clamp((Now/60.-GuestWalk.Began)/FMath::Max(1.,GuestWalk.End-GuestWalk.Began),0.,1.);
                    Target=FMath::Lerp(A,B,Part);
                }
            }
            if(!Close)continue;
            Around.Add(I);
            const auto* Meeting=Life.Booking(I);
            const bool Expected=Life.CallWith(I,Now)||(Meeting&&(Meeting->ToldPlayer||Meeting->What==EActivity::Supper));
            const auto* Seen=Guests.Find(C.Origin.Key);
            // Give a conversation its space before a newly arrived passerby
            // chooses their first step in the street. Keep ongoing walks live.
            const bool MeetingNow=V.State==EPlaceState::Together||V.State==EPlaceState::Waiting;
            const double Bias=Expected?1.e10:MeetingNow?950.*950.:Seen&&Seen->Figure?625.*625.:0.;
            Rank.Add(I,FVector::DistSquared(Here,Target)-Bias);
        }
        for(auto It=Guests.CreateIterator();It;++It)
        {
            const int K=It.Key(),I=Life.Index(K);
            if(Around.Contains(I)||Fear.FindRef(K)>Now||
               (World.Injuries.FindRef(K)>=100&&Now-World.FatalAt.FindRef(K)<BodyDuration(K)))
            {Around.AddUnique(I);continue;}
            if(It.Value().Figure)
            {
                auto& Old=It.Value();
                const int Look=Life.People.IsValidIndex(I)?Life.People[I].Origin.Art:12;
                if(World.Injuries.FindRef(K)>=100)Lay(P,K,Old.Figure,Old.Feet,Old.Facing,World.Community.Outfit(K,Look),Look);
                else Leave(P,K,Old.Figure,Old.Feet,Old.Facing,World.Community.Outfit(K,Look),Look);
            }
            It.RemoveCurrent();
        }
        Around.Sort([&](int A,int B)
        {
            // Honour promises to the player even on a busy street.
            const double L=Rank.FindRef(A),R=Rank.FindRef(B);
            return L==R?A<B:L<R;
        });
    }
    // A passerby can go around a conversation. Hold a narrow strip only
    // between the live participants while the player is actually present.
    int Talking=ChatEnd>Now?TalkingTo:-1;
    if(Life.Plans.IsValidIndex(Life.Taken))Talking=Life.Plans[Life.Taken].Requester;
    FVector Line=FVector::ZeroVector;
    int Second=-1;
    if(Life.Alive(Talking))
    {
        int Speaking=Life.Key(Talking);
        const auto* Speaker=Locals.FindByPredicate([Speaking](const FIslandLocal& A){return A.Key==Speaking;});
        if(Speaker&&FVector::DistSquared(Here,Speaker->Feet)<450.*450.)
        {
            Line=FVector(Speaker->Feet.X,Speaker->Feet.Y,Here.Z);
            if(const auto* Plan=Life.Booking(Talking))
            {
                if(Talking==Plan->Host||Talking==Plan->Guest)Second=Plan->Partner(Talking);
            }
        }
        else Talking=-1;
    }
    else Talking=-1;
    int NewBodies=3,Visible=0,RouteBudget=560;
    int Bypasses=2;
    for(int I:Around)
    {
        if(!Life.People.IsValidIndex(I))continue;
        const auto& C=Life.People[I];
        const int Key=C.Origin.Key;
        const bool Dead=World.Injuries.FindRef(Key)>=100;
        const bool Panic=!Dead&&Fear.FindRef(Key)>Now;
        Neighbours::FVisit V;
        const bool Scheduled=Visit(I,V)&&
            (V.State!=EPlaceState::Working||(!C.Origin.HasStation()&&V.Indoor))&&
            !(V.Enclosed&&(V.State==EPlaceState::Waiting||V.State==EPlaceState::Together));
        if(!Scheduled&&!Guests.Contains(Key))continue;
        auto& B=Guests.FindOrAdd(Key);
        auto Hide=[&]()
        {
            B.Hands.Reset();B.Kind=0;
            if(!B.Figure)return;
            Island->CafeScreen(B.Figure,-1);
            const bool Plain=B.OffDuty&&!B.CasualSkin.IsEmpty();
            Leave(P,Key,B.Figure,B.Feet,B.Facing,Plain?B.CasualSkin:C.Origin.Skin,Plain?B.CasualArt:C.Origin.Art);
        };
        // Patrol equipment is for the duty actor. At a private gathering the
        // same resident uses a stable unarmed outfit, even after a reload.
        // Keep the outfit during panic and death so an emergency cannot
        // turn a guest back into an armed officer halfway through a stride.
        if(!Dead&&!Panic)
        {
            const bool Guard=C.Origin.Trade==Neighbours::ETrade::Security||
                (C.Origin.Art>=17&&C.Origin.Art<=19);
            const bool OffDuty=Guard&&!OfficeMoves.IsEmpty()&&V.State!=EPlaceState::Working;
            if(OffDuty&&B.CasualArt==INDEX_NONE)
            {
                const uint32 Mix=uint32(C.Persistent)*2654435761u;
                const int Usual=ResidentPose::Model(C.Origin.Art);
                const int Model=Usual==3?int(Mix%3u):Usual;
                B.CasualArt=12+Model;
                B.CasualSkin=FString::Printf(TEXT("W%d%d"),Model,int((Mix>>9)&1u));
                B.CasualSkin.AppendChar(TCHAR('a'+(Mix>>29)));
            }
            if(B.OffDuty!=OffDuty)
            {
                Hide();
                B.OffDuty=OffDuty;
            }
        }
        const auto& Wear=B.OffDuty?B.CasualSkin:C.Origin.Skin;
        const int Art=B.OffDuty?B.CasualArt:C.Origin.Art;
        if(Dead)
        {
            if(B.Figure)
            {
                Island->CafeScreen(B.Figure,-1);
                if(B.Kind)Island->WorkCase(B.Figure,0,B.Feet,0.f);
            }
            B.Hands.Reset();B.Kind=0;
            Lay(P,Key,B.Figure,B.Feet,B.Facing,Wear,Art);
            continue;
        }
        if(!Scheduled&&!Panic){Hide();continue;}
        const bool Walking=V.State==EPlaceState::Outward||V.State==EPlaceState::Returning;
        FVector At=V.Seat;
        FPassageSample Step;
        const bool AtWorkstation=V.Indoor&&V.State==EPlaceState::Working;
        const bool Seated=!Panic&&V.Indoor&&(V.What==EActivity::Internet||AtWorkstation);
        const bool Indoor=V.Indoor&&!Panic;
        if(Panic)
        {
            if(!B.Figure)continue;
            At=Escape(Key,B.Feet,B.Feet);
            if(Scheduled&&!B.Fleeing)Life.Disturb(Key);
        }
        else if(Walking)
        {
            if(!B.Figure&&(NewBodies<=0||Visible>=56))continue;
            const auto* Meeting=Life.Booking(I);
            if(!OnTheWay::Walk(*this,V,B,At,RouteBudget,Meeting&&Meeting->ToldPlayer,Step)){Hide();continue;}
        }
        else {B.Leg=0;B.Search.Reset();}
        const bool Sport=!Panic&&V.State==EPlaceState::Waiting&&V.What==EActivity::Exercise;
        const bool Amble=!Panic&&V.State==EPlaceState::Waiting&&!Indoor&&(V.What==EActivity::Stroll||
            (V.Partner<0&&V.What!=EActivity::Lunch&&V.Plan>=0));
        // Two people out for the afternoon walk side by side, stop, and walk on.
        const auto* Outing=Life.Plans.IsValidIndex(V.Plan)?&Life.Plans[V.Plan]:nullptr;
        const bool Together=!Panic&&Outing&&V.State==EPlaceState::Together&&!Outing->ToldPlayer&&
            (V.What==EActivity::Outing||V.What==EActivity::MakePeace);
        if(Together&&B.Figure)
        {
            const double Since=Now-60.*(Outing->Begin+Outing->Delay);
            const uint32 Mix=HashCombineFast(uint32(FMath::Max(0.,Since)/360.),uint32(V.Plan)*2654435761u);
            const FVector Way=FRotator(0,double(Mix%360u),0).Vector();
            At=Life.Spot(*Outing)+Way*(260.+double((Mix>>9)%420u));
            At+=FVector(-Way.Y,Way.X,0.)*(Outing->Host==I?-72.:72.);
            At.Z=B.Feet.Z;
        }
        if((Sport||Amble)&&B.Figure)
        {
            // Run laps, wander, or pace up and down while waiting for a friend.
            const auto* Ground=Life.Site(V.Place);
            if(B.Lap.IsZero()||FVector::DistSquared2D(B.Lap,B.Feet)<120.*120.||Now>=B.LapUntil)
            {
                const uint32 Mix=HashCombineFast(uint32(++B.Laps),uint32(C.Persistent)*2654435761u);
                const bool Rest=!Sport&&Mix%3u==0;
                B.LapUntil=Now+(Rest?130.+Mix%150u:420.);
                if(Rest)B.Lap=B.Feet+FVector(130.,0,0);
                else if(!Ground||V.Plan>=0||Ground->Bays.Num()<2)
                    B.Lap=V.Seat+FRotator(0,double(Mix%360u),0).Vector()*(V.Plan>=0?190.:520.);
                else B.Lap=Ground->Bays[(C.Persistent+B.Laps)%Ground->Bays.Num()]+
                    FRotator(0,double((Mix>>9)%360u),0).Vector()*170.;
                B.LapRest=Rest;
            }
            At=B.LapRest?B.Feet:FVector(B.Lap.X,B.Lap.Y,B.Feet.Z);
        }
        else B.Lap=FVector::ZeroVector;
        const bool Commuting=Walking&&!Panic&&V.What==EActivity::Duty;
        int ExitPriorityDoor=0;
        if(B.Figure&&Walking&&!Panic&&Step.Stage==0&&(Commuting||B.LeavingDoor>0))
        {
            // A queue may keep this walker indoors after the timetable
            // reaches the street. Exit through the measured opening first.
            const auto* OriginSite=Life.Site(V.State==EPlaceState::Returning?V.Place:V.From);
            if(OriginSite&&EntryWays.Legs.IsValidIndex(OriginSite->EntranceWay))
            {
                const auto& ExitLeg=EntryWays.Legs[OriginSite->EntranceWay];
                if(ExitLeg.Use==FEntryWays::Foyer&&ExitLeg.Count>=2)
                {
                    const FVector Sill=EntryWays.Point(ExitLeg,ExitLeg.Count-2);
                    const FVector Out=(Sill-ExitLeg.Anchor).GetSafeNormal2D();
                    const FVector Relative=B.Feet-Sill;
                    const double Outside=Relative|Out;
                    const double Lateral=FMath::Abs(Relative|FVector(-Out.Y,Out.X,0.));
                    // Turning onto the pavement does not mean the person
                    // behind the threshold already has a clear way in.
                    if(Relative.SizeSquared()<360.*360.&&Outside<136.&&Lateral<135.)ExitPriorityDoor=ExitLeg.Door;
                    if(ExitPriorityDoor&&Outside<53.&&Lateral<122.)
                    {
                        Step.Stage=1;Step.Direction=Out;Step.Leg=OriginSite->EntranceWay;
                        Step.Door=ExitLeg.Door;Step.Entering=false;At=Sill+Out*130.;
                    }
                }
            }
        }
        const bool Inside=Step.Stage>0;
        B.Destination=Commuting?(V.State==EPlaceState::Returning?V.From:V.Place):0;
        // A walk to a meeting or a shop uses the same narrow opening as
        // a commute. Do not let the timetable carry it through a queue.
        const bool Foyer=Walking&&!Panic&&EntryWays.Legs.IsValidIndex(Step.Leg)&&
            EntryWays.Legs[Step.Leg].Use==FEntryWays::Foyer;
        B.LeavingDoor=Foyer&&Inside&&!Step.Entering?EntryWays.Legs[Step.Leg].Door:ExitPriorityDoor;
        // A hidden pedestrian already inside the destination is handed
        // straight to the room. Opening the door just to draw the final
        // two steps produced a brief flash of a person in the doorway.
        if(Foyer&&Step.Entering&&!B.Figure&&!Traces.Contains(Key))continue;
        const auto& GuestBand=Inside||Indoor?CharacterRange::Guest:Commuting?CharacterRange::Commuter:CharacterRange::Street;
        if((Inside&&FMath::Abs(Here.Z-At.Z-88.)>430.)||
           (Indoor&&FMath::Abs(Here.Z-At.Z-88.)>224.)||
           FVector::DistSquared2D(B.Figure?B.Feet:At,Here)>FMath::Square(GuestBand.Cm(B.Figure.IsValid()))||FMath::Abs(Here.Z-At.Z)>1300.)
        {Hide();continue;}
        if(!B.Figure&&(NewBodies<=0||Visible>=56))continue;
        // One continuous walk: no jumps to where the timetable expects them.
        if(B.Figure&&!Panic&&!Sport&&!Amble&&!Together&&!Commuting&&FVector::Dist2D(At,B.Feet)>(Walking?1200.:230.)&&Observed(P,B.Feet))
        {Hide();continue;}
        if(!B.Figure&&!Panic)
        {
            int SourceDoor=INDEX_NONE;
            if(Commuting)
            {
                const auto* Source=Life.Site(V.State==EPlaceState::Returning?V.Place:V.From);
                SourceDoor=Source&&(!Inside||(Foyer&&!Step.Entering))?Source->Door:0;
            }
            if(!Enter(P,Key,B.Figure,B.Feet,B.Facing,At,C.Origin.Skin,C.Origin.Art,
                GuestBand.Protected()*100.,SourceDoor))continue;
            if(B.Figure){B.Stamp=Now;B.Sitting=false;--NewBodies;}
        }
        const FVector Last=B.Feet;
        const bool Entered=B.Sitting!=Indoor;
        const bool Fresh=!B.Figure||Now-B.Stamp>=75.||B.Stamp>Now;
        // A long delay can leave the schedule a block ahead. Keep taking
        // physical steps even when the next point has just come into view.
        const bool CanContinue=!Fresh&&!Indoor&&!B.Sitting;
        const bool MovingFromHere=CanContinue&&(!Inside||Foyer);
        const FEntryWays::FLeg* Landing=Foyer&&Inside?&EntryWays.Legs[Step.Leg]:nullptr;
        // A short errand can finish on the street leg with no final
        // indoor sample. Reach for the door before the handoff, while
        // there is still room for the leaf to swing.
        if(MovingFromHere&&Walking&&!Panic&&!Inside&&!B.LeavingDoor&&
           (Commuting||V.State==EPlaceState::Returning))
        {
            const auto* Arrival=Life.Site(V.State==EPlaceState::Returning?V.From:V.Place);
            if(Arrival&&EntryWays.Legs.IsValidIndex(Arrival->EntranceWay))
            {
                const auto& Passage=EntryWays.Legs[Arrival->EntranceWay];
                if(Passage.Use==FEntryWays::Foyer&&Passage.Count>=2&&
                   FVector::DistSquared(Last,EntryWays.Point(Passage,Passage.Count-2))<270.*270.)
                {
                    Landing=&Passage;
                    Step.Door=Passage.Door;
                }
            }
        }
        if(Step.Door||Inside)IndoorWays::Pass(*this,Key,Step,At);
        if(Landing&&(!Inside||Step.Entering))B.Destination=Landing->Door;
        if(MovingFromHere&&Landing&&(((!Inside||Step.Entering)&&YieldAtEntrance(*this,*Landing,Key,Last,At))||
            IndoorWays::StandClear(*this,*Landing,!Inside||Step.Entering,Last,At)))
        {
            B.Bypass.Clear();
            Step.Direction=At.Equals(Last,1.)?FRotator(0.,B.Facing,0.).Vector():(At-Last).GetSafeNormal2D();
        }
        B.Sitting=Indoor;
        if(Fresh||Entered||B.Stage!=Step.Stage||(Walking&&Step.Stage!=4)){B.LastBite=-1;B.EffectTime=Now;}
        // Recover a little time after giving way, using the actual stride.
        // Do not lock a late walker to the next anchor at a doorway.
        double Speed=Panic?334.:Sport?292.+(I%5)*7.:Amble||Together?121.+(I%5)*6.:185.+(I%5)*8.;
        if(MovingFromHere&&Walking&&!Panic&&Step.Leg>=0)
        {
            const double Behind=FVector::Dist2D(At,Last)-Speed*Dt;
            if(Behind>12.)Speed=FMath::Max(Speed,FMath::Min(241.,185.+Behind*.76));
        }
        const bool PassBy=Walking&&!Panic&&!Inside&&Talking>=0&&I!=Talking&&I!=Second&&
            FMath::Abs(At.Z+90.-Here.Z)<155.&&FVector::DistSquared2D(At,Here)<594.*594.;
        if(PassBy)
        {
            // Choose a side using the current stride instead of alternating
            // between two detours as the visitor passes the centre line.
            const FVector Ground(At.X,At.Y,Here.Z);
            const FVector Side=FVector::CrossProduct(FVector::UpVector,Line-Here).GetSafeNormal2D();
            const double Distance=FMath::PointDistToSegment(Ground,Here,Line);
            if(Distance<112.)
            {
                const double Dir=(MovingFromHere?Last-Here:Ground-Here)|Side;
                At+=Side*(Dir<0?-1.:1.)*(112.-Distance);
            }
        }
        if(!MovingFromHere||!Walking||Panic||Inside)B.Bypass.Clear();
        const FVector ScheduledPoint=At;
        if(B.Bypass.Active())At=B.Bypass.Next(Last,ScheduledPoint);
        if(MovingFromHere)
        {
            At=Last+(At-Last).GetClampedToMaxSize2D(Speed*FMath::Min(.08f,Dt));
            // A late traveller on a hill still stands on this step.
            At.Z=Last.Z;
        }
        else if(CanContinue&&Step.Stage==1&&Step.Entering)
            At=Last+(At-Last).GetClampedToMaxSize2D(237.*FMath::Min(.08f,Dt));
        B.Stamp=Now;
        // Use the same personal space both for the next stride and for
        // every link of a short detour. A clear wall trace alone misses
        // an oncoming pedestrian or a group standing on the pavement.
        auto RoomForStep=[&](const FVector& StepOrigin,const FVector& Candidate)
        {
            const double Clearance=Walking&&!Panic?91.:68.;
            if(P.GetActorEnableCollision()&&FMath::Abs(Candidate.Z+88.-Here.Z)<166.&&
               FVector::DistSquared2D(Candidate,Here)<Clearance*Clearance&&
               (!MovingFromHere||FVector::DistSquared2D(Candidate,Here)<=FVector::DistSquared2D(StepOrigin,Here)))return false;
            for(const auto& Other:Guests)if(Other.Key!=Key&&Other.Value.Figure)
            {
                const double Gap=FVector::DistSquared(Other.Value.Feet,Candidate);
                const double Need=Walking&&!Panic&&Other.Value.Leg==0&&
                    Other.Key!=Life.Key(V.Partner)?(MovingFromHere?115.:143.):86.;
                if(Gap<Need*Need&&(!MovingFromHere||Gap<=FVector::DistSquared(Other.Value.Feet,StepOrigin)))return false;
            }
            // Both sides of a handoff use the same clearance at the door.
            // Otherwise a walker can approach to 77 cm and permanently
            // block the other's first step, which needs 110 cm on a street.
            if(Commuting&&MovingFromHere&&!PedestrianSpace(*this,Key,Candidate,&StepOrigin,
                Foyer||B.LeavingDoor?77.:110.))return false;
            // Someone crossing the plaza for an errand also shares the
            // pavement with bodies between a room and a street controller.
            if(!Commuting||!MovingFromHere)
            {
                const FVector* OriginFeet=MovingFromHere?&StepOrigin:nullptr;
                // A hidden departure requested earlier in the frame
                // already owns its start, before FollowThrough draws it.
                if(!ClearOfDrivers(*this,Key,Candidate,OriginFeet)||
                   !ClearOfWalkers(Traces,Key,Candidate,OriginFeet,!B.Figure))return false;
            }
            return true;
        };
        auto Safe=[&](FVector& Candidate)
        {
            if(PassBy&&!MovingFromHere&&FMath::PointDistToSegment(
                FVector(Candidate.X,Candidate.Y,Here.Z),Here,Line)<82.)return false;
            FHitResult Ground;
            // A rendezvous is on the entrance level. Casting down from
            // above the next storey could put both guests in an attic.
            const bool ByDoor=!Walking&&!Panic;
            const double Range=MovingFromHere||Step.Leg>=0?95.:ByDoor||Step.Door?115.:410.;
            const double Drop=MovingFromHere?185.:500.;
            const bool Paved=Step.Leg>=0&&Walking&&!Panic;
            if(!OnTheWay::Footing(Scene,Candidate,Range,Drop,Probe,Ground,Paved)||
               (MovingFromHere&&FMath::Abs(Ground.ImpactPoint.Z-Last.Z)>36.))return false;
            Candidate.Z=Ground.ImpactPoint.Z+1.4;
            // Allow one kerb (22 cm) under the leading shoe. The upper
            // capsule still checks clearance from shins to crown.
            const FVector Torso=Paved?FVector(0,0,98):Lift;
            if(MovingFromHere&&Scene->SweepTestByChannel(Last+Torso,Candidate+Torso,FQuat::Identity,ECC_Pawn,
               FCollisionShape::MakeCapsule(24,Paved?74:77),Probe))return false;
            if(!MovingFromHere&&Scene->OverlapBlockingTestByChannel(Candidate+Torso,FQuat::Identity,ECC_Pawn,
               FCollisionShape::MakeCapsule(ByDoor?37:25,ByDoor?85:Paved?74:78),Probe))return false;
            return RoomForStep(Last,Candidate);
        };
        // The timetable continues during avoidance. A detour around another
        // walker may now finish behind us. Rejoin only when the next stretch
        // is clear, including both the floor and a sweep towards the route.
        const FVector ToSchedule=ScheduledPoint-Last;
        if(MovingFromHere&&B.Bypass.Active()&&B.Bypass.Index>0&&ToSchedule.SizeSquared2D()>105.*105.&&
           ((At-Last)|ToSchedule)<0.&&((B.Bypass.Steps.Last()-Last)|ToSchedule)<0.)
        {
            FVector Stretch=Last+ToSchedule.GetClampedToMaxSize2D(140.);
            Stretch.Z=Last.Z;
            if(Safe(Stretch))
            {
                B.Bypass.Clear();
                At=Last+ToSchedule.GetClampedToMaxSize2D(Speed*FMath::Min(.08f,Dt));
                At.Z=Last.Z;
            }
        }
        // The stool and counter are permanent colliders. Their floor heights
        // were measured when the room was fitted, not on the top of a stool.
        if(Indoor&&!B.Figure&&FVector::DistSquared(Here,At+Lift)<52.*52.)continue;
        if(!Indoor&&(!Inside||Foyer)&&!Safe(At))
        {
            if(Foyer&&!B.Figure)continue;
            if(MovingFromHere)
            {
                const FVector Forward=(At-Last).GetSafeNormal2D();
                const double StepCm=FVector::Dist2D(At,Last);
                At=Last;
                // Near a narrow door, wait behind the preceding pedestrian.
                // A failed short step must never become a full-speed sidestep.
                const bool Queue=Foyer&&Inside&&!Panic;
                if(!Queue&&Bypasses>0&&Walking&&!Panic&&Now>=B.Bypass.Retry&&
                   FVector::DistSquared2D(Last,ScheduledPoint)>105.*105.)
                {
                    --Bypasses;
                    OnTheWay::WalkAround(B.Bypass,Scene,Probe,Last,ScheduledPoint,Now,
                        [&](const FVector& StepOrigin,const FVector& To)
                        {
                            const FVector First=FMath::Lerp(StepOrigin,To,.1);
                            return RoomForStep(StepOrigin,First)&&RoomForStep(First,To);
                        });
                }
                const bool ChosenSide=Now<B.PassUntil;
                if(!ChosenSide)B.PassingSide=1;
                if(!Queue&&!B.Bypass.Active()&&StepCm>.5)for(double Angle:{51.,-51.,77.,-77.})
                {
                    if(ChosenSide&&Angle<0.)continue;
                    FVector Try=Last+Forward.RotateAngleAxis(Angle*B.PassingSide,FVector::UpVector)*StepCm;
                    if(!Safe(Try))continue;
                    At=Try;
                    if(!ChosenSide)
                    {
                        B.PassingSide=Angle>0.?1:-1;
                        B.PassUntil=Now+12.;
                    }
                    break;
                }
            }
            else
            {
                bool Found=false;
                for(int N=0;N<14;++N)
                {
                    FVector Try=At+FRotator(0,N*137+Key%90,0).Vector()*(48.+N*11.);
                    if(Safe(Try)){At=Try;Found=true;break;}
                }
                if(!Found)
                {
                    if(!B.Figure)continue;
                    At=Last;
                }
            }
        }
        // A sudden change of course starts with a turn, not a backward
        // walking cycle while the torso is still facing the previous point.
        const FVector StrideDirection=At-Last;
        const bool PivotFirst=Commuting&&MovingFromHere&&!Inside&&StrideDirection.SizeSquared2D()>.25&&
            FMath::Abs(FMath::FindDeltaAngleDegrees(double(B.Facing),StrideDirection.Rotation().Yaw))>75.+Dt*310.;
        if(PivotFirst)At=Last;
        const bool Moving=CanContinue&&FVector::DistSquared2D(Last,At)>.25;
        const bool Interacting=Hail.FindRef(Key)>Now&&!Panic;
        const auto* Call=Life.CallFor(Id);
        const bool Greeting=Call&&Call->Person==I&&!Walking&&
            FVector::DistSquared(At,Here)<600.*600.;
        FVector Face=Inside?Step.Direction:(Moving||PivotFirst)?StrideDirection:(Interacting||Greeting)?Here-At:
            Walking&&CanContinue?FRotator(0,B.Facing,0).Vector():V.Facing;
        const int FriendKey=Life.Key(V.Partner);
        const auto* FriendBody=Guests.Find(FriendKey);
        const bool Pair=V.State==EPlaceState::Together&&FriendBody&&FriendBody->Figure&&
            FVector::DistSquared(At,FriendBody->Feet)<365.*365.;
        if(Pair&&!Interacting&&!Moving)Face=FriendBody->Feet-At;
        const bool Turn=(int(Now/88.)%2)==(Life.Plans.IsValidIndex(V.Plan)&&Life.Plans[V.Plan].Host==I?0:1);
        const auto* Task=Life.Plans.IsValidIndex(V.Plan)?&Life.Plans[V.Plan]:nullptr;
        const bool NearTools=!Panic&&!Moving&&!Walking&&!Indoor&&Task&&I==Task->Host&&
            (V.What==EActivity::Repair||V.What==EActivity::Move)&&
            (V.State==EPlaceState::Waiting||V.State==EPlaceState::Together)&&
            Wear.StartsWith(TEXT("W"))&&FVector::DistSquared(At,Here)<FMath::Square(B.Kind?1620.:1450.);
        if(Fresh||!NearTools)B.Hands.Reset();
        const bool Helping=NearTools&&Task->WorkingTogether(Life.Minute);
        const bool Start=Helping||(NearTools&&Pair&&!Interacting);
        const int WorkingFrame=B.Hands.Tick(Start,Dt,ClipCount[ResidentPose::Repair]);
        const int Kit=NearTools&&(WorkingFrame>=0||Task->Reply!=Neighbours::EReply::Done)?
            (V.What==EActivity::Repair?1:2):0;
        if(WorkingFrame>=0)Face=V.Facing;
        int Clip=ResidentPose::Idle;
        if(WorkingFrame>=0)Clip=ResidentPose::Repair;
        else if(Moving)Clip=Panic||Sport?ResidentPose::Run:ResidentPose::Walk;
        else if(Sport)Clip=ResidentPose::SquatCycle;
        else if(Interacting||(Pair&&Turn))Clip=ResidentPose::Talk;
        else if(V.State==EPlaceState::Working)Clip=ResidentPose::Reach;
        else if(Pair&&V.What==EActivity::Repair)Clip=ResidentPose::Repair;
        else if(Pair&&V.What==EActivity::Move)Clip=ResidentPose::Pickup;
        // The spare spot next to a blocked one may be in plain view.
        if(!B.Figure&&!Panic&&Observed(P,At,GuestBand.Protected()*100.))continue;
        if(!B.Figure)
        {
            --NewBodies;B.Facing=Face.Rotation().Yaw;
        }
        B.Feet=At;
        if(Panic)Life.LeaveDanger(Key,At,Fear.FindRef(Key));
        B.Fleeing=Panic;
        B.Facing=Seated?V.Facing.Rotation().Yaw:Step.Stage==3?Step.Heading:
            Step.Stage==2?Step.Direction.Rotation().Yaw:FMath::FixedTurn(B.Facing,Face.Rotation().Yaw,Dt*310.);
        B.Cadence-=Dt;
        const int Frame=ClipStart[Clip]+(WorkingFrame>=0?WorkingFrame:int(FMath::Fmod(Now*1.25+I*37,ClipCount[Clip])));
        int Pose=0;
        const float* Anim=nullptr;
        auto Play=[&](const TCHAR* Sound,float Gain)
        {
            if(FVector::DistSquared(Here,At)<1050.*1050.)CueAt(P,Sound,At+Lift,Gain,.94f+.019f*(Key%7),1040);
        };
        if(Entered&&!Fresh&&Indoor&&Now>=V.Arrive*60.&&Now<V.Arrive*60.+5.&&
           (V.What==EActivity::Internet||V.What==EActivity::Lunch))
            Play(TEXT("Register"),Seated?.19f:.23f);
        if(Step.Clip>=0&&!EntryWays.Motion.IsEmpty()&&Wear.StartsWith(TEXT("W"))&&ResidentPose::Model(Art)<3)
        {
            const bool Stair=Step.Stage==2;
            Anim=EntryWays.Motion.GetData();
            const int Time=FMath::RoundToInt(Step.Phase*(Stair?132.f:Step.Stage==4?150.f:64.f));
            Pose=EntryWays.Start[Step.Clip]+Time;
            if(Step.Stage==4)
            {
                for(int BiteFrame:{19,49,83,103})
                {
                    if(B.LastBite>=BiteFrame||Time<BiteFrame)continue;
                    B.LastBite=BiteFrame;
                    if(!Fresh&&Time-BiteFrame<7)Play(BiteFrame==103?TEXT("ZipBag"):TEXT("PaperSlide"),BiteFrame==103?.24f:.16f);
                }
            }
            else if(Stair)
            {
                const int Gait=ClipCount[ResidentPose::Walk];
                const int Stride=int(Step.Phase*(5.5f*Gait))%Gait;
                StepSound(P,Key,At,ResidentPose::Walk,ClipStart[ResidentPose::Walk]+Stride);
            }
            else if(!Fresh&&B.Stage!=3&&!Step.Entering)Play(TEXT("Caster"),.21f);
        }
        else if(Seated&&!OfficeMoves.IsEmpty())
        {
            // Keep the hips in the seat even when turning to acknowledge a hail.
            const bool Keyboard=AtWorkstation&&C.Origin.Trade!=Neighbours::ETrade::Artist;
            const int State=Interacting?12:Keyboard?0:1;
            const int AtFrame=int(Scene->GetTimeSeconds()*15.7+Key*7);
            Pose=OfficeStart[State]+AtFrame%OfficeLength[State];
            Anim=OfficeMoves.GetData();
            if(Entered&&!Fresh)Play(TEXT("Caster"),.21f);
            if(!Interacting&&Now>=B.EffectTime)
            {
                const bool Typing=AtWorkstation?Keyboard:(int(Now/99.)+Key)%3!=0;
                Play(Typing?TEXT("HomeType"):TEXT("Click"),Typing?.139f:.23f);
                if(!AtWorkstation&&Typing)Play(TEXT("CoastDrive"),.115f);
                B.EffectTime=Now+(Typing?114.:36.)+I%19;
            }
        }
        else if(!Moving&&!Panic&&!MealPoses.IsEmpty()&&Wear.StartsWith(TEXT("W"))&&
               ((V.State==EPlaceState::Waiting&&V.What==EActivity::Lunch)||
                (V.State==EPlaceState::Together&&(V.What==EActivity::Supper||V.What==EActivity::Trial))))
        {
            // Stagger a tasting and the host's thank-you meal. Give
            // the guest a moment to answer instead of chewing in unison.
            int Served=C.Lunch.Arrive;
            if(V.What!=EActivity::Lunch)
            {
                const auto& Table=Life.Plans[V.Plan];
                Served=Table.Begin+Table.Delay+(I==Table.Host?2:7);
            }
            const int AtFrame=FMath::FloorToInt((Now-Served*60.)*1.25);
            if(AtFrame>=0&&AtFrame<MealPoses.Num()/ResidentPose::Width)
            {
                Anim=MealPoses.GetData();
                Pose=AtFrame;
                if(B.LastBite<0&&AtFrame<=5&&!Fresh)Play(TEXT("PaperSlide"),.23f);
                for(int BiteFrame:{0,70,141,212,232})
                {
                    if(B.LastBite<BiteFrame&&AtFrame>=BiteFrame)
                    {
                        B.LastBite=BiteFrame;
                        if(!Fresh&&AtFrame-BiteFrame<5&&BiteFrame)
                            Play(BiteFrame==232?TEXT("Crumbs"):TEXT("Bite"),BiteFrame==232?.204f:.247f);
                    }
                }
            }
        }
        if(!Anim)
        {
            Anim=Moves.GetData();
            Pose=StrideFrame(P,Key,Art,At,Clip,Frame);
        }
        Island->StreetPose(B.Figure,Wear,HitPose(Key,At,B.Facing,Scene->GetTimeSeconds()),B.Facing,
                           Anim,Pose,B.Cadence<=0||Entered||B.Stage!=Step.Stage);
        B.Stage=Step.Stage;
        if(B.Cadence<=0)B.Cadence=FVector::DistSquared(Here,At)<1480.*1480.?.025f:FVector::DistSquared(Here,At)>7600.*7600.?.125f:.057f;
        ++Visible;
        if(!B.Figure)continue;
        if(!Walking&&!Indoor&&!Panic)MeetingFeet.Add(B.Feet);
        // Give the home actor the final approach heading, including on a
        // diagonal last step. Its normal turn limit takes over at arrival.
        if(!Panic&&Step.Entering&&Step.Stage==1&&Step.Leg==C.Origin.HomeWay&&Step.Leg>=0&&
           C.Origin.HomePost&&C.Home==C.Origin.Home&&Rooms.IsValidIndex(Key-20000))
        {
            auto& Flat=Rooms[Key-20000];
            if(FVector::DistSquared(Flat.A,B.Feet)<95.*95.)Flat.Heading=B.Facing;
        }
        if(Kit||B.Kind)
        {
            Island->WorkCase(B.Figure,Kit,At,V.Facing.Rotation().Yaw);
            if(Kit!=B.Kind&&!Fresh)
            {
                if(Kit)Play(Kit==1?TEXT("Tools"):TEXT("BagDrop"),.24f);
                else if(!Panic&&!Walking)Play(B.Kind==1?TEXT("ZipBag"):TEXT("PaperSlide"),.21f);
            }
            B.Kind=Kit;
        }
        if(Seated&&!AtWorkstation&&!OfficeMoves.IsEmpty()&&FVector::DistSquared(At,Here)<1160.*1160.)
        {
            const Neighbours::FVenue* Site=Life.Site(V.Place);
            const int Slot=C.Games.Seat;
            if(Site&&Site->Computers.IsValidIndex(Slot))
            {
                const auto& Desk=Site->Computers[Slot];
                const int Cell=(int(FMath::Fmod(Scene->GetTimeSeconds()*12.,48.))+I*7)%48;
                Island->CafeScreen(B.Figure,Cell,Desk.Panel,Desk.View,Desk.Width,Desk.Height);
            }
        }
        else Island->CafeScreen(B.Figure,-1);
        if(Street.IsValidIndex(Key))World.Town[Key].Feet=At;
        if(Pair&&!Moving&&Turn&&Now>=NextExchange&&Now>=ChatEnd&&FVector::DistSquared(At,Here)<780.*780.&&
            !Scene->LineTraceTestByChannel(Eye,At+FVector(0,0,135),ECC_Visibility,Probe))
        {
            Overheard=V.Plan;SpeechTurn=Life.Plans[V.Plan].Host==I?0:1;
            HearUntil=Now+80;NextExchange=Now+91;
            CueAt(P,FString::Printf(TEXT("Talk%d"),I%4),At+Lift,.23f,.91f+(I%7)*.03f,1050);
            if(V.What==EActivity::Repair||V.What==EActivity::Move)
                CueAt(P,V.What==EActivity::Move?TEXT("PaperSlide"):TEXT("Tools"),At,.19f);
            if(V.What==EActivity::Trial||V.What==EActivity::Supper)CueAt(P,TEXT("Crockery"),At,.18f);
        }
    }
}
