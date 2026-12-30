#include "RidgeIsland.h"
#include "Ridge.h"
#include "Lanwan.h"
#include "MediaPlayer.h"
#include "MediaSoundComponent.h"
#include "MediaTexture.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"

namespace Broadcast
{
static UProceduralMeshComponent* NewPanel(ARidgeIsland* Island,UMaterialInstanceDynamic* Signal)
{
    auto* Panel=NewObject<UProceduralMeshComponent>(Island);
    Panel->SetMobility(EComponentMobility::Movable);
    Panel->SetCastShadow(false);
    Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Panel->SetCanEverAffectNavigation(false);
    Panel->SetupAttachment(Island->GetRootComponent());
    Panel->SetMaterial(0,Signal);
    Panel->SetVisibility(false);
    Panel->RegisterComponent();
    return Panel;
}

static void FitPicture(UProceduralMeshComponent* Panel,UMaterialInstanceDynamic* Signal,
    const FVector& Centre,float Heading,float Width,double Ratio)
{
    // Fit the whole programme inside the 16:9 bezel, including portrait footage.
    const double Y=Width*.5*FMath::Min(1.,Ratio*9./16.);
    const double Z=Y/Ratio;
    TArray<FVector> Corners={{0,-Y,-Z},{0,Y,-Z},{0,Y,Z},{0,-Y,Z}};
    const TArray<FVector2D> UV={{0,1},{1,1},{1,0},{0,0}};
    TArray<FVector> Normals;
    TArray<FProcMeshTangent> Tangents;
    TArray<FColor> Colours;
    Normals.Init(-FVector::ForwardVector,4);
    Tangents.Init(FProcMeshTangent(FVector::RightVector,false),4);
    Colours.Init(FColor::White,4);
    const FRotator Angle(0.,Heading,0.);
    Panel->SetVisibility(false);
    Panel->SetWorldLocationAndRotation(Centre-Angle.Vector()*.285,Angle);
    Panel->CreateMeshSection(0,Corners,{0,1,2,0,2,3},Normals,UV,{},UV,{},Colours,Tangents,false);
    Panel->SetMaterial(0,Signal);
}
}

// The catalogue contains only safe basenames, in programme order. Keep
// continuation parts adjacent. Missing files are a per-set failure only.
void ARidgeIsland::ScanChannels()
{
    KnownStations=true;
    const FString Root=FPaths::ProjectContentDir()/TEXT("Broadcast");
    TArray<FString> Rows;
    if(!FFileHelper::LoadFileToStringArray(Rows,*(Root/TEXT("Programme.tsv")))||Rows.Num()>4096)return;
    for(const auto& Row:Rows)
    {
        TArray<FString> Fields;
        if(Row.ParseIntoArray(Fields,TEXT("\t"))!=5)continue;
        const auto& ClipName=Fields[0];
        if(!ClipName.EndsWith(TEXT(".mp4"))||ClipName.Len()>70||ClipName.Len()<5||
            ClipName.Contains(TEXT(".."))||ClipName.Contains(TEXT("/"))||
            ClipName.Contains(TEXT("\\"))||ClipName.Contains(TEXT(":")))continue;
        FProgramme Show;
        Show.Width=FCString::Atoi(*Fields[1]);
        Show.Height=FCString::Atoi(*Fields[2]);
        Show.Continuation=Fields[3]==TEXT("1");
        Show.Audio=Fields[4]==TEXT("1");
        if(Show.Width<48||Show.Width>4096||Show.Height<48||Show.Height>4096||
           (Show.Continuation&&Listings.IsEmpty()))continue;
        Show.File=FPaths::ConvertRelativePathToFull(Root/ClipName);
#if PLATFORM_LINUX
        // The installed Linux engine does not ship an H.264 decoder.
        // Its VPx plugin reads the compact WebM version of the same part.
        const FString Proxy=FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir()/
            TEXT("TelevisionLinux")/FPaths::ChangeExtension(ClipName,TEXT("webm")));
        if(IFileManager::Get().FileExists(*Proxy))Show.File=Proxy;
#endif
        Listings.Add(MoveTemp(Show));
    }
    UE_LOG(LogTemp,Display,TEXT("ISLAND television schedule clips=%d"),Listings.Num());
}

void ARidgeIsland::CloseTuner()
{
    if(Speakers){Speakers->SetVolumeMultiplier(0.f);Speakers->Stop();}
    if(Tuner)Tuner->Close();
    if(PanelMesh)PanelMesh->SetVisibility(false);
    Household=-1;
    Channel=-1;
    Tuned=false;
}

