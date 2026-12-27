#include "Sentry.h"
#include "Components/SphereComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Ridge.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Animation/AnimSequence.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

ARidgeSentry::ARidgeSentry()
{
    PrimaryActorTick.bCanEverTick=true;
    Capsule=CreateDefaultSubobject<UCapsuleComponent>(TEXT("Target"));
    SetRootComponent(Capsule);
    Capsule->InitCapsuleSize(30,90);
    Capsule->SetCollisionProfileName(TEXT("Pawn"));
    Capsule->SetCollisionResponseToChannel(ECC_Visibility,ECR_Ignore);
    Body=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Officer"));
    Body->SetupAttachment(Capsule);
    Body->SetRelativeLocation(FVector(0,0,-90));
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Body->SetVisibility(false);
    Body->SetCastShadow(false);
    Silhouette=CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("BlendedPose"));
    Silhouette->SetupAttachment(Capsule);
    Silhouette->SetRelativeLocation(FVector(0,0,-90));
    Silhouette->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Flash=CreateDefaultSubobject<UPointLightComponent>(TEXT("Flash"));
    Flash->SetupAttachment(Silhouette);
    Flash->SetCastShadows(false);
    Flash->SetLightColor(FLinearColor(1,.43,.13));
    Flash->SetAttenuationRadius(185);
    Flash->SetIntensity(0);
    Flame=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Flame"));
    Flame->SetupAttachment(Silhouette);
    Flame->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Flame->SetCastShadow(false);
    Flame->SetVisibility(false);
}

void ARidgeSentry::BeginPlay()
{
    Super::BeginPlay();
    PatrolAnchor=GetActorLocation();
    auto* Skin=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Sentry/SK_Sentry.SK_Sentry"));
    auto* Clip=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Sentry/SK_Sentry_Anim.SK_Sentry_Anim"));
    if(!Skin || !Clip || Clip->GetSkeleton()!=Skin->GetSkeleton())
    {
        UE_LOG(LogTemp,Error,TEXT("SENTRY missing rig"));
        Destroy();return;
    }
    Silhouette->SetSkinnedAssetAndUpdate(Skin);
    MakeTargets();
    Silhouette->AddTickPrerequisiteActor(this);
    for(USceneComponent* Part : {static_cast<USceneComponent*>(Flash.Get()),static_cast<USceneComponent*>(Flame.Get())})
        Part->AttachToComponent(Silhouette,FAttachmentTransformRules::SnapToTargetNotIncludingScale,TEXT("muzzle"));
    Body->SetSkeletalMesh(Skin);
    Body->SetAnimation(Clip);
    Body->Play(false);Body->SetPlayRate(0);
    Body->SetPosition(65.f/30,false);
    Body->AddTickPrerequisiteActor(this);
    Flame->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Field/FXBloomCore.FXBloomCore")));
    Flame->SetRelativeScale3D(FVector(.137));
    Report=LoadObject<USoundBase>(nullptr,TEXT("/Game/Field/Report.Report"));
    Enter(EAction::Patrol);
}

void ARidgeSentry::Enter(EAction Next)
{
    // Capture the displayed pose, including any interrupted blend.
    if(State!=Next || Next==EAction::Hurt)
    {
        StartPose=Silhouette->GetBoneSpaceTransforms();
        BlendAge=0;
        BlendLength=(Next==EAction::Hurt || Next==EAction::Fall)?.075f:
            (Next==EAction::Raise || Next==EAction::Chase || Next==EAction::Scan)?.19f:.10f;
    }
    State=Next;Age=0;
    static const TCHAR* Names[]={TEXT("patrol"),TEXT("scan"),TEXT("chase"),TEXT("raise"),TEXT("burst"),TEXT("kneel"),
        TEXT("low"),TEXT("stand"),TEXT("reload"),TEXT("hurt"),TEXT("fall")};
    UE_LOG(LogTemp,Display,TEXT("SENTRY %s hp=%d mag=%d at=%s"),Names[int(State)],Health,Rounds,*GetActorLocation().ToString());
}

float ARidgeSentry::TakeDamage(float Damage,const FDamageEvent& Event,AController* Source,AActor* Causer)
{
    if(Health<=0 || Damage<=0)return 0;
    const int Loss=FMath::Min(Health,FMath::RoundToInt(Damage));
    Health-=Loss;
    if(Causer){LastSeen=Causer->GetActorLocation();Lost=0;}
    Notice=2;
    HitEffect(Event,Health==0);
    if(!Health)
    {
        Capsule->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        for(auto Region:Regions)Region->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }
    Enter(Health?EAction::Hurt:EAction::Fall);
    return Loss;
}

