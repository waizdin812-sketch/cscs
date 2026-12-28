// Compiled only into the offline Linux editor survey target. Use its actual
// loaded UE collision rather than a simplified map of furniture footprints.
// Positions in this file are feet (centimetres), including stair landings.
#include "Serialization/BufferArchive.h"
namespace IslandFoot
{
struct FFloor
{
    int32 Door,Level,Count,Type;
    double HalfW,HalfD,X,Y,Z,Ax,Ay,Bx,By;
    FVector At(double U,double V,double H=0.)const
    {
        return FVector((X+Ax*U+Bx*V)*100.,(Y+Ay*U+By*V)*100.,(Z+H)*100.+1.5);
    }
};
static const FFloor Floors[]={
#include "Plates132.inl"
};
struct FSurvey
{
    UWorld* Scene;
    FCollisionQueryParams Query;
    FCollisionShape Shape=FCollisionShape::MakeCapsule(25.5f,75.f);
    FVector Lift=FVector(0,0,96);
    int32 Search=0;
    explicit FSurvey(ARidgePawn& P):Scene(P.GetWorld()),Query(NAME_None,false,&P){}
    bool Clear(FVector& Pos,double Tol)const
    {
        FHitResult Hit;
        if(!Scene->LineTraceSingleByChannel(Hit,Pos+FVector(0,0,66),Pos-FVector(0,0,65),ECC_Pawn,Query)||
           Hit.ImpactNormal.Z<.74||FMath::Abs(Pos.Z-Hit.ImpactPoint.Z)>Tol)return false;
        Pos.Z=Hit.ImpactPoint.Z+1.5;
        return !Scene->OverlapBlockingTestByChannel(Pos+Lift,FQuat::Identity,ECC_Pawn,Shape,Query);
    }
    bool Leg(FVector Start,const FVector& Target,FVector& Out,double Tol=30.)const
    {
        const int Count=FMath::Max(1,FMath::CeilToInt(FVector::Dist2D(Start,Target)/32.));
        FVector From=Start;
        for(int I=1;I<=Count;++I)
        {
            auto To=FMath::Lerp(Start,Target,double(I)/Count);
            if(!Clear(To,Tol)||FMath::Abs(To.Z-From.Z)>32.)return false;
            if(Scene->SweepTestByChannel(From+Lift,To+Lift,FQuat::Identity,ECC_Pawn,Shape,Query))
            {
                // A step riser is passable only if the entire capsule
                // fits above it in both directions.
                if(FMath::Abs(To.Z-From.Z)<3.)return false;
                const FVector High(0,0,FMath::Max(To.Z,From.Z)+Lift.Z+1.);
                FVector A(From.X,From.Y,High.Z),B(To.X,To.Y,High.Z);
                if(Scene->SweepTestByChannel(A,B,FQuat::Identity,ECC_Pawn,Shape,Query)||
                   Scene->SweepTestByChannel(From+Lift,A,FQuat::Identity,ECC_Pawn,Shape,Query)||
                   Scene->SweepTestByChannel(B,To+Lift,FQuat::Identity,ECC_Pawn,Shape,Query))return false;
            }
            From=To;
        }
        Out=From;
        return true;
    }
    // A bounded A* search on the current landing. No diagonal cutting or
    // crossing levels, including the last connection to the target.
    bool Path(TArray<FVector>& Route,FVector To,bool Exterior=false,int32 Extra=0)
    {
        auto Push=[&](const FVector& Pos){if(FVector::DistSquared2D(Route.Last(),Pos)>1.)Route.Add(Pos);};
        const FVector Start=Route.Last();
        if(!Clear(To,Exterior?56.:31.))return false;
        FVector Finish;
        if(Leg(Start,To,Finish,Exterior?50.:30.)){Push(Finish);return true;}
        ++Search;
        constexpr int32 Radius=58,Side=Radius*2+1,Origin=Radius*Side+Radius;
        const double Pitch=Exterior?65.:Extra?31.:46.;
        struct FCell {FVector Pos;int32 Parent=-1;double Cost=1.e10;bool Used=false;};
        struct FItem {int32 K;double Score;};
        auto Less=[](const FItem& A,const FItem& B){return A.Score<B.Score;};
        TArray<FCell> Nodes;Nodes.SetNum(Side*Side);
        TArray<FItem> Open;
        Open.HeapPush(FItem{Origin,0.},Less);
        Nodes[Origin].Pos=Start;Nodes[Origin].Cost=0.;
        int Limit=Extra?4750:Exterior?1240:1450;
        while(Open.Num()&&Limit>0)
        {
            FItem Item;Open.HeapPop(Item,Less,EAllowShrinking::No);
            auto& Node=Nodes[Item.K];
            if(Node.Used)continue;
            Node.Used=true;--Limit;
            if(FVector::DistSquared2D(Node.Pos,To)<FMath::Square(Pitch*3.2)&&Leg(Node.Pos,To,Finish))
            {
                TArray<FVector> Chain;
                Chain.Add(Finish);
                for(int J=Item.K;J!=Origin;J=Nodes[J].Parent)Chain.Add(Nodes[J].Pos);
                for(int J=Chain.Num()-1;J>=0;)
                {
                    int End=J;
                    FVector Snap;
                    for(int K=FMath::Max(0,J-11);K<J;++K)if(Leg(Route.Last(),Chain[K],Snap)){End=K;break;}
                    Push(Chain[End]);
                    J=End-1;
                }
                return true;
            }
            for(int V=-1;V<=1;++V)for(int U=-1;U<=1;++U)
            {
                int X=Item.K%Side+U,Y=Item.K/Side+V;
                if(X<0||Y<0||X>=Side||Y>=Side)continue;
                int K=Y*Side+X;
                auto& Next=Nodes[K];
                const double Length=Node.Cost+(U&&V?Pitch*1.41421356:Pitch);
                if(Next.Used||Next.Cost<=Length)continue;
                const auto Spot=FVector(Start.X+(X-Radius)*Pitch,Start.Y+(Y-Radius)*Pitch,Node.Pos.Z);
                if(!Leg(Node.Pos,Spot,Next.Pos,30.)||(!Exterior&&FMath::Abs(Next.Pos.Z-To.Z)>22.))continue;
                Next.Parent=Item.K;Next.Cost=Length;
                Open.HeapPush(FItem{K,Length+FVector::Dist2D(Next.Pos,To)*1.11},Less);
            }
        }
        return false;
    }
};
}

