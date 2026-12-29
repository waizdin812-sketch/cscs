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

// Sample only the right arm of the existing first-person pressbutton clip.
// Its prop, left hand, animation events and placement motion stay off screen.
void ARidgePawn::CachePhonePress()
{
    PhonePressStyle=DrivingStyle;
    PhonePress.Reset();
    const bool Female=DrivingStyle!=int(Male);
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

// The two hand skeletons share the canonical wrist and finger order used
// for driving. Retarget in eye space and articulate the index to each key.
void ARidgePawn::PhoneView(float Dt)
{
    const bool Show=Health>0&&Lan.Panel==8&&Lan.PublicPhone<0&&Lan.HasPhone();
    PhoneLift=FMath::Clamp(PhoneLift+Dt*(Show?2.9f:-4.f),0.f,1.f);
    if(!Health||Lan.World.Driver==Lan.Id)PhoneLift=0;
    if(PhoneLift<=0)
    {
        if(Handset)Handset->SetVisibility(false);
        if(DriverHands)DriverHands->SetVisibility(false);
        return;
    }
    // Match the unarmed view, including its bare female hand mesh.
    {
        TGuardValue<EHandStyle> StyleGuard(HandStyle,HandStyle==Male?Male:Bare);
        DriveView();
    }
    if(!DriverHands||DrivingPose.Num()!=39)return;
    if(PhonePressStyle!=DrivingStyle)CachePhonePress();
    if(!Handset)
    {
        Handset=NewObject<UProceduralMeshComponent>(this);
        Handset->SetupAttachment(Eye);Handset->SetOnlyOwnerSee(true);
        Handset->SetCastShadow(false);Handset->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        RidgeDrive::FShape Model;
        Model.Block({0,0,0},{.55,3.95,8.1},FColor(84,99,121));
        Model.Block({-.5,0,0},{.21,3.79,7.97},FColor(9,17,26));
        Model.Block({-.73,0,.15},{.05,3.52,6.8},FColor(12,82,103));
        Model.Block({-.78,0,7.38},{.06,1.17,.13},FColor(80,91,99));
        Model.Block({-.82,0,4.7},{.05,2.85,.14},FColor(105,223,229));
        Model.Block({-.82,-1,4.},{.05,1.85,.08},FColor(71,171,191));
        // Seven-segment numerals sit on the keys in the same space as the fingertip.
        constexpr int Segments[]={63,6,91,79,102,109,125,7,127,111};
        const FColor Ink(216,247,249);
        for(int Row=0;Row<4;++Row)for(int Col=0;Col<3;++Col)
        {
            const FVector Pad(-.83,2.*(Col-1),1.9-Row*1.77);
            Model.Block(Pad,{.06,.75,.68},FColor(22,49,69));
            if(Row==3&&Col!=1)
            {
                for(int Bar=0;Bar<2;++Bar)
                {
                    const double D=Col==0?0.:.14;
                    Model.Block(Pad+FVector(-.09,0,Bar?D:-D),{.02,.34,.052},Ink);
                    Model.Block(Pad+FVector(-.09,Bar?D:-D,0),{.02,.052,.34},Ink);
                }
                continue;
            }
            const int Mask=Segments[Row==3?0:Row*3+Col+1];
            for(int Bar=0;Bar<7;++Bar)if(Mask&(1<<Bar))
            {
                const bool Across=Bar%3==0;
                const double Y=Across?0.:(Bar<3?.23:-.23);
                const double Z=Across?(Bar==0?.4:Bar==3?-.4:0.):(Bar==1||Bar==5?.2:-.2);
                Model.Block(Pad+FVector(-.09,Y,Z),Across?FVector(.02,.25,.05):FVector(.02,.05,.2),Ink);
            }
        }
        Model.Block({-.83,0,-5.38},{.06,1.44,.55},FColor(61,238,142));
        Model.Block({-.93,0,-5.25},{.03,.6,.08},Ink);
        for(int Side:{-1,1})Model.Block({-.93,Side*.58,-5.39},{.03,.14,.18},Ink);
        Model.Block({0,3.98,2.6},{.23,.075,.9},FColor(101,116,133));
        Model.Finish(*Handset,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite")));
        Handset->RegisterComponent();
    }
    if(DriverHands->GetAttachParent()!=Eye.Get())
        DriverHands->AttachToComponent(Eye,FAttachmentTransformRules::SnapToTargetIncludingScale);
    // CSCS presents the source viewmodel mirrored. Mirror the hand rig only.
    DriverHands->SetRelativeScale3D(FVector(1,-1,1));
    DriverHands->SetVisibility(true);Handset->SetVisibility(true);
    const double Rise=FMath::SmoothStep(0.,1.,double(PhoneLift));
    const double Time=Lan.DialTime;
    const double Listen=FMath::SmoothStep(1.64,2.31,Time)*(1.-FMath::SmoothStep(3.18,3.78,Time));
    const FVector Body=FMath::Lerp(FVector(24,-15,-37),FVector(34,-8,-4),Rise)+FVector(-32,-10,4)*Listen;
    const FRotator Angle(-9.,-11.+77.*Listen,-7.+18.*(1.-Rise));
    const FQuat Tilt=Angle.Quaternion();
    const FTransform Device(Tilt,Body);
    Handset->SetRelativeLocationAndRotation(FVector(Body.X,-Body.Y,Body.Z),FRotator(Angle.Pitch,-Angle.Yaw,-Angle.Roll));
    const double Beat=FMath::Clamp((Time-.26)*6.,0.,7.999);
    const int Press=int(Beat);
    const int Number=Lan.Cards.IsValidIndex(Lan.CardIndex)?7000001+Lan.Cards[Lan.CardIndex]:7000000;
    auto KeyPosition=[Number](int Index)
    {
        if(Index>=7)return FVector(0,0,-5.38);
        int Digit=Number;
        for(int K=Index;K<6;++K)Digit/=10;
        const int Cell=Digit%10?Digit%10-1:10;
        return FVector(0,2.*(1-Cell%3),1.9-Cell/3*1.77);
    };
    const double Tap=Time>.26&&Time<1.6?FMath::Sin(PI*(Beat-Press)):0.;
    const int Prev=FMath::Max(0,int(Beat-.5));
    const FVector KeyPoint=FMath::Lerp(KeyPosition(Prev),KeyPosition(Prev+1),FMath::SmoothStep(.61,1.39,Beat-Prev));
    // The end of the skinned fingertip extends past the terminal joint.
    const FVector Target=Device.TransformPosition(KeyPoint+FVector(-3.55+1.86*Tap,1.28,-.35));
    const double Reach=FMath::SmoothStep(.02,.29,Time)*(1.-FMath::SmoothStep(1.54,1.88,Time));
    const FQuat LeftTurn=Tilt*FQuat(FVector::ForwardVector,.204);
    const FQuat RightTurn=FRotator(-28,-24,-8).Quaternion();
    const FVector Tip=FMath::Lerp(FVector(29,13,-27),Target,Reach);
    TArray<FTransform,TInlineAllocator<40>> Bones;
    Bones.Append(DrivingPose);
    for(int J=1;J<39;++J)
    {
        const bool Right=J<21;
        const FQuat Rot=Right?RightTurn:LeftTurn;
        const FVector Grip=Right?DrivingPose[8].GetLocation():FQuat(FVector::ForwardVector,-.204).RotateVector(FVector(0,-17,0));
        const FVector Base=Right?Tip+FVector(-4.7,5,-3):Device.TransformPosition(FVector(1.9,-4.1,-2.6));
        Bones[J].SetLocation(Base+Rot.RotateVector(DrivingPose[J].GetLocation()-Grip));
        Bones[J].SetRotation(Rot*DrivingPose[J].GetRotation());
    }
    // Uncurl the wheel grip. The back of the handset is at local X = 0.55 cm.
    for(int Finger=0;Finger<4;++Finger)
    {
        const int Root=26+3*Finger;
        FVector Knuckle=Device.InverseTransformPosition(Bones[Root].GetLocation());
        Knuckle.X=FMath::Max(2.1,Knuckle.X);
        for(int Part=0;Part<3;++Part)
        {
            const int J=Root+Part;
            const int Start=Part==2?J-1:J;
            const FVector Original=DrivingPose[Start+1].GetLocation()-DrivingPose[Start].GetLocation();
            const double Length=FMath::Max(.1,Original.Size());
            const FVector Along=FVector(FMath::Clamp((1.62-Knuckle.X)/Length,-.52,.0),1.,.09-Finger*.06).GetSafeNormal();
            Bones[J].SetLocation(Device.TransformPosition(Knuckle));
            Bones[J].SetRotation(FQuat::FindBetweenNormals(Original.GetSafeNormal(),Tilt.RotateVector(Along))*DrivingPose[J].GetRotation());
            Knuckle+=Along*Length;
        }
    }
    if(PhonePress.Num()==140)
    {
        // Alternate the two raised poses so repeated digits have no seam.
        const double Phase=6.*((Press&1)?1.-(Beat-Press):Beat-Press);
        const int A=FMath::Min(5,int(Phase));
        for(int J=1;J<20;++J)
            Bones[J].Blend(PhonePress[A*20+J],PhonePress[(A+1)*20+J],float(Phase-A));
        const FVector Pad=Bones[10].GetLocation()+(Bones[10].GetLocation()-Bones[9].GetLocation())*1.08;
        const FQuat Orient=Tilt*FRotator(28,-17,0).Quaternion()*FQuat(FVector::UpVector,PI);
        const FVector Touch=FMath::Lerp(FVector(29,13,-27),Device.TransformPosition(KeyPoint+FVector(-3.55+1.88*Tap,0,1.05)),Reach);
        for(int J=1;J<20;++J)
        {
            Bones[J].SetLocation(Touch+Orient.RotateVector(Bones[J].GetLocation()-Pad));
            Bones[J].SetRotation(Orient*Bones[J].GetRotation());
        }
    }
    else
    {
        FVector Joint=Bones[8].GetLocation();
        for(int J=8;J<=10;++J)
        {
            const FVector Link=J==10?DrivingPose[10].GetLocation()-DrivingPose[9].GetLocation():
                DrivingPose[J+1].GetLocation()-DrivingPose[J].GetLocation();
            const FVector Direction=(Tip-Joint).GetSafeNormal();
            Bones[J].SetLocation(Joint);
            Bones[J].SetRotation(FQuat::FindBetweenNormals(Link.GetSafeNormal(),Direction)*DrivingPose[J].GetRotation());
            Joint+=Direction*Link.Size();
        }
    }
    for(int J=1;J<39;++J)
    {
        if(HandStyle==Male&&J==20)continue;
        auto& Bone=Bones[J];
        if((J==1&&PhonePress.IsEmpty())||J==21)
        {
            const FVector Wrist=Bones[J+1].GetLocation();
            const FVector Arm=Bone.GetLocation()-Wrist;
            const FVector AimDir=(FVector(10,J==1?29:-29,-42)-Wrist).GetSafeNormal();
            Bone.SetRotation(FQuat::FindBetweenNormals(Arm.GetSafeNormal(),AimDir)*Bone.GetRotation());
            Bone.SetLocation(Wrist+AimDir*Arm.Size());
        }
        DriverHands->SetBoneTransformByName(DriverHands->GetBoneName(DriveIndices[J]),Bone,EBoneSpaces::ComponentSpace);
    }
    DriverHands->RefreshBoneTransforms();
}
