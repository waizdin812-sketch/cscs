#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "ProceduralMeshComponent.h"
#include "RidgeLobby.generated.h"

class UAudioComponent;
class USoundWaveProcedural;

struct FRidgeWeapon
{
    FName Key;
    int Group,Slot,Rounds;
    float Interval;
    FVector Grip;
    FString Label;
};

const TArray<FRidgeWeapon>& RidgeArmory();

// Shared by the lobby preview and an equipped adventurer on the island.
bool RidgeEquipModel(const FRidgeWeapon& Gun,class USkeletalMeshComponent* Item,
    UProceduralMeshComponent* UniMesh,TSharedPtr<struct FUniView>& Uni,FQuat& Basis);
bool RidgeWeaponContact(const FString& Identity,const FRidgeWeapon& Gun,
    const TArray<uint8>& Skin,TArray<float>& Pose,TArray<uint8>& Weights);

UCLASS()
class URidgeLoadout : public UGameInstanceSubsystem
{
    GENERATED_BODY()
public:
    FString Id, Hands;
    int Gear=0, Map=0, Active=0;
    int Slots[5]={0,1,2,3,4};
};

struct FRidgeProfile
{
    FString Id, Name, Hands, Job, Country, Height, Team;
};

UCLASS()
class ARidgeLobby : public AActor
{
    GENERATED_BODY()
public:
    friend struct FLanwan;
    ARidgeLobby();
    bool Open(class ARidgePawn* OwnerPawn);
    void Paint(class UCanvas* Screen);
    void Advance(APlayerController* PC,float Delta);
    void Press();
    // Music loops for as long as the lobby exists. See LobbyMusic.inl.
    void StartMusic();
    void EndPlay(const EEndPlayReason::Type Reason) override;
    void MusicTick();
    FTransform StudioTransform;
    float StudioTurn=0;
    int ObserveGun=-1;
    bool Observing=false,EmptyPose=false;
    const float* ActionPalette=nullptr;
    void IslandPose(const float*,int,FVector,double,bool,bool bOperatorFrame=false);
    void IslandSample(const float*,FVector,double,bool);
    void Observe(bool Active,float Dt,int WeaponIndex);
    void ShowLoadout(int Index);
    static bool Sight(FName Key,FVector& Offset,FQuat& Rotation);
private:
    UPROPERTY() TObjectPtr<ARidgePawn> Player;
    UPROPERTY() TObjectPtr<URidgeLoadout> Kit;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Body;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> UniMesh;
    TSharedPtr<struct FUniView> Uni;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Item;
    UPROPERTY() TObjectPtr<class USceneCaptureComponent2D> Lens;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Matte;
    UPROPERTY() TMap<FString,TObjectPtr<class UTexture2D>> Images;
    UTexture2D* Image(const FString& File);
    TMap<int,FIntPoint> Fonts[2];
    TArray<FRidgeProfile> Roster;
    TArray<int> Choices;
    TArray<float> Loop;
    TMap<FName,TArray<float>> GripPoses;
    TMap<FName,TArray<float>> SupportTemplate;
    TArray<uint8> GripWeights;
    TArray<FString> Contacts;
    TArray<uint8> Skin;
    TArray<FVector> Points,Normals;
    TArray<FProcMeshTangent> Tangents;
    TArray<FVector2D> UV;
    TArray<int32> Triangles;
    FQuat Basis=FQuat::Identity;
    float Age=0,Turn=-10,LastX=0,UiScale=1,SincePose=0;
    FVector2D Origin=FVector2D::ZeroVector;
    int Panel=0,WeaponPage=0,Filter=0,First=0,Selected=0,Group=3,Tour=-1;
    bool Drag=false,Ready=false,Started=false;
    UPROPERTY() TObjectPtr<UAudioComponent> Music;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> MusicWave;
    TArray<uint8> MusicData;
    int32 MusicRate=0,MusicAt=0;
    int32 Boarding=0;
    void Board();
    FVector2D Pointer() const;
    void Choose(int Id);
    void FilterBy(int Mode);
    void Page(int Offset);
    void Arm(int Id);
    void Click(FVector2D P);
    void Pose(bool Init);
    void Enter();
    void TourFrame();
};





