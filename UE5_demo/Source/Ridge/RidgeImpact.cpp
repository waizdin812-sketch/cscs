#include "RidgeImpact.h"
#include "Sentry.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SphereComponent.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
struct FSurface
{
    TArray<FVector> Vertices,Normals;
    TArray<FVector2D> UV;
    TArray<FLinearColor> Paint;
    TArray<int32> Triangles;
    void Vertex(FVector P,FVector N,FLinearColor C)
    {
        Vertices.Add(P); Normals.Add(N);
        Paint.Add(C); UV.Emplace((P.X+P.Z*.33)*.09,P.Y*.09);
    }
    void Join(int32 A,int32 B,int32 Count)
    {
        for(int32 i=0;i<Count;i++)
        {
            int32 j=(i+1)%Count;
            Triangles.Append({A+i,B+i,A+j,B+i,B+j,A+j});
        }
    }
    void Commit(UProceduralMeshComponent* Part)
    {
        Part->CreateMeshSection_LinearColor(0,Vertices,Triangles,Normals,UV,Paint,{},false,false);
    }
};
UProceduralMeshComponent* Surface(AActor* Owner,USceneComponent* Attach)
{
    auto* Mesh=NewObject<UProceduralMeshComponent>(Owner);
    Mesh->SetupAttachment(Attach);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/M_Wound.M_Wound")));
    Mesh->RegisterComponent();return Mesh;
}
void Rim(AActor* Owner,USceneComponent* Socket,FVector Center,FVector Axis,float Size)
{
    // Irregular concentric cross section with a recessed centre and folded textile lip.
    auto* Part=Surface(Owner,Socket);
    Part->SetWorldLocationAndRotation(Center,FRotationMatrix::MakeFromZ(Axis).Rotator());
    constexpr int Count=48;
    FSurface G;
    const float Width[]={.002f,.16f,.19f,.32f,.53f,.72f,.83f,.91f,.98f,1.04f,1.01f,.9f};
    const float Depth[]={.36f,.34f,.21f,.19f,.25f,.21f,.37f,.31f,.4f,.25f,.01f,-.4f};
    const FLinearColor Layers[]={{.22,.087,.048},{.56,.26,.11},{.18,.008,.007},{.07,.002,.003},
        {.3,.011,.012},{.17,.003,.008},{.34,.031,.024},{.085,.002,.005},{.082,.017,.018},
        {.035,.027,.032},{.017,.021,.032},{.012,.017,.026}};
    for(int k=0;k<12;++k)
    {
        for(int i=0;i<Count;i++)
        {
            double A=i*2.*PI/Count;
            FVector D(FMath::Cos(A),FMath::Sin(A),0);
            float Fold=FMath::Sin(7*A+.8)+.55*FMath::Cos(13*A)+.4*FMath::Sin(19*A+.6*k);
            float R=Size*Width[k]*(1+.049*Fold);
            float Z=Size*(Depth[k]+.065*Fold*Width[k]);
            FVector N=(D*(k>8?1.:.22)+FVector::UpVector*(k>8?.12:1.)).GetSafeNormal();
            G.Vertex(D*R+FVector(0,0,Z),N,Layers[k]*(1.22f+.24f*Fold));
        }
        if(k)G.Join((k-1)*Count,k*Count,Count);
    }
    G.Commit(Part);
}
}
ARidgeImpact::ARidgeImpact()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Origin")));
}
void ARidgeImpact::Start(UPoseableMeshComponent* Target,FName Joint,FVector Direction)
{
    Spray=Surface(this,RootComponent);
    Spray->SetCastShadow(false);
    const bool Separate=!Joint.IsNone();
    // Project the near spray away from the target, with smaller droplets following the shot.
    const FVector Back=-Direction.GetSafeNormal();
    for(int i=0;i<(Separate?66:32);i++)
    {
        const FVector D=FMath::VRand();
        const FVector Flight=(i%4?Back:-Back)*FMath::FRandRange(88.f,278.f)+D*FMath::FRandRange(79.f,224.f)+FVector(0,0,69);
        Drops.Add({D*3.+Back*2.,Flight,FMath::FRandRange(.43f,i%5?1.24f:2.31f)});
    }
    SetLifeSpan(Separate?32.f:8.f);
    if(!Separate)return;
    const FTransform Pose=Target->GetSocketTransform(Joint);
    const bool Head=Joint==TEXT("head");
    const bool Arm=Joint.ToString().StartsWith(TEXT("arm"));
    Radius=Head?10.f:Arm?8.f:11.f;
    const FVector Point=Pose.GetLocation();
    const FName Parent=Target->GetParentBone(Joint);
    FVector Out=Head?FVector::UpVector:(Point-Target->GetSocketLocation(Parent)).GetSafeNormal();
    if(Arm)Out=(Point-Target->GetSocketLocation(TEXT("spine"))*FVector(1,1,0)-FVector(0,0,Point.Z)).GetSafeNormal();
    if(!Head && !Arm)Out=-FVector::UpVector;
    auto* Anchor=NewObject<USceneComponent>(Target->GetOwner());
    Anchor->SetupAttachment(Target,Parent);Anchor->RegisterComponent();
    Anchor->SetWorldLocation(Point);
    Rim(Target->GetOwner(),Anchor,Point+Out*1.5,Out,Radius*.97);
    Loose=NewObject<UPoseableMeshComponent>(this);
    Loose->SetupAttachment(RootComponent);Loose->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Loose->SetSkinnedAssetAndUpdate(Target->GetSkinnedAsset());
    Loose->RegisterComponent();
    Loose->SetWorldLocation(Point);
    // Collapse all ancestors into the joint pivot and retain the actual animated subtree.
    auto& Bones=Loose->BoneSpaceTransforms;
    Bones=Target->GetBoneSpaceTransforms();
    for(int i=0;i<Bones.Num();i++)
    {
        FName Name=Target->GetBoneName(i);
        if(Name==Joint)Bones[i]=FTransform(Pose.GetRotation(),FVector::ZeroVector,FVector(100000.));
        else if(!Target->BoneIsChildOf(Name,Joint))
            Bones[i]=FTransform(FQuat::Identity,FVector::ZeroVector,FVector(i==0?.00001:1.));
    }
    Loose->MarkRefreshTransformDirty();
    Rim(this,Loose,Point-Out*(Head?5.:Arm?8.:3.),-Out,Radius*.95);
    Velocity=Direction*175+Out*92+FVector(0,0,126);
    Spin=FMath::VRand()*6.5;
}
void ARidgeImpact::Casing(FVector Launch,bool Shell)
{
    Spray=Surface(this,RootComponent);
    Spray->SetCastShadow(false);
    FSurface Mesh;
    const FLinearColor Brass(.78,.43,.085);
    for(int Ring=0;Ring<6;++Ring)
    {
        const double R=Ring==0?.01:Ring==1?.65:Ring==5?.39:.52;
        const double Z=Ring<2?-1.6:Ring==2?-1.25:Ring==3?1.5:Ring==4?1.62:1.2;
        for(int I=0;I<10;++I)
        {
            const double T=2*PI*I/10.;
            const FVector N(FMath::Cos(T),FMath::Sin(T),0);
            Mesh.Vertex(N*R+FVector(0,0,Z),N,Ring==5?FLinearColor::Black:Shell&&Ring>=2?FLinearColor(.48,.015,.008):Brass);
        }
        if(Ring)Mesh.Join((Ring-1)*10,Ring*10,10);
    }
    Mesh.Commit(Spray);
    Velocity=Launch;
    Spin=FMath::VRand()*12;
    SetLifeSpan(2.4f);
}
void ARidgeImpact::Tick(float Delta)
{
    Super::Tick(Delta);
    Age+=Delta;
    const FVector O=GetActorLocation();
    FCollisionQueryParams Query(NAME_None,true,GetOwner());
    FHitResult Hit;
    if(Drops.IsEmpty())
    {
        Velocity.Z-=980*Delta;
        const FVector End=O+Velocity*Delta;
        if(GetWorld()->LineTraceSingleByChannel(Hit,O,End,ECC_WorldStatic,Query))
        {
            SetActorLocation(Hit.ImpactPoint+Hit.Normal);
            Velocity=Velocity.MirrorByVector(Hit.Normal)*.31;
            if(Velocity.Size()<55)SetActorTickEnabled(false);
        }
        else SetActorLocation(End);
        AddActorLocalRotation(FQuat(Spin.GetSafeNormal(),Spin.Size()*Delta));
        return;
    }
    if(Loose && Age<4 && !Velocity.IsNearlyZero())
    {
        auto P=Loose->GetComponentLocation();
        Velocity.Z-=980*Delta;
        auto End=P+Velocity*Delta;
        if(GetWorld()->SweepSingleByChannel(Hit,P,End,FQuat::Identity,ECC_WorldStatic,FCollisionShape::MakeSphere(Radius),Query))
        {
            End=Hit.Location+Hit.Normal*.7;
            Velocity=Velocity.MirrorByVector(Hit.Normal)*.34;Spin*=.55;
            if(Velocity.Size()<48){Velocity=Spin=FVector::ZeroVector;}
        }
        Loose->SetWorldLocation(End);
        Loose->AddWorldRotation(FQuat(Spin.GetSafeNormal(UE_SMALL_NUMBER,FVector::UpVector),Spin.Size()*Delta));
    }
    if(Age<1.7f)
    {
        FSurface G;
        for(auto& D:Drops)
        {
            if(!D.Stuck)
            {
                auto Next=D.P+D.V*Delta;
                D.V.Z-=980*Delta;
                if(GetWorld()->LineTraceSingleByChannel(Hit,O+D.P,O+Next,ECC_Visibility,Query))
                {
                    D.P=Hit.ImpactPoint-O+.12*Hit.ImpactNormal;D.V=Hit.ImpactNormal;
                    D.Stuck=true;D.Radius*=1.7;
                }
                else D.P=Next;
            }
            if(!D.Stuck && Age>1.5f)continue;
            auto A=D.V.GetSafeNormal();
            FVector U,V;A.FindBestAxisVectors(U,V);
            double Length=D.Stuck?.08:FMath::Clamp(D.V.Size()*.017,.32,6.6);
            int Base=G.Vertices.Num();
            for(int j=-2;j<=2;j++)
            {
                for(int h=0;h<7;h++)
                {
                    double Q=h*2.*PI/7;
                    auto F=U*FMath::Cos(Q)+V*FMath::Sin(Q);
                    G.Vertex(D.P+F*D.Radius*(FMath::Abs(j)==2?.04:j==0?1.:.83)+A*(j*Length*.5),(F+A*j).GetSafeNormal(),
                        D.Stuck?FLinearColor(.105,.001,.003):FLinearColor(.65,.004,.006));
                }
            }
            for(int k=0;k<4;k++)G.Join(Base+k*7,Base+k*7+7,7);
        }
        if(G.Vertices.Num())G.Commit(Spray);else Spray->ClearAllMeshSections();
    }
    if(Age>4 || (!Loose && Age>=1.7f))SetActorTickEnabled(false);
}
void ARidgeSentry::MakeTargets()
{
    auto Add=[&](FName Bone,FName Region,float Radius,float Height)
    {
        auto* S=NewObject<USphereComponent>(this);
        S->SetupAttachment(Silhouette,Bone);
        S->InitSphereRadius(Radius);
        S->SetRelativeLocation(FVector(0,0,Height));
        S->ComponentTags.Add(Region);
        S->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        S->SetCollisionResponseToAllChannels(ECR_Ignore);
        S->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
        S->SetGenerateOverlapEvents(false);S->RegisterComponent();
        Regions.Add(S);
    };
    Add(TEXT("head"),TEXT("head"),13,13);
    Add(TEXT("hips"),NAME_None,18,0);
    for(int H:{10,27,38})Add(TEXT("spine"),NAME_None,18,H);
    for(FString Side:{FString(TEXT("L")),FString(TEXT("R"))})
    {
        FName Arm(*(TEXT("arm")+Side)),Leg(*(TEXT("thigh")+Side));
        for(int H:{-5,-18,-30})
        {
            Add(Arm,Arm,9,H);Add(Leg,Leg,10,H);
            Add(FName(*(TEXT("shin")+Side)),Leg,8,H);
        }
        Add(FName(*(TEXT("elbow")+Side)),Arm,8,0);
        Add(FName(*(TEXT("palm")+Side)),Arm,7,0);
    }
}
void ARidgeSentry::HitEffect(const FDamageEvent& Event,bool Fatal)
{
    FHitResult Hit;FVector Direction;

    if(Event.IsOfType(FPointDamageEvent::ClassID))
    {
        const auto& E=static_cast<const FPointDamageEvent&>(Event);
        Hit=E.HitInfo;Direction=E.ShotDirection;
    }
    else {Hit.ImpactPoint=GetActorLocation();Direction=FVector::UpVector;}
    auto* Part=Hit.GetComponent();
    if(Fatal && Part && Part->ComponentTags.Num())Detached=Part->ComponentTags[0];
    auto* FX=GetWorld()->SpawnActor<ARidgeImpact>(Hit.ImpactPoint,FRotator::ZeroRotator);
    if(FX){FX->SetOwner(this);FX->Start(Silhouette,Detached,Direction.GetSafeNormal());}
    UE_LOG(LogTemp,Display,TEXT("IMPACT hp=%d sever=%s point=%s"),Health,*Detached.ToString(),*Hit.ImpactPoint.ToString());
}
