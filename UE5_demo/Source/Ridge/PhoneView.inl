void FLanwan::PlacePhones(ARidgePawn& P)
{
    auto* Island=P.Island.Get();
    if(!Island||!World.Community.Bound)return;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
    if(!Finish)return;
    RidgeDrive::FShape Booth;
    const FColor Navy(12,30,46),Metal(139,156,164),Blue(8,141,163),Light(201,245,234);
    Booth.Block({0,0,2},{44,51,2},Navy);
    Booth.Block({33,0,110},{5,47,108},Blue);
    for(int Side:{-1,1})
    {
        Booth.Block({-35,Side*46.,111},{3,3,108},Metal);
        Booth.Block({0,Side*46.,42},{36,3,39},Navy);
        Booth.Block({0,Side*46.,168},{36,2,2},Blue);
    }
    Booth.Block({0,0,222},{46,54,9},Blue);
    Booth.Block({-46,0,222},{1,31,5},Light);
    Booth.Block({17,0,141},{12,28,37},Navy);
    Booth.Block({4,5,160},{1,14,7},Light);
    Booth.Block({2,-18,142},{4,3,22},Metal);
    for(int Side:{-1,1})Booth.Block({0,-18,142+Side*19.},{7,6,6},Light);
    for(int Row=0;Row<4;++Row)for(int Col=0;Col<3;++Col)
        Booth.Block({3.,(Col-1)*7.+5,145.-Row*7},{2,2.5,2.5},Metal);
    FCollisionQueryParams Probe(NAME_None,false,&P);
    for(int Door=1;Door<=Built;++Door)
    {
        const auto* Site=World.Community.Site(Door);
        if(!Site)continue;
        for(const FVector& Bay:Site->Bays)
        {
            if(Booths.ContainsByPredicate([&](const FPublicPhone& B){return FVector::DistSquared2D(B.Feet,Bay)<11000.*11000.;}))continue;
            FHitResult Ground;
            if(!P.GetWorld()->LineTraceSingleByChannel(Ground,Bay+FVector(0,0,130),Bay-FVector(0,0,215),ECC_Visibility,Probe)||
               Ground.ImpactNormal.Z<.94||P.GetWorld()->OverlapBlockingTestByChannel(Ground.ImpactPoint+FVector(0,0,126),
                FQuat::Identity,ECC_Pawn,FCollisionShape::MakeBox(FVector(55,55,108)),Probe))continue;
            auto* Mesh=NewObject<UProceduralMeshComponent>(Island);
            Mesh->SetWorldLocationAndRotation(Ground.ImpactPoint,FRotator(0,(Site->Point-Bay).Rotation().Yaw,0));
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Booth.Finish(*Mesh,Finish);
            Mesh->RegisterComponent();
            auto* Back=NewObject<UBoxComponent>(Island);
            Back->SetupAttachment(Mesh);Back->SetBoxExtent(FVector(12,46,105));
            Back->SetRelativeLocation(FVector(29,0,110));
            Back->SetCollisionProfileName(TEXT("BlockAll"));Back->RegisterComponent();
            Booths.Add(FPublicPhone{Ground.ImpactPoint,Mesh});
            break;
        }
    }
}