void ARidgeIsland::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    EnableVeil(false);
    StopDisplays();
    if(CityTexture)CityTexture->SetMediaPlayer(nullptr);
    CloseTuner();
    if(Speakers)Speakers->SetMediaPlayer(nullptr);
    if(Picture)Picture->SetMediaPlayer(nullptr);
    Super::EndPlay(EndPlayReason);
}

bool ARidgeIsland::ShowProgramme(const FHomeTelevision& Set)
{
    if(!Listings.IsValidIndex(Channel))return false;
    const FProgramme& Show=Listings[Channel];
    const int64 Size=IFileManager::Get().FileSize(*Show.File);
    if(Size<=8||Size>=50000000)return false;
    if(!Tuner)
    {
        auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Weathered/M_Broadcast.M_Broadcast"));
        if(!Material)return false;
        Tuner=NewObject<UMediaPlayer>(this);
        Tuner->SetDesiredPlayerName(FName(TEXT("ElectraPlayer")));
        Tuner->PlayOnOpen=true;
        Tuner->SetLooping(false);
        Picture=NewObject<UMediaTexture>(this);
        Picture->NewStyleOutput=true;
        Picture->AutoClear=true;
        Picture->SetMediaPlayer(Tuner);
        Picture->UpdateResource();
        Phosphor=UMaterialInstanceDynamic::Create(Material,this);
        Phosphor->SetTextureParameterValue(TEXT("Programme"),Picture);
        PanelMesh=Broadcast::NewPanel(this,Phosphor);
        if(GetWorld()->AllowAudioPlayback())
        {
            Speakers=NewObject<UMediaSoundComponent>(this);
            Speakers->SetAutoActivate(false);
            Speakers->SetupAttachment(RootComponent);
            Speakers->SetMediaPlayer(Tuner);
            Speakers->RegisterComponent();
            Speakers->SetVolumeMultiplier(0.f);
        }
    }
    Broadcast::FitPicture(PanelMesh,Phosphor,Set.Screen,Set.Heading,Set.Width,double(Show.Width)/Show.Height);
    if(Speakers)
    {
        Speakers->SetWorldLocation(Set.Screen);
        Speakers->SetVolumeMultiplier(0.f);
        if(Show.Audio)Speakers->Start();
        else Speakers->Stop();
    }
    Tuned=false;
    TuningAt=Age;
    return Tuner->OpenFile(Show.File);
}

void ARidgeIsland::TuneIn(const FHomeTelevision* Set,int32 Viewer,int32 DayIndex,bool ClearSound)
{
    if(!Set||!Walker.IsValid()||BelowStreet()||!FApp::CanEverRender())
    {
        if(Household>=0)CloseTuner();
        return;
    }
    if(!KnownStations)ScanChannels();
    if(Listings.IsEmpty()||Age<QuietUntil)return;
    const bool Changed=Household!=Viewer;
    if(Changed)
    {
        CloseTuner();
        Household=Viewer;
        const uint32 Mix=HashCombineFast(GetTypeHash(Viewer),GetTypeHash(DayIndex));
        Channel=int32(Mix%uint32(Listings.Num()));
        while(Channel>0&&Listings[Channel].Continuation)--Channel;
        BadChannels=0;
    }
    else if(Tuner&&Tuner->IsPlaying())
    {
        if(!Tuned&&Tuner->GetTime().GetTicks()>0)
        {
            BadChannels=0;
            PanelMesh->SetVisibility(true);
            Tuned=true;
            UE_LOG(LogTemp,Verbose,TEXT("ISLAND TV playing %s at %s"),*FPaths::GetCleanFilename(Listings[Channel].File),*Set->Screen.ToString());
        }
        if(Speakers&&Listings[Channel].Audio)
        {
            const float D=float(FVector::Dist(Walker->GetActorLocation(),Set->Screen));
            const float Gain=(1.f-FMath::SmoothStep(140.f,870.f,D))*.225f;
            Speakers->SetVolumeMultiplier(ClearSound?Gain:0.f);
        }
        if(Tuned||Age<TuningAt+8.f)return;
    }
    else if(Tuner&&!Tuned&&Age<TuningAt+8.f&&(!Tuner->HasError()||Age<TuningAt+.5f))return;
    if(!Changed)
    {
        if(!Tuned)++BadChannels;
        Channel=(Channel+1)%Listings.Num();
    }
    for(int32 Attempt=0;Attempt<Listings.Num()&&BadChannels<4;++Attempt)
    {
        if(ShowProgramme(*Set))return;
        ++BadChannels;
        Channel=(Channel+1)%Listings.Num();
    }
    CloseTuner();
    QuietUntil=Age+30.f;
}

