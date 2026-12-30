#include "RidgeDoor.h"
#include "Ridge.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Engine/OverlapResult.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Engine/StaticMesh.h"
#include "PhysicsEngine/BodySetup.h"

ARidgeDoor::ARidgeDoor()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Hinge")));
    Leaf=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
    Leaf->SetupAttachment(GetRootComponent());
    Leaf->SetMobility(EComponentMobility::Movable);
    Leaf->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Leaf->SetGenerateOverlapEvents(false);
}
void ARidgeDoor::BeginPlay()
{
    Super::BeginPlay();
    Rest=GetActorQuat();
    const UBodySetup* Body=Leaf->GetBodySetup();
    if(!Body || !Body->AggGeom.GetElementCount())
        UE_LOG(LogTemp,Warning,TEXT("Door %s needs a leaf with simple collision."),*GetName());
}
ARidgeDoor* ARidgeDoor::Focus(APlayerController* Player,bool bIncludeOpenFrame)
{
    if(!Player || !Player->GetPawn())return nullptr;
    FVector Eye; FRotator Aim;
    Player->GetPlayerViewPoint(Eye,Aim);
    FHitResult Hit;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RidgeDoor),false,Player->GetPawn());
    UWorld* Scene=Player->GetWorld();
    constexpr double Reach=235.;
    const FVector End=Eye+Aim.Vector()*Reach;
    Scene->LineTraceSingleByChannel(Hit,Eye,End,ECC_Visibility,Q);
    ARidgeDoor* Best=Cast<ARidgeDoor>(Hit.GetActor());
    if(Best&&Best->Leaf!=Hit.GetComponent())Best=nullptr;
    if(!bIncludeOpenFrame)return Best;

    // A swung leaf moves out of the sight line. Test its closed bounds only
    // for interaction, without adding collision to the empty doorway.
    double Limit=Hit.bBlockingHit?Hit.Time:1.;
    TArray<FOverlapResult> Nearby;
    Scene->OverlapMultiByChannel(Nearby,Eye,FQuat::Identity,ECC_Visibility,
        FCollisionShape::MakeSphere(Reach+200.),Q);
    for(const FOverlapResult& Contact:Nearby)
    {
        auto* Door=Cast<ARidgeDoor>(Contact.GetActor());
        if(!Door||Door==Best||!Door->Opening||Door->Leaf!=Contact.GetComponent())continue;
        const UStaticMesh* Mesh=Door->Leaf->GetStaticMesh();
        if(!Mesh)continue;
        const FTransform Closed=Door->Leaf->GetRelativeTransform()*
            FTransform(Door->Rest,Door->GetActorLocation(),Door->GetActorScale3D());
        FVector Point,Normal;
        float Fraction=0.f;
        if(FMath::LineExtentBoxIntersection(Mesh->GetBoundingBox(),Closed.InverseTransformPosition(Eye),
            Closed.InverseTransformPosition(End),FVector::ZeroVector,Point,Normal,Fraction)&&Fraction<Limit)
        {
            Best=Door;
            Limit=Fraction;
        }
    }
    return Best;
}
void ARidgeDoor::Toggle()
{
    const UBodySetup* Body=Leaf->GetBodySetup();
    if(!Body || !Body->AggGeom.GetElementCount())return;
    Opening=!Opening;
    ReachDelay=0;
    if(ActorHasTag(TEXT("IronWard")))
    {
        auto* Controller=GetWorld()->GetFirstPlayerController();
        if(auto* Visitor=Controller?Cast<ARidgePawn>(Controller->GetPawn()):nullptr)
            Visitor->Lan.CueAt(*Visitor,TEXT("Estuary/IronDoor"),Leaf->GetComponentLocation(),.81f,Opening?.92f:.79f,3300.f);
    }
    SetActorTickEnabled(true);
}
void ARidgeDoor::ToggleByHand(float ReachSeconds)
{
    const bool Before=Opening;
    Toggle();
    if(Opening!=Before)ReachDelay=ReachSeconds;
}
void ARidgeDoor::Tick(float Dt)
{
    Super::Tick(Dt);
    if(ReachDelay>0)
    {
        const float Pause=FMath::Min(ReachDelay,Dt);
        ReachDelay-=Pause;Dt-=Pause;
        if(Dt<=0)return;
    }
    const float Goal=Opening ? OpenDegrees : 0.f;
    const float Before=Angle;
    float Remaining=FMath::Min(FMath::Max(Dt,0.f)*DegreesPerSecond,FMath::Abs(Goal-Angle));
    // Subdivide the rotation. Sweeping only the root would miss the tip of the leaf.
    FComponentQueryParams Q(SCENE_QUERY_STAT(DoorClearance),this);
    FCollisionObjectQueryParams Objects(ECC_Pawn);
    while(Remaining>UE_KINDA_SMALL_NUMBER)
    {
        const float Step=FMath::Min(1.f,Remaining);
        float Next=Angle+FMath::Sign(Goal-Angle)*Step;
        FQuat Rotation=Rest*FQuat(FVector::UpVector,FMath::DegreesToRadians(Next));
        const FTransform Pose=Leaf->GetRelativeTransform()*FTransform(Rotation,GetActorLocation(),GetActorScale3D());
        TArray<FOverlapResult> Contacts;
        GetWorld()->ComponentOverlapMulti(Contacts,Leaf,Pose.GetLocation(),Pose.GetRotation(),Q,Objects);
        if(!Contacts.IsEmpty())
        {
            // A blocked close must remain closable once the doorway clears.
            Opening=Angle!=0.f;
            SetActorTickEnabled(false);
            return;
        }
        Angle=Next;
        SetActorRotation(Rotation);
        Remaining-=Step;
    }
    const bool Reached=FMath::IsNearlyEqual(Angle,Goal,.001f);
    if((Opening&&Before==0&&Angle!=0)||(!Opening&&Reached&&Before!=0))
    {
        auto* PC=GetWorld()->GetFirstPlayerController();
        auto* P=PC?Cast<ARidgePawn>(PC->GetPawn()):nullptr;
        if(P&&P->Lan.Playing)P->Lan.CueAt(*P,Opening?TEXT("Latch"):TEXT("Shut"),Leaf->Bounds.Origin,.41f);
    }
    if(Reached)SetActorTickEnabled(false);
}