namespace PhoneModel
{
// Measured in handset space against each LOD0 skin. The palm pivot, longitudinal
// and vertical axes, elbow, then proximal-to-distal directions of all five digits.
// Joint lengths and the local twist of each phalanx come from the actual rig.
void Hold(TArray<FTransform>& Pose,const FReferenceSkeleton& Rig,const int* Indices,bool Female)
{
    static const FVector BareGrip[]={
        {2.3696,-3.87093,-2.52},{0.34529,0.68392,0.6887},{0.01528,-0.57701,0.81198},{-17,-17,-31},
        {-0.70222,0.41019,0.38843},{0.19862,0.65278,0.66481},{0.31504,0.38483,0.7832},
        {-0.15938,0.91778,0.32877},{-0.0432,0.97939,0.24382},{-0.02062,0.912,0.23068},
        {0.07125,0.98454,0.10219},{-0.24378,0.93074,0.0857},{-0.41231,0.81463,0.06463},
        {0.00228,0.9952,-0.05614},{-0.1678,0.9505,-0.10275},{-0.23373,0.7736,-0.07646},
        {0.0184,0.78429,-0.60394},{-0.37191,0.60007,-0.91712},{-0.81544,0.3198,-0.32112}
    };
    static const FVector GloveGrip[]={
        {2.17145,-3.55,-2.52},{0.42489,0.66175,0.67151},{0.00085,-0.65015,0.75989},{-17,-17,-31},
        {-0.16203,0.58417,0.6519},{0.15799,0.49668,0.83481},{0.34795,0.38413,0.65255},
        {-0.0737,0.92325,0.33988},{0.03412,0.96949,0.26436},{0.03726,0.90387,0.25105},
        {-0.06931,0.97706,0.19856},{-0.01083,0.96232,0.17073},{-0.01865,0.98098,0.14855},
        {-0.1181,0.96521,0.03516},{-0.14556,0.9742,0.00246},{-0.08698,0.91368,-0.02454},
        {0.06955,0.60549,-0.86045},{-0.47342,0.65914,-0.68007},{-0.53885,0.69735,-0.67399}
    };
    const FVector* Targets=Female?BareGrip:GloveGrip;
    Pose.Init(FTransform::Identity,39);
    for(int I=21;I<39;++I)
    {
        Pose[I]=Rig.GetRefBonePose()[Indices[I]];
        for(int Parent=Rig.GetParentIndex(Indices[I]);Parent>=0;Parent=Rig.GetParentIndex(Parent))
            Pose[I]*=Rig.GetRefBonePose()[Parent];
    }
    auto At=[&](int I){return Pose[I].GetLocation();};
    const FVector Pivot=(At(26)+At(29)+At(32)+At(35))*.25;
    const FQuat Basis=FRotationMatrix::MakeFromZY(At(26)-At(35),Pivot-At(22)).ToQuat();
    const FQuat Mount=FRotationMatrix::MakeFromZY(Targets[2],Targets[1]).ToQuat()*Basis.Inverse();
    for(int I=21;I<39;++I)
    {
        Pose[I].SetLocation(Targets[0]+Mount.RotateVector(At(I)-Pivot));
        Pose[I].SetRotation(Mount*Pose[I].GetRotation());
    }
    const FVector Arm=At(21)-At(22);
    const FQuat Bend=FQuat::FindBetweenNormals(Arm.GetSafeNormal(),(Targets[3]-At(22)).GetSafeNormal());
    Pose[21].SetLocation(At(22)+Bend.RotateVector(Arm));
    Pose[21].SetRotation(Bend*Pose[21].GetRotation());
    for(int Digit=0;Digit<5;++Digit)
    {
        const int Root=23+Digit*3;
        const FVector Link[]={At(Root+1)-At(Root),At(Root+2)-At(Root+1)};
        for(int Part=0;Part<3;++Part)
        {
            const int I=Root+Part;
            const FVector& Original=Link[FMath::Min(Part,1)];
            const FVector Aim=Targets[4+Digit*3+Part].GetSafeNormal();
            Pose[I].SetRotation(FQuat::FindBetweenNormals(Original.GetSafeNormal(),Aim)*Pose[I].GetRotation());
            if(Part<2)Pose[I+1].SetLocation(At(I)+Aim*Original.Size());
        }
    }
}
}

