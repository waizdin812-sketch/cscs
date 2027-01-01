#include "TimerManager.h"
#include "IslandMoods.h"
namespace
{
bool IslandSample(TArray<uint8>& PCM,const FString& Name)
{
    if(PCM.Num())return true;
    const TCHAR* Directory=Name.StartsWith(TEXT("Estuary/"))?TEXT("RidgeData"):TEXT("RidgeData/Citizens");
    if(!FFileHelper::LoadFileToArray(PCM,*(FPaths::ProjectContentDir()/Directory/(Name+TEXT(".pcm"))))||
       PCM.Num()<2||(PCM.Num()&1)!=0)
    {
        PCM.Reset();
        return false;
    }
    return true;
}
bool IslandMuffled(ARidgePawn& P,FVector From,FVector To)
{
    // Trace by response. Vehicle hulls and character hitboxes only block
    // Pawn/Visibility. An object type trace would muffle their own emitters.
    FCollisionQueryParams Query(NAME_None,true,&P);
    return P.GetWorld()->LineTraceTestByChannel(From,To,ECC_WorldStatic,Query);
}
UAudioComponent* IslandEmitter(ARidgePawn& P,FVector At,float Range)
{
    auto* Voice=NewObject<UAudioComponent>(&P);
    Voice->bAutoActivate=false;Voice->bAutoDestroy=true;Voice->bStopWhenOwnerDestroyed=true;
    Voice->bOverrideAttenuation=true;
    auto& Att=Voice->AttenuationOverrides;
    Att.bSpatialize=true;Att.bAttenuate=true;
    Att.AttenuationShapeExtents=FVector(95,0,0);Att.FalloffDistance=Range;
    Att.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
    Att.dBAttenuationAtMax=-38;
    Voice->SetWorldLocation(At);
    return Voice;
}
UAudioComponent* IslandVoice(ARidgePawn& P,FVector At,const uint8* Data,int Bytes,int Rate,float Gain,float Pitch,float Range,bool Loop=false)
{
    if(!Data||!Bytes||!P.GetWorld()->AllowAudioPlayback())return nullptr;
    auto* Voice=IslandEmitter(P,At,Range);
    auto* Wave=NewObject<USoundWaveProcedural>(Voice);
    Wave->SetSampleRate(Rate);Wave->NumChannels=1;Wave->Duration=Loop?INDEFINITELY_LOOPING_DURATION:Bytes/(2.f*Rate);
    Wave->QueueAudio(Data,Bytes);
    Voice->SetSound(Wave);
    Voice->RegisterComponent();Voice->SetVolumeMultiplier(Gain);Voice->SetPitchMultiplier(Pitch);Voice->Play();
    if(!Loop)
    {
        FTimerHandle Stop;
        P.GetWorld()->GetTimerManager().SetTimer(Stop,Voice,&UAudioComponent::Stop,Wave->Duration/Pitch+.06f,false);
    }
    return Voice;
}
}
void FLanwan::CueAt(ARidgePawn& P,FString Key,FVector At,float Gain,float Pitch,float Range)
{
    const FVector EarLocation=P.Eye->GetComponentLocation();
    if(FVector::DistSquared(EarLocation,At)>FMath::Square(Range+150.f))return;
    const bool Wall=FVector::DistSquared(EarLocation,At)>120.*120.&&IslandMuffled(P,EarLocation,At);
    auto& PCM=Samples.FindOrAdd(Key);
    if(!IslandSample(PCM,Key))return;
    auto* V=IslandVoice(P,At,PCM.GetData(),PCM.Num(),24000,Gain*(Wall?.32f:1.f),Pitch*FMath::FRandRange(.96f,1.04f),Range);
    if(Wall&&V){V->SetLowPassFilterEnabled(true);V->SetLowPassFilterFrequency(1230);}
}

