// Local space is centred at the driver's eyes, X forward. The rim turns about X.
namespace RidgeDrive
{
constexpr double Radius=17.;
struct FShape
{
    TArray<FVector> Points,Normals;
    TArray<FVector2D> UV;
    TArray<int32> Indices;
    TArray<FColor> Colors;
    void Quad(FVector A,FVector B,FVector C,FVector D,FColor Shade)
    {
        const int I=Points.Num();
        const FVector N=((B-A)^(D-A)).GetSafeNormal();
        Points.Append({A,B,C,D});
        Normals.Append({N,N,N,N});Colors.Append({Shade,Shade,Shade,Shade});
        UV.Append({FVector2D(0,0),FVector2D(1,0),FVector2D(1,1),FVector2D(0,1)});
        Indices.Append({I,I+2,I+1,I,I+3,I+2});
    }
    void Block(FVector Center,FVector Extent,FColor Shade,FQuat Orientation=FQuat::Identity)
    {
        FVector Axes[]={Orientation.RotateVector(FVector(Extent.X,0,0)),
            Orientation.RotateVector(FVector(0,Extent.Y,0)),Orientation.RotateVector(FVector(0,0,Extent.Z))};
        for(int J=0;J<3;++J)for(int Sign:{-1,1})
        {
            const FVector O=Center+Axes[J]*Sign,A=Axes[(J+1)%3]*Sign,B=Axes[(J+2)%3];
            Quad(O-A-B,O+A-B,O+A+B,O-A+B,Shade);
        }
    }
    static FVector Radial(double A){return FVector(0,FMath::Sin(A),FMath::Cos(A));}
    void Lathe(double X,double R,double NextX,double NextR,FColor Shade)
    {
        for(int I=0;I<96;++I)
        {
            const FVector A=Radial(I*PI/48.),B=Radial((I+1)*PI/48.);
            Quad(FVector(X,0,0)+A*R,FVector(X,0,0)+B*R,
                FVector(NextX,0,0)+B*NextR,FVector(NextX,0,0)+A*NextR,
                (I==0||I==95)&&R>15?FColor(180,52,9):Shade);
        }
    }
    void Finish(UProceduralMeshComponent& Mesh,UMaterialInterface* Surface,int Section=0)
    {
        Mesh.CreateMeshSection(Section,Points,Indices,Normals,UV,Colors,{},false);
        Mesh.SetMaterial(Section,Surface);
    }
};

void BuildInnerDoor(UProceduralMeshComponent& Leaf,UMaterialInterface* Surface)
{
    const FColor Leather(13,17,21),Rubber(5,7,9),Trim(44,53,59),Alloy(123,139,148);
    FShape Lining;
    Lining.Block({-47,1,65},{47,3,39},Leather);
    Lining.Block({-47,4,102},{47,1.3,2},Rubber);
    Lining.Block({-46,4,96},{40,.7,.45},Alloy);
    Lining.Block({-48,7,71},{29,3,4},Trim);
    Lining.Block({-48,8,75},{29,3,1.2},Leather);
    Lining.Block({-31,4.4,88},{12,.7,10},Rubber);
    Lining.Block({-49,5,89},{5,1,1.7},Alloy);
    Lining.Block({-48,6.1,88.6},{4.5,.5,.52},Trim);
    const FVector Axis=IslandActions::FTransfer::Rail();
    for(double Z:{-9.,9.})
    {
        Lining.Block(Axis+FVector(0,-5,Z),{2.3,6.6,1.9},Trim);
        Lining.Block(Axis+FVector(0,.7,Z),{2.1,1.1,1.7},Alloy);
    }
    for(int I=0;I<24;++I)
    {
        const double A=I*PI/12.,B=(I+1)*PI/12.;
        const FVector P=Axis+FVector(1.58*FMath::Cos(A),1.58*FMath::Sin(A),0);
        const FVector Q=Axis+FVector(1.58*FMath::Cos(B),1.58*FMath::Sin(B),0);
        const FVector Up(0,0,8.2);
        Lining.Quad(P-Up,Q-Up,Q+Up,P+Up,Trim);
    }
    Lining.Finish(Leaf,Surface);
}

void Build(UProceduralMeshComponent& Cockpit,UProceduralMeshComponent& Wheel,UMaterialInterface* Surface)
{
    const FColor Leather(12,15,18),Dark(4,6,8),Silver(103,121,130),Trim(33,41,46);
    FShape Dash,Rim;
    Dash.Block({85,0,-36},{20,112,13},Leather);
    Dash.Block({84,0,-23},{19,112,.55},Trim);
    Dash.Block({64,0,-26},{1,112,.27},Silver);
    Dash.Block({65,0,-33},{1,112,6},Dark);
    Dash.Block({63,0,-21},{5,15,4},Dark);
    for(int Side:{-1,1})
    {
        Dash.Block({63,Side*31.,-31},{2,8,3.8},Trim);
        for(int J=-3;J<=3;++J)Dash.Block({60.8,Side*31.,-31+J*.94},{.5,7.5,.32},Dark);
        // Pillars taper into the roof, leaving the quarter lights open.
        Dash.Block({79,Side*68.,10},{4,4.4,44},Leather,FRotator(0,0,-Side*17.).Quaternion());
        Dash.Block({78,Side*63.,10},{2,.45,44},Trim,FRotator(0,0,-Side*17.).Quaternion());
        Rim.Block({.25,Side*11.,-1.6},{1.2,6,2.1},Leather);
        Rim.Block({-1,Side*10.7,-3.3},{.19,4.7,.22},Silver);
        Rim.Block({-1.2,Side*10.,-1.2},{.25,2.8,1.28},Trim);
        for(int J=-1;J<=1;++J)Rim.Block({-1.5,Side*10.+J*1.7,-1.2},{.1,.68,.83},Dark);
    }
    Dash.Block({75,0,47},{14,110,8},Dark);
    Dash.Finish(Cockpit,Surface);
    Rim.Block({0,0,-11},{1,2,6},Leather);
    Rim.Block({-1,0,-11},{.2,1.2,5},Trim);
    for(int I=0;I<48;++I)
    {
        double A=I*PI/24.,B=(I+1)*PI/24.;
        Rim.Lathe(-1.65*FMath::Sin(A),Radius+1.65*FMath::Cos(A),
            -1.65*FMath::Sin(B),Radius+1.65*FMath::Cos(B),I==22?FColor(72,37,18):Leather);
    }
    Rim.Lathe(4,7,-1,7,Dark);Rim.Lathe(-1,7,-1.4,6.6,Silver);
    Rim.Lathe(-1.4,6.6,-2,6,Trim);Rim.Lathe(-2,6,-2.3,2.5,Leather);
    Rim.Lathe(-2.3,2.5,-2.5,2.25,Silver);Rim.Lathe(-2.5,2.25,-2.5,0,Dark);
    for(int S:{-1,1})Rim.Block({-2.6,S*.72,0},{.1,.23,1.24},Silver,FRotator(0,0,-S*35.).Quaternion());
    Rim.Finish(Wheel,Surface);
}

// The idle clip supplies the neutral wrist twist and skinning axes. Bind the
// fingertips in rim space once, then solve the elbows independently of steering.
void Grip(TArray<FTransform>& Pose,bool MaleRig)
{
    const TArray<FTransform> Src=Pose;
    auto P=[&](int I){return Src[I].GetLocation();};
    for(int Side:{-1,1})
    {
        const bool Right=Side>0;
        const int Wrist=Right?2:22,First=Right?8:26;
        const FVector Axis=P(First)-P(First+9);
        const FVector Knuckles=(P(First+3)+P(First+6))*.5;
        const FVector Forward=Right?Knuckles-(P(13)+P(16))*.5:Knuckles-P(Wrist);
        const FQuat Roll(FVector::UpVector,Right?(MaleRig?1.33:1.39):.34);
        const FQuat Align=FRotationMatrix::MakeFromZX(Axis,Forward).ToQuat().Inverse();
        const FVector Center=Right?(Knuckles+(P(13)+P(16))*.5)*.5:Knuckles-Align.UnrotateVector(FVector(1.3,MaleRig?-2.6:-2.4,0));
        const FQuat Mount(FVector::ForwardVector,Side*.204);
        const FQuat Lock=Mount*Roll;
        const FVector GripPoint(0,Side*Radius,0);
        for(int I=Wrist-1;I<(Right?21:39);++I)
        {
            Pose[I].SetRotation(Lock*Align*Src[I].GetRotation());
            Pose[I].SetLocation(Mount.RotateVector(GripPoint+Roll.RotateVector(Align.RotateVector(P(I)-Center))*1.1));
            Pose[I].SetScale3D(Src[I].GetScale3D()*1.1);
        }
        if(Right)continue;
        // Oppose the curled fingers with the thumb on the driver-facing side.
        FVector Thumb=Pose[23].GetLocation();
        for(int I=23;I<=25;++I)
        {
            const FVector Original=Lock.RotateVector(Align.RotateVector(I==25?P(25)-P(24):P(I+1)-P(I)));
            const FVector Aim=Mount.RotateVector(I==23?FVector(.65,.86,.61):
                I==24?FVector(.58,.82,.7):FVector(.39,.34,1.)).GetSafeNormal();
            Pose[I].SetLocation(Thumb);
            Pose[I].SetRotation(FQuat::FindBetweenNormals(Original.GetSafeNormal(),Aim)*Pose[I].GetRotation());
            Thumb+=Aim*Original.Size()*1.1;
        }
        // The unarmed left hand starts open. Curl each phalanx around the tube.
        for(int Digit=0;Digit<4;++Digit)
        {
            int Base=26+3*Digit;
            FVector Joint=Pose[Base].GetLocation();
            for(int J=0;J<3;++J)
            {
                const int I=Base+J;
                const FVector Aim=Lock.RotateVector(J==0?FVector(.35,1,0):J==1?FVector(-1,.48,0):FVector(-1,-.24,0)).GetSafeNormal();
                const FVector Original=Lock.RotateVector(Align.RotateVector(P(J==2?I:I+1)-P(J==2?I-1:I)));
                Pose[I].SetLocation(Joint);
                Pose[I].SetRotation(FQuat::FindBetweenNormals(Original.GetSafeNormal(),Aim)*Pose[I].GetRotation());
                Joint+=Aim*Original.Size()*(MaleRig?1.24:1.05);
            }
        }
    }
}
}

