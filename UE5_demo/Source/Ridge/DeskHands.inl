// The portable workstation uses the same 19 mm key grid, legends and
// intranet panels as Tools/IslandFabric. At a furnished desk only the
// hands are drawn. All measurements below are centimetres.
namespace RidgeHands
{
namespace Office
{
using FShape=RidgeDrive::FShape;
inline FQuat Lid(){return FRotator(-15.,0.,0.).Quaternion();}
inline FVector Screen(double Y,double Height,double Lift=0.)
{
    return FVector(7.52,0,.12)+Lid().RotateVector(FVector(-Lift,Y,Height));
}
inline void Print(FShape& Face,FVector A,FVector B,FVector C,FVector D,
                  double X,double Y,double Width,double Height)
{
    // The screen faces -X, the keys +Z. Wind toward the viewer while
    // retaining the original bottom-left to top-right atlas orientation.
    Face.Quad(A,D,C,B,FColor::White);
    const int N=Face.UV.Num();
    Face.UV[N-4]=FVector2D(X,Y+Height)/2048.;
    Face.UV[N-3]=FVector2D(X,Y)/2048.;
    Face.UV[N-2]=FVector2D(X+Width,Y)/2048.;
    Face.UV[N-1]=FVector2D(X+Width,Y+Height)/2048.;
}

inline void Portable(UProceduralMeshComponent& Mesh,UMaterialInterface* Atlas)
{
    Mesh.ClearAllMeshSections();
    Mesh.EmptyOverrideMaterials();
    const FColor Alloy(109,127,139),Dark(22,29,37),Rim(65,78,87),Light(56,213,196);
    FShape Case,Face;
    Case.Block({-4.1,0,-1.08},{12.15,17.67,.46},Rim);
    Case.Block({-4.1,0,-.58},{12.24,17.77,.27},Alloy);
    Case.Block({.12,0,-.31},{5.9,14.61,.04},Dark);
    Case.Block({-11.13,-1.1,-.307},{3.83,6.72,.027},Rim);
    Case.Block({-11.13,-1.1,-.282},{3.74,6.63,.027},Alloy);
    Case.Block({-16.3,0,-.68},{.083,2.8,.12},Dark);
    for(double S:{-1.,1.})
    {
        Case.Block({7.35,11.3*S,-.08},{.48,3.9,.52},Dark);
        for(int I=0;I<27;++I)
            Case.Block({-5.15+.4*I,16.12*S,-.3},{.065,.83,.018},Rim);
    }
    // The screen faces the player. A separate plane for the pointer leaves
    // the scene texture, key legends and screen itself completely static.
    Case.Block(Screen(0,10.44,-.36),{.27,17.58,10.46},Rim,Lid());
    Case.Block(Screen(0,10.44,-.09),{.078,17.49,10.34},Dark,Lid());
    Case.Block(Screen(0,20.48,.001),{.019,.12,.12},Rim,Lid());
    Case.Block(Screen(14.76,.58,.001),{.018,.27,.064},Light,Lid());
    Print(Face,Screen(-16.8,1.22),Screen(16.8,1.22),Screen(16.8,20.12),Screen(-16.8,20.12),
        5,5,502,278);
    // Row widths in key pitches. Keep the UVs on the raised top surface.
    static constexpr double Layout[][15]={
        {1.5,1.,1.5,6.,1.5,1.5,1.,1.,1.},
        {2.2,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.8,1.},
        {1.8,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,2.2},
        {1.5,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.5},
        {1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,2.},
        {1.5,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,1.5}};
    for(int Row=0;Row<6;++Row)
    {
        double Total=0.;
        for(double Size:Layout[Row])Total+=Size;
        double Start=-.95*Total;
        for(int J=0;J<15&&Layout[Row][J]>0;++J)
        {
            const double X=(Row-2.5)*1.9;
            const double Half=.95*Layout[Row][J];
            const double Y=Start+Half;
            Start+=Half*2.;
            Case.Block({X,Y,-.17},{.871,Half-.084,.146},Dark);
            const double Left=Y-Half+.124,Right=Y+Half-.124;
            Print(Face,{X-.81,Left,0},{X-.81,Right,0},{X+.81,Right,0},{X+.81,Left,0},
                5.+116.*J,1739.+50.*Row,106.,44.);
        }
    }
    auto* Metal=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
    Case.Finish(Mesh,Metal);
    if(Atlas)Face.Finish(Mesh,Atlas,1);
}

inline void Pointer(UProceduralMeshComponent& Part)
{
    Part.ClearAllMeshSections();Part.EmptyOverrideMaterials();
    FShape Arrow;
    Arrow.Block({0,0,0},{.026,.17,.49},FColor(9,23,38),FRotator(0,0,-32).Quaternion());
    Arrow.Block({-.03,0,0},{.017,.120,.44},FColor::White,FRotator(0,0,-32).Quaternion());
    Arrow.Block({-.03,-.21,.13},{.02,.065,.313},FColor::White);
    Arrow.Finish(Part,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")));
}

inline double Press(ECue Cue,int Digit,double Time)
{
    double Value=0.;
    for(const auto& Stroke:IslandActions::Strokes(Cue))
        if(Stroke.Digit==Digit)Value=FMath::Max(Value,IslandActions::Pressure(Time,Stroke.Time));
    return Value;
}

// Each triple describes the proximal pitch, interphalangeal flexion and
// splay at contact. Calibrated against the skinned pad, not the last bone.
inline void Keys(FArm& Arm,const FVector& At,const FQuat& Board,ECue Cue,double Time,bool Mouse)
{
    static const FVector BareR[]={{.153,.839,.024},{-.055,1.444,-.001},{-.060,1.537,-.006},{.228,1.002,-.012}};
    static const FVector BareL[]={{.139,.874,.012},{-.080,1.474,.011},{-.061,1.533,-.013},{.229,1.015,-.022}};
    static const FVector GloveR[]={{.310,.472,.075},{-.089,1.223,.018},{.037,1.,-.013},{.272,.681,-.082}};
    static const FVector GloveL[]={{.332,.417,.060},{-.074,1.197,.015},{.058,.951,-.036},{.184,1.004,-.064}};
    static const FVector MouseBare[]={{.110,.778,-.067},{.065,1.080,-.171},{.334,1.027,-.29},{.307,1.112,-.001}};
    static const FVector MouseGlove[]={{.096,.774,-.024},{-.024,1.001,-.195},{.194,.993,-.220},{.469,.861,-.075}};
    const FVector* Shape=Arm.Glove?(Arm.Right?GloveR:GloveL):(Arm.Right?BareR:BareL);
    if(Mouse)Shape=Arm.Glove?MouseGlove:MouseBare;
    const double S=Arm.Side;
    const FQuat Facing=Board*FRotationMatrix::MakeFromZY(FVector(0,-S,0),FVector::ForwardVector).ToQuat();
    Arm.Mount(At,Facing,FVector(-3,S*21,-26));
    const FVector Thumb[]={{S*.32,.68,.58},{S*.12,.84,.42},{-S*.10,.98,.18}};
    const FVector SideGrip[]={{-.29,.48,.83},{-.48,.81,.28},{-.27,.96,.04}};
    Arm.Finger(0,Mouse?SideGrip:Thumb,Facing);
    for(int D=1;D<=4;++D)
    {
        const double Touch=Press(Cue,Arm.Right?-D:D,Time);
        const FVector& Bend=Shape[D-1];
        const double Lift=Mouse?(D<3?.054:.01):.132+.033*FMath::Sin(Time*4.1+.65*D+S);
        const double Pitch=Bend.X-(1.-Touch)*Lift;
        FVector Directions[3];
        for(int K=0;K<3;++K)
        {
            const double Angle=Pitch+Bend.Y*(K==2?.90:K==1?.55:0.);
            Directions[K]=FVector(S*FMath::Sin(Angle),FMath::Cos(Angle),Bend.Z);
        }
        Arm.Finger(D,Directions,Facing);
    }
}

inline void Work(FArm& Right,FArm& Left,FLoad& Load,UProceduralMeshComponent* Prop,UProceduralMeshComponent* Detail,
    const IslandActions::FPlayer& State,const FTransform& View)
{
    const ECue Cue=State.Hands.Cue;
    const bool Point=Cue==ECue::Computer;
    const double Time=State.Time;
    const double End=State.Hands.Duration;
    const double Show=Window(Time,.015,.57,End-.54,End);
    const double Swipe=Window(Time,1.35,1.92,2.49,3.19)-Window(Time,3.47,3.87,4.33,4.79);
    const double Glide=Window(Time,.75,1.,2.63,3.26)-Window(Time,3.29,4.06,4.31,4.79);
    const FQuat Seat=FRotator(0,State.Facing,0).Quaternion();
    const FQuat Relative=View.GetRotation().Inverse()*Seat;
    const FQuat Plane=FQuat(-Relative.X,Relative.Y,-Relative.Z,Relative.W);
    auto Local=[&](FVector Offset)
    {
        return View.InverseTransformPosition(State.Origin+Seat.RotateVector(Offset))*FVector(1,-1,1);
    };
    FQuat Board=FRotator(23.+2.*Show,0,.24*FMath::Sin(2.28*Time)).Quaternion();
    FVector Base(42,0,-7.3-46.*(1.-Show));
    if(State.AtDesk)
    {
        Board=Plane*FRotator(4.52,1.89,0).Quaternion();
        Base=Local({49.5,-2.5,78.5});
    }
    else if(Prop)
    {
        Load.Center=FVector::ZeroVector;
        Load.Attach(*Prop,Base,Board);
        if(Detail&&Point)
        {
            const FVector Cursor=Screen(9.4*Swipe,10.6+6.1*Glide,.17);
            Load.Detail(*Detail,Base+Board.RotateVector(Cursor),Board*Lid());
        }
    }
    for(auto* Arm:{&Right,&Left})
    {
        const double S=Arm->Side;
        const bool Mouse=Point&&Arm->Right&&State.AtDesk;
        const bool PadUse=Point&&Arm->Right&&!State.AtDesk;
        const double Lift=Window(Time,.17-S*.035,.75-S*.035,End-.67-S*.05,End-.09);
        const double Reach=.23*FMath::Sin(4.1*Time+.7*S);
        // Move the supporting hand one key to the left on the portable
        // keyboard, leaving clearance for a full right-to-left swipe.
        const double Lane=Arm->Right?6.27:7.03+(Point&&!State.AtDesk?1.9:0.);
        FVector Target=Base+Board.RotateVector({(Arm->Glove?-7.02:-7.64)+Reach,S*Lane,4.08});
        FQuat PlaneAt=Board;
        if(PadUse)Target=Base+Board.RotateVector({-17.2+Glide*1.55,-4.1+Swipe*1.42,3.825});
        if(Mouse)
        {
            Target=Local({51.4,29.,82.44});
            PlaneAt=Plane;
        }
        const FVector At=FMath::Lerp(FVector(21,S*18,-35.),Target,Lift)+FVector(0,S*1.8,5.)*FMath::Sin(PI*Lift);
        Keys(*Arm,At,PlaneAt,Cue,Time,Mouse);
    }
}
}
}
