// Translate the shared action skeleton to the 63 matrix slots of a 7201
// operator rig. Only the animation and its skeleton are needed. The source
// mesh is deliberately absent in the shipped content.
struct FAdventurerClips
{
    static constexpr int32 Width=64*12;
    struct FClip
    {
        TArray<float> Values;
        double Duration=0.;
        int32 Index(const FAdventurerPose& Request)const
        {
            const int32 End=Values.Num()/Width-1;
            double Fraction=Request.Phase>=0.?Request.Phase:Request.Seconds/Duration;
            if(!Request.Once)Fraction-=FMath::FloorToDouble(Fraction);
            return FMath::Clamp(FMath::RoundToInt(Fraction*End),0,End);
        }
    };
    TMap<FName,TSharedPtr<const FClip>> Clips;

    static bool Read(FName Action,FClip& Result)
    {
        auto* Sequence=URidgeActions::BodyClip(Action);
        if(!Sequence||!Sequence->GetSkeleton()||Sequence->GetPlayLength()<=0.)return false;
        const auto& Reference=Sequence->GetSkeleton()->GetReferenceSkeleton();
        static constexpr const TCHAR* Order[]={
            TEXT("Pelvis"),TEXT("Spine"),TEXT("Chest"),TEXT("Neck"),TEXT("Head"),
            TEXT("ClavicleL"),TEXT("ArmL"),TEXT("ElbowL"),TEXT("WristL"),TEXT("ThighL"),TEXT("KneeL"),TEXT("AnkleL"),TEXT("ToeL"),
            TEXT("ClavicleR"),TEXT("ArmR"),TEXT("ElbowR"),TEXT("WristR"),TEXT("ThighR"),TEXT("KneeR"),TEXT("AnkleR"),TEXT("ToeR"),
            TEXT("BicepProxL"),TEXT("BicepDistL"),TEXT("ForeProxL"),TEXT("ForeDistL"),TEXT("ElbowFoldL"),
            TEXT("QuadProxL"),TEXT("QuadDistL"),TEXT("ShinRollL"),TEXT("PatellaL"),
            TEXT("BicepProxR"),TEXT("BicepDistR"),TEXT("ForeProxR"),TEXT("ForeDistR"),TEXT("ElbowFoldR"),
            TEXT("QuadProxR"),TEXT("QuadDistR"),TEXT("ShinRollR"),TEXT("PatellaR"),
            TEXT("SpineMid"),TEXT("HairBack"),TEXT("GluteL"),
            TEXT("LittleL"),TEXT("LittleTipL"),TEXT("RingL"),TEXT("RingTipL"),TEXT("MiddleL"),TEXT("MiddleTipL"),
            TEXT("IndexL"),TEXT("IndexTipL"),TEXT("ThumbL"),TEXT("ThumbTipL"),TEXT("GluteR"),
            TEXT("LittleR"),TEXT("LittleTipR"),TEXT("RingR"),TEXT("RingTipR"),TEXT("MiddleR"),TEXT("MiddleTipR"),
            TEXT("IndexR"),TEXT("IndexTipR"),TEXT("ThumbR"),TEXT("ThumbTipR")};
        static_assert(UE_ARRAY_COUNT(Order)==63);
        int32 Bones[63];
        for(int32 K=0;K<63;++K)
        {
            Bones[K]=Reference.FindBoneIndex(FName(Order[K]));
            if(Bones[K]==INDEX_NONE||Bones[K]>=Reference.GetRawBoneNum())
            {
                UE_LOG(LogTemp,Warning,TEXT("Operator skeleton has no %s"),Order[K]);
                return false;
            }
        }
        TArray<FTransform> Bind,Pose;
        Bind.SetNum(Reference.GetRawBoneNum());Pose.SetNum(Bind.Num());
        for(int32 K=0;K<Bind.Num();++K)
        {
            const int32 Parent=Reference.GetParentIndex(K);
            Bind[K]=Reference.GetRefBonePose()[K];
            if(Parent>=0)Bind[K]*=Bind[Parent];
        }
        // The lobby exporter stores anatomical left on X and forward on Y.
        // Determine the source handedness from joints, including FBX imports
        // which have already had the Unreal axis conversion applied.
        const FVector X=(Bind[Bones[6]].GetLocation()-Bind[Bones[14]].GetLocation()).GetSafeNormal2D();
        FVector Y(-X.Y,X.X,0.);
        if(((Bind[Bones[12]].GetLocation()-Bind[Bones[11]].GetLocation())|Y)<0.)Y=-Y;
        if(X.IsNearlyZero())return false;
        auto InRig=[&](const FVector& V){return FVector(V|X,V|Y,V.Z);};
        Result.Duration=Sequence->GetPlayLength();
        const int32 Last=FMath::Clamp(FMath::RoundToInt(Result.Duration*30.),1,900);
        Result.Values.SetNumZeroed((Last+1)*Width);
        for(int32 Frame=0;Frame<=Last;++Frame)
        {
            const double Time=Result.Duration*Frame/Last;
            for(int32 K=0;K<Pose.Num();++K)
            {
                // In an uncooked editor game compressed tracks can still be
                // building on the first tick. Do not cache an identity pose.
                Sequence->GetBoneTransform(Pose[K],FSkeletonPoseBoneIndex(K),FAnimExtractContext(Time),WITH_EDITOR!=0);
                const int32 Parent=Reference.GetParentIndex(K);
                if(Parent>=0)Pose[K]*=Pose[Parent];
                if(Pose[K].ContainsNaN())return false;
            }
            if(FVector::DistSquared(Pose[Bones[6]].GetLocation(),Pose[Bones[7]].GetLocation())<4.)return false;
            for(int32 K=0;K<63;++K)
            {
                const int32 Bone=Bones[K];
                const FQuat Turn=Pose[Bone].GetRotation()*Bind[Bone].GetRotation().Inverse();
                const FVector A=InRig(Turn.RotateVector(X)),B=InRig(Turn.RotateVector(Y)),C=InRig(Turn.GetAxisZ());
                const FVector Delta=InRig(Pose[Bone].GetLocation()-Turn.RotateVector(Bind[Bone].GetLocation()));
                float* Matrix=Result.Values.GetData()+Frame*Width+12*K;
                for(int32 Axis=0;Axis<3;++Axis)
                {
                    Matrix[4*Axis]=float(A[Axis]);Matrix[4*Axis+1]=float(B[Axis]);
                    Matrix[4*Axis+2]=float(C[Axis]);Matrix[4*Axis+3]=float(Delta[Axis]);
                }
            }
        }
        return true;
    }
    const FClip* Find(FName Action)
    {
        if(const auto* Known=Clips.Find(Action))return Known->Get();
        auto Data=MakeShared<FClip>();
        if(!Read(Action,*Data))
        {
            UE_LOG(LogTemp,Warning,TEXT("Operator action unavailable %s"),*Action.ToString());
            Clips.Add(Action,nullptr);
            return nullptr;
        }
        return Clips.Add(Action,Data).Get();
    }
};
