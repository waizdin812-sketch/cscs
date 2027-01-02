// Huangying's narrow storefront faces the vehicle compound across the street.
// Local X runs out of the station, Y follows the dispatch lane. All distances in cm.
namespace PrecinctYard
{
constexpr double Floor=20;
static FVector Stall(const FIslandPrecinct& S,int Bay)
{
    return S.Point(2420,-390-290*Bay,Floor+1);
}
static void Build(ARidgeIsland& Map,const FIslandPrecinct& S,const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Finishes)
{
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Map);
    Mesh->SetWorldLocationAndRotation(S.Center,FRotator(0,S.Yaw,0));
    Mesh->SetCollisionProfileName(TEXT("BlockAll"));
    Mesh->SetCullDistance(23000);
    TArray<FVector> Points,Normals;
    TArray<FColor> Colors;
    TArray<FVector2D> UV;
    TArray<int> Tri;
    auto Flush=[&](int Id,int Material,bool Solid){
        Mesh->CreateMeshSection(Id,Points,Tri,Normals,UV,Colors,{},Solid);
        Mesh->SetMaterial(Id,Finishes[Material].Get());
        Points.Reset();Tri.Reset();Normals.Reset();Colors.Reset();UV.Reset();
    };
    auto Quad=[&](FVector P,FVector A,FVector B,FColor Tint){
        const auto N=FVector::CrossProduct(A,B).GetSafeNormal();
        int J=Points.Num();
        for(int K:{0,1,2,3})
        {
            double X=K==1||K==2,Y=K>=2;
            Points.Add(P+A*X+B*Y);Normals.Add(N);Colors.Add(Tint);
            UV.Emplace(X*A.Size()*.01,Y*B.Size()*.01);
        }
        Tri.Append({J,J+2,J+1,J,J+3,J+2});
    };
    auto Block=[&](double X,double Y,double Base,double L,double W,double H,FColor Tint){
        FVector P(X-L*.5,Y-W*.5,Base),A(L,0,0),B(0,W,0),C(0,0,H);
        Quad(P+C,A,B,Tint);Quad(P,B,A,Tint);
        Quad(P,A,C,Tint);Quad(P+B,C,A,Tint);
        Quad(P,C,B,Tint);Quad(P+A,B,C,Tint);
    };
    const FColor Stone(159,164,165),Steel(24,43,65),White(226,230,220),Yellow(239,170,32);
    Block(2230,-650,Floor-60,1320,1960,60,Stone);
    Flush(0,7,true);
    // A separate pedestrian entrance and a clear throat in line with the bays.
    auto Rail=[&](double X,double Y,int Axis,double Length,double H){
        auto Piece=[&](double T,double Width,double Depth,double Z,double Height,FColor Tint){
            Block(X+(Axis?0:T),Y+(Axis?T:0),Z,Axis?Depth:Width,Axis?Width:Depth,Height,Tint);
        };
        Piece(0,Length,19,0,Floor+29,Stone);
        for(double Z:{Floor+35,Floor+H})Piece(0,Length,7,Z,6,Steel);
        const int Count=FMath::CeilToInt(Length/17.);
        for(int I=0;I<=Count;++I)Piece(Length*(I/double(Count)-.5),4,4,Floor+29,H-18,Steel);
        const int Posts=FMath::CeilToInt(Length/224.);
        for(int I=0;I<=Posts;++I)
        {
            double T=Length*(I/double(Posts)-.5);
            Piece(T,25,25,0,Floor+H+12,Stone);
            Piece(T,29,29,Floor+H+12,7,Steel);
            Piece(T,25.5,25.5,Floor+H-13,6,Yellow);
        }
    };
    Rail(2870,-650,1,1920,152);Rail(2240,-1610,0,1260,152);
    Rail(2240,310,0,1260,152);Rail(1610,35,1,550,120);
    Rail(1610,-1385,1,450,120);
    for(int Side:{-1,1})
    {
        Rail(529,Side*334,1,324,71);
        Rail(454,Side*496,0,150,71);
    }
    Flush(1,9,true);
    for(int J=0;J<4;++J)Block(2440,-245-290*J,Floor+.8,596,9,1.4,White);
    for(int J=0;J<3;++J)
    {
        Block(2735,-390-290*J,Floor+1,12,290,1,White);
        for(int Side:{-1,1})Block(2634,-390-290*J+Side*74,Floor+1,18,54,12,Yellow);
    }
    for(int J=0;J<10;++J)Block(1630,-290-83*J,Floor+1,56,38,1,Yellow);
    Flush(2,9,false);
    FRandomStream Rand(2311);
    auto Hedge=[&](double X,double Y,int Axis,double Length){
        Block(X,Y,Floor,Axis?59:Length,Axis?Length:59,27,Stone);
        for(int K=0;K<Length*1.6;++K)
        {
            double T=Rand.FRandRange(-Length*.48,Length*.48);
            double W=Rand.FRandRange(-24,24);
            FVector P(X+(Axis?W:T),Y+(Axis?T:W),Floor+Rand.FRandRange(38,76)-FMath::Abs(W)*.5);
            double G=Rand.FRandRange(.52,1.);
            FColor Leaf(43*G,102*G,30*G);
            auto R=FRotator(Rand.FRandRange(-32,32),Rand.FRandRange(-180,180),0);
            FVector A=R.Vector()*Rand.FRandRange(12,23);
            FVector B=R.RotateVector(FVector(0,14,7));
            Quad(P,A,B,Leaf);Quad(P,B,A,Leaf);
            Quad(P,B,FVector(0,0,-26),Leaf);Quad(P,FVector(0,0,-26),B,Leaf);
        }
    };
    for(int Side:{-1,1})Hedge(475,Side*330,1,277);
    Hedge(1680,38,1,462);Hedge(1680,-1392,1,302);
    Hedge(2270,236,0,1070);Hedge(2270,-1545,0,1080);
    Flush(3,13,false);
    Mesh->RegisterComponent();
}
}

