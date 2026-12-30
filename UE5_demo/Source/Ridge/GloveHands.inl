namespace RidgeGloves
{
// Measured on the original knife meshes. Center and Face are in the
// prop frame. Joint rotations are in the neutral palm frame. At runtime
// the source skeleton supplies all lengths, scales and attachment points.
struct FGrip
{
    FVector Center;
    FQuat Face;
    FQuat Turn[15];
};
#include "GlovePoses.inl"

inline FGrip Blend(const FGrip& From,const FGrip& To,double Amount)
{
    if(Amount<=0.)return From;
    if(Amount>=1.)return To;
    FGrip Shape;
    Shape.Center=FMath::Lerp(From.Center,To.Center,Amount);
    Shape.Face=FQuat::Slerp(From.Face,To.Face,Amount);
    for(int I=0;I<15;++I)Shape.Turn[I]=FQuat::Slerp(From.Turn[I],To.Turn[I],Amount);
    return Shape;
}

struct FPair
{
    RidgeHands::FArm Right,Left;
    const int Style;
    FPair(TArrayView<FTransform> Pose,const TArray<FTransform>& Bind,int Profile)
        :Right(Pose,Bind,true,Profile==0),Left(Pose,Bind,false,Profile==0),Style(Profile){}

    FTransform Place(bool Main,const FGrip& Shape,const FVector& At,const FQuat& Rotation,const FVector& Elbow)
    {
        auto& Arm=Main?Right:Left;
        const FQuat Palm=Rotation*Shape.Face;
        Arm.Mount(At+Rotation.RotateVector(Shape.Center),Palm,Elbow);
        const FQuat Inverse=Arm.Basis.Inverse();
        for(int I=0;I<15;++I)
        {
            const int Joint=Arm.First-3+I;
            const FQuat Delta=Palm*Shape.Turn[I]*Inverse;
            Arm.Bones[Joint].SetRotation(Delta*Arm.Bind[Joint].GetRotation());
            if(I%3!=2)
                Arm.Bones[Joint+1].SetLocation(Arm.Bones[Joint].GetLocation()+
                    Delta.RotateVector(Arm.Point(Joint+1)-Arm.Point(Joint)));
        }
        const FVector Wrist=Arm.Bones[Arm.Wrist].GetLocation();
        const FVector Along=Wrist-Arm.Bones[Arm.Wrist-1].GetLocation();
        return FTransform(FRotationMatrix::MakeFromYX(Along,Palm.GetAxisX()).ToQuat(),Wrist);
    }
    void ParkLeft()
    {
        Place(false,Rest[Style],{17,19,-43},FQuat::Identity,{4,32,-53});
    }
    void Dial(const FVector& Point,const FQuat& Tilt,double Tap)
    {
        Place(false,Blend(Hover[Style],Press[Style],Tap),Point,Tilt,{2,34,-22});
    }
    void Submit(UPoseableMeshComponent& Mesh,const int* Indices)
    {
        auto Bones=Right.Bones;
        RidgeHands::FrameArms(Bones,Style==0);
        // The female rigs have a rigid seam at each wrist.
        if(Style!=0)
            for(int I:{20,38})
            {
                const int Wrist=I==20?2:22;
                Bones[I]=Right.Bind[I].GetRelativeTransform(Right.Bind[Wrist])*Bones[Wrist];
            }
        for(int I=1;I<39;++I)
        {
            if(I==20&&Style==0)continue;
            Mesh.SetBoneTransformByName(Mesh.GetBoneName(Indices[I]),Bones[I],EBoneSpaces::ComponentSpace);
        }
        Mesh.RefreshBoneTransforms();
    }
};
}