void FLanwan::OperatorVoice(ARidgePawn& P,int Key,bool Dead)
{
    if(Key!=-1&&!World.Town.IsValidIndex(Key))return;
    const double Now=P.GetWorld()->GetTimeSeconds();
    if(!Dead&&Now<NextPain.FindRef(Key))return;
    NextPain.Add(Key,Now+.26);
    const bool Male=MaleOperators.Contains(Key==-1?Id:World.Town[Key].Skin);
    const FVector At=Key==-1?P.Eye->GetComponentLocation():World.Town[Key].Feet+FVector(0,0,110);
    const TCHAR* Prefix=Dead?(Male?TEXT("die"):TEXT("f_die")):(Male?TEXT("pl_pain"):TEXT("f_bhit_flesh-"));
    static constexpr int Pain[]={2,4,5};
    const int Pick=FMath::RandRange(0,2);
    CueAt(P,FString::Printf(TEXT("Actor_%s%d"),Prefix,Male&&!Dead?Pain[Pick]:1+Pick),At,Dead?.74f:.57f);
}

void FLanwan::PeerGunSound(ARidgePawn& P,FVector At,int Code,bool Pistol,bool Reloading)
{
    const float Range=Reloading?2200.f:7200.f;
    const FVector Ear=P.Eye->GetComponentLocation();
    if(FVector::DistSquared(At,Ear)>Range*Range||!P.GetWorld()->AllowAudioPlayback())return;
    const float Gain=Reloading?.42f:.72f;
    const auto* Spec=Code<0?FRidgeHeritage::Find(RidgeArmory()[-1-Code].Key):nullptr;
    if(Spec)
    {
        const FName Clip=Reloading?(Spec->Magazine.IsEmpty()?NAME_None:Spec->Magazine[0].Sound):Spec->Report;
        const auto* WeaponMotion=Spec->MotionSource();
        if(!Clip.IsNone()&&WeaponMotion)
        {
            const FString SoundPath=((Spec->IsRevival()||Spec->IsFrontier())?WeaponMotion->Directory():FString(TEXT("/Game/CSCS/University/Sounds/")))+Clip.ToString();
            auto& Wave=P.PeerAudio.FindOrAdd(SoundPath);
            if(!Wave)Wave=LoadObject<USoundBase>(nullptr,*SoundPath);
            if(Wave)
            {
                const bool Wall=IslandMuffled(P,Ear,At);
                auto* Voice=IslandEmitter(P,At,Range);
                Voice->SetSound(Wave.Get());Voice->RegisterComponent();
                Voice->SetVolumeMultiplier(Gain*(Wall?.32f:1.f));
                if(Wall){Voice->SetLowPassFilterEnabled(true);Voice->SetLowPassFilterFrequency(1230);}
                Voice->Play();return;
            }
        }
    }
    CueAt(P,Pistol?(Reloading?TEXT("UspMagazine"):TEXT("UspReport")):
        (Reloading?TEXT("Actor_m4a1_clipout"):TEXT("Actor_m4a1_unsil-1")),At,Gain,1.f,Range);
}

