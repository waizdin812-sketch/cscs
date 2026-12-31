// Loop the lobby music from RidgeData/Lobby/Music.pcm, as the other sounds on
// the island do. The file is mono 16-bit at 24 kHz with its ends cross-faded.
void ARidgeLobby::StartMusic()
{
    if(Music||!GetWorld()||!GetWorld()->AllowAudioPlayback())return;
    if(!FFileHelper::LoadFileToArray(MusicData,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Lobby/Music.pcm")))||
       MusicData.Num()<48000)
    {
        MusicData.Reset();return;
    }
    MusicRate=24000;MusicAt=0;
    Music=NewObject<UAudioComponent>(this);
    MusicWave=NewObject<USoundWaveProcedural>(Music);
    MusicWave->SetSampleRate(MusicRate);
    MusicWave->NumChannels=1;
    MusicWave->Duration=INDEFINITELY_LOOPING_DURATION;
    Music->bAutoActivate=false;
    Music->bAllowSpatialization=false;
    Music->bStopWhenOwnerDestroyed=true;
    Music->bIsUISound=true;
    Music->SetSound(MusicWave);
    Music->RegisterComponent();
    // Same starting level as the cscs menu music.
    Music->SetVolumeMultiplier(.42f);
    Music->Play();
    MusicTick();
}
void ARidgeLobby::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Music){Music->Stop();Music->DestroyComponent();}
    Music=nullptr;MusicWave=nullptr;
    Super::EndPlay(Reason);
}
void ARidgeLobby::MusicTick()
{
    if(!Music||!MusicWave||MusicData.IsEmpty())return;
    // Called every frame while the lobby is shown. Always keep about four
    // seconds queued across the loop seam; the queue never runs dry here.
    const int32 Queued=MusicWave->GetAvailableAudioByteCount();
    if(Queued>=MusicRate*2)return;
    int32 Want=MusicRate*4-Queued;
    auto* Base=MusicData.GetData();const int32 Total=MusicData.Num();
    while(Want>0)
    {
        const int32 Chunk=FMath::Min(Want,Total-MusicAt);
        MusicWave->QueueAudio(Base+MusicAt,Chunk);
        MusicAt=(MusicAt+Chunk)%Total;
        Want-=Chunk;
    }
}
