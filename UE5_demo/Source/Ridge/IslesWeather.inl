namespace Isles
{
    static UTexture2D* Blanket(int32 Size)
    {
        auto* Image=UTexture2D::CreateTransient(Size,Size,PF_B8G8R8A8);
        if(!Image)return nullptr;
        Image->SRGB=false;
        Image->NeverStream=true;
        Image->AddressX=TA_Clamp;Image->AddressY=TA_Clamp;
        Image->Filter=TF_Bilinear;
        auto& Bulk=Image->GetPlatformData()->Mips[0].BulkData;
        void* Pixels=Bulk.Lock(LOCK_READ_WRITE);
        FMemory::Memzero(Pixels,Size*Size*4);
        Bulk.Unlock();
        Image->UpdateResource();
        return Image;
    }

    static void Upload(UTexture2D* Image,TArray<FColor>&& Field,int32 Size)
    {
        if(!Image||!Image->GetResource()||Field.Num()!=Size*Size)return;
        FUpdateTextureRegion2D* Bounds=new FUpdateTextureRegion2D(0,0,0,0,Size,Size);
        auto* Storage=new TArray<FColor>(MoveTemp(Field));
        Image->UpdateTextureRegions(0,1,Bounds,uint32(Size)*4u,4u,reinterpret_cast<uint8*>(Storage->GetData()),
            [Storage](uint8*,const FUpdateTextureRegion2D* Area){delete Storage;delete Area;});
    }

    static TArray<FColor> Accumulate(const TArray<FVector>& Sites,double Seconds,int32 Seed)
    {
        TArray<FColor> Cover;
        Cover.Reserve(Sites.Num());
        for(const auto& Place:Sites)
        {
            const auto Sunny=IslandClimate::Ground(Place,Seconds,Seed,1.42f);
            const auto Shady=Place.Y< -450.?IslandClimate::Ground(Place,Seconds,Seed,.31f):Sunny;
            Cover.Emplace(uint8(Sunny.DepthCm*6.375f),uint8(Sunny.Water*255.f),uint8(Shady.DepthCm*6.375f),255);
        }
        return Cover;
    }
}