void FLanwan::GunReflection(ARidgePawn& P,float Gain)
{
    const double Now=P.GetWorld()->GetTimeSeconds();
    if(Now<ReportAt)return;
    ReportAt=Now+.12;
    const TCHAR* Name=Enclosure>.43f?TEXT("Hall"):Facades>.26f?TEXT("Block"):TEXT("Hills");
    CueAt(P,Name,P.Eye->GetComponentLocation(),Gain*(.17f+.36f*Enclosure+.11f*Facades));
}
// Play the same distance phase for the mesh and the footfall events.
int FLanwan::StrideFrame(ARidgePawn& P,int Key,int Art,FVector Feet,int Clip,int Frame)
{
    // Play one speaking gesture per line, then listen without looping the gesture.
    if(Clip==ResidentPose::Talk&&SpeechStarted>=0&&Key==Listener&&
       ((ChatEnd>World.Time&&TalkingTo>=0&&World.Community.Key(TalkingTo)==Key)||
        (OfferEnd>World.Time&&OfferFrom==Key)))
    {
        const int Sample=int(FMath::Max(0.,World.Time-SpeechStarted)*1.25);
        if(Sample<ClipCount[ResidentPose::Talk])Frame=ClipStart[ResidentPose::Talk]+Sample;
        else
        {
            Clip=ResidentPose::Idle;
            Frame=ClipStart[Clip]+(Sample-ClipCount[ResidentPose::Talk])%ClipCount[Clip];
        }
    }
    auto& S=Sources.FindOrAdd(Key);
    if(World.Community.Index(Key)>=0||Key>=10010)
    {
        const double PoseSeconds=P.GetWorld()->GetTimeSeconds();
        if(S.StrideProgress.Stationary(Feet,PoseSeconds)&&
           (Clip==ResidentPose::Walk||Clip==ResidentPose::Run||Clip==ResidentPose::Sprint||Clip==ResidentPose::CrouchWalk))
        {
            Clip=Clip==ResidentPose::CrouchWalk&&ClipCount[ResidentPose::Crouch]>0?ResidentPose::Crouch:ResidentPose::Idle;
            Frame=ClipStart[Clip]+int(PoseSeconds*30.)%ClipCount[Clip];
        }
    }
    const int Style=ResidentPose::Style(World.Seed,Key,Clip);
    const bool Custom=Style>=0&&StyleLength[Style]>0;
    const bool Close=FVector::DistSquared(P.GetActorLocation(),Feet)<=2100.*2100.;
    if(Custom&&Clip==ResidentPose::Idle)
        Frame=ClipStart[Clip]+(Frame-ClipStart[Clip]+Key%ClipCount[Clip])%ClipCount[Clip];
    if(Clip==ResidentPose::Walk||Clip==ResidentPose::Run)
    {
        static constexpr double WalkCm[]={5.258503,5.127896,4.702294,4.954051};
        static constexpr double RunCm[]={8.8455,8.6258,7.9098,8.3333};
        const int ResidentIndex=World.Community.Index(Key);
        const int ExtraId=ResidentIndex>=0?ResidentPose::MeshId(World.Community.People[ResidentIndex].Origin.Skin):0;
        const int Variant=ExtraId&&World.Community.People[ResidentIndex].Origin.Art==Art?
            ResidentPose::ExtraPalette(ExtraId):ResidentPose::Model(Art);
        const double Step=FVector::Dist2D(Feet,S.Last);
        if(Clip!=S.Clip||Step>135)S.GaitFrame=Frame-ClipStart[Clip];
        else
        {
            const double Unit=Clip==ResidentPose::Run?RunCm[Variant]:WalkCm[Variant];
            S.GaitFrame=FMath::Fmod(S.GaitFrame+Step/Unit,double(ClipCount[Clip]));
        }
        Frame=ClipStart[Clip]+int(S.GaitFrame);
    }
    if(Close)StepSound(P,Key,Feet,Clip,Frame);
    else
    {
        S.Last=Feet;S.Clip=Clip;S.Frame=Frame-ClipStart[Clip];
        S.Stamp=P.GetWorld()->GetTimeSeconds();
    }
    // Quantize only the visual sample. A rounded pose at the loop seam
    // must not advance the step sound or reset the accumulated distance.
    if(Close&&(Clip==ResidentPose::Walk||Clip==ResidentPose::Run))
    {
        const int Base=GaitStart[Clip-ResidentPose::Walk];
        if(Base!=INDEX_NONE)
        {
            const int Tick=FMath::RoundToInt(S.GaitFrame*GaitSlices)%(ClipCount[Clip]*GaitSlices);
            const int Index=Tick/GaitSlices,Slice=Tick%GaitSlices;
            return Slice?Base+Index*(GaitSlices-1)+Slice-1:ClipStart[Clip]+Index;
        }
    }
    if(Custom)
    {
        const int N=StyleLength[Style];
        return StyleStart[Style]+(Frame-ClipStart[Clip])*N/ClipCount[Clip];
    }
    return Frame;
}