// Sample only the right arm of the existing first-person pressbutton clip.
// Its prop, left hand, animation events and placement motion stay off screen.
void ARidgePawn::CachePhonePress()
{
    PhonePressStyle=DrivingStyle;
    PhonePress.Reset();
    const bool Female=DrivingStyle!=int(Male);
    PhoneModel::Hold(PhoneGrip,DriverHands->GetSkinnedAsset()->GetRefSkeleton(),DriveIndices,Female);
    auto* Source=URidgeActions::WeaponMesh(TEXT("c4"),Female,false);
    auto* Clip=URidgeActions::WeaponAction(TEXT("c4"),Female,false,TEXT("plant"));
    if(!Source||!Clip||Clip->GetSkeleton()!=Source->GetSkeleton()||Clip->GetPlayLength()<1.3f)return;
    int Map[20]={};
    for(int J=1;J<20;++J)
    {
        Map[J]=Source->GetRefSkeleton().FindBoneIndex(DriverHands->GetBoneName(DriveIndices[J]));
        // The knife's two accessory joints do not drive finger skin.
        if(Map[J]<0&&J!=3&&J!=4)return;
    }
    auto* Sample=NewObject<USkeletalMeshComponent>(this);
    Sample->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Sample->SetVisibility(false);
    Sample->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Sample->SetSkeletalMesh(Source);
    Sample->RegisterComponent();
    Sample->PlayAnimation(Clip,false);
    for(int FrameIndex=33;FrameIndex<=39;++FrameIndex)
    {
        Sample->SetPosition(FrameIndex/30.f,false);
        Sample->TickAnimation(0,false);
        Sample->RefreshBoneTransforms();
        const auto& Transforms=Sample->GetComponentSpaceTransforms();
        for(int J=0;J<20;++J)
        {
            if(J==3||J==4)Map[J]=Map[2];
            if(!Transforms.IsValidIndex(Map[J])){PhonePress.Reset();Sample->DestroyComponent();return;}
            PhonePress.Add(Transforms[Map[J]]);
        }
    }
    Sample->DestroyComponent();
    UE_LOG(LogTemp,Display,TEXT("Phone press %s, %d poses"),*Clip->GetName(),PhonePress.Num()/20);
}

