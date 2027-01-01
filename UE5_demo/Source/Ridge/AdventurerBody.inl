// The character comes from the lobby roster, the pose from the shared
// action library and the prop from the actual item in this run's bag.
#include "AdventurerGrip.inl"
static void OperatorEquipment(ARidgeIsland* Map,FPineClerk& Person,int32 Weapon)
{
    if(Person.HeldIndex!=Weapon)
    {
        Person.HeldProp.Reset();
        Person.HandWeights.Reset();Person.HandContact.Reset();
        if(Person.Sidearm.IsValid())Person.Sidearm->DestroyComponent();
        if(Person.PropMesh.IsValid())Person.PropMesh->DestroyComponent();
        Person.Sidearm.Reset();Person.PropMesh.Reset();Person.HeldIndex=INDEX_NONE;
        if(!RidgeArmory().IsValidIndex(Weapon))return;
        auto* Item=NewObject<USkeletalMeshComponent>(Map);
        auto* Prop=NewObject<UProceduralMeshComponent>(Map);
        for(UPrimitiveComponent* Part:{static_cast<UPrimitiveComponent*>(Item),static_cast<UPrimitiveComponent*>(Prop)})
        {
            Part->SetMobility(EComponentMobility::Movable);
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->SetGenerateOverlapEvents(false);
            Part->SetupAttachment(Person.Body.Get());
            Part->RegisterComponent();
        }
        if(!RidgeEquipModel(RidgeArmory()[Weapon],Item,Prop,Person.HeldProp,Person.GunBasis))
        {
            Item->DestroyComponent();Prop->DestroyComponent();
            return;
        }
        if(Item->GetSingleNodeInstance()){Item->Stop();Item->SetPosition(0.f,false);}
        if(RidgeArmory()[Weapon].Group<6&&
           !RidgeWeaponContact(Person.OperatorId,RidgeArmory()[Weapon],Person.Rig->Skin,Person.HandContact,Person.HandWeights))
            UE_LOG(LogTemp,Warning,TEXT("Operator grip unavailable %s %s"),*Person.OperatorId,*RidgeArmory()[Weapon].Key.ToString());
        Person.Sidearm=Item;Person.PropMesh=Prop;Person.HeldIndex=Weapon;
    }
}

static bool OperatorContact(FPineClerk& Person,const FAdventurerPose& Request,
                            const float* Matrices,float* Fitted)
{
    const int32 Weapon=Person.HeldIndex;
    if(Weapon==INDEX_NONE||!Person.Sidearm.IsValid()||!Person.PropMesh.IsValid())return false;
    const auto& Gun=RidgeArmory()[Weapon];
    if(!Person.HandContact.IsEmpty())
    {
        FQuat Aim;
        FVector Centre;
        AdventurerGrip::Attach(Fitted,Matrices,Person.HandContact.GetData(),Request,Gun,Aim,Centre);
        const FVector Place=Centre-Aim.RotateVector(Gun.Grip);
        if(Person.HeldProp)Person.PropMesh->SetRelativeLocationAndRotation(Place,Aim);
        else Person.Sidearm->SetRelativeLocationAndRotation(Place,Aim*Person.GunBasis);
        return true;
    }
    auto Point=[&](int32 Index,const FVector& Rest)
    {
        const float* M=Matrices+Index*12;
        auto Apply=[&](int32 Row){return M[Row]*Rest.X+M[Row+1]*Rest.Y+M[Row+2]*Rest.Z+M[Row+3];};
        return FVector(Apply(0),Apply(4),Apply(8));
    };
    const FVector Wrist=Point(16,FVector(-39.1,2.,100.));
    const FVector Hand=Point(16,FVector(-42.3,4.8,91.));
    const FVector Other=Point(8,FVector(42.3,4.8,91.));
    const bool Long=Gun.Group>0&&Gun.Group<6;
    FVector Direction=Long?Other-Hand:Wrist-Point(15,FVector(-28.2,-4.2,118.));
    Direction.Y=FMath::Max(Direction.Y,15.);
    Direction.X=FMath::Clamp(Direction.X,-5.,5.);
    Direction.Z=FMath::Clamp(Direction.Z,-12.,12.);
    const FQuat Aim=FRotationMatrix::MakeFromXZ(Direction,FVector::UpVector).ToQuat();
    const FVector Centre=FMath::Lerp(Wrist,Hand,.76)+FVector(0.,1.5,3.);
    FVector Pivot=Gun.Grip;
    if(Gun.Group>=6)
    {
        if(Person.HeldProp)Pivot=Person.PropMesh->CalcBounds(FTransform::Identity).Origin;
        else if(const auto* Mesh=Person.Sidearm->GetSkeletalMeshAsset())
        {
            Pivot=Mesh->GetBounds().Origin;
            if(Gun.Group==7)Pivot+=FVector(0.,11.,0.);
        }
    }
    const FVector Place=Centre-Aim.RotateVector(Pivot);
    if(Person.HeldProp)Person.PropMesh->SetRelativeLocationAndRotation(Place,Aim);
    else Person.Sidearm->SetRelativeLocationAndRotation(Place,Aim*Person.GunBasis);
    return false;
}

const float* ARidgeIsland::OperatorFrame(const FAdventurerPose& Pose,int32& Frame)
{
    if(!OperatorActions)OperatorActions=MakeShared<FAdventurerClips>();
    const auto* Clip=OperatorActions->Find(Pose.Action);
    if(!Clip)return nullptr;
    Frame=Clip->Index(Pose);
    return Clip->Values.GetData();
}

void ARidgeIsland::ShowOperator(TSharedPtr<FPineClerk>& Figure,const FString& Identity,
    const FVector& Feet,float Yaw,const FAdventurerPose& Pose,bool Refresh)
{
    if(Figure&&(Figure->OperatorId!=Identity||!Figure->Body.IsValid()))
    {
        Figure->Close();Figure.Reset();
    }
    if(Identity.IsEmpty())return;
    int32 Frame=0;
    const float* Clip=OperatorFrame(Pose,Frame);
    if(!Clip)
    {
        FAdventurerPose Rest;
        Rest.Action=TEXT("Unarmed.Idle");
        Clip=OperatorFrame(Rest,Frame);
        if(!Clip)return;
    }
    if(!Figure)
    {
        auto NewBody=MakeShared<FPineClerk>();
        NewBody->OperatorId=Identity;
        if(!NewBody->Open(this,Identity,Feet,Yaw))
        {
            UE_LOG(LogTemp,Warning,TEXT("ISLAND_OPERATOR missing rig %s"),*Identity);
            return;
        }
        Figure=MoveTemp(NewBody);
        Refresh=true;
    }
    if(Refresh||Figure->LastAction!=Pose.Action||Figure->HeldIndex!=Pose.Weapon)
    {
        Figure->LastAction=Pose.Action;
        OperatorEquipment(this,*Figure,Pose.Weapon);
        float Fitted[FAdventurerClips::Width];
        const bool Adjusted=OperatorContact(*Figure,Pose,Clip+Frame*FAdventurerClips::Width,Fitted);
        Figure->Animate(Clip,Frame,Adjusted?Fitted:nullptr);
    }
    Figure->Body->SetWorldLocationAndRotation(Feet-FVector(0,0,Figure->Grounding),FRotator(0,Yaw-90.f,0));
}
