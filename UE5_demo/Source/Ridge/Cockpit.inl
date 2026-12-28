// No continuously ticking cameras. Each mirror is refreshed at most 10 Hz.
void FLanwan::RearView(ARidgePawn& P,float Dt)
{
    MirrorClock-=Dt;
    if(Panel||MirrorClock>0||IsRunningDedicatedServer()||!FApp::CanEverRender())return;
    MirrorClock=.05f;
    const FRotator Heading(0,World.Yaw,0);
    const int Next=MirrorIndex++%2;
    for(int K=0;K<2;++K)
    {
        auto* View=Mirrors[K].Get();
        if(View&&Next!=K)continue;
        if(!View)
        {
            View=NewObject<USceneCaptureComponent2D>(&P);
            View->bCaptureEveryFrame=false;View->bCaptureOnMovement=false;
            View->CaptureSource=ESceneCaptureSource::SCS_FinalColorLDR;
            View->FOVAngle=63;View->MaxViewDistanceOverride=16000;
            View->ShowFlags.SetMotionBlur(false);View->ShowFlags.SetDynamicShadows(false);
            View->ShowFlags.SetBloom(false);View->ShowFlags.SetTemporalAA(false);
            View->TextureTarget=NewObject<UTextureRenderTarget2D>(View);
            View->PostProcessSettings.bOverride_AutoExposureBias=true;
            View->PostProcessSettings.AutoExposureBias=2.f;
            View->TextureTarget->RenderTargetFormat=RTF_RGBA8;
            View->TextureTarget->TargetGamma=2.2f;
            View->TextureTarget->InitAutoFormat(320,160);
            View->HideActorComponents(&P);
            View->RegisterComponent();Mirrors[K]=View;
        }
        const int Side=K?1:-1;
        View->SetWorldLocationAndRotation(World.CarPos+Heading.RotateVector(FVector(74,Side*110,111)),
            FRotator(-4,World.Yaw+180-Side*19,0));
        View->CaptureScene();
    }
}

