#include "TimerManager.h"
namespace
{
UAudioComponent* IslandVoice(ARidgePawn& P,FVector At,const uint8* Data,int Bytes,int Rate,float Gain,float Pitch,float Range,bool Loop=false)
{
    if(!Data||!Bytes||!P.GetWorld()->AllowAudioPlayback())return nullptr;
    auto* Voice=NewObject<UAudioComponent>(&P);
    auto* Wave=NewObject<USoundWaveProcedural>(Voice);
    Wave->SetSampleRate(Rate);Wave->NumChannels=1;Wave->Duration=Loop?INDEFINITELY_LOOPING_DURATION:Bytes/(2.f*Rate);
    Wave->QueueAudio(Data,Bytes);
    Voice->bAutoActivate=false;Voice->bAutoDestroy=true;Voice->bStopWhenOwnerDestroyed=true;
    Voice->bOverrideAttenuation=true;
    auto& Att=Voice->AttenuationOverrides;
    Att.bSpatialize=true;Att.bAttenuate=true;
    Att.AttenuationShapeExtents=FVector(95,0,0);Att.FalloffDistance=Range;
    Att.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
    Att.dBAttenuationAtMax=-38;
    Voice->SetSound(Wave);Voice->SetWorldLocation(At);
    Voice->RegisterComponent();Voice->SetVolumeMultiplier(Gain);Voice->SetPitchMultiplier(Pitch);Voice->Play();
    if(!Loop)
    {
        FTimerHandle Stop;
        P.GetWorld()->GetTimerManager().SetTimer(Stop,Voice,&UAudioComponent::Stop,Wave->Duration/Pitch+.06f,false);
    }
    return Voice;
}
}
void FLanwan::CueAt(ARidgePawn& P,FString Key,FVector At,float Gain,float Pitch)
{
    auto& PCM=Samples.FindOrAdd(Key);
    if(!PCM.Num()&&!FFileHelper::LoadFileToArray(PCM,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Key+TEXT(".pcm")))))return;
    IslandVoice(P,At,PCM.GetData(),PCM.Num(),24000,Gain,Pitch*FMath::FRandRange(.96f,1.04f),3100);
}
// Play the same distance phase for the mesh and the footfall events.
int FLanwan::StrideFrame(ARidgePawn& P,int Key,int Art,FVector Feet,int Clip,int Frame)
{
    if(FVector::DistSquared(P.GetActorLocation(),Feet)>2100.*2100.)return Frame;
    auto& S=Sources.FindOrAdd(Key);
    if(Clip==ResidentPose::Walk||Clip==ResidentPose::Run)
    {
        static constexpr double WalkCm[]={3.9024,3.8055,3.4896,3.6765};
        static constexpr double RunCm[]={8.8455,8.6258,7.9098,8.3333};
        const int Variant=ResidentPose::Model(Art);
        const double Step=FVector::Dist2D(Feet,S.Last);
        if(Clip!=S.Clip||Step>135)S.GaitFrame=Frame-ClipStart[Clip];
        else S.GaitFrame=FMath::Fmod(S.GaitFrame+Step/(Clip==ResidentPose::Run?RunCm[Variant]:WalkCm[Variant]),double(ClipCount[Clip]));
        Frame=ClipStart[Clip]+int(S.GaitFrame);
    }
    StepSound(P,Key,Feet,Clip,Frame);
    return Frame;
}

