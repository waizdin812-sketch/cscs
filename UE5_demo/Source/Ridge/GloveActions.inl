namespace RidgeHands
{
// Props keep their existing local anchors. These poses start at the prop
// and solve back towards the elbows, independent of any weapon animation.
struct FInteraction
{
    RidgeGloves::FPair& Pair;
    ECue Cue;
    double U;
    FVector Bob;
    UProceduralMeshComponent* Prop;
    UProceduralMeshComponent* Detail;
    FLoad& Load;

    void Bottle(FQuat Orientation)
    {
        // RemoveCap only shifted the cap vertices along the local Z axis.
        // Reattach in that same frame, also during the lift from the floor.
        const FTransform Whole=Prop->GetRelativeTransform();
        const FVector Mouth=Whole.TransformPosition(FVector(0,0,LidCenter));
        if(Cue!=ECue::Drink)
        {
            Detail->SetRelativeTransform(FTransform(Whole.GetRotation(),Mouth,Whole.GetScale3D()));
            Load.Extra=true;
            return;
        }
        const FVector Seal=Mouth*FVector(1,-1,1);
        const double Touch=Ease(.07,.213,U);
        const double Turn=Ease(.245,.367,U);
        const double Off=Ease(.338,.447,U);
        const double Return=Ease(.40,.63,U);
        const FQuat Twirl=FRotator(0,9.+Turn*43.,0).Quaternion();
        const FQuat Tilt=Orientation*Twirl;
        const FVector Start(22,18,-34);
        const FVector Away=FMath::Lerp(FVector(28,6,3),Start,Return);
        const FVector Top=FMath::Lerp(Seal,Away,Off)+FVector(-1.6,0,3.4)*FMath::Sin(PI*Off);
        const FQuat Twist=FQuat::Slerp(Tilt,FRotator(11,26,-8).Quaternion(),Off);
        Load.Detail(*Detail,Top,Twist,FVector(Load.Scale));
        const FVector Above=Twist.GetAxisZ()*5.3;
        const FVector Reach=FMath::Lerp(Start,Top+Above,Touch)-Above*Ease(.213,.265,U)
            +FVector(1.,7.,4.)*FMath::Sin(PI*Touch);
        Pair.Place(false,RidgeGloves::Lid[Pair.Style],Reach,Twist,{5,30,-13});
    }

    void Sign()
    {
        if(!Detail||!Prop)return;
        const double Lift=Window(U,0.,.26,.72,1.);
        const double Effort=Window(U,.22,.33,.62,.82);
        const double Shift=FMath::Sin(Ease(.22,.72,U)*PI*4.)*Effort;
        const double Write=Ease(.31,.69,U);
        const double Press=Window(U,.21,.31,.69,.79);
        const FQuat Board=FRotator(26.,-4.,-3.).Quaternion();
        const FVector Paper=FMath::Lerp(FVector(29,12,-42),FVector(37,3,-6)+Bob,Lift);
        const FVector Tip=Paper+Board.RotateVector(Signature(Write)+FVector(0,-2.,5.)*(1.-Press));
        const FQuat Turn=FRotator(-4.*Shift,5.*Shift,1.).Quaternion();
        const FVector Axis=Turn.RotateVector(FVector(-.4,-.53,.87).GetSafeNormal());
        Load.Detail(*Detail,Paper,Board);
        for(int J=1;J<=18;++J)
            if(Detail->IsMeshSectionVisible(J)!=(J<=18.*Write))Detail->SetMeshSectionVisible(J,J<=18.*Write);
        const FQuat PenQ=FRotationMatrix::MakeFromX(Axis).ToQuat();
        Load.Attach(*Prop,Tip+Axis*Load.Half.X+PenQ.RotateVector({0,-Load.Center.Y,Load.Center.Z}),PenQ);
        Pair.Place(false,RidgeGloves::Folder[Pair.Style],Paper,Board,{3,31,-19});
        Pair.Place(true,RidgeGloves::Biro[Pair.Style],Tip+Axis*5.4,Turn,{7,-29,-17});
    }

    // Open from the MCP joints while approaching a load. Blend from the same side
    // of the load, retaining the per-rig finger lengths during release.
    void Carry(int Kind,const TOptional<FTransform>& GroundPose)
    {
        const FItemPath Path=MoveItem(Cue,U,Bob,Load,Prop,GroundPose);
        const double Open=1.-Path.Grip;
        if(Load.Two)
        {
            for(bool Right:{true,false})
            {
                const auto& Closed=Right?RidgeGloves::ParcelR[Pair.Style]:RidgeGloves::ParcelL[Pair.Style];
                const auto& Spread=Right?RidgeGloves::OpenR[Pair.Style]:RidgeGloves::OpenL[Pair.Style];
                const double Depth=Load.Half.X-4.35;
                auto Hold=RidgeGloves::Blend(Closed,Spread,FMath::Max(Open,Ease(.15,2.6,Depth)));
                Hold.Center.X-=Depth;
                Hold.Center.Y+=(Right?1.:-1.)*(6.035-Load.Half.Y-2.6*Open);
                Hold.Center.Z-=FMath::Clamp(.31*(Load.Half.Z-7.),0.,1.5);
                Pair.Place(Right,Hold,Path.At,Path.Q,FVector(4,Right?-29.:29.,-22));
            }
            return;
        }
        const bool Drinking=Cue==ECue::Drink;
        const FQuat Facing=Path.Q*FRotator(0,-65.+(Drinking?39.*Path.Bite:0.),0).Quaternion();
        // Near-circular silhouettes also include straight-sided cans and food
        // containers. Use the measured side wall wherever it can touch the palm.
        const double Width=FMath::Max(Load.Half.X,Load.Half.Y);
        const bool Fruit=Load.Round&&Load.Half.Z>Width*.87&&Load.Half.Z<Width*1.09;
        auto Hold=Fruit?RidgeGloves::Fruit[Pair.Style]:RidgeGloves::Bottle[Pair.Style];
        Hold.Center.X+=(Fruit?Load.Radius-3.16:Width-3.35)+2.*Open;
        auto Loose=RidgeGloves::Release[Pair.Style];
        Loose.Center=Hold.Center;
        Loose.Face=Hold.Face;
        Hold=RidgeGloves::Blend(Hold,Loose,.77*Open);
        const FVector At=Load.Round?Path.At:Path.At+Path.Q.RotateVector(Load.HandPoint);
        Pair.Place(true,Hold,At,Facing,{4,-29,-18});
        if(!Drinking||!Detail||Kind!=WaterBottle)Pair.ParkLeft();
        if(Kind==WaterBottle&&Load.Shown&&Detail)Bottle(Path.Q);
    }

    void Card()
    {
        const double Show=Window(U,0.,.26,.80,1.);
        const double Reach=Window(U,0.,.23,.29,.50);
        const FQuat Angle=FRotator(-7.+Reach*13.,-8.,3.-12.*Reach).Quaternion();
        const FVector Center=FMath::Lerp(FVector(25,-15,-32),FVector(23.6,-2.5,-2.2)+Bob,Show)+FVector(21,2,0)*Reach;
        Pair.ParkLeft();
        const auto Shape=RidgeGloves::Blend(RidgeGloves::Offer[Pair.Style],RidgeGloves::Card[Pair.Style],Ease(.13,.23,U));
        Pair.Place(true,Shape,Center,Angle,{1,-25,-23});
        if(Prop&&U>.19)Load.Attach(*Prop,Center,Angle);
    }

    void Aid()
    {
        const bool Wrap=Cue==ECue::Wrap;
        const double Show=Window(U,0.,.225,.815,1.);
        const double Contact=Window(U,.19,.355,.692,.816);
        const double Stroke=Ease(.32,.71,U);
        const double Glide=FMath::Sin(Stroke*PI*(Wrap?2.:3.));
        const double Press=FMath::Square(FMath::Sin(Stroke*PI*2.));
        const FVector Palm=FMath::Lerp(FVector(19,19,-35),FVector(37,-7,-6.4)+Bob,Show);
        const auto Rest=RidgeGloves::Blend(RidgeGloves::Rest[Pair.Style],RidgeGloves::Brace[Pair.Style],
            .48*Contact+.52*Press);
        const FTransform Arm=Pair.Place(false,Rest,Palm,FQuat::Identity,{11,32,-21});
        // The forearm bone is eccentric in both CSCS meshes. Measure the
        // dressing from the wrist in the same frame as the arm cross-section.
        const FVector Axis=-Arm.GetRotation().GetAxisY();
        const FQuat Frame=FRotationMatrix::MakeFromXZ(Axis,FVector::UpVector).ToQuat();
        const bool Wide=Pair.Style==0;
        const FVector Center=Arm.GetLocation()+Frame.RotateVector(Wide?FVector(8.5,-.2,-.49):FVector(8.5,-.84,.12));
        const double Height=Wide?2.55:2.03;
        if(Wrap&&Detail&&U>.295)
        {
            const double Span=Ease(.295,.62,U);
            Load.Detail(*Detail,Center+Axis*(Span-1.)*3.,Frame,
                FVector(FMath::Max(.01,Span),Wide?3.15:2.3,Height));
        }
        const double Angle=Glide*(Wrap?.44:.20);
        const FVector Surface=Frame.RotateVector(FVector(0,FMath::Sin(Angle),FMath::Cos(Angle)));
        const double Slide=Wrap?4.5*(Stroke-.5):2.3*Glide;
        const FVector Area=Center+Axis*Slide+Surface*(Height+.73+.21*Stroke-.12*Press+.04*Slide);
        const FVector Start=FMath::Lerp(FVector(23,-18,-34),FVector(30,-13,.5),Show);
        const FVector At=FMath::Lerp(Start,Area,Contact)+FVector(.7,0,4.4)*FMath::Sin(PI*Contact);
        const FQuat Apply=FRotationMatrix::MakeFromZX(Surface,FVector(1,-.30,0)).ToQuat();
        const FQuat Turn=FQuat::Slerp(FRotator(12,-8,-6).Quaternion(),Apply,Contact);
        if(Prop)Load.Attach(*Prop,At,Turn);
        Pair.Place(true,RidgeGloves::Dress[Pair.Style],At,Turn,{6,-33,-11});
    }
};
}