bool ARidgeSentry::StepTo(FVector Goal,float Speed,float Dt)
{
    FVector Dir=(Goal-GetActorLocation()).GetSafeNormal2D();
    SetActorRotation(FMath::RInterpConstantTo(GetActorRotation(),Dir.Rotation(),Dt,320));
    FVector Next=GetActorLocation()+Dir*Speed*Dt;
    FHitResult Floor;
    if(!GetWorld()->LineTraceSingleByChannel(Floor,Next,Next-FVector(0,0,162),ECC_Visibility,
        FCollisionQueryParams(NAME_None,true,this)) || FMath::Abs(Floor.ImpactPoint.Z+90-Next.Z)>26)return false;
    Next.Z=Floor.ImpactPoint.Z+91;
    // Sweep the torso above the sloped road. The separate foot probe sets height.
    FHitResult Block;
    if(GetWorld()->SweepSingleByChannel(Block,GetActorLocation(),Next,FQuat::Identity,ECC_Pawn,
        FCollisionShape::MakeCapsule(30,78),FCollisionQueryParams(NAME_None,true,this)))return false;
    SetActorLocation(Next);
    return true;
}

void ARidgeSentry::Fire(ARidgePawn* Target)
{
    UE_LOG(LogTemp,Display,TEXT("CUE %d Enemy"),Target->RecordingFrame());
    --Rounds;LastShot=0;LightTime=.07f;
    if(Report)UGameplayStatics::PlaySoundAtLocation(this,Report,GetActorLocation(),.48f);
    const FVector Start=Body->GetSocketLocation(TEXT("muzzle"));
    const bool Head=Target->Lan.Playing && Rounds==3;
    const FVector End=Target->GetActorLocation()+FVector(0,0,Head?71:35);
    FHitResult Hit;
    const bool Clear=!GetWorld()->LineTraceSingleByChannel(Hit,Start,End,ECC_Visibility,FCollisionQueryParams(NAME_None,true,this)) || Hit.GetActor()==Target;
    if(Clear && Rounds%3!=2)
    {
        if(Head)
        {
            FVector Source=(Start-Target->GetActorLocation()).GetSafeNormal2D();
            Target->Lan.Hurt(*Target,18,true,FVector::DotProduct(Source,Target->GetActorForwardVector())>.57);
        }
        else Target->ReceiveRound(8);
    }
    UE_LOG(LogTemp,Display,TEXT("SENTRY fire %d clear=%d muzzle=%s player=%d"),Rounds,int(Clear),*Start.ToString(),Target->Health);
}