void FLanwan::StepSound(ARidgePawn& P,int Key,FVector Feet,int Clip,int Frame)
{
    if(FVector::DistSquared(P.GetActorLocation(),Feet)>2100.*2100.)return;
    auto& S=Sources.FindOrAdd(Key);int Prev=S.Frame,Old=S.Clip;
    const double D=FVector::Dist2D(Feet,S.Last);S.Last=Feet;
    S.Frame=Frame-ClipStart[Clip];S.Clip=Clip;
    if((Clip!=1&&Clip!=2)||Clip!=Old||Prev==S.Frame||D<.08||D>135)return;
    auto Land=[&](int F){return Prev<S.Frame?Prev<F&&F<=S.Frame:Prev<F||F<=S.Frame;};
    bool Left=Land(Clip==1?25:20);
    if(!Left&&!Land(8))return;
    auto* Map=P.Island.Get();FHitResult Hit;FCollisionQueryParams Query(NAME_None,true,&P);
    if(!P.GetWorld()->LineTraceSingleByChannel(Hit,Feet+FVector(0,0,18),Feet-FVector(0,0,32),ECC_WorldStatic,Query))return;
    auto* Floor=Hit.GetComponent();if(!Floor)return;
    int Cell=FMath::FloorToInt(Feet.X*.01+1024)+4096*FMath::FloorToInt(Feet.Y*.01+1024);
    int Group=Floor->ComponentHasTag(TEXT("Interior"))?4:Floor->ComponentHasTag(TEXT("Ground"))&&Cost&&Cost->IsValidIndex(Cell)&&(*Cost)[Cell]==4?1:0;
    int I=Group*4+int(Left)*2+FMath::RandRange(0,1);
    if(!Map->StepStarts.IsValidIndex(I))return;
    auto* Data=Map->StepPCM.GetData()+Map->StepStarts[I];int Rate,Bytes;
    FMemory::Memcpy(&Rate,Data,4);FMemory::Memcpy(&Bytes,Data+4,4);
    TArray<uint8> Echo;
    if(Enclosure>.15f)
    {
        Echo.Append(Data+8,Bytes);auto* V=reinterpret_cast<int16*>(Echo.GetData());
        for(int J=Bytes/2-1;J>Rate/13;--J)V[J]=FMath::Clamp(int(V[J]+Enclosure*(.19*V[J-Rate/27]+.095*V[J-Rate/13])),-32767,32767);
    }
    const bool Wall=P.GetWorld()->LineTraceTestByChannel(P.Eye->GetComponentLocation(),Feet+FVector(0,0,70),ECC_WorldStatic,Query);
    auto* Voice=IslandVoice(P,Feet,Echo.Num()?Echo.GetData():Data+8,Bytes,Rate,(Clip==2?.65f:.43f)*(Wall?.33f:1.f),FMath::FRandRange(.92f,1.07f),2100);
    if(Wall&&Voice){Voice->SetLowPassFilterEnabled(true);Voice->SetLowPassFilterFrequency(1350);}
}
void FLanwan::Soundscape(ARidgePawn& P,float Dt)
{
    SoundClock+=Dt;if(SoundClock<.085f)return;
    const float Elapsed=SoundClock;SoundClock=0;
    const FVector Here=P.Eye->GetComponentLocation();auto* Scene=P.GetWorld();
    FCollisionQueryParams Q(NAME_None,false,&P);int Covered=0;
    for(int I=0;I<9;++I)
    {
        FVector V=Here+FRotator(0,45*I,0).Vector()*(I==8?0.:I%2?350.:680.);
        if(Scene->LineTraceTestByChannel(V,V+FVector(0,0,920),ECC_WorldStatic,Q))++Covered;
    }
    Enclosure=FMath::FInterpTo(Enclosure,Covered/9.f,Elapsed,2.7f);
    TSet<int> Active;
    auto Loop=[&](int Key,FString Name,FVector Pos,float Volume,float Pitch,float Range)
    {
        if(Volume<.001f)return;
        Active.Add(Key);
        auto& Source=Sources.FindOrAdd(Key);auto* Voice=Source.Voice.Get();
        auto& PCM=Samples.FindOrAdd(Name);
        if(!PCM.Num()&&!FFileHelper::LoadFileToArray(PCM,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens")/(Name+TEXT(".pcm")))))return;
        if(!Voice||!Voice->IsPlaying())
        {
            Voice=IslandVoice(P,Pos,PCM.GetData(),PCM.Num(),24000,Volume,Pitch,Range,true);Source.Voice=Voice;
            if(!Voice)return;
        }
        else if(auto* Wave=Cast<USoundWaveProcedural>(Voice->Sound))
            if(Wave->GetAvailableAudioByteCount()<48000)Wave->QueueAudio(PCM.GetData(),PCM.Num());
        Voice->SetWorldLocation(Pos);Voice->SetPitchMultiplier(Pitch);
        Voice->SetVolumeMultiplier(Volume*(1-.78f*Enclosure));
        Voice->SetLowPassFilterEnabled(true);Voice->SetLowPassFilterFrequency(16500.f*FMath::Pow(.059f,Enclosure));
    };
    if(World.Driver==Id)
        Loop(-3,TEXT("Auto3"),World.CarPos+FVector(0,0,51),.32f,.66f+FMath::Min(.7f,float(FMath::Abs(CarSpeed)*.00038)),4200);
    float Density=0;FVector Centre=FVector::ZeroVector;
    for(int J:LocalTraffic)
    {
        auto& A=Travellers[J];if(!A.Vehicle.IsValid()||A.Parked)continue;
        double D=FVector::Dist2D(Here,A.Feet);if(D>9700)continue;
        float W=1-D/9800.;Density+=W;Centre+=W*(A.Feet-Here).GetSafeNormal2D();
        int Key=-100-J;auto& E=Sources.FindOrAdd(Key);
        float Speed=FMath::Clamp(FVector::Dist2D(E.Last,A.Feet)/(Elapsed*1350),0.,1.);
        float Doppler=FMath::Clamp((FVector::Dist(E.Last,Here)-D)/(Elapsed*34000),-.055,.055);
        E.Last=A.Feet;
        Loop(Key,FString::Printf(TEXT("Auto%d"),J%4),A.Feet+FVector(0,0,58),.26f+.55f*Speed,.69f+.53f*Speed+Doppler,5700);
    }
    StreetLevel=FMath::FInterpTo(StreetLevel,FMath::Clamp(Density*.18f,0.f,1.f),Elapsed,1.2f);
    Loop(-1,TEXT("Road2"),Here+Centre.GetSafeNormal2D()*280,.19f*StreetLevel,.93f,4100);
    Loop(-2,TEXT("Air0"),Here,.046f+.017f*FMath::Sin(World.Time*.011),.87f,1600);
    if(World.Time>=MurmurAt&&Locals.Num()>2)
    {
        MurmurAt=World.Time+FMath::RandRange(89,290);
        auto& L=Locals[FMath::RandRange(0,Locals.Num()-1)];
        if((!Fear.Contains(L.Key)||Fear.FindRef(L.Key)<World.Time)&&Locals.ContainsByPredicate([&](const auto& Other){return L.Key!=Other.Key&&FVector::DistSquared(L.Feet,Other.Feet)<420.*420.;}))
            CueAt(P,FString::Printf(TEXT("Talk%d"),FMath::RandRange(0,3)),L.Feet+FVector(0,0,140),.13f);
    }
    for(auto It=Sources.CreateIterator();It;++It)if(It.Key()<0&&!Active.Contains(It.Key()))
    {
        if(auto* V=It.Value().Voice.Get())V->FadeOut(.38f,0);
        It.RemoveCurrent();
    }
}
