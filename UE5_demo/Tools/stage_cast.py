"""Stage the actor and tracking camera only inside an isolated review copy."""
from pathlib import Path
p=Path('scene/Ridge/Source/Ridge')
assert not (p.parents[1]/'Content/Sentry').exists()
def edit(file,a,b):
    path=p/file
    text=path.read_text()
    assert text.count(a)==1,a
    path.write_text(text.replace(a,b))
edit('Sentry.h','bool Waiting=false;', 'bool Waiting=false;\n    void Review(int Frame);')
with (p/'Sentry.cpp').open('a') as file:
    file.write("""
void ARidgeSentry::Review(int Index)
{
    if(!Body->IsVisible())
    {
        Silhouette->SetVisibility(false);
        Silhouette->SetCastShadow(false);
        Body->SetVisibility(true);
        Body->SetCastShadow(true);
        auto* Fill=NewObject<UPointLightComponent>(this);
        Fill->SetMobility(EComponentMobility::Movable);
        Fill->SetCastShadows(false);
        Fill->SetIntensityUnits(ELightUnits::Lumens);
        Fill->SetAttenuationRadius(500);
        Fill->SetLightColor(FLinearColor(1,.94,.85));
        Fill->SetIntensity(235);
        Fill->SetupAttachment(Capsule);
        Fill->SetRelativeLocation(FVector(-110,-166,175));
        Fill->RegisterComponent();
    }
    Body->SetPosition(Index/30.f,false);
    Body->RefreshBoneTransforms();
}
""")
file=p/'Ridge.cpp'
edit('Ridge.cpp','#include "Camera/CameraActor.h"','#include "Camera/CameraActor.h"\n#include "Camera/PlayerCameraManager.h"')
a=file.read_text()
edit('Ridge.cpp',a[a.index('    if(Frame==-100'):a.index('\n}',a.index('    if(Frame==-100'))],r"""    static TArray<FString> Rows;
    static ACameraActor* Lens=nullptr;
    static AStaticMeshActor* Crate=nullptr;
    static int32 Start=0, End=0;
    if(!Lens)
    {
        if(!FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectDir()/TEXT("Art/route.csv"))) || !Rows.Num() || !Sentry.IsValid())
        {
            UE_LOG(LogTemp,Error,TEXT("CAST no route or character"));FPlatformMisc::RequestExit(false);return;
        }
        End=Rows.Num();
        FParse::Value(FCommandLine::Get(),TEXT("CastStart="),Start);
        FParse::Value(FCommandLine::Get(),TEXT("CastEnd="),End);
        Lens=GetWorld()->SpawnActor<ACameraActor>();
        Lens->GetCameraComponent()->SetFieldOfView(59);
        CastChecked<APlayerController>(Controller)->SetViewTarget(Lens);
        SetActorHiddenInGame(true);
        SetActorEnableCollision(false);
        Crate=GetWorld()->SpawnActor<AStaticMeshActor>();
        auto* Box=Crate->GetStaticMeshComponent();
        Box->SetMobility(EComponentMobility::Movable);
        Box->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Field/Case.Case")));
        Box->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }
    ++Frame;
    const int32 Stride=FParse::Param(FCommandLine::Get(),TEXT("ReviewSample"))?16:1;
    int32 Index=FMath::Max(Frame,0)*Stride+Start;
    if(Index>=End || !Rows.IsValidIndex(Index))
    {
        UE_LOG(LogTemp,Display,TEXT("CAST END frames=%d"),Written);
        GetWorld()->GetFirstPlayerController()->ConsoleCommand(TEXT("quit"));return;
    }
    TArray<FString> Fields;
    Rows[Index].ParseIntoArray(Fields,TEXT(","));
    auto Val=[&](int i){return FCString::Atof(*Fields[i]);};
    FVector Base(Val(0),Val(1),Val(2));
    Sentry->SetActorLocationAndRotation(Base+FVector(0,0,90),FRotator(0,Val(3)+90,0));
    Sentry->Review(Index);
    const FVector Focus(Val(4),Val(5),Val(6)), EyePoint(Val(7),Val(8),Val(9));
    Lens->SetActorLocationAndRotation(EyePoint,(Focus-EyePoint).Rotation());
    Crate->SetActorHiddenInGame(Val(10)==0);
    if(Val(10)>0)
    {
        Crate->SetActorLocationAndRotation(FVector(Val(11),Val(12),Val(13)),FRotator(0,90,0));
        Crate->SetActorScale3D(Val(10)>1?FVector(1.6,.78,1.95):FVector(1,1,1.04));
    }
    if(Val(14)>0 || Stride>1)CastChecked<APlayerController>(Controller)->PlayerCameraManager->SetGameCameraCutThisFrame();
    if(Frame>=0 && Hook.IsValid())FScreenshotRequest::RequestScreenshot(false);""")