namespace RidgeHands
{
// Canonical wrist, thumb and finger chains in the bare rig's order.
inline int ArmBone(bool MaleRig,int Canonical)
{
    constexpr int MaleOrder[]={0,3,4,5,6,19,20,21,10,11,12,7,8,9,13,14,15,16,17,18,1,22,23,34,35,36,31,32,33,28,29,30,25,26,27,37,38,39,24};
    return MaleRig?MaleOrder[Canonical]:Canonical;
}
}

bool ARidgePawn::PrepareHands(EHandStyle Style)
{
    if(!DriverHands)
    {
        DriverHands=NewObject<UPoseableMeshComponent>(this);
        DriverHands->SetupAttachment(Eye);
        DriverHands->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        DriverHands->SetOnlyOwnerSee(true);
        DriverHands->SetCastShadow(false);
        DriverHands->SetBoundsScale(6);
        DriverHands->RegisterComponent();
    }
    if(DrivingStyle!=int(Style))
    {
        // Both CSCS rigs use the original hand material in slot 1. Slot 0 is the knife.
        const bool MaleRig=Style==Male;
        const RidgeGloves::FSource Hands(Style);
        auto* Clip=URidgeActions::WeaponAction(TEXT("knife"),!MaleRig,false,TEXT("idle"));
        if(!Clip||!Hands.Valid())return false;
        auto* Sample=NewObject<USkeletalMeshComponent>(this);
        Sample->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Sample->SetVisibility(false);
        Sample->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        Sample->SetSkeletalMesh(Hands.Original);
        Sample->RegisterComponent();
        Sample->PlayAnimation(Clip,false);
        Sample->SetPosition(0,false);
        Sample->TickAnimation(0,false);
        Sample->RefreshBoneTransforms();
        const auto Snapshot=Sample->GetComponentSpaceTransforms();
        Sample->DestroyComponent();
        if(Snapshot.Num()!=(MaleRig?40:39))return false;
        DrivingPose.SetNum(39);
        HandBind.SetNum(39);
        const FReferenceSkeleton& Rig=Hands.Skin->GetRefSkeleton();
        for(int I=0;I<39;++I)
        {
            DriveIndices[I]=RidgeHands::ArmBone(MaleRig,I);
            DrivingPose[I]=Snapshot[DriveIndices[I]];
            HandBind[I]=Rig.GetRefBonePose()[DriveIndices[I]];
            for(int Parent=Rig.GetParentIndex(DriveIndices[I]);Parent>=0;Parent=Rig.GetParentIndex(Parent))
                HandBind[I]*=Rig.GetRefBonePose()[Parent];
        }
        RidgeDrive::Grip(DrivingPose,MaleRig);
        Hands.Apply(*DriverHands);
        DrivingStyle=int(Style);
        UE_LOG(LogTemp,Display,TEXT("Driving hands %s, %d bones"),*Hands.Skin->GetName(),Snapshot.Num());
    }
    return DrivingPose.Num()==39;
}

