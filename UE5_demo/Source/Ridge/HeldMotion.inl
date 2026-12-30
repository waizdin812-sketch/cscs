namespace RidgeHands
{
// Keep the visual centre, hand-off time and world placement identical on
// both rigs. Finger solvers consume this transform after the prop moves.
struct FItemPath
{
    FVector At;
    FQuat Q;
    FQuat PalmFrame;
    FRotator Tilt;
    double Grip;
    double Bite;
};

inline FItemPath MoveItem(ECue Cue,double U,const FVector& Bob,FLoad& Load,
    UProceduralMeshComponent* Prop,const TOptional<FTransform>& GroundPose)
{
    const bool Take=Cue==ECue::Take||Cue==ECue::Search;
    const bool Give=Cue==ECue::Give;
    const bool Eat=Cue==ECue::Eat||Cue==ECue::Drink;
    const bool Drink=Cue==ECue::Drink;
    const bool Large=Load.Two;
    const double In=Ease(0.,Take?.22:.29,U);
    const double Drop=Ease(.76,1.,U);
    const double Inspect=Cue==ECue::Present?Ease(0.,1.,U):Cue==ECue::Stow?1.-Ease(0.,1.,U):In*(1.-Drop);
    const double Bite=Eat?Window(U,Drink?.36:.30,Drink?.54:.48,.65,.83):0.;
    const double Sips=FMath::Sin(PI*Ease(.52,.69,U));
    const double Offer=Give?Window(U,.22,.51,.67,.92):0.;
    const double Reach=Take?Window(U,0.,.23,.32,.60):Offer;
    const double Grip=Take?Ease(.10,.40,U):Give?1.-Ease(.54,.83,U):1.;
    const double Swing=FMath::Sin(PI*Inspect);
    const FVector Low(Large?34.:23.,Large?0.:-17.,Large?-50.:-34.-FMath::Max(0.,Load.Half.Z-9.));
    FVector High=Large?FVector(43,0,-4.3):FVector(34,-12,-6.7);
    if(Load.Handle)
    {
        High.X+=FMath::Max(0.,Load.Half.Z-8.)*.42;
        High.Z+=FMath::Max(0.,-Load.HandPoint.Z-2.5)*.72;
    }
    else High.Z+=FMath::Max(0.,Load.Half.Z-11.)*.32;
    FVector At=FMath::Lerp(Low,High+Bob,Inspect)+FVector(4.2,Large?0.:-1.4,1.8)*Swing;
    FTransform Ground=FTransform::Identity;
    FVector Aim(Large?51.:47.,Large?0.:-2.5,Give?-4.:-16.);
    const bool Pickup=Cue==ECue::Take&&Prop&&GroundPose.IsSet();
    const bool Place=Give&&Prop&&GroundPose.IsSet();
    if(Pickup||Place)
    {
        Ground=GroundPose->GetRelativeTransform(Prop->GetAttachParent()->GetComponentTransform());
        const FVector Point=Ground.TransformPosition(Load.Center);
        const double ToReach=Aim.X/FMath::Max(Point.X,25.);
        Aim.Y=FMath::Clamp(-Point.Y*ToReach,-22.,Large?12.:19.);
        Aim.Z=FMath::Clamp(Point.Z*ToReach,-17.,9.);
    }
    if(Take||Give)At=FMath::Lerp(At,Aim,Reach);
    if(Cue==ECue::Search)At.Y+=FMath::Sin(3.*PI*U)*Reach*3.;
    const double Pitch=Large?4.:Load.Flat?-6.:Load.Round?2.:Load.Handle?-19.:7.;
    const FRotator Tilt(Pitch-14.*Swing+(Drink?79.+Sips*8.:-13.)*Bite+9.*Reach,
        (Large?-2.:-6.)-14.*Swing+6.*Reach+6.*Bite,(Large?.7:Load.Handle?12.:2.)+3.*Swing-2.*Bite);
    FQuat Q=Tilt.Quaternion();
    FQuat PalmFrame=FQuat::Identity;
    if(Load.Palm)
    {
        PalmFrame=Q*FRotationMatrix::MakeFromZY(FVector(.68,-.78,.19),FVector(.77,.64,.21)).ToQuat();
        Q=FRotationMatrix::MakeFromZY(-PalmFrame.GetAxisX(),PalmFrame.GetAxisY()).ToQuat();
    }
    else if(Load.Stem)
        Q=Q*FRotationMatrix::MakeFromZ(FVector(-.4,-.53,.87)).ToQuat();
    if(Eat)
    {
        // The lip of the bottle, not its centre, moves to the mouth.
        const FVector Mouth(3.6,-.4,-10.+.42*Sips);
        const FVector ToLips=Drink?Mouth-Q.RotateVector({0,0,Load.Half.Z}):
            FVector(Large?Load.Half.X+6.:Load.Half.X+3.6,Large?0.:-1.3,Large?-10.5:-9.3);
        At=FMath::Lerp(At,ToLips,Bite)+FVector(.5,1.1,3.7)*FMath::Sin(Bite*PI);
    }
    if(Prop&&(Pickup||!Take||U>.25)&&(!Give||U<(Place?.81:.68)))Load.Attach(*Prop,At,Q);
    if((Pickup&&U<.36)||(Place&&U>.58&&Load.Shown))
    {
        // Blend about the visual centre. Many scans have their origin at
        // the base, so interpolating origins swings the tip out of the grip.
        const FTransform Hand=Prop->GetRelativeTransform();
        const FVector Start=Ground.TransformPosition(Load.Center);
        const FVector End=Hand.TransformPosition(Load.Center);
        const double Lift=Pickup?Ease(.16,.36,U):1.-Ease(.58,.79,U);
        FTransform Between;
        Between.Blend(Ground,Hand,float(Lift));
        const FVector Path=FMath::Lerp(Start,End,Lift);
        Between.SetTranslation(Path-Between.TransformVector(Load.Center));
        Prop->SetRelativeTransform(Between);
    }
    return {At,Q,PalmFrame,Tilt,Grip,Bite};
}
}
