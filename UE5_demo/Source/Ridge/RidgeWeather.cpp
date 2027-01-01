#include "RidgeWeather.h"
#include "IslandClimate.h"
#include "Ridge.h"
#include "RidgeIsland.h"
#include "EngineUtils.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/WindDirectionalSourceComponent.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"

namespace RidgeSky
{
struct FFront { const TCHAR* Key; float Celsius,Cloud,Fog,Water,Direction; int32 Wind; };
constexpr FFront Fronts[]={
    {TEXT("Clear"),18,0,0,0,30,1}, {TEXT("Cloudy"),13,.54f,.08f,0,90,2},
    {TEXT("Fog"),7,.51f,.93f,0,110,0}, {TEXT("Drizzle"),12,.6f,.17f,.18f,125,1},
    {TEXT("Rain"),10,.75f,.25f,.5f,165,2}, {TEXT("Downpour"),8,1,.65f,1,215,4},
    {TEXT("Sleet"),.7f,.85f,.32f,.58f,270,2}, {TEXT("Flurries"),-3,.6f,.22f,.2f,300,1},
    {TEXT("Snow"),-6,.81f,.44f,.56f,335,2}, {TEXT("Blizzard"),-10,1,1.f,1,20,4},
    {TEXT("Heatwave"),39,.08f,.12f,0,65,1}, {TEXT("Hurricane"),22,1,.72f,1,145,5}
};
constexpr float Winds[]={0,2,5.5f,10,17,34};
constexpr int32 Route[]={0,1,3,4,5,4,2,6,7,8,9,8,7,2,1,0,10,1,4,11,5,2};
static_assert(UE_ARRAY_COUNT(Fronts)==FRidgeWeather::Count);
static_assert(UE_ARRAY_COUNT(Winds)==FRidgeWeather::WindCount);
}
void FRidgeWeather::Select(int32 Index)
{
    Front=FMath::Clamp(Index,0,int32(Count)-1);
    Elapsed=0;
}
void FRidgeWeather::Simulate(float Dt,float Altitude,bool Snap)
{
    using namespace RidgeSky;
    Clock+=Dt;
    if(Auto)
    {
        Elapsed+=Dt;
        while(Elapsed>=210.f)
        {
            Elapsed-=210.f;
            RouteIndex=(RouteIndex+1)%UE_ARRAY_COUNT(Route);
            Front=Route[RouteIndex];
        }
    }
    const auto& F=Fronts[Front];
    auto Move=[&](float& V,float Target,float Rate){V=Snap?Target:FMath::FInterpConstantTo(V,Target,Dt,Rate);};
    const float Daily=FMath::Cos((Hour-15.f)*PI/12.f);
    const float Swing=Front==6?.45f:(Front>=7?1.8f:3.2f);
    Move(Temperature,F.Celsius+Offset+Daily*Swing-.0065f*FMath::Max(0.f,Altitude),1.45f);
    Move(Cloud,F.Cloud,.12f);Move(Fog,F.Fog,.09f);Move(Precip,F.Water,.13f);
    const float Liquid=FMath::SmoothStep(-.7f,2.1f,Temperature);
    Rain=Precip*Liquid;Snow=Precip-Rain;
    const float Thaw=FMath::Max(Temperature,0.f);
    Frost=FMath::Clamp(Frost+Dt*(Snow*.026f-Thaw*.002f-Rain*.014f),0.f,1.f);
    Wet=FMath::Clamp(Wet+Dt*(Rain*.078f+Frost*Thaw*.003f-(1-Cloud)*.012f-.002f),0.f,1.f);
    Move(MeanWind,Winds[WindOverride<0?F.Wind:WindOverride],2.8f);
    Heading=Snap?F.Direction:FMath::FixedTurn(Heading,F.Direction,Dt*18.f);
    Speed=MeanWind*(1.f+.134f*FMath::Sin(Clock*1.57f)+.075f*FMath::Sin(Clock*3.72f));
    Drift=FRotator(0,Heading+8.f*FMath::Sin(Clock*.51f),0).Vector()*(100.f*Speed);
    Travel+=Drift*Dt;
}
FString FRidgeWeather::Name() const
{
    if(Front==10)return TEXT("HEATWAVE");
    if(Front==11)return TEXT("HURRICANE");
    if(Precip<.025f&&Fog<=.58f&&Speed>=7.f)return TEXT("WINDY");
    if(Precip<.025f)return Fog>.58f?TEXT("FOG"):(Cloud>.31f?TEXT("CLOUDY"):TEXT("CLEAR"));
    if(Rain>.1f*Precip && Snow>.1f*Precip)return TEXT("SLEET");
    if(Snow>Rain)return Precip<.33f?TEXT("LIGHT SNOW"):(Precip<.75f?TEXT("SNOW"):(Speed>12?TEXT("BLIZZARD"):TEXT("HEAVY SNOW")));
    return Precip<.33f?TEXT("DRIZZLE"):(Precip<.75f?TEXT("RAIN"):TEXT("DOWNPOUR"));
}
FString FRidgeWeather::WindText() const
{
    static const TCHAR* Dir[]={TEXT("N"),TEXT("NE"),TEXT("E"),TEXT("SE"),TEXT("S"),TEXT("SW"),TEXT("W"),TEXT("NW")};
    const int32 I=FMath::RoundToInt(FRotator::ClampAxis(Drift.Rotation().Yaw+180.f)/45.f)%8;
    return FString::Printf(TEXT("%s  %.1f m/s"),Speed<.05f?TEXT("CALM"):Dir[I],Speed);
}
void FRidgeWeather::Start(ARidgePawn& Pawn,bool Coast)
{
    Ready=true;
    BaseFriction=Pawn.GetCharacterMovement()->GroundFriction;
    UWorld* W=Pawn.GetWorld();
    if(!Coast)
    {
        for(TActorIterator<ADirectionalLight> It(W);It;++It)Sun=It->FindComponentByClass<UDirectionalLightComponent>();
        for(TActorIterator<ASkyLight> It(W);It;++It)Sky=It->FindComponentByClass<USkyLightComponent>();
        for(TActorIterator<AExponentialHeightFog> It(W);It;++It)Haze=It->FindComponentByClass<UExponentialHeightFogComponent>();
        if(Sun.IsValid())SunBase=Sun->Intensity;
        if(Sky.IsValid())SkyBase=Sky->Intensity;
        if(Haze.IsValid()){FogBase=Haze->FogDensity;Haze->SetMobility(EComponentMobility::Movable);}
    }
    auto* Wind=NewObject<UWindDirectionalSourceComponent>(&Pawn);
    Wind->SetMobility(EComponentMobility::Movable);Wind->RegisterComponent();Air=Wind;
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Pawn);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);Mesh->SetCastShadow(false);
    Mesh->SetGenerateOverlapEvents(false);Mesh->RegisterComponent();Particles=Mesh;
    Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/M_RainFX.M_RainFX")));
    Mesh->SetMaterial(1,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Cape/M_Cove.M_Cove")));
    FString Key;
    if(FParse::Value(FCommandLine::Get(),TEXT("Weather="),Key))
        for(int32 I=0;I<Count;++I)if(Key.Equals(RidgeSky::Fronts[I].Key,ESearchCase::IgnoreCase)){Select(I);Auto=false;break;}
    int32 Level=-1;
    if(FParse::Value(FCommandLine::Get(),TEXT("WindLevel="),Level))WindOverride=FMath::Clamp(Level,0,int32(WindCount)-1);
    Simulate(0,Pawn.GetActorLocation().Z*.01f,true);
}
void FRidgeWeather::Regional(const FVector& Metres,double Seconds,int32 Seed,float Delta)
{
    const auto Local=IslandClimate::At(Metres,Seconds,Seed);
    Front=Local.Front();
    Clock+=Delta;
    Temperature=Local.Celsius+Offset;
    Cloud=Local.Cloud;
    Fog=Local.Fog;
    Rain=Local.Rain;
    Snow=Local.Snow;
    Precip=Rain+Snow;
    if(SurfaceSeed!=Seed||Seconds<SurfaceAt||Seconds-SurfaceAt>=6.||
       FVector::DistSquared(SurfacePoint,Metres)>36.)
    {
        const auto Layer=IslandClimate::Ground(Metres,Seconds,Seed);
        SurfaceAt=Seconds;
        SurfacePoint=Metres;
        SurfaceSeed=Seed;
        Frost=Layer.Mask();
        SnowDepthCm=Layer.DepthCm;
        Wet=Layer.Water;
    }
    MeanWind=WindOverride<0?Local.Wind:RidgeSky::Winds[WindOverride];
    Heading=Local.Azimuth;
    Speed=MeanWind*(1.f+.1f*FMath::Sin(Clock*1.57f));
    Drift=FRotator(0,Heading+8.f*FMath::Sin(Clock*.51f),0).Vector()*(100.f*Speed);
    Travel+=Drift*Delta;
}
void FRidgeWeather::Advance(ARidgePawn& Pawn,APlayerController& PC,float Dt,bool Coast,float LocalHour)
{
    Hour=Coast?LocalHour:FMath::Fmod(8.f+Clock/100.f,24.f);
    if(!Ready)Start(Pawn,Coast);
    if(!Pawn.Lan.Playing)
    {
    if(PC.WasInputKeyJustPressed(EKeys::Y)){Auto=false;Select((Front+1)%Count);}
    if(PC.WasInputKeyJustPressed(EKeys::U))WindOverride=(WindOverride+2)%(WindCount+1)-1;
    if(PC.WasInputKeyJustPressed(EKeys::I))
    {
        Auto=true;WindOverride=-1;Offset=0;Elapsed=0;
        for(int32 I=0;I<int32(UE_ARRAY_COUNT(RidgeSky::Route));++I)if(RidgeSky::Route[I]==Front){RouteIndex=I;break;}
    }
    if(PC.WasInputKeyJustPressed(EKeys::O))Visible=!Visible;
    if(PC.WasInputKeyJustPressed(EKeys::L))Offset=FMath::Min(30.f,Offset+2.f);
    }
    FVector Eye;FRotator View;Pawn.GetActorEyesViewPoint(Eye,View);
    if(Coast&&Pawn.Lan.Playing&&Auto)
        Regional(Eye*.01,Pawn.Lan.World.Time,Pawn.Lan.World.Seed,Dt);
    else
    {
        Simulate(Dt,Eye.Z*.01f);
        SurfaceSeed=-1;
        SnowDepthCm=Frost*12.f;
    }
    if(!Coast)
    {
        if(Sun.IsValid())Sun->SetIntensity(SunBase*(1-.91f*Cloud));
        if(Sky.IsValid())Sky->SetIntensity(SkyBase*(1-.28f*Cloud));
        if(Haze.IsValid())Haze->SetFogDensity(FogBase+.37f*Fog+.05f*Precip+.51f*Snow*Snow+.09f*Rain*Rain);
    }
    Probe-=Dt;
    if(Probe<=0 || FVector::DistSquared(Eye,LastProbe)>10000.)
    {
        LastProbe=Eye;Probe=.12f;
        FCollisionQueryParams Query(NAME_None,true,&Pawn);
        Covered=(Pawn.Island.IsValid()&&Pawn.Island->BelowStreet())||
            Pawn.GetWorld()->LineTraceTestByChannel(Eye,Eye+FVector(0,0,8000),ECC_Visibility,Query);
        if(Air.IsValid())
        {
            Air->SetWorldRotation(Drift.Rotation());Air->SetSpeed(Speed/10.f);Air->SetStrength(Speed/17.f);
        }
    }
    Pawn.GetCharacterMovement()->GroundFriction=BaseFriction*(Covered?1.f:1-.38f*Wet-.27f*Frost);
    ParticleClock-=Dt;
    if(Particles.IsValid() && (ParticleClock<=0 || Covered || Precip<.015f))
    {
        ParticleClock=1.f/60.f;
        DrawPrecipitation(Pawn,Eye,View);
    }
}
void FRidgeWeather::DrawPrecipitation(ARidgePawn& Pawn,const FVector& Eye,const FRotator& View)
{
    auto* Mesh=Particles.Get();
    Mesh->SetVisibility(!Covered && Precip>=.015f);
    if(Covered || Precip<.015f)return;
    Mesh->SetWorldLocation(Eye);
    const FRotationMatrix M(View);
    const FVector Right=M.GetUnitAxis(EAxis::Y),Up=M.GetUnitAxis(EAxis::Z),Forward=View.Vector();
    auto Wrap=[](double X,double Span){return X-Span*FMath::FloorToDouble(X/Span+.5);};
    for(int32 Type=0;Type<2;++Type)
    {
        const bool Flake=Type==1;
        const int32 CountHere=FMath::RoundToInt(FMath::Clamp(Flake?Snow:Rain,0.f,1.f)*(Flake?6100:5700));
        if(!CountHere){if(Mesh->GetProcMeshSection(Type)&&Mesh->GetProcMeshSection(Type)->ProcVertexBuffer.Num())Mesh->ClearMeshSection(Type);continue;}
        auto& V=Vertices;auto& N=Normals;auto& Tri=Indices;auto& Colors=Shades;
        V.Reset();N.Reset();Tri.Reset();Colors.Reset();
        const int32 VertexCapacity=CountHere*(Flake?6:4);
        V.Reserve(VertexCapacity);N.Reserve(VertexCapacity);Colors.Reserve(VertexCapacity);Tri.Reserve(CountHere*(Flake?24:12));
        auto& Pool=Samples[Type];
        if(Pool.IsEmpty())
        {
            FRandomStream R(Flake?152:821);
            Pool.SetNumUninitialized(Flake?6100:5700);
            for(auto& Sample:Pool)
                Sample={R.FRand()*6.28,R.FRand(),R.FRand()*1800,R.FRand()*1800,R.FRand()*1200};
        }
        for(int32 J=0;J<CountHere;++J)
        {
            const auto& Sample=Pool[J];
            const double Seed=Sample.Phase,Size=Sample.Scale;
            const double X=Sample.X,Y=Sample.Y,Z=Sample.Z;
            const double Fall=Flake?87+Size*117:1070+Size*370;
            const double Motion=Flake?FMath::Sin(Clock*2.7+Seed)*19:0;
            const FVector P(Wrap(X+Travel.X+Motion-Eye.X,1800),Wrap(Y+Travel.Y+Motion*.57-Eye.Y,1800),Wrap(Z-Clock*Fall-Eye.Z,1200));
            if((P|Forward)<96. || P.SizeSquared()>850000.)continue;
            const int32 K=V.Num();
            if(Flake)
            {
                const float Radius=(.59f+Size*1.27f)*FMath::Clamp(float((P|Forward)/240.),.39f,1.f);
                const float Rotation=Seed+Clock*(1.5f+Size);
                const FVector A=(Right*FMath::Cos(Rotation)+Up*FMath::Sin(Rotation))*Radius;
                const FVector B=(Up*FMath::Cos(Rotation)-Right*FMath::Sin(Rotation))*Radius*(.71f+.24f*FMath::Sin(Seed+Clock*3));
                V.Append({P+A,P+A*.48+B*.93,P-A*.56+B*.79,P-A*.89,P-A*.33-B,P+A*.68-B*.76});
                const float Shade=.125f+.19f*Size;
                for(int I=0;I<6;++I){N.Add(-Forward);Colors.Emplace(.86f*Shade,.94f*Shade,Shade);}
                for(int I=1;I<=4;++I)Tri.Append({K,K+I,K+I+1,K+I+1,K+I,K});
                continue;
            }
            else
            {
                const FVector Tail=(FVector(0,0,Fall)-Drift)*(.012+.008*Size);
                const FVector Side=FVector::CrossProduct(Tail,Forward).GetSafeNormal()*(.38+.32*Size);
                V.Append({P+Side,P+Tail,P-Side,P-Tail*.34});
            }
            Tri.Append({K,K+1,K+2,K,K+2,K+3,K+2,K+1,K,K+3,K+2,K});
            for(int I=0;I<4;++I)
            {
                N.Add(-Forward);Colors.Emplace(.73f,.81f,.92f);
            }
        }
        if(V.IsEmpty())Mesh->ClearMeshSection(Type);
        else Mesh->CreateMeshSection_LinearColor(Type,V,Tri,N,{},Colors,{},false,false);
    }
}
