namespace RidgeHands
{
// The moving piece and the receptacle use the same origin at the opening.
// +Y is left in hand space. The prop geometry itself stays unreflected.
inline bool HasFastener(int Kind)
{
    return Kind==Buckle||Kind==ShortBox||Kind==LongBox;
}
inline void GripPost(RidgeDrive::FShape& Part,FVector At,const FColor& Grip,const FColor& Edge)
{
    const int Start=Part.Points.Num();
    Part.Lathe(-6.,0.,-6.,1.43,Edge);
    Part.Lathe(-6.,1.43,-5.6,1.58,Edge);
    Part.Lathe(-5.6,1.58,5.6,1.58,Grip);
    Part.Lathe(5.6,1.58,6.,1.43,Edge);
    Part.Lathe(6.,1.43,6.,0.,Edge);
    const FQuat Up=FRotator(90.,0.,0.).Quaternion();
    for(int I=Start;I<Part.Points.Num();++I)
    {
        Part.Points[I]=At+Up.RotateVector(Part.Points[I]);
        Part.Normals[I]=Up.RotateVector(Part.Normals[I]);
    }
}
inline void MakeBracket(UProceduralMeshComponent& Fixed)
{
    const FColor Steel(104,112,113),Dark(45,51,51),Brass(178,133,76);
    RidgeDrive::FShape Part;
    Part.Block({2.12,-4.16,0},{.63,7.55,3.74},Steel);
    Part.Block({2.12,-9.98,-5.56},{.63,1.76,3.12},Steel);
    Part.Block({1.01,-5.74,0},{.47,.64,3.74},Dark);
    for(int Side:{-1,1})Part.Block({1.28,-.38,3.56*Side},{.26,3.78,.18},Brass);
    Part.Lathe(.66,0.,.66,2.51,Brass);
    Part.Lathe(.66,2.51,1.47,2.51,Dark);
    Part.Lathe(-.12,0.,-.12,1.71,Steel);
    Part.Lathe(-.12,1.71,.66,1.71,Steel);
    GripPost(Part,{.21,-10.,-8.9},Dark,Brass);
    Fixed.ClearAllMeshSections();Fixed.EmptyOverrideMaterials();
    Part.Finish(Fixed,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")));
}

inline void Tighten(FArm& Right,FArm& Left,FLoad& Load,UProceduralMeshComponent& Tool,
    UProceduralMeshComponent& Fixed,double U,const FVector& Sway)
{
    const double Lift=Window(U,0.,.225,.745,1.);
    const double Contact=Window(U,.117,.273,.735,.865);
    const double Turn=Window(U,.265,.389,.408,.482)+Window(U,.49,.594,.63,.739);
    const double Pressure=Window(U,.266,.38,.395,.46)+Window(U,.49,.595,.617,.679);
    const FQuat Frame=FRotator(1.,-5.,1.6*Pressure).Quaternion();
    const FVector Pivot=FMath::Lerp(FVector(27,8,-41),FVector(39,3.4,3.9)+Sway,Lift)
        +FVector(.42,.37,-.28)*Pressure;
    Load.Detail(Fixed,Pivot,Frame);
    Left.Around(Pivot+Frame.RotateVector({.21,10.,-8.9}),Frame*FRotator(0,-74.,0).Quaternion(),
        1.58,1.,false,FVector(3,26,-19));
    // Scan 203 has its socket on +X, 14.85 cm above the centre after
    // standing the scan up. Keep this point on the bolt during both strokes.
    const FQuat Q=Frame*FRotator(0,0,41.+28.*Turn+11.*(1.-Contact)).Quaternion();
    const FVector Socket=Pivot+Frame.RotateVector(FVector(-6,-3,1)*(1.-Contact));
    const FVector At=Socket-Q.RotateVector(FVector(3.4,0,14.85)*Load.Scale);
    Load.Attach(Tool,At,Q);
    Right.Around(At+Q.RotateVector(Load.HandPoint),Q*FRotator(0,-76.,0).Quaternion(),Load.Radius);
}

inline void MakeFastener(UProceduralMeshComponent& Moving,UProceduralMeshComponent& Fixed,int Kind)
{
    const bool Strap=Kind==Buckle;
    const FColor Web(89,93,69),Seam(167,158,114),Edge(52,56,50),Rim(89,99,100),Metal(169,172,166);
    RidgeDrive::FShape A,B;
    if(Strap)
    {
        // Woven strap folded around the tongue. Two spring arms slide
        // under the lip of the clasp and remain visible in its openings.
        A.Block({0,2.,0},{.52,3.24,2.17},Web);
        A.Block({0,-1.22,0},{.81,.46,2.62},Edge);
        A.Block({0,-2.83,0},{.44,1.46,.32},Rim);
        for(int Sign:{-1,1})
        {
            A.Block({0,-2.83,1.74*Sign},{.43,1.46,.32},Rim);
            A.Block({0,-3.90,1.93*Sign},{.45,.36,.34},Metal);
            A.Block({0,2.,1.91*Sign},{.55,3.07,.04},Seam);
            B.Block({0,-2.52,2.65*Sign},{.90,2.52,.19},Edge);
            B.Block({.76*Sign,-2.47,0},{.14,2.47,2.47},Edge);
            B.Block({.85*Sign,-.21,0},{.14,.21,2.42},Rim);
        }
        for(int J=0;J<12;++J)A.Block({-.54,.38*J,0},{.014,.034,1.85},Edge);
        B.Block({-.97,-1.98,0},{.087,1.12,1.37},Rim);
        for(int J=0;J<3;++J)B.Block({-1.08,-1.54-.44*J,0},{.05,.085,.92},Edge);
        B.Block({0,-7.45,0},{.49,2.72,2.17},Web);
    }
    else
    {
        const FColor Stripe=Kind==ShortBox?FColor(126,44,37):FColor(38,80,105);
        const FColor Board(194,158,89);
        A.Block({0,0,0},{1.17,4.97,2.67},Board);
        A.Block({0,-2.59,0},{1.19,1.36,2.69},Stripe);
        A.Block({0,4.62,0},{1.21,.08,2.68},Web);
        for(int J=0;J<4;++J)A.Block({-1.19,.18+.48*J,.37},{.032,.108,1.67-.12*J},Edge);
        for(int Sign:{-1,1})
        {
            B.Block({1.56*Sign,-3.85,0},{.22,3.85,3.04},Web);
            B.Block({0,-3.85,2.98*Sign},{1.36,3.85,.20},Web);
            B.Block({0.,-.24,3.14*Sign},{1.77,.24,.15},Edge);
            B.Block({1.68*Sign,-.24,0},{.18,.24,3.14},Edge);
            B.Block({-1.79,-3.55,2.56*Sign},{.022,2.96,.042},Seam);
        }
        B.Block({0,-7.78,0},{1.61,.25,3.05},Edge);
        B.Block({-1.86,-4.,0},{.14,1.34,2.58},Edge);
    }
    GripPost(B,{0,-9.37,0},Web,Edge);
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
    Moving.ClearAllMeshSections();Moving.EmptyOverrideMaterials();
    Fixed.ClearAllMeshSections();Fixed.EmptyOverrideMaterials();
    A.Finish(Moving,Surface);
    B.Finish(Fixed,Surface);
}

inline void Fasten(FArm& Right,FArm& Left,FLoad& Load,UProceduralMeshComponent& Moving,
    UProceduralMeshComponent& Fixed,int Kind,ECue Cue,double U,const FVector& Sway)
{
    const bool Strap=Kind==Buckle;
    const double T=Cue==ECue::Unfasten?1.-U:U;
    const double Reach=Window(T,0.,.269,.71,1.);
    const double Slide=Ease(.29,.596,T);
    const double Lock=Window(T,.51,.596,.608,.71);
    const double Align=Ease(.07,.34,T);
    const double Tug=Cue==ECue::Mend?Window(T,.61,.721,.74,.83):0.;
    const FVector At=FMath::Lerp(FVector(24,3,-37),FVector(34,-1.,-4.5)+Sway,Reach)
        +FVector(.82,1.13,.24)*Lock+FVector(-1.4,-1.1,1.73)*Tug;
    const FQuat Turn=FRotator(-7.,-4.+3.1*Tug,-5.+2.7*Lock).Quaternion();
    Load.Detail(Fixed,At,Turn);
    Left.Around(At+Turn.RotateVector({0,9.37,0}),Turn*FRotator(0,-76,0).Quaternion(),
        1.58,1.,false,FVector(3,27,-21));
    const FQuat Face=Turn*FQuat::Slerp(FRotator(2.,-13.,11.).Quaternion(),FQuat::Identity,Align);
    const double Distance=Strap?-1.73:1.95;
    const FVector Point=At+Turn.RotateVector({-3.5*(1.-Align),FMath::Lerp(-10.3,Distance,Slide)+.12*Lock,2.8*(1.-Align)});
    const FVector Center=Point+Face.RotateVector(Load.Center*FVector(1,-1,1));
    Load.Attach(Moving,Center,Face);
    const FVector Grip=Strap?Point+Face.RotateVector({0,-2.,0}):Point;
    Right.Pinch(Grip,Face,Strap?FVector(.54,3.23,2.17):FVector(1.19,4.97,2.67));
}
}
