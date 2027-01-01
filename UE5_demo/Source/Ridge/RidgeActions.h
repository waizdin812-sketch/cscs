#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "RidgeActions.generated.h"

class UAnimSequence;
class USkeletalMesh;

UCLASS()
class RIDGE_API URidgeActions : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Example Action = Pistol.Shoot or Unarmed.Walk. Leave Variant empty for the shared default. */
    UFUNCTION(BlueprintCallable, Category="Ridge|Actions")
    static UAnimSequence* BodyAction(USkeletalMesh* CharacterMesh, FName Action, FName Variant);

    // Procedural operator rigs validate the sequence skeleton by joint name.
    static UAnimSequence* BodyClip(FName Action);

    UFUNCTION(BlueprintCallable, Category="Ridge|Actions")
    static USkeletalMesh* WeaponMesh(FName Weapon, bool Female, bool Detailed);

    UFUNCTION(BlueprintCallable, Category="Ridge|Actions")
    static UAnimSequence* WeaponAction(FName Weapon, bool Female, bool Detailed, FName Action);
};