void ARidgeSentry::Tick(float Dt)
{
    Super::Tick(Dt);
    if(Waiting)return;
    auto* Player=Cast<ARidgePawn>(UGameplayStatics::GetPlayerPawn(this,0));
    if(!Player)return;
    Age+=Dt;LightTime-=Dt;LastShot+=Dt;
    FVector Delta=Player->GetActorLocation()-GetActorLocation();
    const double Range=Delta.Size2D();
    FHitResult Obstacle;
    const bool Low=State==EAction::LowBurst || State==EAction::Stand;
    const FVector Eyes=GetActorLocation()+FVector(0,0,Low?46:77);
    bool Visible=Range<2200 && (Lost<3 || Range<300 || FVector::DotProduct(GetActorForwardVector(),Delta.GetSafeNormal2D())>-.28)
        && (!GetWorld()->LineTraceSingleByChannel(Obstacle,Eyes,Player->GetActorLocation()+FVector(0,0,55),ECC_Visibility,
            FCollisionQueryParams(NAME_None,true,this)) || Obstacle.GetActor()==Player);
    Lost=Visible?0:Lost+Dt;
    Notice=Visible?Notice+Dt:0;
    if(Visible)LastSeen=Player->GetActorLocation();
    if(State!=EAction::Patrol && State!=EAction::Scan && State!=EAction::Fall && Lost<3)
        SetActorRotation(FMath::RInterpConstantTo(GetActorRotation(),(LastSeen-GetActorLocation()).GetSafeNormal2D().Rotation(),Dt,285));
    if(Notice>1.1f && (State==EAction::Patrol || State==EAction::Scan))Enter(EAction::Chase);
    float Key=0;
    switch(State)
    {
        case EAction::Patrol:
        {
            FVector Goal=PatrolAnchor+FVector(0,Route>0?204:-24,0);
            Cycle=FMath::Fmod(Cycle+Dt,1.f);Key=65+30*Cycle;
            if(FVector::Dist2D(Goal,GetActorLocation())<8 || !StepTo(Goal,88,Dt) || Age>4)
            {Route=-Route;Enter(EAction::Scan);}
            break;
        }
        case EAction::Scan:
            Key=FMath::Fmod(Age*30,60.f);
            if(Age>2)Enter(EAction::Patrol);
            break;
        case EAction::Chase:
            Key=100+FMath::Fmod(Age*30,20.f);
            if(Lost>2){Enter(EAction::Scan);break;}
            if(FVector::Dist2D(LastSeen,GetActorLocation())<285 || !StepTo(LastSeen,192,Dt) || Age>3)
                Enter(Visible?EAction::Raise:EAction::Scan);
            break;
        case EAction::Raise:
            Key=125+FMath::Min(15.f,Age*30);
            if(Age>=.52f)Enter(Rounds?EAction::Burst:EAction::Reload);
            break;
        case EAction::Burst:
        case EAction::LowBurst:
            if(!Visible){if(Lost>.6f)Enter(EAction::Chase);}
            else if(Range>740){Enter(EAction::Chase);}
            else if(!Rounds && LastShot>.24f)Enter(Low?EAction::Stand:EAction::Reload);
            else if(Rounds==3 && !Low && LastShot>.21f)Enter(EAction::Kneel);
            else if(Rounds && LastShot>.25f && Age>.11f)Fire(Player);
            Key=(Low?295:145)+FMath::Min(6.f,30*LastShot);
            break;
        case EAction::Kneel:
        case EAction::Stand:
            Key=275+(State==EAction::Stand?15-FMath::Min(15.f,30*Age):FMath::Min(15.f,30*Age));
            if(Age>=.5f)Enter(State==EAction::Stand?EAction::Reload:EAction::LowBurst);
            break;
        case EAction::Reload:
            Key=155+FMath::Min(60.f,30*Age);
            if(Age>=2){Rounds=6;Enter(Visible?EAction::Burst:EAction::Scan);}
            break;
        case EAction::Hurt:
            Key=220+FMath::Min(12.f,30*Age);
            if(Age>.4f)Enter(Visible?(Rounds?EAction::Burst:EAction::Reload):EAction::Chase);
            break;
        case EAction::Fall:
            Key=302+FMath::Min(60.f,30*Age);
            if(Age>2.1f)SetActorTickEnabled(false);
            break;
    }
    float Half=90;
    if(State==EAction::LowBurst)Half=73;
    if(State==EAction::Kneel)Half-=17*FMath::Min(1.f,Age*2);
    if(State==EAction::Stand)Half-=17*(1-FMath::Min(1.f,Age*2));
    const float Diff=Half-Capsule->GetUnscaledCapsuleHalfHeight();
    if(!FMath::IsNearlyZero(Diff))
    {
        Capsule->SetCapsuleHalfHeight(Half);
        AddActorWorldOffset(FVector(0,0,Diff));
        Body->SetRelativeLocation(FVector(0,0,-Half));
    }
    Body->SetPosition(Key/30.f,false);
    Body->RefreshBoneTransforms();
    const auto TargetPose=Body->GetBoneSpaceTransforms();
    auto& Output=Silhouette->BoneSpaceTransforms;
    BlendAge+=Dt;
    const float Alpha=BlendLength>0?FMath::SmoothStep(0.f,BlendLength,BlendAge):1.f;
    Output=TargetPose;
    if(Alpha<1 && StartPose.Num()==TargetPose.Num())
        for(int i=0;i<Output.Num();++i)Output[i].Blend(StartPose[i],TargetPose[i],Alpha);
    if(!Detached.IsNone())
    {
        int32 Index=Silhouette->GetBoneIndex(Detached);
        if(Output.IsValidIndex(Index))Output[Index].SetScale3D(FVector::ZeroVector);
    }
    Silhouette->SetRelativeLocation(Body->GetRelativeLocation());
    Silhouette->MarkRefreshTransformDirty();
    Flame->SetVisibility(LightTime>0);
    Flash->SetIntensity(LightTime>0?1900.f:0.f);
}
