"""Prepare the benchmark-only game mode in an isolated Ridge working copy."""
from pathlib import Path
p=Path('still/Ridge/Source/Ridge/Ridge.cpp')
assert p.is_file()
s=p.read_text()
s=s.replace('HUDClass=ARidgeHUD::StaticClass();','HUDClass=nullptr;')
s=s.replace('    Super::BeginPlay();',r'''    Super::BeginPlay();
    Frame=-30;
    Reels=FPaths::ProjectSavedDir()/TEXT("Orbit");
    IFileManager::Get().MakeDirectory(*Reels,true);
    Hook=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ARidgePawn::Capture);
    SetActorHiddenInGame(true);
    SetActorEnableCollision(false);
    GetCharacterMovement()->DisableMovement();
    return;''',1)
# Remove unreachable gameplay initialization and avoid loading the FPS rig.
s=s[:s.index('    return;',s.index('    Super::BeginPlay();'))]+'}\n\n'+s[s.index('void ARidgePawn::ReceiveRound('):]
a=s.index('    AddMovementInput(',s.index('void ARidgePawn::Tick('))
b=s.index('\n}',a)
s=s[:a]+r'''    static ACameraActor* Cam=nullptr;
    static int End=480;
    if(!Cam)
    {
        FParse::Value(FCommandLine::Get(),TEXT("Frames="),End);
        Cam=GetWorld()->SpawnActor<ACameraActor>();
        Cam->GetCameraComponent()->SetFieldOfView(59);
        PC->SetViewTarget(Cam);
        if(FParse::Param(FCommandLine::Get(),TEXT("WithAnRen")))
        {
            auto* Mesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Orbit/AnRen.AnRen"));
            if(!Mesh){UE_LOG(LogTemp,Error,TEXT("Missing AnRen")); FPlatformMisc::RequestExit(false);return;}
            auto* Actor=GetWorld()->SpawnActor<AStaticMeshActor>();
            auto* C=Actor->GetStaticMeshComponent();
            C->SetMobility(EComponentMobility::Movable);
            C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            C->SetStaticMesh(Mesh);
            Actor->SetActorLocationAndRotation(FVector(-80,-12,.6693),FRotator(0,180,0));
            UE_LOG(LogTemp,Display,TEXT("ORBIT model %s"),*C->Bounds.ToString());
        }
    }
    if(Frame>=End){
        UE_LOG(LogTemp,Display,TEXT("ORBIT DONE %d"),Written);
        PC->ConsoleCommand(TEXT("quit"));return;
    }
    const double A=2.0*PI*(FMath::Max(Frame,0)/480.0-.125);
    const FVector Focus(-76,-12,91.6693);
    const FVector EyePoint=Focus+FVector(353*cos(A),353*sin(A),26);
    Cam->SetActorLocationAndRotation(EyePoint,(Focus-EyePoint).Rotation());
    if(Frame>=0) FScreenshotRequest::RequestScreenshot(false);
    if(Frame%10==0) UE_LOG(LogTemp,Display,TEXT("ORBIT frame %d"),Frame);
    ++Frame;'''+s[b:]
p.write_text(s)
