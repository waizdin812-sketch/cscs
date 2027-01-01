#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RidgeDoor.generated.h"

// The actor origin is the hinge. Offset an authored leaf in the editor.
// The frame stays part of the static building. No geometry is synthesized here.
UCLASS(Blueprintable)
class ARidgeDoor : public AActor
{
    GENERATED_BODY()
public:
    ARidgeDoor();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    static ARidgeDoor* Focus(APlayerController* Player,bool bIncludeOpenFrame=true);
    UFUNCTION(BlueprintCallable, Category="Door") void Toggle();
    // A pedestrian may still need passage after another pawn stopped
    // the swing. Resume the usual contact checks at the current angle.
    void ResumeOpening();
    bool AwaitingClearance() const
    {
        return Opening&&FMath::Abs(Angle)+.01f<FMath::Min(82.f,FMath::Abs(OpenDegrees));
    }
    void ToggleByHand(float ReachSeconds);
    void RestoreOpen(bool Positive);
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<class UStaticMeshComponent> Leaf;
    UPROPERTY(EditAnywhere, Category="Door", meta=(ClampMin="-150",ClampMax="150")) float OpenDegrees=98;
    UPROPERTY(EditAnywhere, Category="Door", meta=(ClampMin="10",ClampMax="240")) float DegreesPerSecond=110;
    UPROPERTY(BlueprintReadOnly, Category="Door") bool Opening=false;
    FRotator ClosedRotation() const { return Rest.Rotator(); }
private:
    FQuat Rest=FQuat::Identity;
    float Angle=0,ReachDelay=0;
};

