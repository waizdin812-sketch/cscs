namespace RidgeHands
{
inline void CallOrPress(FArm& Arm,ECue Cue,double U)
{
    if(Cue==ECue::Hail)
    {
        const double Lift=Window(U,0.,.23,.735,1.);
        const double Wave=FMath::Sin(3.5*PI*Ease(.17,.78,U));
        const FPalmPose Palm({34.,-17.+4.5*Wave,4.2+1.6*Wave},
            {.22,.31*Wave,.96},{-.20,1.,-.23*Wave},.057,1.26);
        Palm.Place(Arm,Lift);
        return;
    }
    const double Tap=Window(U,.31,.47,.55,.73);
    const double Lift=Window(U,0.,.29,.67,1.);
    const FPalmPose Palm({34.+7.2*Tap,-8.4+2.*Tap,-7.2+3.1*Tap},
        {1.,.26,.31-Tap*.12},{-.23,.55,.81},.74,.48);
    Palm.Place(Arm,Lift,Window(U,.12,.33,.674,.94));
}

inline void Ride(FArm& Arm,ECue Cue,double U,double Time,bool Cabin)
{
    const double S=Arm.Side;
    const bool Enter=Cue==ECue::Board,Leave=Cue==ECue::Alight;
    const double T=Leave?1.-U:Enter?U:1.;
    const double Step=Window(T,.07,.32,.43,.84);
    const double Shift=FMath::Sin(2.42*Time+.24*S);
    const double Breath=FMath::Sin(1.79*Time);
    // Keep resting hands low enough to leave the window and station signs
    // unobstructed. Fingers open for the step across the threshold.
    const double Height=Cabin?-13.8:-15.55;
    FPalmPose Palm({32.+S*.83,S*12.1+.68*Shift,Height+.42*Breath},
        {1,-S*.44,.09},{-.37,-S,.43+.12*Shift},.27+.038*Breath,.63);
    if(Arm.Right)
        Palm.Towards({{42,-16,-4.2},{.66,.13,.79},{-.23,.96,.18},.085,1.02},Step,1.4);
    else
        Palm.Towards({{33,15,-11.8},{1,-.18,.32},{-.25,-.8,.42},.12,.99},Step,1.9);
    Palm.Place(Arm,Ease(0.,.24,T));
}

inline void Prone(FArm& Arm,double Time,double Fall,const FQuat& Floor)
{
    const double S=Arm.Side;
    const double Reach=Window(Time,.04,.42,.56,1.32);
    const double Shake=FMath::Sin(3.1*Time+.45*S);
    const double Grip=Window(FMath::Fmod(Time+.38*S+4.,4.),.36,1.02,1.2,2.18);
    const FVector Plant(Arm.Right?36.:30.,S*15.,-20.3);
    const FVector Point=Floor.RotateVector(Plant+FVector(.34*Shake,Grip*S,.57*Grip));
    FPalmPose Palm(Point,Floor.RotateVector({1.,-S*.27,.03}),Floor.RotateVector({-.26,-S,.21}),
        .082+.032*Shake+.11*Grip,1.12-.26*Grip);
    Palm.Towards({{41.,17.*S,-6.1},{1.,-S*.14,.23},{-.18,-S,.12},.04,1.3},Reach*(1.-Fall));
    Palm.Place(Arm,Ease(.015,.37,Time));
}
}
