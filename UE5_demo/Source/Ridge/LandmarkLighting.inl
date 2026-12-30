// Use a few shared, local spots rather than keeping every facade illuminated
// across the island. Fittings and targets are given in survey metres.
void ARidgeIsland::LandmarkLighting(const FVector& View,float Night)
{
    int32 InUse=0;
    auto Aim=[&](FVector Fixture,FVector Subject,float Width,FLinearColor Tint,float Output)
    {
        if(Output<4.f)return;
        if(InUse>=AccentLights.Num())
        {
            auto* NewSpot=NewObject<USpotLightComponent>(this);
            NewSpot->SetupAttachment(RootComponent);
            NewSpot->SetMobility(EComponentMobility::Movable);
            NewSpot->SetCastShadows(false);
            NewSpot->SetIntensityUnits(ELightUnits::Unitless);
            NewSpot->SetVolumetricScatteringIntensity(.08f);
            NewSpot->SetSourceRadius(13.f);
            NewSpot->SetSoftSourceRadius(20.f);
            NewSpot->SetIntensity(0.f);
            NewSpot->RegisterComponent();
            AccentLights.Add(NewSpot);
        }
        USpotLightComponent* Beam=AccentLights[InUse++].Get();
        Beam->SetWorldLocationAndRotation(Fixture*100.,(Subject-Fixture).Rotation());
        Beam->SetAttenuationRadius(float(FVector::Dist(Subject,Fixture))*157.f+410.f);
        Beam->SetOuterConeAngle(Width);
        Beam->SetInnerConeAngle(Width*.43f);
        Beam->SetLightColor(Tint);
        Beam->SetIntensity(Output);
    };
    // Westhaven lantern. Rotate on the fixture axis in real seconds,
    // so that a time skip never produces a burst of flashes.
    const float CoastLamp=Night*IslandMoods::Zone(View,-800.675,2737.462,174.f,307.f);
    if(CoastLamp>.001f)
    {
        const double SweepAngle=GetWorld()->GetTimeSeconds()*.3716;
        const FVector Lantern(-800.675,2737.462,33.794);
        for(int32 FaceSign:{-1,1})
        {
            const FVector Ray(FMath::Cos(SweepAngle)*FaceSign,FMath::Sin(SweepAngle)*FaceSign,-.132);
            Aim(Lantern+2.24*Ray,Lantern+172.*Ray,5.6f,{1.f,.883f,.655f},CoastLamp*1340000.f);
        }
        Aim({-792.669,2730.721,6.998},{-800.675,2737.462,22.158},22.f,{.752f,.851f,1.f},CoastLamp*47314.f);
    }
    const float Museum=Night*IslandMoods::Zone(View,2030.,660.,86.f,146.f);
    if(Museum>.001f)
    {
        Aim({2048.11,664.2,13.6},{2040.61,660.7,23.4},24.f,{1.f,.797f,.544f},Museum*68742.f);
        Aim({2032.33,654.91,10.7},{2039.41,660.,20.17},32.f,{.457f,.719f,1.f},Museum*41334.f);
        for(int32 Side:{-1,1})
            Aim({2017.2,660.+22.62*Side,7.94},{2012.5,660.+22.62*Side,21.3},31.f,
                {.636f,.824f,1.f},Museum*73641.f);
        Aim({2010.6,660.,10.61},{2011.,660.,25.21},49.f,{1.f,.66f,.31f},Museum*71430.f);
    }
    const float Deck=IslandMoods::Zone(View,2124.,1016.,32.f,75.f);
    if(Deck>.001f)
    {
        const double Beat=GetWorld()->GetTimeSeconds();
        const bool Open=Hour>=17.f||Hour<4.f;
        const float Hall=Deck*(Open?1.f:.18f);
        for(int32 Side:{-1,1})
        {
            const FLinearColor Gel=Side<0?FLinearColor(.87f,.071f,.247f):FLinearColor(.118f,.492f,1.f);
            const double Sweep=Open?FMath::Sin(Beat*.72+Side*.687):0.;
            Aim({2124.+Side*6.19,1013.389,13.71},{2124.-Side*3.4+3.12*Sweep,1017.45+Sweep,7.885},
                28.f,Gel,Hall*44511.f);
            Aim({2124.+Side*4.173,1027.87,13.701},{2124.+Side*3.4,1030.77,9.15},
                28.f,Gel,Hall*19440.f);
            Aim({2124.+Side*11.77,997.93,8.245},{2124.+Side*14.71,1000.84,16.18},
                33.f,Gel,Night*Deck*45815.f);
        }
        Aim({2110.42,1017.81,12.74},{2107.38,1017.33,9.32},53.f,{1.f,.492f,.16f},Hall*9243.f);
        Aim({2136.33,1018.81,13.723},{2141.51,1017.33,8.03},51.f,{.819f,.148f,.216f},Hall*24061.f);
    }
    const float Springs=IslandMoods::Zone(View,2212.,136.,29.f,74.f);
    if(Springs>.001f)
    {
        for(int32 Side:{-1,1})
        {
            Aim({2218.57,136.+Side*7.91,16.1},{2221.44,136.+Side*8.231,8.51},
                43.f,{.798f,.963f,.941f},Springs*18418.f);
            Aim({2206.77,136.+Side*8.11,14.7},{2205.14,136.+Side*9.311,8.38},
                45.f,{1.f,.71f,.48f},Springs*9264.f);
            Aim({2194.39,136.+Side*12.63,8.515},{2199.39,136.+Side*14.24,16.568},
                38.f,{1.f,.641f,.315f},Springs*Night*62711.f);
        }
    }
    const float InWood=IslandMoods::Infirmary(View);
    if(InWood>.015f)
    {
        const float Buried=(1.f-FMath::SmoothStep(2380.f,2960.f,float(View.Z)))*InWood;
        if(Buried>.001f&&Walker.IsValid())
        {
            // A short cone follows the sightline, even at knee height.
            // Limit it to the basement. Failed lamps remain dark elsewhere.
            const FVector Origin=Walker->GetPawnViewLocation()*.01;
            const FVector Ahead=Walker->GetViewRotation().Vector();
            FHitResult DistanceHit;
            FCollisionQueryParams BeamTrace(NAME_None,false,Walker.Get());
            const bool VeryNear=GetWorld()->LineTraceSingleByChannel(DistanceHit,Origin*100.,
                Origin*100.+Ahead*414.,ECC_Visibility,BeamTrace);
            const float Bounce=VeryNear?FMath::Lerp(.069f,.846f,FMath::SmoothStep(54.f,384.f,DistanceHit.Distance)):1.f;
            Aim(Origin+.129*Ahead,Origin+5.41*Ahead,39.f,{.779f,.894f,.841f},5979.f*Buried*Bounce);
        }
        const float Ward=InWood*(1.f-Buried);
        Aim({488.,1866.77,32.511},{487.16,1868.74,29.3},43.f,{.58f,.911f,.791f},1236.f*Ward);
        Aim({487.78,1853.51,31.612},{488.91,1850.3,27.24},39.f,{1.f,.401f,.18f},2375.f*Ward);
        Aim({486.53,1846.6,25.91},{488.64,1844.9,23.7},46.f,{.469f,.742f,.823f},949.f*InWood);
        Aim({489.67,1847.1,20.311},{487.17,1851.2,18.31},47.f,{.587f,.817f,.722f},748.f*InWood);
    }
    for(int32 I=InUse;I<AccentLights.Num();++I)AccentLights[I]->SetIntensity(0.f);
}
