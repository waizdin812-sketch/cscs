// A desk belongs to a particular resident even when the room streams
// out. Avoid the general standing spawn probe while sitting on a chair.
if(R.OnGuard&&!Dead&&!Fright&&!Hold)
{
    if(!R.Figure)
    {
        if(!Loading||Dist<68.||(Dist>1600&&Scene->LineTraceTestByChannel(P.Eye->GetComponentLocation(),R.A+Lift,ECC_Visibility,Q)))continue;
        FHitResult Landing;
        if(!Scene->LineTraceSingleByChannel(Landing,R.A+Lift,R.A-Lift,ECC_Pawn,Q)||
           Landing.ImpactNormal.Z<.72||FMath::Abs(Landing.ImpactPoint.Z-R.A.Z)>39)continue;
        R.Feet=Landing.ImpactPoint+FVector(0,0,1.2);
        if(Who>=0&&!Enter(P,Key,R.Figure,R.Feet,R.Heading,R.A,World.Community.Outfit(Key,17),17,3500.,0))continue;
        --Loading;
    }
    const double Seconds=Scene->GetTimeSeconds();
    const int State=Serve?ResidentPose::Talk:ResidentPose::Idle;
    const double Head=Serve?(Here-R.Feet).Rotation().Yaw:R.StationYaw+16.*FMath::Sin(Seconds*.55+J);
    R.Heading=FMath::FixedTurn(R.Heading,Head,Dt*160.);
    R.Timer-=Dt;
    const int Pose=ClipStart[State]+int(Seconds*30+J*7)%ClipCount[State];
    Map->StreetPose(R.Figure,World.Community.Outfit(Key,17),R.Feet,R.Heading,Moves.GetData(),Pose,R.Timer<=0);
    if(R.Timer<=0)R.Timer=Dist<1260?.035f:.073f;
    ++Visible;
    continue;
}
if(R.Activity>=0&&!OfficeMoves.IsEmpty())
{
    if(!R.Figure){R.Away=false;R.AtDesk=false;}
    if(!Dead&&!Fright&&!Hold&&!Answer&&!R.Away)
    {
        if(!R.Figure)
        {
            if(Loading<=0||Dist<51.||(Dist>1550&&Scene->LineTraceTestByChannel(
                P.Eye->GetComponentLocation(),R.A+FVector(0,0,129),ECC_Visibility,Q)))continue;
            // A walker may still be crossing the lobby when the shift starts.
            // Adopt the same figure at the seat before showing the desk pose.
            if(Who>=0&&
               !Enter(P,Key,R.Figure,R.Feet,R.Heading,R.A,World.Community.Outfit(Key,12+J%3),12+J%3,3500.,0))continue;
            --Loading;
        }
        R.Feet=R.A;
        R.Heading=R.StationYaw;
        R.Way.Reset();
        const double Seconds=Scene->GetTimeSeconds();
        // A hail changes the upper body and gaze, never spins the chair
        // through the desk. Stand-up tasks use a separate conversation clip.
        const int State=Serve?(R.Activity<8?12:13):R.Activity;
        const int Tick=int(Seconds*(15.+.27*(R.WorkOffset%5))+R.WorkOffset);
        const int Pose=OfficeStart[State]+Tick%OfficeLength[State];
        R.Timer-=Dt;
        // Use time at the actual stop so streaming a desk in never restarts a sit.
        double SeatedFor=MAX_dbl;
        if(!Serve&&R.Activity<2&&Transit.Plans.IsValidIndex(R.Service)&&!EntryWays.Motion.IsEmpty())
        {
            const auto& Plan=Transit.Plans[R.Service];
            if(Plan.AtWork()&&Plan.Legs.IsValidIndex(Plan.Leg))
                SeatedFor=Plan.Offset-Plan.Legs[Plan.Leg].Total;
        }
        const FString DeskSkin=ResidentPose::WithMesh(R.WorkSkin(),Who<0?0:
            ResidentPose::MeshId(World.Community.People[Who].Origin.Skin));
        if(SeatedFor>=0.&&SeatedFor<64./30.)
        {
            const int FrameInSeat=FMath::RoundToInt(SeatedFor*30.);
            if(!R.AtDesk&&SeatedFor<.15)CueAt(P,TEXT("Caster"),R.Feet,.21f);
            Map->StreetPose(R.Figure,DeskSkin,R.Feet,R.Heading,EntryWays.Motion.GetData(),
                EntryWays.Start[R.Activity==0?2:4]+FrameInSeat,R.Timer<=0);
        }
        else Map->StreetPose(R.Figure,DeskSkin,R.Feet,R.Heading,OfficeMoves.GetData(),Pose,
                        R.Timer<=0||Serve);
        if(R.Timer<=0)R.Timer=Dist<870?.044f:Dist<1610?.086f:.158f;
        R.AtDesk=true;
        ++Visible;
        continue;
    }
    if(R.AtDesk&&!Dead)
    {
        // A standing collision capsule cannot pass through the seat and
        // armrests. Test the rear, then both sides on the same floor.
        const FVector Front=FRotator(0,R.StationYaw,0).Vector();
        const FVector Side(-Front.Y,Front.X,0);
        bool Rose=R.Activity>=8;
        for(FVector2D Step:{FVector2D(-82,0),FVector2D(-62,64),FVector2D(-62,-64),
                            FVector2D(0,75),FVector2D(0,-75),FVector2D(-103,0)})
        {
            if(Rose)break;
            const FVector Spot=R.A+Front*Step.X+Side*Step.Y;
            if(FVector::Dist2D(Spot,Here)<65.)continue;
            FHitResult Landing;
            if(!Scene->LineTraceSingleByChannel(Landing,Spot+Lift,Spot-Lift,ECC_Pawn,Q)||
               Landing.ImpactNormal.Z<.74||FMath::Abs(Landing.ImpactPoint.Z-R.A.Z)>18)continue;
            if(Scene->OverlapBlockingTestByChannel(Landing.ImpactPoint+Lift,FQuat::Identity,
                    ECC_Pawn,FCollisionShape::MakeCapsule(25,79),Q))continue;
            if(Scene->LineTraceTestByChannel(R.A+FVector(0,0,125),Spot+FVector(0,0,125),ECC_Pawn,Q))continue;
            R.Feet=Landing.ImpactPoint+FVector(0,0,1.2);
            Rose=true;
        }
        if(Rose){R.AtDesk=false;R.Away=true;}
    }
    // Leave any frightened employee under the existing escape and cover
    // controller. Reacquire the seat after the room has streamed out.
}
