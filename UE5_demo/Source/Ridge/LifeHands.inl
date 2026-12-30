// Gestures in the reflected view space of the two CSCS knife rigs.
// Keep the finger chains at their original length, even between poses.
namespace RidgeHands
{
struct FPalmPose
{
    FVector Point;
    FQuat Frame;
    double Curl,Spread;
    FPalmPose(FVector At,FVector Along,FVector Index,double Bend,double Width)
        :Point(At),Frame(FRotationMatrix::MakeFromZY(Index,Along).ToQuat()),Curl(Bend),Spread(Width){}
    void Towards(const FPalmPose& To,double Weight,double Arc=0.)
    {
        Point=FMath::Lerp(Point,To.Point,Weight)+FVector(0,0,Arc*FMath::Sin(PI*Weight));
        Frame=FQuat::Slerp(Frame,To.Frame,Weight);
        Curl=FMath::Lerp(Curl,To.Curl,Weight);
        Spread=FMath::Lerp(Spread,To.Spread,Weight);
    }
    void Place(FArm& Arm,double Rise,double Pointing=0.)const
    {
        const FVector At=FMath::Lerp(FVector(19,Arm.Side*20,-34),Point,Rise)
            +FVector(1.7,Arm.Side*2.,2.4)*FMath::Sin(PI*Rise);
        Arm.Pose(At,Frame.GetAxisY(),Frame.GetAxisZ(),Curl,Spread,Pointing,FVector::ZeroVector,true);
    }
};

inline void CrouchHands(FArm& Arm,double U,double Time)
{
    const double S=Arm.Side;
    const double T=U+(Arm.Right?-.012:.012);
    const double Low=Window(T,.12,.25,.71,.92);
    const double Push=Window(T,.68,.78,.81,.91);
    const double Breath=FMath::Sin(Time*2.7+.8*S);
    // Reach forward to counterbalance the drop, then put the weight over
    // the knees. The left hand leads on descent and leaves the knee last.
    FPalmPose Palm({39,16*S,-8.8},{1,-.16*S,.14},{-.14,-S,.40},.08,1.14);
    Palm.Towards({{31+1.5*S+2.2*Push,(12.+1.6*Push)*S,-13.6+.52*Breath-1.6*Push},
        {1,-.27*S,.18-.17*Push},{-.31,-S,.19},.295+.027*Breath-.19*Push,.82},Low,1.);
    Palm.Place(Arm,Window(T,0.,.127,.865,1.));
}

inline void ChairHands(FArm& Arm,const IslandActions::FPlayer& State,double U)
{
    const double S=Arm.Side;
    const int Clip=State.Action;
    const bool Speech=State.Hands.Cue==ECue::SeatedTalk;
    const bool Cycle=Clip==ResidentPose::SeatConversation||Clip==ResidentPose::SeatRest;
    const double T=U+(Arm.Right?-.015:.015);
    const double In=Cycle?.17:.21;
    const double Show=Window(T,.005,In,.81,.995);
    const double Breath=FMath::Sin(2.33*State.Time+.47*S);
    const double Lean=Cycle?1.-Window(T,.155,.32,.67,.843):0.;
    const double Fidget=Arm.Right?Window(T,.42,.52,.59,.69):Window(T,.26,.37,.43,.56);
    FPalmPose Palm({31.+1.4*S+1.9*Fidget,S*(11.8-2.5*Fidget),-13.36+.44*Breath+1.3*Fidget},
        {1,-S*(.42+.32*Fidget),.09},{-.4,-S,.21+.47*Fidget},.21+.067*Fidget,.68);
    Palm.Towards({{35.,18.*S,-10.3},{1,-S*.18,.13},{-.15,-S,.14},.075,1.15},Lean,1.7);
    double Pointing=0.;
    if(Speech)
    {
        // SeatConversation includes both transfers. SeatChat starts seated.
        // At the desk the speaker punctuates a point with the index finger.
        const bool Meeting=Clip==112;
        const double Phrase=Cycle?(T-.202)/.591:T;
        const double Beat=Window(Phrase,.04,.25,.31,.52);
        const double Reply=Window(Phrase,.32,.54,.59,.82);
        const double Nod=Window(Phrase,.51,.724,.74,.957);
        const double Lead=Arm.Right?Beat+Nod:Reply;
        const double Listen=Arm.Right?Reply:Beat+Nod;
        const double Accent=FMath::Min(1.,Lead+Listen*(Meeting?.16:.36));
        FPalmPose Open({35.+3.9*Lead,S*(15.-3.6*Lead),-8.4+2.8*Lead+Breath},
            {1,-S*.49,.48},{.28,S*.58,1.},.17+.045*Breath,1.13);
        if(Meeting&&Arm.Right)
        {
            Pointing=Beat;
            Open.Towards({{39,-6.,-4.3},{1,.28,.22},{-.3,.12,1},.73,.52},Pointing);
        }
        Palm.Towards(Open,Accent,1.6);
    }
    Palm.Place(Arm,Show,Pointing);
}

inline void BedHands(FArm& Arm,const IslandActions::FPlayer& State)
{
    const auto& Bed=State.BedTrack;
    const double S=Arm.Side;
    const double T=Bed.Phase;
    const double Breath=FMath::Sin((State.Time-4.4)*2.35);
    const bool Support=!Bed.Side||S==-Bed.Side;
    const double Delay=Support?0.:.06;
    const double Show=Window(T,.02+Delay,.20+Delay,2.81-Delay,2.98-Delay);
    const double Lie=Window(T,.54+Delay,.86+Delay,2.12+Delay,2.47+Delay);
    const double PropUp=Window(T,.16,.29,.44,.65)+Window(T,2.34,2.54,2.76,2.88);
    const double Wake=Window(T,2.01,2.18,2.24,2.43);
    FPalmPose Palm({32,13.*S,-13.5},{1,-S*.27,.17},{-.3,-S,.27},.20,.76);
    if(Support)
        Palm.Towards({{28,19.*S,-11.7},{.86,-S*.17,-.19},{-.2,-S,.22},.06,1.26},PropUp);
    else
        Palm.Towards({{35,8.*S,-10.1},{.84,-S*.5,.23},{-.5,-S,.72},.37,.75},PropUp,1.8);
    // Fold the hands inward as the shoulders roll onto the mattress. On
    // waking, reach up before transferring weight to the supporting palm.
    const double Chest=Support?32.:26.;
    Palm.Towards({{Chest+.35*Breath,10.*S,-12.1+.54*Breath},
        {.68,-S*.76,.06},{-.72,-S,.35},.29+.032*Breath,.65},Lie,3.7);
    const double Stretch=Wake*(Support?.42:1.);
    Palm.Towards({{39,13.*S,3.2},{.55,-S*.14,.84},{.15,-S,.13},.09,1.26},Stretch,1.);
    Palm.Place(Arm,Show);
}
}