void FLanwan::Standby(ARidgePawn& P)
{
    const auto* Station=MotorStation();
    if(!Station||!CarModel.IsValid())return;
    for(int I=0;I<3;++I)
    {
        auto& A=MotorPool[I];
        const FVector Park=PrecinctYard::Stall(*Station,I);
        const bool Ready=Pursuit.Bay!=I&&!Units.ContainsByPredicate([I](const FPoliceUnit& U){return U.Bay==I;});
        if(!Ready||(FVector::DistSquared2D(Park,P.GetActorLocation())>14000.*14000.&&
           (!A.Vehicle.IsValid()||!A.Vehicle->WasRecentlyRendered(.5f))))
        {
            if(A.Vehicle.IsValid())HideCar(P,A);
            continue;
        }
        if(A.Vehicle.IsValid())continue;
        A.Index=11000+I*2;A.Police=A.Parked=true;
        A.Feet=Park;A.Facing=Station->Yaw+180;
        ShowCar(P,A,I==1&&DeliveryVan.IsValid());
        if(A.Beacon.IsValid())A.Beacon->SetVisibility(false);
        A.Vehicle->SetWorldLocationAndRotation(Park,FRotator(0,A.Facing,0));
    }
}

// Leave the stall nose first. The final tangent joins the baked street lane.
static void LeaveYard(const FIslandPrecinct& S,FPoliceUnit& U,const FIslandTrip& Road)
{
    auto& Lane=U.Exit;
    auto Append=[&](FVector Point){
        const float Distance=Lane.Arc.Num()?Lane.Arc.Last()+FVector::Dist2D(Lane.Points.Last(),Point):0.f;
        Lane.Points.Add(Point);Lane.Arc.Add(Distance);
    };
    const FVector A=PrecinctYard::Stall(S,U.Bay);
    Append(A);
    const FVector B=A-FRotator(0,S.Yaw,0).Vector()*815.;
    Append(B);
    const FVector D=Road.Points[0];
    const FVector Control=B-FRotator(0,S.Yaw,0).Vector()*314.;
    const FVector C=D-(Road.Points[1]-D).GetSafeNormal2D()*250.;
    for(int K=1;K<=15;++K)
    {
        const double T=K/15.,V=1.-T;
        Append(B*V*V*V+Control*3.*V*V*T+
               C*3.*V*T*T+D*T*T*T);
    }
}
