namespace RidgeHands
{
#include "GripTargets.inl"

inline double Ease(double A,double B,double U){return FMath::SmoothStep(A,B,U);}
inline double Window(double U,double Start,double Up,double Down,double End)
{
    return Ease(Start,Up,U)*(1.-Ease(Down,End,U));
}

// The cut-off forearms have different lengths (14 cm on the right glove,
// about 20 on the other arms). Extend only when the cut would be visible.
// The local Z axis follows each forearm. The female rig has an extra wrist
// ring. Scale from its forearm-side edge, leaving the joint and palm intact.
inline void FrameArms(TArrayView<FTransform> Bones,bool Glove)
{
    for(int I:{1,21})
    {
        FTransform& Arm=Bones[I];
        const FVector Wrist=Bones[I+1].GetLocation();
        const FVector Span=Arm.GetLocation()-Wrist;
        const FVector Axis=Span.GetSafeNormal();
        const double Length=Glove&&I==21?13.6:19.5;
        const double Bottom=(.76*Wrist.X+Wrist.Z+5.5)/FMath::Max(.01,-Axis.Z-.76*Axis.X);
        const double Side=(Wrist.X+5.5-FMath::Sign(Axis.Y)*Wrist.Y)/FMath::Max(.01,FMath::Abs(Axis.Y)-Axis.X);
        const double Seam=Glove?0.:3.35;
        const double Stretch=FMath::Clamp((FMath::Min(Bottom,Side)-Seam)/(Length-Seam),1.,3.45);
        if(Stretch<=1.)continue;
        const FVector Scale(1,1,Stretch);
        const FQuat Turn=Arm.GetRotation();
        Arm.SetScale3D(Arm.GetScale3D()*Scale);
        Arm.SetLocation(Wrist+Turn.RotateVector(Turn.UnrotateVector(Span)*Scale)-Axis*(Seam*(Stretch-1.)));
    }
}

// The CSCS press and hold rigs have opposite handedness after the camera
// reflection. Author in centimetres in that space, with +Y to the player's left.
struct FArm
{
    TArrayView<FTransform> Bones;
    const TArray<FTransform>& Bind;
    const int Wrist,First;
    const bool Right,Glove;
    const double Side;
    FVector Pivot;
    FQuat Basis;

    FArm(TArrayView<FTransform> InPose,const TArray<FTransform>& Ref,bool Main,bool MaleRig)
        :Bones(InPose),Bind(Ref),Wrist(Main?22:2),First(Main?26:8),Right(Main),Glove(MaleRig),Side(Main?-1.:1.)
    {
        Pivot=(Point(First)+Point(First+3)+Point(First+6)+Point(First+9))*.25;
        Basis=FRotationMatrix::MakeFromZY(Point(First)-Point(First+9),Pivot-Point(Wrist)).ToQuat();
    }
    FVector Point(int I)const{return Bind[I].GetLocation();}

    // Abduct at the knuckle in the plane of the palm. Move the entire
    // digit rigidly so neither the joint angles nor the nail roll change.
    void SpreadDigit(int Digit,double Radians)
    {
        if(FMath::IsNearlyZero(Radians))return;
        const FQuat PalmFrame=Bones[Wrist].GetRotation()*Bind[Wrist].GetRotation().Inverse()*Basis;
        const FQuat Turn(PalmFrame.GetAxisX(),Radians);
        const int Root=First-3+3*Digit;
        const FVector Origin=Bones[Root].GetLocation();
        for(int I=Root;I<Root+3;++I)
        {
            Bones[I].SetLocation(Origin+Turn.RotateVector(Bones[I].GetLocation()-Origin));
            Bones[I].SetRotation(Turn*Bones[I].GetRotation());
        }
    }