// The screen geometry can stream without video support. Only pair the
// feed with brackets from the same island packet and the active layout.
void ARidgeIsland::ReadDisplays(const FString& Root)
{
    StopDisplays();
    Displays.Reset();
    TArray<uint8> Data;
    const FString File=Root/TEXT("Weathered/Displays.rdg");
    if(!FFileHelper::LoadFileToArray(Data,*File)||Data.Num()<16)return;
    FMemoryReader Reader(Data);
    int32 Version=0,Count=0;
    uint32 SurveyCrc=0,PayloadCrc=0;
    Reader<<Version<<SurveyCrc<<PayloadCrc<<Count;
    if((Version!=16001&&Version!=16002)||SurveyCrc!=RegionCheck||Count<1||Count>96||Data.Num()!=16+Count*24||
       FCrc::MemCrc32(Data.GetData()+16,Data.Num()-16)!=PayloadCrc)return;
    for(int32 Index=0;Index<Count;++Index)
    {
        int32 Mask=0;
        FVector3f Point;
        FStreetDisplay Screen;
        Reader<<Mask<<Point.X<<Point.Y<<Point.Z<<Screen.Heading<<Screen.Width;
        Screen.Auditorium=Version>=16002&&(Mask&8)!=0;
        if(Screen.Auditorium)Mask&=~8;
        const float ShortestPanel=Screen.Auditorium?380.f:600.f;
        if(Reader.IsError()||Mask<1||Mask>7||!(Mask&RegionSurvey)||Point.ContainsNaN()||
           !FMath::IsFinite(Screen.Heading)||!(Screen.Width>=ShortestPanel&&Screen.Width<=2400.f))continue;
        Screen.Centre=FVector(Point);
        Screen.Frontage=FRotator(0.,Screen.Heading-90.,0.).Vector();
        Displays.Add(Screen);
    }
    UE_LOG(LogTemp,Display,TEXT("ISLAND public screens=%d survey=%d"),Displays.Num(),RegionSurvey);
}

FVector ARidgeIsland::PlazaTreePosition(const FVector& SurveyPosition) const
{
    // The survey separates each tree into a timber trunk, branches,
    // crown clusters and ground cover. Move the entire planting pit,
    // keeping the authored offsets and leaving adjacent streets intact.
    for(const auto& Screen:Displays)
    {
        if(Screen.Auditorium)continue;
        const FVector Delta=SurveyPosition-Screen.Centre*.01;
        if(Delta.SizeSquared2D()>125.||Delta.Z < -9.2||Delta.Z > 1.)continue;
        const FVector& Across=Screen.Frontage;
        const double Along=FVector::DotProduct(Delta,Across);
        const double Lateral=FMath::Abs(Along)-6.;
        const double Depth=Delta.Y*Across.X-Delta.X*Across.Y+4.937;
        if(Lateral*Lateral+Depth*Depth<4.84)
            return SurveyPosition+Across*(Along<0.?-5.294:5.294);
    }
    return SurveyPosition;
}

void ARidgeIsland::StopDisplays()
{
    if(CityPlayer)CityPlayer->Close();
    for(auto& Component:DisplayPanels)Component->SetVisibility(false);
    VisibleDisplays.Reset();
    CityPlaying=false;
    CityClip=-1;
    CitySkips=0;
}

void ARidgeIsland::AimDisplays()
{
    if(!Listings.IsValidIndex(CityClip)||!CitySignal)return;
    const auto& Show=Listings[CityClip];
    for(int32 I=0;I<VisibleDisplays.Num();++I)
    {
        if(!DisplayPanels.IsValidIndex(I))DisplayPanels.Add(Broadcast::NewPanel(this,CitySignal));
        const auto& Screen=Displays[VisibleDisplays[I]];
        auto* OutputSignal=Screen.Auditorium&&ProjectorSignal?ProjectorSignal.Get():CitySignal.Get();
        Broadcast::FitPicture(DisplayPanels[I],OutputSignal,Screen.Centre,Screen.Heading,
                              Screen.Width,double(Show.Width)/Show.Height);
        DisplayPanels[I]->SetVisibility(CityPlaying);
    }
    for(int32 I=VisibleDisplays.Num();I<DisplayPanels.Num();++I)DisplayPanels[I]->SetVisibility(false);
}