void ARidgePawn::DriveView()
{
    const auto& Transfer=Lan.Motion;
    const bool Outside=Transfer.Transfer&&(!Transfer.FirstPerson()||
        IslandActions::FTransfer(Transfer.DoorPhase,Transfer.Side).Slide<.40);
    if(!Lan.Playing||Lan.World.Driver!=Lan.Id||Outside||!Health||!Island.IsValid())
    {
        if(DashMesh&&DashMesh->IsVisible())DashMesh->SetVisibility(false,true);
        return;
    }
    if(!DashMesh)
    {

        auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Graphite.M_Graphite"));
        if(!Finish)return;
        DashMesh=NewObject<UProceduralMeshComponent>(this);
        RimMesh=NewObject<UProceduralMeshComponent>(this);
        DoorTrim=NewObject<UProceduralMeshComponent>(this);

        RimMesh->SetupAttachment(DashMesh);
        DoorTrim->SetupAttachment(DashMesh);
        for(UMeshComponent* Part:TArray<UMeshComponent*>{DashMesh.Get(),RimMesh.Get(),DoorTrim.Get()})
        {
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->SetOnlyOwnerSee(true);
            Part->SetCastShadow(false);
            Part->SetBoundsScale(6);
            Part->RegisterComponent();
        }
        RidgeDrive::Build(*DashMesh,*RimMesh,Finish);
        RidgeDrive::BuildInnerDoor(*DoorTrim,Finish);
        DashLight=NewObject<UPointLightComponent>(this);
        DashLight->SetupAttachment(DashMesh);
        DashLight->SetRelativeLocation(FVector(23,0,5));
        DashLight->SetCastShadows(false);
        DashLight->SetAttenuationRadius(88);
        DashLight->SetLightColor(FLinearColor(.86,.92,1));
        DashLight->SetIntensity(26);
        DashLight->RegisterComponent();
    }
    DashMesh->SetWorldLocationAndRotation(Lan.World.CarPos+FRotator(0,Lan.World.Yaw,0).RotateVector(FVector(12,-38,122)),FRotator(-6,Lan.World.Yaw,0));
    if(!DashMesh->IsVisible())DashMesh->SetVisibility(true,true);
    const bool Pulling=Transfer.Transfer&&Transfer.DoorPhase>.55;
    DoorTrim->SetVisibility(Pulling);
    if(Pulling)
    {
        const IslandActions::FTransfer TransferPose(Transfer.DoorPhase,Transfer.Side);
        DoorTrim->SetWorldTransform(TransferPose.Trim(Transfer.Side)*FTransform(FRotator(0,Lan.World.Yaw,0),Lan.World.CarPos));
    }
    if(Transfer.Transfer&&Transfer.DoorPhase<IslandActions::FTransfer::TakeWheel)
    {
        RimMesh->SetRelativeLocationAndRotation(FVector(54,0,-24),FRotator(-12,0,0));
        return;
    }
    if(!PrepareHands(HandStyle))return;
    if(DriverHands->GetAttachParent()!=DashMesh.Get())
        DriverHands->AttachToComponent(DashMesh,FAttachmentTransformRules::SnapToTargetIncludingScale);
    if(!DriverHands->IsVisible())DriverHands->SetVisibility(true);
    if(!Transfer.Transfer&&LastSteer==Lan.WheelAngle&&LastStyle==DrivingStyle)return;
    LastSteer=Lan.WheelAngle;LastStyle=Transfer.Transfer?INDEX_NONE:DrivingStyle;
    const FQuat Rotation=FRotator(-12,0,0).Quaternion()*FQuat(FVector::ForwardVector,-FMath::DegreesToRadians(Lan.WheelAngle));
    const FVector Center(54,0,-24);
    RimMesh->SetRelativeLocationAndRotation(Center,Rotation);
    const double SeatGrip=Transfer.Transfer?FMath::SmoothStep(IslandActions::FTransfer::TakeWheel,1.,Transfer.DoorPhase):1.;
    const FTransform WheelTransform(Rotation,Center+FVector(-14,0,-31)*(1.-SeatGrip));
    for(int I=1;I<DrivingPose.Num();++I)
    {
        if(HandStyle==Male&&I==20)continue; // auxiliary root, not a hand
        FTransform Bone=DrivingPose[I]*WheelTransform;
        if(I==1||I==21)
        {
            const FVector Wrist=WheelTransform.TransformPosition(DrivingPose[I+1].GetLocation());
            const FVector Direction=(FVector(15,I==1?30:-30,-42)-Wrist).GetSafeNormal();
            const FVector Arm=Bone.GetLocation()-Wrist;
            Bone.SetRotation(FQuat::FindBetweenNormals(Arm.GetSafeNormal(),Direction)*Bone.GetRotation());
            // Extend along the forearm's own longitudinal axis. Keep the wrist
            // pivot fixed so the cut end stays beyond the lower edge at full lock.
            const FVector Local=Bone.GetRotation().UnrotateVector(Direction);
            FVector Stretch(1.);
            const int Axis=FMath::Abs(Local.X)>FMath::Abs(Local.Y)?
                (FMath::Abs(Local.X)>FMath::Abs(Local.Z)?0:2):(FMath::Abs(Local.Y)>FMath::Abs(Local.Z)?1:2);
            Stretch[Axis]=HandStyle==Male?1.78:1.37;
            Bone.SetScale3D(Bone.GetScale3D()*Stretch);
            Bone.SetLocation(Wrist+Bone.GetRotation().RotateVector(Local*Stretch)*Arm.Size());
        }
        DriverHands->SetBoneTransformByName(DriverHands->GetBoneName(DriveIndices[I]),Bone,EBoneSpaces::ComponentSpace);
    }
    DriverHands->RefreshBoneTransforms();
}