    void Mount(const FVector& Center,const FQuat& Facing,const FVector& Elbow)
    {
        const FQuat Turn=Facing*Basis.Inverse();
        for(int I=Wrist-1;I<(Right?39:21);++I)
        {
            if(!Right&&Glove&&I==20)continue;
            Bones[I]=FTransform(Turn*Bind[I].GetRotation(),Center+Turn.RotateVector(Point(I)-Pivot),Bind[I].GetScale3D());
        }
        const FVector Joint=Bones[Wrist].GetLocation();
        FTransform& Forearm=Bones[Wrist-1];
        const FVector Old=Forearm.GetLocation()-Joint;
        // Let the elbow follow a turn of the hand. Preserve finger contact
        // while easing out of the authored bend, not through the wrist.
        const FVector Desired=(Elbow-Joint).GetSafeNormal();
        const FQuat ToElbow=FQuat::FindBetweenNormals(Old.GetSafeNormal(),Desired);
        const double Angle=ToElbow.GetAngle();
        constexpr double Soft=.33;
        const double Over=FMath::Max(0.,Angle-Soft);
        const double Swing=Soft+Over/(1.+Over*5.6);
        const FQuat Bend=Over>0.?FQuat::Slerp(FQuat::Identity,ToElbow,Swing/Angle):ToElbow;
        Forearm.SetRotation(Bend*Forearm.GetRotation());
        Forearm.SetLocation(Joint+Bend.RotateVector(Old));
    }
    FVector PadAxis(int Digit)const
    {
        // Distal directions in the palm frame, measured from the outermost
        // weighted vertices of each LOD0 finger. These differ across skins.
        static const FVector LeftBare[]={{.15,.559,-.816},{-.074,-.995,-.062},{-.47,-.881,.055},{-.357,-.833,.423},{-.325,-.727,.605}};
        static const FVector LeftGlove[]={{-.132,.958,-.256},{-.547,-.835,-.058},{-.487,-.872,-.056},{-.289,-.953,.085},{-.106,-.993,.041}};
        static const FVector RightBare[]={{-.235,.683,.692},{-.791,.583,.185},{-.953,.226,.203},{-.892,-.15,.427},{-.902,.185,.39}};
        static const FVector RightGlove[]={{-.367,.841,.397},{-.804,.587,.092},{-.998,-.03,-.057},{-.982,.186,.03},{-.933,.355,-.061}};
        return (Right?(Glove?RightGlove:RightBare):(Glove?LeftGlove:LeftBare))[Digit].GetSafeNormal();
    }
    // In the rest pose the supporting hand is a closed fist. Orient its
    // distal bones through the open side of the palm to prevent twist flips.
    void Finger(int Digit,const FVector* Directions,const FQuat& Facing,bool FollowParent=false)
    {
        const int Root=First-3+3*Digit;
        const FVector Links[]={Point(Root+1)-Point(Root),Point(Root+2)-Point(Root+1)};
        FQuat ParentTurn=FQuat::Identity;
        for(int Part=0;Part<3;++Part)
        {
            const int I=Root+Part;
            const FVector& Segment=Links[FMath::Min(Part,1)];
            const FVector Aim=Directions[Part].GetSafeNormal();
            FVector From=Basis.UnrotateVector(Segment).GetSafeNormal();
            if(Part==2)From=PadAxis(Digit);
            FQuat Curl;
            if(FollowParent)
            {
                // Carry the transverse axes of the preceding phalanx through
                // flexion. Independent shortest arcs can invert the nail.
                Curl=FQuat::FindBetweenNormals(ParentTurn.RotateVector(From),Aim)*ParentTurn;
                ParentTurn=Curl;
            }
            else if(!Right&&Part>(Digit==0?1:0))
            {
                const FVector Via=Digit==0?FVector::RightVector:FVector::ForwardVector;
                Curl=FQuat::FindBetweenNormals(Via,Aim)*FQuat::FindBetweenNormals(From,Via);
            }
            else Curl=FQuat::FindBetweenNormals(From,Aim);
            Bones[I].SetRotation(Facing*Curl*Basis.Inverse()*Bind[I].GetRotation());
            if(Part<2)Bones[I+1].SetLocation(Bones[I].GetLocation()+Facing.RotateVector(Aim)*Segment.Size());
        }
    }
    void Pose(FVector At,FVector Along,FVector Up,double Curl,double Spread=1.,double Pointing=0.,
              FVector Elbow=FVector::ZeroVector,bool Relaxed=false)
    {
        const FQuat Facing=FRotationMatrix::MakeFromZY(Up,Along).ToQuat();
        Mount(At,Facing,Elbow.IsZero()?FVector(2,Side*24,-36):Elbow);
        for(int D=0;D<5;++D)
        {
            FVector Directions[3];
            double C=FMath::Clamp(Curl,0.,1.);
            if(D==1)C*=1.-Pointing;
            if(!D)
            {
                // In open, unladen poses let the thumb oppose the rest of
                // the hand later. The bare webbing reaches further forward.
                const double Free=Relaxed?(Glove?.48:1.):0.;
                C*=1.-Free*(1.-C);
                Directions[0]=FMath::Lerp(FVector(Side*(.4+.04*Free),.46-.18*Free,.82+.11*Free),FVector(Side*.86,.41,.46),C);
                Directions[1]=FMath::Lerp(FVector(Side*(.18+.06*Free),.67-.10*Free,.71+.15*Free),FVector(Side*.41,.8,-.37),C);
                Directions[2]=FMath::Lerp(FVector(-Side*(.09-.03*Free),.84-.11*Free,.49+.18*Free),FVector(-Side*.14,.81,-.56),C);
            }
            else
            {
                // Little finger closes first. Keep a small natural bend even
                // when pressing a flat surface.
                if(Relaxed)C*=FMath::Lerp(Glove?.87:.70,1.,Ease(.35,.94,C));
                const double Splay=(2.37-D)*.105*Spread*(1.-C);
                for(int K=0;K<3;++K)
                {
                    const double Closed[]={1.27,2.76,3.49};
                    const double Angle=.06+.065*K+C*(Closed[K]+(D-2)*.045);
                    Directions[K]=FVector(Side*FMath::Sin(Angle),FMath::Cos(Angle),Splay);
                }
            }
            Finger(D,Directions,Facing,true);
        }
    }
    // Interpolate measured CSCS grips. Fingers use their own segment lengths
    // at all times, including during the release and pickup transitions.
    void Around(FVector At,FQuat Facing,double Radius,double Close=1.,bool Round=false,
                FVector Elbow=FVector(-4,-21,-22))
    {
        const bool Slim=!Round&&Radius<2.15;
        const double Limit=Slim?2.15:Round?3.15:3.35;
        const double Narrow=Slim?1.08:2.15;
        const double Blend=FMath::Clamp((Radius-Narrow)/(Limit-Narrow),0.,1.);
        const FVector* Tube=Glove?GloveSmall:BareSmall;
        const FVector* Small=Slim?(Glove?GloveStem:BareStem):Round?(Glove?GloveFruit:BareFruit):Tube;
        const FVector* Wide=Slim?Tube:Round?(Glove?GloveRound:BareRound):(Glove?GloveWide:BareWide);
        if(!Right)Small=Wide=Glove?GloveRail:BareRail;
        FVector Center=FMath::Lerp(Small[0],Wide[0],Blend);
        Center.X-=Side*(Radius-FMath::Clamp(Radius,Narrow,Limit)+1.1*(1.-Close));
        Mount(At+Facing.RotateVector(Center),Facing,Elbow);
        for(int D=0;D<5;++D)
        {
            FVector Directions[3];
            const double Grip=Ease(.04*(4-D),1.,Close);
            for(int K=0;K<3;++K)
            {
                const int I=1+3*D+K;
                FVector Target=FMath::Lerp(Small[I],Wide[I],Blend);
                const FVector Open=D?FVector(Side*(.05+.1*K),1.,(2.4-D)*.08):FVector(Side*.51,.48,.74);
                Directions[K]=FMath::Lerp(Open,Target,Grip);
            }
            Finger(D,Directions,Facing,true);
        }
        if(Right&&Round)SpreadDigit(0,.11*(1.-Ease(.5,.95,Close)));
    }
    void Precision(FVector At,FQuat Rot,const FVector* Grip,FVector Elbow,bool FollowFingers=false)
    {
        const FQuat Facing=Rot*FRotationMatrix::MakeFromZY(Grip[2],Grip[1]).ToQuat();
        Mount(At+Rot.RotateVector(Grip[0]),Facing,Elbow);
        for(int D=0;D<5;++D)Finger(D,Grip+D*3+3,Facing,FollowFingers&&D!=0);
    }
    void Pinch(FVector At,FQuat Rot,FVector Half,double Hold=1.)
    {
        const double Thickness=FMath::Clamp((Half.X-.095)/1.255,0.,1.);
        const FVector* Thin=Glove?GloveNote:BareNote;
        const FVector* Thick=Glove?GloveSlab:BareSlab;
        FVector Grip[18];
        for(int I=0;I<18;++I)Grip[I]=FMath::Lerp(Thin[I],Thick[I],Thickness);
        Grip[0]+=FVector(0,4.5-Half.Y,2.8-Half.Z);
        // Begin with the distal joints already curved around the edge.
        // Only open the aperture between the thumb and the first two digits.
        for(int I=3;I<12;++I)
        {
            const double Offset=(I<6?.18:-.18)*(1.-Hold);
            Grip[I]=FQuat(FVector::UpVector,Offset).RotateVector(Grip[I]);
        }
        const FQuat Facing=Rot*FRotationMatrix::MakeFromZY(Grip[2],Grip[1]).ToQuat();
        Mount(At+Rot.RotateVector(Grip[0]),Facing,FVector(1,-25,-23));
        for(int D=0;D<5;++D)
        {
            FVector Shape[3];
            const bool Fold=D>=3;
            const double Curl[]={.96,1.79,2.30};
            const FVector Middle[]={{-.14,.96,.14},{-.64,.76,-.18},{-.46,-.33,-.82}};
            for(int K=0;K<3;++K)
            {
                const double Angle=Curl[K]+.085*(D-3);
                const FVector ThinAim=Fold?FVector(-FMath::Sin(Angle),FMath::Cos(Angle),-.21-.08*(D-3)):
                    FQuat(FVector::UpVector,-.18*(1.-Hold)).RotateVector(Middle[K]);
                Shape[K]=Fold||(Glove&&D==2)?FMath::Lerp(ThinAim,Grip[3+D*3+K],Thickness):Grip[3+D*3+K];
            }
            Finger(D,Shape,Facing,Fold||(Glove&&D==2));
        }
    }

};
}
