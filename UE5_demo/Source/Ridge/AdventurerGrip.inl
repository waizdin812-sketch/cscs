// Align a fitted trigger hand and fore-end with the animated shoulders.
// A 7402 fit stores the two hands and the gun in the same coordinate space.
// Reposition them as a unit, then solve the two elbow bends in the plane
// suggested by the sampled action. Leave the off hand free while reloading.
namespace AdventurerGrip
{
static FVector Point(const float* Bones,int32 Bone,FVector Rest)
{
    const float* M=Bones+12*Bone;
    auto Row=[&](int32 I){return M[I]*Rest.X+M[I+1]*Rest.Y+M[I+2]*Rest.Z+M[I+3];};
    return FVector(Row(0),Row(4),Row(8));
}
static void MoveBone(float* Output,const float* Input,int32 Bone,const FQuat& Spin,const FVector& Shift)
{
    const float* In=Input+12*Bone;
    float* Out=Output+12*Bone;
    for(int32 J=0;J<4;++J)
    {
        FVector V=Spin.RotateVector(FVector(In[J],In[J+4],In[J+8]));
        if(J==3)V+=Shift;
        Out[J]=float(V.X);Out[J+4]=float(V.Y);Out[J+8]=float(V.Z);
    }
}
struct FArm
{
    int32 Arm,Aux,Fingers;
    double Sign;
    FVector Shoulder,Elbow,Wrist,Offset;
    double Upper,Lower;
    FArm(const float* Clip,const float* Fit,bool Left,const FQuat& Rotate,const FVector& Socket)
        :Arm(Left?6:14),Aux(Left?21:30),Fingers(Left?42:53),Sign(Left?1.:-1.)
    {
        Shoulder=Point(Clip,Arm,FVector(Sign*15.9,-2.2,141.));
        Elbow=Point(Clip,Arm+1,FVector(Sign*28.2,-4.2,118.));
        // Use the seam between the palm and sleeve, as in FitLobbyHands.
        const FVector Seam(40.5*Sign,2.,96.3);
        Wrist=Point(Clip,Arm+1,Seam);
        Offset=Rotate.RotateVector(Point(Fit,Arm+2,Seam)-Socket);
        Upper=FVector::Dist(Elbow,Shoulder);
        Lower=FVector::Dist(Wrist,Elbow);
    }
    void Limit(FVector& Grip)const
    {
        const FVector Centre=Shoulder-Offset;
        Grip=Centre+(Grip-Centre).GetClampedToMaxSize(FMath::Max(1.,Upper+Lower-.35));
    }
    void Solve(float* Out,const float* Clip,const float* Fit,const FQuat& Rotation,
               const FVector& Translation,const FVector& Grip)const
    {
        const FVector End=Grip+Offset;
        const double Reach=FMath::Max(.01,FVector::Dist(End,Shoulder));
        const FVector Axis=(End-Shoulder)/Reach;
        const double Along=(Upper*Upper-Lower*Lower+Reach*Reach)/(2.*Reach);
        const FVector Outward(Sign*.72,-.4,-1.);
        const FVector Bend=FVector::VectorPlaneProject(Elbow-Shoulder+Outward*8.,Axis).GetSafeNormal();
        const FVector Joint=Shoulder+Axis*Along+Bend*FMath::Sqrt(FMath::Max(0.,Upper*Upper-Along*Along));
        const FQuat UpperTurn=FQuat::FindBetweenVectors(Elbow-Shoulder,Joint-Shoulder);
        const FQuat LowerTurn=FQuat::FindBetweenVectors(Wrist-Elbow,End-Joint);
        const FVector UpperOffset=Shoulder-UpperTurn.RotateVector(Shoulder);
        const FVector LowerOffset=Joint-LowerTurn.RotateVector(Elbow);
        for(int32 K:{Arm,Aux,Aux+1})MoveBone(Out,Clip,K,UpperTurn,UpperOffset);
        for(int32 K:{Arm+1,Aux+2,Aux+3,Aux+4})MoveBone(Out,Clip,K,LowerTurn,LowerOffset);
        MoveBone(Out,Fit,Arm+2,Rotation,Translation);
        for(int32 K=Fingers;K<Fingers+10;++K)MoveBone(Out,Fit,K,Rotation,Translation);
    }
};

static void Attach(float* Out,const float* Clip,const float* Fit,const FAdventurerPose& Request,
                   const FRidgeWeapon& Gun,FQuat& Rotation,FVector& Grip)
{
    FMemory::Memcpy(Out,Clip,sizeof(float)*FAdventurerClips::Width);
    const float* G=Fit+63*12;
    auto Col=[&](int32 I){return FVector(G[I],G[I+4],G[I+8]);};
    const FVector Socket=Col(3);
    const FQuat Base=FRotationMatrix::MakeFromXY(Col(0),Col(1)).ToQuat();
    const bool Rifle=Gun.Group>0;
    const bool Both=Rifle&&!Request.Reloading;
    const double Pitch=Request.Raised?.015:Request.Reloading?.22:Rifle?-.27:-.33;
    Rotation=FRotationMatrix::MakeFromXZ(FVector(0.,1.,Pitch),FVector::UpVector).ToQuat();
    const FQuat Pivot=Rotation*Base.Inverse();
    const FArm Trigger(Clip,Fit,false,Pivot,Socket);
    const FArm Support(Clip,Fit,true,Pivot,Socket);
    const FVector Front=(Trigger.Shoulder+Support.Shoulder)*.5;
    const FVector Hold=Front+FVector(Rifle?-8.:-6.,Rifle?20.:42.,Request.Raised?-4.:Rifle?-22.:-25.);
    // Retain recoil, lateral motion and the reload gesture.
    Grip=FMath::Lerp(Hold,Trigger.Wrist-Trigger.Offset,Request.Reloading?.88:Request.Raised?.15:.43);
    for(int K=0;K<4;++K)
    {
        if(Both)Support.Limit(Grip);
        Trigger.Limit(Grip);
    }
    const FVector Translation=Grip-Pivot.RotateVector(Socket);
    Trigger.Solve(Out,Clip,Fit,Pivot,Translation,Grip);
    if(Both)Support.Solve(Out,Clip,Fit,Pivot,Translation,Grip);
    else if(!Rifle&&!Request.Reloading)
    {
        // Single-hand fits include the character's relaxed opposite arm.
        // Keep it attached to the moving shoulder, clear of the barrel.
        const FVector Across=(Support.Shoulder-Trigger.Shoulder).GetSafeNormal2D();
        const FQuat Turn=Across.IsNearlyZero()?FQuat::Identity:
            FQuat::Slerp(FQuat::Identity,FQuat::FindBetweenNormals(FVector::ForwardVector,Across),.32);
        const FVector Shift=Support.Shoulder-Turn.RotateVector(FVector(15.9,-2.2,141.));
        for(int32 K:{6,7,8,21,22,23,24,25,42,43,44,45,46,47,48,49,50,51})
            MoveBone(Out,Fit,K,Turn,Shift);
    }
    MoveBone(Out,Fit,63,Pivot,Translation);
}
}