void FLanwan::StepSound(ARidgePawn& P,int Key,FVector Feet,int Clip,int Frame)
{
    if(FVector::DistSquared(P.GetActorLocation(),Feet)>2100.*2100.)return;
    auto& S=Sources.FindOrAdd(Key);int Prev=S.Frame,Old=S.Clip;
    const double D=FVector::Dist2D(Feet,S.Last);S.Last=Feet;
    S.Stamp=P.GetWorld()->GetTimeSeconds();
    S.Frame=Frame-ClipStart[Clip];S.Clip=Clip;
    if(World.Injuries.FindRef(Key)>=100||World.Converted.Contains(Key))return;
    if((Clip!=1&&Clip!=2)||Clip!=Old||Prev==S.Frame||D<.08||D>135)return;
    auto Land=[&](int F){return Prev<S.Frame?Prev<F&&F<=S.Frame:Prev<F||F<=S.Frame;};
    // The fitted cycles have support centres half a period apart.
    bool Left=Land(ClipCount[Clip]/2);
    if(!Left&&!Land(0))return;
    auto* Map=P.Island.Get();FHitResult Hit;FCollisionQueryParams Query(NAME_None,true,&P);
    if(!P.GetWorld()->LineTraceSingleByChannel(Hit,Feet+FVector(0,0,18),Feet-FVector(0,0,32),ECC_WorldStatic,Query))return;
    auto* Floor=Hit.GetComponent();if(!Floor)return;
    if(!Map)return;
    const int Group=Map->StepGroup(Floor,Hit.ImpactPoint);
    int I=Group*4+int(Left)*2+FMath::RandRange(0,1);
    if(!Map->StepStarts.IsValidIndex(I))return;
    auto* Data=Map->StepPCM.GetData()+Map->StepStarts[I];int Rate,Bytes;
    FMemory::Memcpy(&Rate,Data,4);FMemory::Memcpy(&Bytes,Data+4,4);
    TArray<uint8> Echo;
    if(Enclosure>.15f)
    {
        // Include the decay beyond the original dry sample.
        Echo.Append(Data+8,Bytes);
        Echo.AddZeroed(2*(Rate/8));
        auto* V=reinterpret_cast<int16*>(Echo.GetData());
        for(int J=Echo.Num()/2-1;J>=0;--J)
        {
            const float Reflection=(J>=Rate/36?.18f*V[J-Rate/36]:0)+(J>=Rate/19?.12f*V[J-Rate/19]:0)
                -(J>=Rate/12?.08f*V[J-Rate/12]:0)+(J>=Rate/8?.055f*V[J-Rate/8]:0);
            V[J]=FMath::Clamp(int(V[J]+Enclosure*Reflection),-32767,32767);
        }
        Bytes=Echo.Num();
    }
    const bool Wall=IslandMuffled(P,P.Eye->GetComponentLocation(),Feet+FVector(0,0,70));
    auto* Voice=IslandVoice(P,Feet,Echo.Num()?Echo.GetData():Data+8,Bytes,Rate,Map->StepGain(Group)*(Clip==2?1.08f:.8f)*(Wall?.33f:1.f),1.f,2100);
    if(Wall&&Voice){Voice->SetLowPassFilterEnabled(true);Voice->SetLowPassFilterFrequency(1350);}
}
// The acoustic clock uses real gameplay seconds. Changing the island day rate
// must not change motor pitch, conversation density or wildlife cadence.
void FLanwan::Soundscape(ARidgePawn& P,float Dt)
{
    SoundClock+=Dt;
    if(SoundClock<.063f)return;
    const float Elapsed=SoundClock;
    SoundClock=0;
    auto* Scene=P.GetWorld();
    const double Now=Scene->GetTimeSeconds();
    const FVector Here=P.Eye->GetComponentLocation();
    const FVector Head(0,0,135);
    const float Wet=FMath::Clamp(P.Atmosphere.Wet,0.f,1.f);
    auto BlockedPath=[&](FVector At){return IslandMuffled(P,Here,At);};
    if(Now>=AcousticProbeAt)
    {
        AcousticProbeAt=Now+.16;
        int RoofHits=0,Walls=0;
        for(int I=0;I<8;++I)
        {
            const FVector Dir=FRotator(0,I*45.,0).Vector();
            const FVector V=Here+Dir*(I%2?260.:580.);
            RoofHits+=IslandMuffled(P,V,V+FVector(0,0,1140));
            Walls+=BlockedPath(Here+Dir*1170.);
        }
        const float Ceiling=BlockedPath(Here+FVector(0,0,1140))?1.f:0.f;
        Shelter=.52f*RoofHits/8.f+.27f*Ceiling+.21f*Ceiling*Walls/8.f;
        Facades=Walls/8.f;
    }
    Enclosure=FMath::FInterpTo(Enclosure,Shelter,Elapsed,2.9f);
    TSet<int> Active;
    auto Loop=[&](int Key,const FString& Name,FVector Pos,float Volume,float Pitch,float Range,float Screen)
    {
        if(Volume<.001f)return;
        // Keep the original tread alive until the wet/dry change is audible.
        if(auto* Old=Sources.Find(Key);Old&&Old->Voice.IsValid()&&Old->Sample!=Name)
        {
            Old->Voice->FadeOut(.45f,0);
            Old->Voice.Reset();
            Old->Level=0;
        }
        auto& PCM=Samples.FindOrAdd(Name);
        if(!IslandSample(PCM,Name))return;
        Active.Add(Key);
        auto& Source=Sources.FindOrAdd(Key);
        Source.Shade=FMath::FInterpTo(Source.Shade,Screen,Elapsed,6.f);
        Source.Level=FMath::FInterpTo(Source.Level,Volume*(1.f-.84f*Source.Shade),Elapsed,8.f);
        auto* Voice=Source.Voice.Get();
        if(!Voice||!Voice->IsPlaying())
        {
            // Start each vehicle on a different engine cycle, even for identical models.
            int Offset=2*FMath::RandRange(0,FMath::Max(0,(PCM.Num()-72000)/2));
            Voice=IslandVoice(P,Pos,PCM.GetData()+Offset,PCM.Num()-Offset,24000,Source.Level,Pitch,Range,true);
            Source.Voice=Voice;
            Source.Sample=Name;
            if(!Voice)return;
        }
        else if(auto* Wave=Cast<USoundWaveProcedural>(Voice->Sound))
        {
            if(Wave->GetAvailableAudioByteCount()<48000)Wave->QueueAudio(PCM.GetData(),PCM.Num());
        }
        Voice->SetWorldLocation(Pos);
        Voice->SetPitchMultiplier(Pitch);
        Voice->SetVolumeMultiplier(Source.Level);
        Voice->SetLowPassFilterEnabled(true);
        Voice->SetLowPassFilterFrequency(18500.f*FMath::Pow(.037f,Source.Shade));
    };

    struct FCarSound { int Id; float Distance; };
    for(int PatrolIndex=Pursuit.Route>=0?-1:0;PatrolIndex<Units.Num();++PatrolIndex)
    {
        const auto& U=PatrolIndex<0?Pursuit:Units[PatrolIndex];
        if(World.Time<U.Depart||U.Arrived||U.Returning||U.Released||!U.Car.Vehicle.IsValid())continue;
        const FVector Pos=U.Car.Feet+FVector(0,0,154);
        const float D=FVector::Dist(Here,Pos);
        if(D>9800.f)continue;
        const bool Van=U.Crew==2;
        const float Screen=BlockedPath(Pos)?FMath::Max(.74f,Enclosure):Enclosure*.62f;
        const int Key=U.SirenKey();
        auto& Horn=Sources.FindOrAdd(Key);
        const bool Continuous=Horn.Stamp>0&&Now-Horn.Stamp<.35&&FVector::Dist2D(Pos,Horn.Last)<Elapsed*2300.;
        const float Radial=Continuous?FMath::Clamp((Horn.Distance-D)/(Elapsed*34300.f),-.05f,.05f):0.f;
        const float Shift=1.f/(1.f-Radial);
        Horn.Distance=D;Horn.Stamp=Now;Horn.Last=Pos;
        if(!U.Obstructed)Horn.Stalled=0;
        else if(!Horn.Stalled)Horn.Stalled=Now;
        else if(Now-Horn.Stalled>.55&&Now>HornAt&&D<2400)
        {
            HornAt=Now+4.5;
            CueAt(P,TEXT("Beep"),Pos,.57f,Van?.82f:1.f);
        }
        Loop(Key,Van?TEXT("SirenVan"):TEXT("SirenCar"),Pos,U.Order?.52f:.65f,Shift,9800,Screen);
        if(D<5500.f)
            Loop(Key-1,Van?TEXT("Motor2"):TEXT("Motor1"),Pos-FVector(0,0,84),
                U.Obstructed?.34f:.66f,(U.Obstructed?.69f:Van?1.06f:1.24f)*Shift,5500,Screen);
        if(!U.Obstructed&&D<2900.f)
            Loop(Key-2,Wet>.35f?TEXT("Tread1"):TEXT("Tread0"),U.Car.Feet+FVector(0,0,21),
                .34f+.12f*Wet,1.12f*Shift,3000,Screen);
    }
    TArray<FCarSound,TInlineAllocator<16>> Nearby;
    float Density=0;
    FVector Centre=FVector::ZeroVector;
    for(int J:LocalTraffic)
    {
        const auto& A=Travellers[J];
        if(!A.Vehicle.IsValid()||A.Parked)continue;
        const float Dist=FVector::Dist(Here,A.VehiclePoint());
        if(Dist>10000)continue;
        const float W=FMath::Square(1.f-Dist/10000.f);
        Density+=W;
        Centre+=W*(A.VehiclePoint()-Here).GetSafeNormal2D();
        if(Dist<5400)Nearby.Add(FCarSound{J,Dist});
    }
    Nearby.Sort([](const FCarSound& A,const FCarSound& B){return A.Distance<B.Distance;});
    for(int I=0;I<FMath::Min(6,Nearby.Num());++I)
    {
        const int J=Nearby[I].Id,Key=-100-J*2;
        const auto& A=Travellers[J];
        const float D=Nearby[I].Distance;
        auto& E=Sources.FindOrAdd(Key);
        const double Travel=FVector::Dist2D(E.Last,A.VehiclePoint());
        const bool Continuous=E.Stamp>0&&Travel<Elapsed*2200.&&Elapsed<.35f;
        const float SpeedRatio=Continuous?FMath::Clamp(float(Travel/(Elapsed*850)),0.f,1.f):0.f;
        const float Radial=Continuous?FMath::Clamp(float((E.Distance-D)/(Elapsed*34300.f)),-.055f,.055f):0.f;
        E.Last=A.VehiclePoint();E.Distance=D;E.Stamp=Now;
        const FVector Pos=A.VehiclePoint()+FVector(0,0,68);
        const float Screen=BlockedPath(Pos)?FMath::Max(.74f,Enclosure):Enclosure*.62f;
        if(Continuous&&E.Speed>.55f&&SpeedRatio<.08f&&Now>=E.BrakeAt&&D<2050)
        {
            E.BrakeAt=Now+4;
            E.Stalled=Now;
            CueAt(P,TEXT("Brake"),Pos,.29f);
        }
        if(SpeedRatio>.1f)E.Stalled=0;
        if(E.Stalled>0&&Now>E.Stalled+2.4)
        {
            E.Stalled=0;
            if(D<1650&&Now>HornAt&&FMath::FRand()<.19f)
            {
                HornAt=Now+18;
                CueAt(P,TEXT("Beep"),Pos,.39f);
            }
        }
        E.Speed=FMath::FInterpTo(E.Speed,SpeedRatio,Elapsed,5.f);
        const float V=E.Speed,Pitch=1.f/(1.f-Radial);
        Loop(Key,FString::Printf(TEXT("Motor%d"),J%4),Pos,.29f+.39f*V,(.68f+.57f*V)*Pitch,5500,Screen);
        if(I<3&&D<2650)
            Loop(Key-1,Wet>.35f?TEXT("Tread1"):TEXT("Tread0"),Pos,(.27f+.17f*Wet)*V,(.76f+.31f*V)*Pitch,3000,Screen);
    }
    if(!World.Driver.IsEmpty())
    {
        const float V=FMath::Min(1.f,float(FMath::Abs(CarSpeed)*.00052));
        Loop(-3,TEXT("Motor3"),World.CarPos+FVector(0,0,65),.32f,.63f+.75f*V,4200,0);
        Loop(-4,Wet>.35f?TEXT("Tread1"):TEXT("Tread0"),World.CarPos,.21f*V,.7f+.56f*V,2000,0);
    }
    StreetLevel=FMath::FInterpTo(StreetLevel,FMath::Min(1.f,Density*.31f),Elapsed,1.25f);
    StreetDirection=FMath::VInterpTo(StreetDirection,Centre.GetSafeNormal2D(),Elapsed,1.6f);
    Loop(-1,TEXT("Avenue"),Here+StreetDirection*245.,.21f*StreetLevel,.94f,4500,Enclosure);
    Loop(-2,TEXT("Vent"),Here,.032f*FMath::Max(0.f,Enclosure-.33f),.91f,1500,0);
    if(Now>=MurmurAt)
    {
        MurmurAt=Now+FMath::FRandRange(3.6f,10.f);
        auto Calm=[&](const FIslandLocal& L)
        {
            return World.Injuries.FindRef(L.Key)<100&&Fear.FindRef(L.Key)<=World.Time&&!World.Converted.Contains(L.Key);
        };
        const int Start=Locals.Num()?FMath::RandHelper(Locals.Num()):0;
        for(int I=0;I<Locals.Num();++I)
        {
            const auto& L=Locals[(Start+I)%Locals.Num()];
            if(!Calm(L)||FVector::DistSquared(Here,L.Feet)>2950.*2950.)continue;
            if(Locals.ContainsByPredicate([&](const FIslandLocal& B){
                return B.Key!=L.Key&&FVector::DistSquared(B.Feet,L.Feet)<385.*385.&&Calm(B)
                    &&!IslandMuffled(P,L.Feet+Head,B.Feet+Head);}))
            {
                CueAt(P,FString::Printf(TEXT("Talk%d"),FMath::RandRange(0,3)),L.Feet+Head,.16f);
                break;
            }
        }
    }
    const float Hour=FMath::Fmod(World.Time,86400.)/3600.;
    MixPlaces(P,Here,Now,Hour,Loop);
    const bool QuietZone=IslandMoods::SilentWildlife(Here);
    // Only the listener inside the audible perimeter keeps a loop alive.
    for(int Site=0;Site<2;++Site)
    {
        const bool Graves=Site==0;
        const FVector SiteCentre=Graves?FVector(-46000,132200,850):FVector(283400,69200,865);
        const double Distance=FVector::Dist(Here,SiteCentre);
        const int Channel=-5-Site;
        if(Distance>=5600.)continue;
        const float Night=FMath::Clamp(float(FMath::Abs(Hour-12.f)-5.f)*.5f,0.f,1.f);
        const float Proximity=1.f-FMath::SmoothStep(1250.f,5600.f,float(Distance));
        const FVector WindAt=Here+(SiteCentre-Here)*.125;
        Loop(Channel,Graves?TEXT("HollowPines"):TEXT("FlueDraft"),WindAt,
            Proximity*(.158f+.139f*Night+.051f*Wet),1.f-.092f*Night,4800,.4f*Enclosure);
        FEmitter* Bed=Sources.Find(Channel);
        if(!Bed||Distance>2150.||Now<Bed->CallAt)continue;
        if(Bed->CallAt==0.)
        {
            Bed->CallAt=Now+FMath::FRandRange(1.2f,3.3f);
            continue;
        }
        Bed->CallAt=Now+FMath::FRandRange(8.f,19.f)*(1.f-.35f*Night);
        const int Choice=(Bed->Frame+1+FMath::RandRange(0,1))%3;
        Bed->Frame=Choice;
        const TCHAR* Sounds[]={TEXT("GateKnock"),TEXT("Whisper0"),TEXT("Whisper1"),
                               TEXT("RustHinge"),TEXT("Clatter0"),TEXT("Clatter1")};
        const FVector Offset=Graves?(Choice?FVector(Choice==1?-660:560,280,0):FVector(0,-900,170)):
            (Choice?FVector(Choice==1?640:-730,-320,-70):FVector(-410,0,230));
        CueAt(P,Sounds[Site*3+Choice],SiteCentre+Offset,.35f+.23f*Night,1.f-.11f*Night);
    }
    if(Now>=RoomAt)
    {
        RoomAt=Now+FMath::FRandRange(6.f,14.f);
        if(Enclosure>.22f&&Hour>6&&Hour<22)
        {
            for(int J:NearbyRooms)
            {
                const auto& R=Rooms[J];
                const int Key=20000+J;
                if(!R.Figure||World.Injuries.FindRef(Key)>=100||World.Converted.Contains(Key)||Fear.FindRef(Key)>World.Time||
                   FVector::DistSquared(Here,R.Feet)>1220.*1220.||FMath::Abs(Here.Z-R.Feet.Z)>245)continue;
                const TCHAR* Name=!R.ActivitySound.IsEmpty()?*R.ActivitySound:
                    R.Village||R.Activity>=4?nullptr:
                    R.Role==2?TEXT("Crockery"):R.Role==5?TEXT("Tools"):
                    R.Role==1&&R.Appearance<0?TEXT("Keys"):nullptr;
                if(!Name)continue;
                CueAt(P,Name,R.Feet+FVector(0,0,96),.18f);
                break;
            }
        }
    }
    if(Now>=NatureAt)
    {
        NatureAt=Now+FMath::FRandRange(6.f,16.f);
        const FVector Dir=FRotator(0,FMath::FRandRange(-180.f,180.f),0).Vector();
        if(P.Atmosphere.Rain>.65f&&Now>ThunderAt)
        {
            ThunderAt=Now+FMath::FRandRange(43.f,115.f);
            CueAt(P,TEXT("Storm"),Here+Dir*710.+FVector(0,0,610),.39f);
        }
        else if(!QuietZone&&!Active.Contains(-5)&&!Active.Contains(-6)&&P.Atmosphere.Precip<.15f&&P.Atmosphere.Temperature>5&&Enclosure<.52f&&StreetLevel<.38f)
        {
            const FVector V=Here+Dir*FMath::FRandRange(470.f,1080.f);
            const int X=FMath::FloorToInt(V.X*.01+1024),Y=FMath::FloorToInt(V.Y*.01+1024);
            if(Cost&&X>=0&&X<4096&&Y>=0&&Y<4096&&(*Cost)[X+4096*Y]==4)
            {
                const bool Day=Hour>5&&Hour<19;
                CueAt(P,Day?FString::Printf(TEXT("Finch%d"),FMath::RandRange(0,2)):FString(TEXT("Chirps")),
                    V+FVector(0,0,Day?170:-90),Day?.135f:.11f);
            }
        }
    }

    for(int I=0;I<World.Wild.Num();++I)
    {
        const auto& Z=World.Wild[I];
        if(QuietZone||Z.HP<=0||Z.Kind<0||FVector::DistSquared(Here,Z.Position)>2700.*2700.)continue;
        auto& E=Sources.FindOrAdd(100000+I);
        const bool Alert=Z.Alert>World.Time;
        const double Moved=FVector::Dist2D(Z.Position,E.Last);
        const bool Fresh=!E.Stamp||Now-E.Stamp>.36||Moved>150;
        if(Fresh){E.Distance=0;E.CallAt=Now+FMath::FRandRange(.8f,4.f);}
        if(!Fresh&&Moved>.1&&(!Z.Resting||Alert))
        {
            E.Distance+=Moved;
            if(E.Distance>=(Alert?94:69))
            {
                E.Distance=0;
                if(Now>ScuffAt)
                {
                    ScuffAt=Now+.085;
                    CueAt(P,FString::Printf(TEXT("Scuff%d"),FMath::RandRange(0,2)),Z.Position+FVector(0,0,18),Alert?.29f:.19f);
                }
            }
        }
        if(Now>GrowlAt&&((!Fresh&&Alert&&!E.Chasing)||Now>E.CallAt))
        {
            E.CallAt=Now+FMath::FRandRange(6.f,16.f);GrowlAt=Now+1.8;
            CueAt(P,FString::Printf(TEXT("Growl%d"),Z.Kind),Z.Position+Head,Alert?.49f:Z.Resting?.14f:.24f,Alert?1.f:.85f);
        }
        E.Last=Z.Position;E.Stamp=Now;E.Chasing=Alert;
    }
    for(auto It=Sources.CreateIterator();It;++It)
    {
        if(It.Key()<0&&!Active.Contains(It.Key()))
        {
            if(auto* V=It.Value().Voice.Get())V->FadeOut(.32f,0);
            It.RemoveCurrent();
        }
        else if(It.Key()>=0&&Now-It.Value().Stamp>3)It.RemoveCurrent();
    }
}