void FLanwan::DriveAudit132(ARidgePawn& P)
{
    using namespace IslandFoot;
    auto* Map=P.Island.Get();
    if(!Map||Transit.Plans.IsEmpty())return;
    FSurvey Sweep(P);
    for(auto& Space:PersonalSpace)if(Space.Value.IsValid())Sweep.Query.AddIgnoredComponent(Space.Value.Get());
    for(auto& A:Travellers)if(A.Hull.IsValid())Sweep.Query.AddIgnoredComponent(A.Hull.Get());
    for(auto& U:Units)if(U.Car.Hull.IsValid())Sweep.Query.AddIgnoredComponent(U.Car.Hull.Get());
    for(TActorIterator<ARidgeDoor> It(P.GetWorld());It;++It)
        if(It->GetOwner()==Map)Sweep.Query.AddIgnoredActor(*It);
    TMap<int32,const FFloor*> Base;
    for(const auto& F:Floors)if(F.Level==1)Base.Add(F.Door,&F);
    const int32 Count=Transit.Stops.Num();
    TArray<int32> Order,For;For.Init(-1,Count);
    for(int I=0;I<Transit.Plans.Num();++I)
    {
        const auto& A=Transit.Plans[I];
        for(const auto& L:A.Legs)For[Transit.Links[L.Drive].End]=I;
    }
    for(int I=0;I<Count;++I)Order.Add(I);
    Order.Sort([&](int A,int B){return Transit.Stops[A].Door<Transit.Stops[B].Door;});
    FVector Last(8.e7,8.e7,8.e7);
    int32 Streamed=0;
    auto Stream=[&](const FVector& Where,bool Indoor=false)
    {
        const double Range=Indoor?1170.:2650.;
        if(FVector::DistSquared2D(Where,Last)>Range*Range||FMath::Abs(Last.Z-Where.Z)>258.)
        {
            P.SetActorLocation(Where+FVector(0,0,89),false,nullptr,ETeleportType::TeleportPhysics);
            Map->Stream(true);Last=Where;++Streamed;
        }
    };
    FBufferArchive Report;
    int32 Success=0,Reach=0,Apartments=0,Offices=0,Steps=0;
    int32 Version=13256;
    Report<<Version;
    int32 Total=Count;Report<<Total;
    for(int32 S:Order)
    {
        auto& Bay=Transit.Stops[S];
        auto& Plan=Transit.Plans[For[S]];
        bool Flat=S==Plan.Start&&Plan.Apartment>=0;
        bool Desk=S==Plan.Work&&Plan.Role>=0;
        const bool Hinge=Transit.Gates.Contains(Bay.Door)||Bay.Door>=IslandTransit::Rural;
        auto Line=Bay.Line;
        int32 LastOutside=Line.Num()-(Hinge?3:1);
        bool Refined=false;
        int32 Code=0,Level=1,Hole=-1,Room=-1;
        TArray<FVector> Result;
        FVector First(Line[0]);
        Stream(First);
        if(!Sweep.Clear(First,54.))Code=1;
        Result.Add(First);
        int J=1;
        // Keep the route close to the original sidewalk. If a tree, garden,
        // pole or retaining wall blocks the way, reconnect ahead of it.
        for(;!Code&&J<=LastOutside;)
        {
            const auto Previous=Result.Last();
            Stream(Previous);
            int End=J;
            while(End+1<=LastOutside&&FVector::DistSquared2D(Previous,FVector(Line[End+1]))<FMath::Square(534.))++End;
            bool Ok=false;
            for(int I=End;I>=J;--I)
            {
                FVector Out,To(Line[I]);
                if(Sweep.Clear(To,57.)&&Sweep.Leg(Previous,To,Out,44.))
                {
                    if(FVector::DistSquared2D(Out,Previous)>1.)Result.Add(Out);
                    J=I+1;Ok=true;break;
                }
            }
            if(!Ok)
            {
                const int Max=FMath::Min(LastOutside,End+14);
                for(int I=End;I<=Max;I++)
                {
                    const FVector To(Line[I]);
                    if(FVector::DistSquared2D(Previous,To)>FMath::Square(1580.))break;
                    if(Sweep.Path(Result,To,true)){J=I+1;Ok=true;break;}
                }
            }
            if(!Ok&&!Refined)
            {
                // Compressed straight runs can extend well beyond the 15.8 m
                // search window. Retry the remaining sidewalk once, keeping
                // the exact door points and rechecking every new leg in UE.
                Refined=true;
                for(int I=LastOutside;I>=J;--I)
                {
                    const FVector A(Line[I-1]),B(Line[I]);
                    const int Parts=FMath::CeilToInt(FVector::Dist2D(A,B)/350.);
                    for(int K=1;K<Parts;++K)
                    {
                        Line.Insert(FVector3f(FMath::Lerp(A,B,double(K)/Parts)),I+K-1);
                        ++LastOutside;
                    }
                }
                if(Line.Num()!=Bay.Line.Num())continue;
            }
            if(!Ok)Code=2;
        }
        const auto Threshold=FVector(Line[Hinge?LastOutside+1:LastOutside]);
        Stream(Threshold,true);
        if(!Code&&Hinge)
        {
            if(!Sweep.Path(Result,Threshold,true))Code=3;
            else
            {
                Hole=Result.Num()-1;
                if(!Sweep.Path(Result,FVector(Line.Last()),false))Code=4;
            }
        }
        if(!Code)++Success;
        else
            UE_LOG(LogTemp,Display,TEXT("FOOT132 stop=%d door=%d code=%d at=%s to=%s"),
                S,Bay.Door,Code,*Result.Last().ToString(),*FVector(Line[FMath::Min(J,Line.Num()-1)]).ToString());
        ++Reach;
        const int Outside=Result.Num();
        if(!Code&&(Flat||Desk))
        {
            const FFloor* B=Base.FindRef(Bay.Door);
            const auto& Staff=Rooms[Flat?Plan.Apartment:Plan.Role];
            const FVector Destination=Flat?Staff.B:Staff.A;
            if(!B)Code=5;
            if(B)
            {
                Level=1+FMath::RoundToInt((Destination.Z-B->Z*100.)/380.);
                if(Level<1||Level>B->Count||(B->Type==3&&Level>1))Code=6;
                for(int L=1;!Code&&L<Level;++L)
                {
                    double BaseZ=(L-1)*3.8;
                    auto Start=B->At(-.986,-3.021,BaseZ);
                    Stream(Start,true);
                    if(!Sweep.Path(Result,Start)&&!Sweep.Path(Result,Start,false,1)){Code=7;break;}
                    for(auto Target:{B->At(-.986,2.941,BaseZ+1.9),B->At(.986,2.941,BaseZ+1.9),B->At(.986,-3.021,BaseZ+3.8)})
                    {
                        FVector Touch;
                        if(!Sweep.Leg(Result.Last(),Target,Touch,42.)){Code=8;break;}
                        Result.Add(Touch);
                    }
                    if(!Code)++Steps;
                }
            }
            if(!Code)
            {
                Stream(Destination,true);
                auto Point=[&](const FVector& Spot){return Sweep.Path(Result,Spot)||Sweep.Path(Result,Spot,false,1);};
                if(Flat)
                {
                    if(!Point(Staff.Landing))Code=9;
                    else
                    {
                        Room=Result.Num()-1;
                        if(!Point(Destination))Code=10;
                        else ++Apartments;
                    }
                }
                else
                {
                    const FVector Axis=FRotator(0,Staff.StationYaw,0).Vector();
                    const FVector N(-Axis.Y,Axis.X,0.);
                    bool Found=Staff.Activity>=8&&Point(Destination);
                    for(const auto& Candidate:{FVector2D(-87,0),FVector2D(-65,68),FVector2D(-65,-68),FVector2D(0,79),
                                               FVector2D(0,-79),FVector2D(-116,0),FVector2D(-99,94),FVector2D(-99,-94),
                                               FVector2D(-104,39),FVector2D(-104,-39),FVector2D(-35,102),FVector2D(-35,-102)})
                    {
                        if(Found)break;
                        const FVector Spot=Destination+Axis*Candidate.X+N*Candidate.Y;
                        if(!Sweep.Scene->LineTraceTestByChannel(Spot+FVector(0,0,128),Destination+FVector(0,0,128),ECC_Pawn,Sweep.Query))
                            Found=Point(Spot);
                    }
                    if(!Found)Code=11;
                    else ++Offices;
                }
            }
            if(Code)
            {
                UE_LOG(LogTemp,Display,TEXT("LOBBY132 stop=%d door=%d level=%d code=%d floor=%d at=%s to=%s"),
                    S,Bay.Door,Level,Code,Flat,*Result.Last().ToString(),*Destination.ToString());
                Result.SetNum(Outside);Room=-1;
            }
        }
        if(Code>0&&Code<=4){Hole=-1;Result.Reset();}
        int32 N=Result.Num();
        Report<<S<<Code<<Level<<Hole<<Room<<N;
        for(auto& Pos:Result){FVector3f D(Pos);Report.Serialize(&D,12);}
        if(Reach%180==0)UE_LOG(LogTemp,Display,TEXT("SAMPLE132 n=%d access=%d flats=%d desks=%d stairs=%d streams=%d nodes=%d"),
            Reach,Success,Apartments,Offices,Steps,Streamed,Sweep.Search);
    }
    if(!FFileHelper::SaveArrayToFile(Report,*(FPaths::ProjectSavedDir()/TEXT("Access132.bin"))))return;
    UE_LOG(LogTemp,Display,TEXT("ROAD132 end doors=%d of=%d flats=%d desks=%d stairs=%d streams=%d searches=%d"),
        Success,Count,Apartments,Offices,Steps,Streamed,Sweep.Search);
}
