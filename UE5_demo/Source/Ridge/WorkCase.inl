// A resident's work kit belongs to the streamed figure. It is never a
// persistent world pickup. Build one static section when unpacking the kit,
// not a component per spanner or a vertex upload on every gesture.
void ARidgeIsland::WorkCase(const TSharedPtr<FPineClerk>& Figure,int Kind,const FVector& Feet,float Heading)
{
    if(!Figure||!Figure->Body.IsValid())return;
    if(!Kind)
    {
        if(Figure->CaseKind)Figure->PackUp();
        return;
    }
    if(Kind==3&&Figure->CaseKind==3)return;
    const int Fabric=ClassicFittings?20:34;
    if(!IslandFinishes.Contains(Fabric))return;
    const FRotator Angle(0,Heading,0);
    const FVector Centre=Feet+Angle.Vector()*(Figure->Variant==2?49.:53.);
    if(Figure->CaseKind==Kind&&FVector::DistSquared(Centre,Figure->CaseAt)<8.*8.)return;
    Figure->PackUp();
    Figure->CaseKind=Kind;
    Figure->CaseAt=Centre;
    // Sample a new site just once. Do not set a kit on a stair, a wall, a
    // passing car or the top of another object.
    FCollisionQueryParams Probe(NAME_None,false);
    if(Walker.IsValid())Probe.AddIgnoredActor(Walker.Get());
    FHitResult Floor;
    if(Kind!=3&&(!GetWorld()->LineTraceSingleByChannel(Floor,Centre+FVector(0,0,48),Centre-FVector(0,0,25),ECC_WorldStatic,Probe)||
       Floor.ImpactNormal.Z<.965||FMath::Abs(Floor.ImpactPoint.Z-Feet.Z)>7.))return;
    const FVector At=Kind==3?Feet:Floor.ImpactPoint+FVector(0,0,.35);
    if(Kind!=3&&GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,20),Angle.Quaternion(),
        ECC_WorldStatic,FCollisionShape::MakeBox(FVector(15,28,15)),Probe))return;

    TArray<FVector> V,N;
    TArray<FProcMeshTangent> T;
    TArray<FVector2D> UV;
    TArray<int32> Indices;
    TArray<FColor> Ink;
    auto Face=[&](FVector Mid,FVector A,FVector B,FColor Tint)
    {
        const int K=V.Num();
        const FVector Normal=FVector::CrossProduct(A,B).GetSafeNormal();
        const FProcMeshTangent Tangent(A.GetSafeNormal(),false);
        for(const FVector2D Corner : {FVector2D(-1,-1),FVector2D(1,-1),FVector2D(1,1),FVector2D(-1,1)})
        {
            V.Add(Mid+A*Corner.X+B*Corner.Y);
            N.Add(Normal);T.Add(Tangent);Ink.Add(Tint);
            UV.Emplace(Corner.X*A.Size()*.01,Corner.Y*B.Size()*.01);
        }
        Indices.Append({K,K+2,K+1,K,K+3,K+2});
    };
    auto Box=[&](FVector Mid,FVector Half,FColor Tint,double Yaw=0.)
    {
        const FVector X=FRotator(0,Yaw,0).Vector()*Half.X;
        const FVector Y=FRotator(0,Yaw+90.,0).Vector()*Half.Y;
        const FVector Z(0,0,Half.Z);
        Face(Mid+X,Y,Z,Tint);Face(Mid-X,-Y,Z,Tint);
        Face(Mid+Y,Z,X,Tint);Face(Mid-Y,-Z,X,Tint);
        Face(Mid+Z,X,Y,Tint);Face(Mid-Z,-X,Y,Tint);
    };
    const FColor Iron(36,42,52),Steel(125,142,148),Shadow(16,18,21);
    if(Kind==3)
    {
        // Two tiny attachments. Allocate once near the owner. Their transforms
        // come from the same palette and LOD as both hands.
        auto Item=[&](int Slot)
        {
            auto* Piece=NewObject<UProceduralMeshComponent>(this);
            Piece->SetCanEverAffectNavigation(false);
            Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Piece->SetMobility(EComponentMobility::Movable);
            Piece->SetupAttachment(Figure->Body.Get());
            Piece->SetCastShadow(false);
            Piece->SetMaterial(0,IslandFinishes.FindChecked(Fabric).Get());
            Piece->CreateMeshSection(0,V,Indices,N,UV,Ink,T,false);
            Piece->RegisterComponent();
            Figure->Pocket[Slot]=Piece;
            V.Reset();N.Reset();T.Reset();Indices.Reset();Ink.Reset();UV.Reset();
        };
        const FColor Canvas(28,85,91),Edge(13,40,49),Cord(172,113,54),Gold(233,174,74);
        Box({0,0,0},{8.6,2.45,5.3},Canvas);
        for(const double Side:{1.,-1.})
        {
            Box({0,2.46*Side,0},{7.5,.08,4.1},Edge);
            Box({0,2.56*Side,-1},{7.3,.085,2.61},Canvas);
            Box({0,2.66*Side,1.5},{7.45,.075,.33},Cord);
            Box({1,2.69*Side,-.44},{1.62,.06,.88},Gold);
            Box({Side*8.55,0,0},{.28,2.7,5.47},Cord);
            Box({0,1.53*Side,5.29},{8.25,.874,.29},Cord);
            Box({-4,1.5*Side,5.7},{2.4,.18,.42},Edge);
        }
        Box({0,0,5.33},{8.15,.68,.19},Shadow);
        Box({6.42,-.68,5.68},{.48,1.2,.33},Gold);
        Item(0);
        const FColor Paper(235,225,187);
        Box({0,0,0},{4.85,.098,3.34},Paper);
        for(const double Side:{1.,-1.})
        {
            Box({0,.11*Side,2.37},{4.85,.035,.62},FColor(41,79,128));
            Box({-2.36,.122*Side,-.13},{1.5,.04,1.38},Canvas);
            for(int J=0;J<3;++J)Box({1.77,.138*Side,1.05-J*.81},{2.,.036,.136},Iron);
        }
        Item(1);
        return;
    }
    if(Kind==1)
    {
        const FColor Red(167,32,16),Blue(20,67,84),Brass(214,126,19);
        // A cantilever chest with tray, steel clasps, driver and hex sockets.
        Box({0,0,2},{14.8,27.4,2},Iron);
        Box({0,0,14},{14.4,27,11},Red);
        Box({0,0,23},{14.8,27.5,.82},Iron);
        Box({0,0,25.5},{14.7,27.3,1.1},Red);
        Box({0,0,27},{13.3,26.3,.47},Shadow);
        for(int Side : {-1,1})
        {
            const double S=Side;
            Box({0,S*27.6,15},{6,.8,2},Shadow);
            Box({-14.9,S*17,22},{.42,2.3,3.5},Steel);
            Box({-15.5,S*17,21},{.34,1.45,1.7},Iron);
            Box({14.8,S*16,27.2},{1,4,1},Steel);
        }
        Box({15.1,0,34.2},{1.25,27.3,7.7},Red);
        Box({13.71,0,34.2},{.27,25.7,6.1},Iron);
        Box({15,0,42.7},{.9,8.6,.97},Shadow);
        Box({1.,11,29.7},{7.6,10.6,2.1},Blue);
        for(int J=0;J<6;++J)Box({3.,4.+J*2.4,31.88},{3.07,.56,.14},Shadow);
        Box({-5,-15,28.23},{1.02,8.3,.74},Steel,21.);
        Box({-2.4,-21.7,28.43},{1.42,4.18,1.04},Brass,21.);
        for(int J=0;J<4;++J)
        {
            Box({6.,-19.+J*4.7,29.1},{1.53,1.55,1.6},Steel);
            Box({6.,-19.+J*4.7,30.8},{.91,.92,.16},Iron);
        }
    }
    else
    {
        const FColor Kraft(157,97,54),Tape(207,152,89),Paper(230,211,159);
        Box({0,0,12.9},{15.8,26,12.9},Kraft);
        Box({0,0,26},{15.81,26.04,.22},Shadow);
        for(int Side : {-1,1})
        {
            const double S=Side;
            Box({0,S*24.5,28.4},{15.4,1.25,2.4},Kraft);
            Box({S*15.4,0,28.4},{.62,26,2.4},Kraft);
            Box({S*15.93,-7,12.95},{.19,2.7,12.95},Tape);
            Box({S*16.03,11,15.2},{.14,8.2,5.05},Paper);
            for(int J=0;J<5;++J)Box({S*16.24,9.1+J*.85,14.8},{.12,.23,2.53},Iron);
        }
        for(int J=0;J<4;++J)Box({0.,-18.+J*8.,28.7},{12.3,3.87,2.45},
            J==1?FColor(55,82,96):J==3?FColor(119,44,42):Paper);
        Box({2.,16,28.6},{10.8,6,2.38},Tape);
    }
    auto* Part=NewObject<UProceduralMeshComponent>(this);
    Part->SetCanEverAffectNavigation(false);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetMobility(EComponentMobility::Movable);
    Part->SetWorldLocationAndRotation(At,Angle);
    Part->SetCastShadow(false);
    Part->SetMaterial(0,IslandFinishes.FindChecked(Fabric).Get());
    Part->CreateMeshSection(0,V,Indices,N,UV,Ink,T,false);
    Part->RegisterComponent();
    Figure->CaseMesh=Part;
}