void ARidgeIsland::PrepareCoastMaterials()
{
    SnowCover=Isles::Blanket(Isles::ClimateSide);
    SnowPrints=Isles::Blanket(Isles::PrintSide);
    static const struct FOuterSurface {int32 Slot;const TCHAR* Name;int32 Base;} Table[]={
#define FI(SLOT, TITLE, PARENT, MAP, SCALE, BUMP, METAL) {SLOT,TEXT(#TITLE),PARENT},
#include "IslesFinishes.inl"
#undef FI
    };
    int32 Valid=0;
    for(const auto& Entry:Table)
    {
        Surfaces[Entry.Slot]=Surfaces[Entry.Base];
        const auto Ref=FString::Printf(TEXT("/Game/Weathered/Isles/M_%s.M_%s"),Entry.Name,Entry.Name);
        if(auto* Parent=LoadObject<UMaterialInterface>(nullptr,*Ref))
        {
            auto* Layer=UMaterialInstanceDynamic::Create(Parent,this);
            if(SnowCover)Layer->SetTextureParameterValue(TEXT("Coverage"),SnowCover);
            if(SnowPrints)Layer->SetTextureParameterValue(TEXT("Footprints"),SnowPrints);
            IslandFinishes.Add(Entry.Slot,Layer);
            ++Valid;
        }
    }
    TArray<uint8> PNG;
    if(FFileHelper::LoadFileToArray(PNG,*(Isles::Root()/TEXT("World.png"))))
    {
        FiveRelief=FImageUtils::ImportBufferAsTexture2D(PNG);
        if(FiveRelief)
        {
            FiveRelief->AddressX=TA_Clamp;
            FiveRelief->AddressY=TA_Clamp;
            FiveRelief->Filter=TF_Bilinear;
            FiveRelief->UpdateResource();
        }
    }
    PNG.Reset();
    if(FFileHelper::LoadFileToArray(PNG,*(Isles::Root()/TEXT("Signs.png"))))
    {
        if(auto* Sheet=FImageUtils::ImportBufferAsTexture2D(PNG))
        {
            auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
            if(Parent)
            {
                auto* Lettering=UMaterialInstanceDynamic::Create(Parent,this);
                Lettering->SetTextureParameterValue(TEXT("Albedo"),Sheet);
                IslandFinishes.Add(Isles::Inscription,Lettering);
            }
        }
    }
    // A car follows the same moving weather field as the road below it.
    // Keep the old metal finish available with pre-extension content.
    if(FPackageName::DoesPackageExist(TEXT("/Game/Weathered/Isles/M_Touring")))
    {
        if(auto* CoatParent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Weathered/Isles/M_Touring.M_Touring")))
        {
            auto* Enamel=UMaterialInstanceDynamic::Create(CoatParent,this);
            if(SnowCover)Enamel->SetTextureParameterValue(TEXT("Coverage"),SnowCover);
            IslandFinishes.Add(Isles::CoachFinish,Enamel);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES finishes=%d/%d signage=%d"),Valid,int32(UE_ARRAY_COUNT(Table)),
        int32(IslandFinishes.Contains(Isles::Inscription)));
}

void ARidgeIsland::Snowfield(float Delta)
{
    auto& State=WeatherMap;
    const auto& Lan=Walker->Lan;
    const auto& SkyNow=Walker->Atmosphere;
    const FVector Here=Walker->GetActorLocation();
    const FVector2D Position(Here);
    const double Seconds=Lan.World.Time;
    const int32 WorldSeed=Lan.World.Seed;
    const bool Natural=Lan.Playing&&SkyNow.Auto;
    const bool Changed=State.Natural!=Natural||State.Seed!=WorldSeed||Seconds<State.Refresh;
    const bool Jump=Changed||Seconds-State.Refresh>=900.;
    if(Changed||Jump)
    {
        State.Press.Reset();
        State.Last=FVector2D(1.e8,1.e8);
    }
    if(State.Computing.IsValid()&&State.Computing.IsReady())
    {
        auto Map=State.Computing.Get();
        State.Computing=TFuture<TArray<FColor>>();
        if(Natural&&!Jump)Isles::Upload(SnowCover,MoveTemp(Map),Isles::ClimateSide);
    }
    if((Natural&&(Jump||Seconds-State.Refresh>=90.))||(!Natural&&
        (Changed||FMath::Abs(SkyNow.SnowDepthCm-State.StampTime)>.05||Seconds-State.Refresh>=10.)))
    {
        if(!State.Computing.IsValid()||Jump)
        {
            State.Seed=WorldSeed;State.Refresh=Seconds;
            State.StampTime=SkyNow.SnowDepthCm;State.Natural=Natural;
            if(Natural)
            {
                // No UObject is captured. A travel, reload or sleep invalidates
                // the pending field and starts with the new clock immediately.
                State.Computing=Async(EAsyncExecution::ThreadPool,
                    [Sites=Shores.ClimateSites,Seconds,WorldSeed](){return Isles::Accumulate(Sites,Seconds,WorldSeed);});
            }
            else
            {
                const uint8 Depth=uint8(FMath::Clamp(SkyNow.SnowDepthCm*6.375f,0.f,255.f));
                TArray<FColor> Manual;
                Manual.Init(FColor(Depth,uint8(FMath::Clamp(SkyNow.Wet,0.f,1.f)*255.f),Depth,255),
                    Isles::ClimateSide*Isles::ClimateSide);
                Isles::Upload(SnowCover,MoveTemp(Manual),Isles::ClimateSide);
            }
        }
    }
    if((State.Wait-=Delta)>0.f&&!Jump&&FVector2D::DistSquared(State.OriginCm,Position)<900.*900.)return;
    State.Wait=.091f;
    const bool Car=Lan.Playing&&Lan.InCar();
    const bool Pressed=SkyNow.SnowDepthCm>.18f&&!SkyNow.Covered&&
        (Car||Walker->GetCharacterMovement()->IsMovingOnGround());
    const double Life=FMath::Lerp(2800.,220.,double(SkyNow.Snow));
    const bool WasMarked=!State.Press.IsEmpty();
    State.Press.RemoveAll([&](const Isles::FPrint& Mark)
    {
        return Mark.Time>Seconds||Seconds-Mark.Time>=Life||FVector2D::DistSquared(Mark.Point,Position)>4100.*4100.;
    });
    const double Dist=FVector2D::Distance(Position,State.Last);
    if(Pressed&&Dist<750.&&Dist>(Car?15.:63.))
    {
        const auto Axis=(Position-State.Last)/Dist;
        const FVector2D Across(-Axis.Y,Axis.X);
        if(Car)
        {
            const int32 Segments=FMath::CeilToInt32(Dist/21.);
            for(int32 I=1;I<=Segments;++I)
                for(double Sign:{-1.,1.})
                    State.Press.Add({State.Last+Axis*(I*Dist/Segments)+Across*(Sign*78.),Axis,Seconds,true});
        }
        else
        {
            State.Press.Add({Position+Across*((State.Foot++&1)?12.:-12.),Axis,Seconds,false});
        }
        State.Last=Position;
    }
    if(!Pressed||Dist>=750.)State.Last=Position;
    if(State.Press.Num()>2700)State.Press.RemoveAt(0,State.Press.Num()-2700,EAllowShrinking::No);
    if(WasMarked||!State.Press.IsEmpty()||Jump)
    {
        constexpr int32 N=Isles::PrintSide;
        State.OriginCm=FVector2D(FMath::GridSnap(Position.X,400.),FMath::GridSnap(Position.Y,400.));
        TArray<FColor> Marks;
        Marks.Init(FColor(0,0,0,255),N*N);
        for(const auto& Mark:State.Press)
        {
            const FVector2D Cell=(Mark.Point-State.OriginCm)*(N/6400.)+FVector2D(N*.5,N*.5);
            const int32 X=FMath::RoundToInt32(Cell.X),Y=FMath::RoundToInt32(Cell.Y);
            for(int32 V=FMath::Max(0,Y-3);V<=FMath::Min(N-1,Y+3);++V)
            for(int32 U=FMath::Max(0,X-3);U<=FMath::Min(N-1,X+3);++U)
            {
                const FVector2D D=FVector2D(U,V)-Cell;
                const double L=Mark.Forward|D;
                const double W=Mark.Forward.X*D.Y-Mark.Forward.Y*D.X;
                const double Strength=FMath::Clamp(1.38-.67*L*L-(Mark.Tyre?.85:1.91)*W*W,0.,1.);
                auto& Red=Marks[V*N+U].R;
                Red=FMath::Max(Red,uint8(255.*Strength*(1.-(Seconds-Mark.Time)/Life)));
            }
        }
        Isles::Upload(SnowPrints,MoveTemp(Marks),N);
    }
    const float Lux=1.f-FMath::Clamp((Hour-5.3f)*.89f,0.f,1.f)*FMath::Clamp((19.5f-Hour)*.89f,0.f,1.f);
    for(const auto& Plant:PlantLayers)Plant.Value->SetScalarParameterValue(TEXT("SnowHeight"),SkyNow.SnowDepthCm);
    for(const auto& Pair:IslandFinishes)
    {
        if(Pair.Key<Isles::FirstFinish||Pair.Key>=Isles::Inscription)continue;
        Pair.Value->SetScalarParameterValue(TEXT("Light"),Lux);
        Pair.Value->SetScalarParameterValue(TEXT("SnowHeight"),SkyNow.SnowDepthCm);
        Pair.Value->SetVectorParameterValue(TEXT("PrintCenter"),
            FLinearColor(float(State.OriginCm.X),float(State.OriginCm.Y),0.f,0.f));
    }
}
