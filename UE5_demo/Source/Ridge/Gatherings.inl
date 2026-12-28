// Materialise the authoritative trip, not a second population near the player.
// Short walks follow the metre grid. Cross-island travel only materialises its
// local access legs. Obstacles, slopes and people are checked again in world.
struct FNeighbourSearch
{
    struct FCell {int Cell,G,F;};
    TArray<FCell> Open;
    TMap<int,FIntPoint> Via;
    int Start=-1,End=-1;
};

namespace OnTheWay
{
// One island-wide expansion limit for pedestrians. The open list only
// exists while a local search is unfinished, never in a resident save.
static void Route(const FLanwan& L,FNeighbourBody& Body,FVector2D From,FVector2D To,int& Budget)
{
    auto Snap=[&](FVector2D Point)
    {
        int X=FMath::FloorToInt(Point.X*.01)+1024,Y=FMath::FloorToInt(Point.Y*.01)+1024;
        int Best=-1,Range=13*13;
        for(int J=-12;J<=12;++J)for(int I=-12;I<=12;++I)
        {
            int K=X+I+(Y+J)*Lan::N;
            if(X+I<1||X+I>=Lan::N-1||!L.Roof.IsValidIndex(K)||I*I+J*J>=Range)continue;
            if((*L.Cost)[K]&&!L.Roof[K]){Range=I*I+J*J;Best=K;}
        }
        return Best;
    };
    if(!Body.Search.IsValid())
    {
        Body.Walk.Reset();Body.Arc.Reset();
        const int A=Snap(From),B=Snap(To);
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
        auto Less=[](const FPoint& U,const FPoint& V){return U.F<V.F;};
        auto& Open=Body.Search->Open;
        auto& Via=Body.Search->Via;
        const int A=Body.Search->Start,B=Body.Search->End;
        while(!Open.IsEmpty()&&Via.Num()<4700)
        {
            if(Budget<=0)return;
            --Budget;
            FPoint Current;
            Open.HeapPop(Current,Less,EAllowShrinking::No);
            if(Current.Cell==B)break;
            if(Via.FindChecked(Current.Cell).Y<Current.G)continue;
            const int X=Current.Cell%Lan::N,Y=Current.Cell/Lan::N;
            if(X<1||Y<1||X>=Lan::N-1||Y>=Lan::N-1)continue;
            for(int J=-1;J<=1;++J)for(int I=-1;I<=1;++I)
            {
                if(!I&&!J)continue;
                const int K=Current.Cell+I+J*Lan::N;
                if(!(*L.Cost)[K]||L.Roof[K])continue;
                if(I&&J&&(!(*L.Cost)[Current.Cell+I]||!(*L.Cost)[Current.Cell+J*Lan::N]))continue;
                int Score=Current.G+(I&&J?14:10);
                if(const auto* Previous=Via.Find(K);Previous&&Previous->Y<=Score)continue;
                const int DX=FMath::Abs(K%Lan::N-B%Lan::N),DY=FMath::Abs(K/Lan::N-B/Lan::N);
                Via.Add(K,FIntPoint(Current.Cell,Score));
                Open.HeapPush(FPoint{K,Score,Score+12*FMath::Max(DX,DY)+4*FMath::Min(DX,DY)},Less);
            }
        }
        if(!Via.Contains(B)){Body.Search.Reset();return;}
        for(int At=B;At!=A;At=Via.FindChecked(At).X)Body.Walk.Add(Lan::Point(At));
        Body.Walk.Add(Lan::Point(A));
        Algo::Reverse(Body.Walk);
        Body.Search.Reset();
    }
    if((Body.Walk.Last()-To).Size()<170.)Body.Walk.Add(To);
    Body.Arc.Add(0.);
    for(int J=1;J<Body.Walk.Num();++J)
        Body.Arc.Add(Body.Arc.Last()+(Body.Walk[J]-Body.Walk[J-1]).Size());
}

static bool Walk(const FLanwan& L,const Neighbours::FVisit& V,FNeighbourBody& Body,FVector& Goal,int& RouteBudget,bool MustSee)
{
    using Neighbours::EPlaceState;
    const auto& Life=L.World.Community;
    const auto* Origin=Life.Site(V.From);
    if(!Origin)return false;
    const bool Back=V.State==EPlaceState::Returning;
    FVector A=Back?V.Seat:Origin->Point,B=Back?Origin->Point:V.Seat;
    double Began=V.Depart,End=V.Arrive;
    const double Now=L.World.Time/60.;
    int Leg=Back?2:1;
    const double Distance=FVector::Dist2D(A,B);
    if(Distance>25000.||Distance>510.*(End-Began))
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

void FLanwan::Gatherings(ARidgePawn& P,float Dt)
{
    using Neighbours::EPlaceState;
    using Neighbours::EActivity;
    auto& Life=World.Community;
    auto* Island=P.Island.Get();
    MeetingFeet.Reset();
    if(!Life.Bound||!Island||Moves.IsEmpty())return;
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
        StudioIndex.Nearby(Here,[&](int I)
        {
            const FVector& Seat=Studios.FindChecked(I).Feet;
            if(FVector::DistSquared2D(Here,Seat)<3430.*3430.&&FMath::Abs(Here.Z-Seat.Z-88.)<365.)
                Departures.AddUnique(I);
        });
        for(int I:Departures)
        {
            const auto& C=Life.People[I];
            if(!C.Alive())continue;
            Neighbours::FVisit V;
            if(!Visit(I,V))continue;
            if(V.Indoor&&FMath::Abs(Here.Z-V.Seat.Z-88.)>365.)continue;
            // Fixed workers stay at their own counter or desk on overtime.
            if(V.State==EPlaceState::Working&&C.Origin.HasStation())continue;
            bool Close=FVector::DistSquared2D(V.Seat,Here)<5750.*5750.;
            if(!Close&&(V.State==EPlaceState::Outward||V.State==EPlaceState::Returning))
            {
                const auto* Home=Life.Site(V.From);
                if(Home)
                {
                    const FVector A=Home->Point,B=V.Seat;
                    if(FVector::DistSquared2D(A,B)>25000.*25000.)
                        Close=FVector::DistSquared2D(A,Here)<9600.*9600.||FVector::DistSquared2D(B,Here)<9600.*9600.;
                    else Close=FMath::PointDistToSegment(FVector(Here.X,Here.Y,A.Z),A,B)<8300.;
                }
            }
            if(!Close)continue;
            Around.Add(I);
            FVector Target=V.Seat;
            if(V.State==EPlaceState::Outward||V.State==EPlaceState::Returning)
            {
                if(const auto* Home=Life.Site(V.From))
                {
                    const double Part=FMath::Clamp((Now/60.-V.Depart)/FMath::Max(1,V.Arrive-V.Depart),0.,1.);
                    Target=FMath::Lerp(Home->Point,V.Seat,V.State==EPlaceState::Returning?1.-Part:Part);
                }
            }
            const auto* Meeting=Life.Booking(I);
            const bool Expected=Meeting&&(Meeting->ToldPlayer||Meeting->What==EActivity::Supper);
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
            if(It.Value().Figure)Island->StreetPose(It.Value().Figure,FString(),It.Value().Feet,0,nullptr,0,false);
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
    int NewBodies=2,Visible=0,RouteBudget=420;
    for(int I:Around)
    {
        if(!Life.People.IsValidIndex(I))continue;
        const auto& C=Life.People[I];
        const int Key=C.Origin.Key;
        const bool Dead=World.Injuries.FindRef(Key)>=100;
        const bool Panic=!Dead&&Fear.FindRef(Key)>Now;
        Neighbours::FVisit V;
        const bool Scheduled=Visit(I,V)&&
            (V.State!=EPlaceState::Working||!C.Origin.HasStation());
        if(!Scheduled&&!Guests.Contains(Key))continue;
        auto& B=Guests.FindOrAdd(Key);
        auto Hide=[&]()
        {
            B.Hands.Reset();B.Kind=0;
            if(B.Figure)Island->StreetPose(B.Figure,FString(),B.Feet,0,nullptr,0,false);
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
            if(B.Figure&&Now-World.FatalAt.FindRef(Key)<BodyDuration(Key)&&FVector::Dist2D(B.Feet,Here)<4350)
                Island->StreetPose(B.Figure,Wear,B.Feet,B.Facing,Moves.GetData(),
                    FallFrame(P,Key,Art,B.Feet),true);
            else Hide();
            continue;
        }
        if(!Scheduled&&!Panic){Hide();continue;}
        const bool Walking=V.State==EPlaceState::Outward||V.State==EPlaceState::Returning;
        FVector At=V.Seat;
        const bool AtWorkstation=V.Indoor&&V.State==EPlaceState::Working;
        const bool Seated=!Panic&&V.Indoor&&(V.What==EActivity::Internet||AtWorkstation);
        const bool Indoor=V.Indoor&&!Panic;
        if(Panic)
        {
            if(!B.Figure)continue;
            At=Escape(Key,B.Feet,B.Feet);
            if(Scheduled)Life.Disturb(Key);
        }
        else if(Walking)
        {
            if(!B.Figure&&(NewBodies<=0||Visible>=20))continue;
            const auto* Meeting=Life.Booking(I);
            if(!OnTheWay::Walk(*this,V,B,At,RouteBudget,Meeting&&Meeting->ToldPlayer)){Hide();continue;}
        }
        else {B.Leg=0;B.Search.Reset();}
        if((Indoor&&FMath::Abs(Here.Z-At.Z-88.)>224.)||
           FVector::DistSquared2D(At,Here)>4300.*4300.||FMath::Abs(Here.Z-At.Z)>1300.)
        {Hide();continue;}
        if(!B.Figure&&(NewBodies<=0||Visible>=20))continue;
        const FVector Last=B.Feet;
        const bool Entered=B.Sitting!=Indoor;
        const bool Fresh=!B.Figure||Now-B.Stamp>=75.||B.Stamp>Now;
        const bool MovingFromHere=!Fresh&&!Indoor&&!B.Sitting&&FVector::Dist2D(At,Last)<1850.;
        B.Sitting=Indoor;
        if(Fresh||Entered||Walking){B.LastBite=-1;B.EffectTime=Now;}
        const double Speed=Panic?334.:185.+(I%5)*8.;
        const bool PassBy=Walking&&!Panic&&Talking>=0&&I!=Talking&&I!=Second&&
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
        if(MovingFromHere)At=Last+(At-Last).GetClampedToMaxSize2D(Speed*FMath::Min(.08f,Dt));
        B.Stamp=Now;
        auto Safe=[&](FVector& Candidate)
        {
            const double Clearance=Walking&&!Panic?91.:68.;
            if(FVector::DistSquared2D(Candidate,Here)<Clearance*Clearance)return false;
            if(PassBy&&!MovingFromHere&&FMath::PointDistToSegment(
                FVector(Candidate.X,Candidate.Y,Here.Z),Here,Line)<82.)return false;
            FHitResult Ground;
            // A rendezvous is on the entrance level. Casting down from
            // above the next storey could put both guests in an attic.
            const bool ByDoor=!Walking&&!Panic;
            const double Range=MovingFromHere?95.:ByDoor?115.:410.;
            const double Drop=MovingFromHere?185.:500.;
            if(!Scene->LineTraceSingleByChannel(Ground,Candidate+FVector(0,0,Range),Candidate-FVector(0,0,Drop),
                ECC_WorldStatic,Probe)||Ground.ImpactNormal.Z<.74||
               (MovingFromHere&&FMath::Abs(Ground.ImpactPoint.Z-Last.Z)>36.))return false;
            Candidate.Z=Ground.ImpactPoint.Z+1.4;
            if(MovingFromHere&&Scene->SweepTestByChannel(Last+Lift,Candidate+Lift,FQuat::Identity,ECC_Pawn,
               FCollisionShape::MakeCapsule(24,77),Probe))return false;
            if(!MovingFromHere&&Scene->OverlapBlockingTestByChannel(Candidate+Lift,FQuat::Identity,ECC_Pawn,
               FCollisionShape::MakeCapsule(ByDoor?37:25,ByDoor?85:78),Probe))return false;
            for(const auto& Other:Guests)if(Other.Key!=Key&&Other.Value.Figure&&
                FVector::DistSquared(Other.Value.Feet,Candidate)<
                    FMath::Square(Walking&&!Panic&&Other.Value.Leg==0&&
                        Other.Key!=Life.Key(V.Partner)?(MovingFromHere?115.:143.):86.))return false;
            return true;
        };
        // The stool and counter are permanent colliders. Their floor heights
        // were measured when the room was fitted, not on the top of a stool.
        if(Indoor&&FVector::DistSquared(Here,At+Lift)<52.*52.){Hide();continue;}
        if(!Indoor&&!Safe(At))
        {
            if(MovingFromHere)
            {
                const FVector Forward=(At-Last).GetSafeNormal2D();
                At=Last;
                for(double Angle:{51.,-51.,82.,-82.})
                {
                    FVector Try=Last+Forward.RotateAngleAxis(Angle,FVector::UpVector)*Speed*FMath::Min(.08f,Dt);
                    if(Safe(Try)){At=Try;break;}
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
                if(!Found){Hide();continue;}
            }
        }
        const bool Moving=MovingFromHere&&FVector::DistSquared2D(Last,At)>.25;
        const bool Interacting=Hail.FindRef(Key)>Now&&!Panic;
        FVector Face=Moving?(At-Last):Interacting?Here-At:V.Facing;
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
        else if(Moving)Clip=Panic?ResidentPose::Run:ResidentPose::Walk;
        else if(Interacting||(Pair&&Turn))Clip=ResidentPose::Talk;
        else if(V.State==EPlaceState::Working)Clip=ResidentPose::Reach;
        else if(Pair&&V.What==EActivity::Repair)Clip=ResidentPose::Repair;
        else if(Pair&&V.What==EActivity::Move)Clip=ResidentPose::Pickup;
        if(!B.Figure)
        {
            --NewBodies;B.Facing=Face.Rotation().Yaw;
        }
        B.Feet=At;
        B.Facing=Seated?V.Facing.Rotation().Yaw:FMath::FixedTurn(B.Facing,Face.Rotation().Yaw,Dt*310.);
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
        if(Seated&&!OfficeMoves.IsEmpty())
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
                for(int Mark:{0,70,141,212,232})
                {
                    if(B.LastBite<Mark&&AtFrame>=Mark)
                    {
                        B.LastBite=Mark;
                        if(!Fresh&&AtFrame-Mark<5&&Mark)
                            Play(Mark==232?TEXT("Crumbs"):TEXT("Bite"),Mark==232?.204f:.247f);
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
                           Anim,Pose,B.Cadence<=0||Entered);
        if(B.Cadence<=0)B.Cadence=FVector::DistSquared(Here,At)<1480.*1480.?.025f:.057f;
        ++Visible;
        if(!B.Figure)continue;
        if(!Walking&&!Indoor&&!Panic)MeetingFeet.Add(B.Feet);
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