void ARidgePawn::PhoneView(float Dt)
{
    const bool Show=Health>0&&Lan.Panel==8&&Lan.PublicPhone<0&&Lan.HasPhone();
    PhoneLift=FMath::Clamp(PhoneLift+Dt*(Show?2.05f:-2.55f),0.f,1.f);
    if(!Health||Lan.World.Driver==Lan.Id)PhoneLift=0;
    if(PhoneLift<=0)
    {
        if(Handset)Handset->SetVisibility(false);
        if(DriverHands)DriverHands->SetVisibility(false);
        PhoneTime=-1;
        return;
    }
    if(DashMesh&&DashMesh->IsVisible())DashMesh->SetVisibility(false,true);
    if(!PrepareHands(HandStyle==Male?Male:Bare))return;
    LastStyle=-1;
    if(PhonePressStyle!=DrivingStyle)CachePhonePress();
    if(!Handset)
    {
        Handset=NewObject<UProceduralMeshComponent>(this);
        Handset->SetupAttachment(Eye);Handset->SetOnlyOwnerSee(true);
        Handset->SetCastShadow(false);Handset->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        PhoneModel::Build(*Handset);
        Handset->RegisterComponent();
    }
    if(DriverHands->GetAttachParent()!=Eye.Get())
        DriverHands->AttachToComponent(Eye,FAttachmentTransformRules::SnapToTargetIncludingScale);
    // Mirror the two CSCS arms only. The glass and text always face the player.
    DriverHands->SetRelativeScale3D(FVector(1,-1,1));
    DriverHands->SetVisibility(true);Handset->SetVisibility(true);
    if(Show)PhoneTime=Lan.DialTime;
    PhoneSway=FMath::Fmod(PhoneSway+Dt,12.f);
    const double Time=PhoneTime;
    const double Rise=FMath::SmoothStep(0.,1.,double(PhoneLift));
    const double Breath=FMath::Sin(PhoneSway*PI*.5);
    const double Arc=FMath::Sin(Rise*PI);
    const double Beat=IslandPhone::Beat(Time);
    const int Press=FMath::Min(7,int(Beat));
    const double Fraction=Beat-Press;
    const double Tap=FMath::Square(FMath::Sin(PI*Fraction));
    const double Listen=FMath::SmoothStep(2.23,2.94,Time)*(1.-FMath::SmoothStep(3.55,4.27,Time));
    const double Swing=FMath::Sin(Listen*PI);
    const FVector Hold(32.5+.07*Tap,-8.0+.08*Breath,-3.25+.14*Breath-.044*Tap);
    const FVector Call=FMath::Lerp(Hold,FVector(-1,-13.7,-.8),Listen)+FVector(2.5,-7.2,1.7)*Swing;
    const FVector Body=FMath::Lerp(FVector(21,-15,-39),Call,Rise)+FVector(3.7,-1.6,2.5)*Arc;
    const FRotator Angle(-9.+.32*Breath-12.*Arc,-12.-75.*Listen-14.*Arc,-6.+14.*(1.-Rise)+9.*Swing);
    const FQuat Tilt=Angle.Quaternion();
    const FTransform Device(Tilt,Body);
    Handset->SetRelativeLocationAndRotation(FVector(Body.X,-Body.Y,Body.Z),FRotator(Angle.Pitch,-Angle.Yaw,-Angle.Roll));
    const int Number=Lan.Cards.IsValidIndex(Lan.CardIndex)?IslandPhone::NumberValue(Lan.Cards[Lan.CardIndex]):0;
    PhoneModel::Refresh(*Handset,DisplayState,Lan.World.Community.Minute%1440,Number,Time);

    TArray<FTransform,TInlineAllocator<40>> Bones;
    Bones.Append(DrivingPose);
    for(int I=21;I<39;++I)Bones[I]=PhoneGrip[I]*Device;
    // Slide between key centres only while lifted. Each reversal uses the
    // same source pose and stops for an instant, even on repeated zeroes.
    const int Prev=FMath::Clamp(int(Beat-.5),0,7);
    const FVector KeyPoint=FMath::Lerp(PhoneModel::TouchPoint(Number,Prev),PhoneModel::TouchPoint(Number,Prev+1),
        FMath::SmoothStep(.62,1.38,Beat-Prev));
    const double Reach=FMath::SmoothStep(.015,.39,Time)*(1.-FMath::SmoothStep(2.08,2.46,Time))*Rise;
    if(PhonePress.Num()==140)
    {
        const double Phase=6.*((Press&1)?1.-Fraction:Fraction);
        const int A=FMath::Min(5,int(Phase));
        for(int I=1;I<20;++I)
            Bones[I].Blend(PhonePress[A*20+I],PhonePress[(A+1)*20+I],float(Phase-A));
    }
    const FVector Pad=Bones[10].GetLocation()+(Bones[10].GetLocation()-Bones[9].GetLocation())*1.08;
    const FQuat Orient=Tilt*FRotator(21.425,9.11,-10.3).Quaternion()*FQuat(FVector::UpVector,PI);
    // Measured fingertip offsets, including the glove, relative to the glass.
    const FVector Surface=HandStyle==Male?FVector(-.83,-.105,.71):FVector(-.79,-.07,.775);
    const FVector Contact=Device.TransformPosition(KeyPoint+Surface-FVector(1.53*(1.-Tap),0,0));
    const FVector Touch=FMath::Lerp(FVector(25,19,-32),Contact,Reach)+FVector(-2.6,1.8,4.2)*FMath::Sin(PI*Reach);
    for(int I=1;I<20;++I)
    {
        Bones[I].SetLocation(Touch+Orient.RotateVector(Bones[I].GetLocation()-Pad));
        Bones[I].SetRotation(Orient*Bones[I].GetRotation());
    }
    // The bare knife skin also weights a wrist seam joint. The source clip
    // has no such joint. Keep its bind offset relative to the moving wrist.
    if(DrivingStyle!=int(Male))
        Bones[20]=DriverHands->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose()[DriveIndices[20]]*Bones[2];
    for(int I=1;I<39;++I)
    {
        if(HandStyle==Male&&I==20)continue;
        DriverHands->SetBoneTransformByName(DriverHands->GetBoneName(DriveIndices[I]),Bones[I],EBoneSpaces::ComponentSpace);
    }
    DriverHands->RefreshBoneTransforms();
}