void ARidgeIsland::UpdateDisplays()
{
    if(Displays.IsEmpty()||!Walker.IsValid()||!FApp::CanEverRender()||Age<CityRetry)return;
    if(BelowStreet())
    {
        if(CityClip>=0)StopDisplays();
        return;
    }
    if(Age>=NextDisplayCheck)
    {
        NextDisplayCheck=Age+.2f;
        const FVector Eye=Walker->GetPawnViewLocation();
        TArray<int32> InRange;
        for(int32 J=0;J<Displays.Num();++J)
        {
            const auto& Screen=Displays[J];
            const FVector ToScreen=Screen.Centre-Eye;
            if(ToScreen.SizeSquared()>FMath::Square(Screen.Auditorium?2450.:15300.))continue;
            if(FVector::DotProduct(FRotator(0.,Screen.Heading,0.).Vector(),ToScreen)<5.)continue;
            InRange.Add(J);
        }
        if(InRange.IsEmpty())
        {
            if(CityClip>=0)StopDisplays();
            return;
        }
        if(VisibleDisplays!=InRange)
        {
            VisibleDisplays=MoveTemp(InRange);
            AimDisplays();
        }
    }
    if(VisibleDisplays.IsEmpty())return;
    if(!KnownStations)ScanChannels();
    if(Listings.IsEmpty())return;
    if(!CityPlayer)
    {
        auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Weathered/M_Broadcast.M_Broadcast"));
        if(!Material){CityRetry=Age+60.f;return;}
        CityPlayer=NewObject<UMediaPlayer>(this);
        CityPlayer->SetDesiredPlayerName(FName(TEXT("ElectraPlayer")));
        CityPlayer->PlayOnOpen=true;
        CityPlayer->SetLooping(false);
        CityTexture=NewObject<UMediaTexture>(this);
        CityTexture->NewStyleOutput=true;
        CityTexture->AutoClear=true;
        CityTexture->SetMediaPlayer(CityPlayer);
        CityTexture->UpdateResource();
        CitySignal=UMaterialInstanceDynamic::Create(Material,this);
        CitySignal->SetTextureParameterValue(TEXT("Programme"),CityTexture);
        // A dark interior needs a lower white point than the signs in
        // full sun. Both panels can use one decoded public programme.
        ProjectorSignal=UMaterialInstanceDynamic::Create(Material,this);
        ProjectorSignal->SetTextureParameterValue(TEXT("Programme"),CityTexture);
        ProjectorSignal->SetScalarParameterValue(TEXT("Power"),.416f);
    }

    if(CityClip>=0)
    {
        if(CityPlayer->IsPlaying())
        {
            if(CityPlaying)return;
            if(CityPlayer->GetTime().GetTicks()>0)
            {
                CityPlaying=true;
                CitySkips=0;
                for(int32 I=0;I<VisibleDisplays.Num();++I)DisplayPanels[I]->SetVisibility(true);
                UE_LOG(LogTemp,Verbose,TEXT("ISLAND public screen playing %s displays=%d"),
                    *FPaths::GetCleanFilename(Listings[CityClip].File),VisibleDisplays.Num());
                return;
            }
        }
        if(!CityPlaying&&Age-CityOpened<8.f&&(!CityPlayer->HasError()||Age-CityOpened<.5f))return;
        if(!CityPlaying)++CitySkips;
        CityPlaying=false;
        for(auto& Component:DisplayPanels)Component->SetVisibility(false);
    }
    else
    {
        const uint32 Mix=HashCombineFast(GetTypeHash(VisibleDisplays[0]),GetTypeHash(int32(Hour*2.f)));
        CityClip=int32(Mix%uint32(Listings.Num()))-1;
        while(CityClip>=0&&Listings[CityClip+1].Continuation)--CityClip;
    }

    // Select wide public programming. A household's personal files never
    // appear in public. There is no media sound component for the street.
    for(int32 Attempt=0;Attempt<Listings.Num()&&CitySkips<5;++Attempt)
    {
        CityClip=(CityClip+1)%Listings.Num();
        const auto& Show=Listings[CityClip];
        if(Show.Audio||Show.Width*10<Show.Height*13||
           FPaths::GetCleanFilename(Show.File).StartsWith(TEXT("Local-")))continue;
        const int64 BytesOnDisk=IFileManager::Get().FileSize(*Show.File);
        if(BytesOnDisk<9||BytesOnDisk>=50000000)continue;
        if(CityPlayer->OpenFile(Show.File))
        {
            CityOpened=Age;
            AimDisplays();
            return;
        }
        ++CitySkips;
    }
    StopDisplays();
    CityRetry=Age+30.f;
}
