// Climate and local hour are authoritative even when the beach is streamed out.
void FLanwan::Resort48(ARidgePawn& P)
{
    auto* Island48=P.Island.Get();
    if(!Island48||!Playing)return;
    // The beach can be sunny while a traveller on the ridge sees snow.
    static const FVector ShoreMetres(2593.,993.,4.);
    FRidgeWeather LocalBeach;
    if(P.Atmosphere.Auto)LocalBeach.Regional(ShoreMetres,World.Time,World.Seed,0.f);
    const auto& Weather48=P.Atmosphere.Auto?LocalBeach:P.Atmosphere;
    const double Hour48=FMath::Fmod(World.Time,86400.)/3600.;
    const int Day48=FMath::FloorToInt(World.Time/86400.);
    const bool Open48=Hour48>=8.5&&Hour48<18.75;
    const bool Storm48=Weather48.Rain>.024f||Weather48.Snow>.02f||Weather48.Precip>.035f||
        Weather48.MeanWind>=9.f||Weather48.Speed>11.f||Weather48.Fog>.59f||Weather48.Temperature<8.f;
    const bool Sun48=Open48&&!Storm48&&Weather48.Cloud<.32f&&Weather48.Temperature>=16.f&&
        Weather48.Wet<.32f&&Weather48.Frost<.05f&&Hour48>=9.5&&Hour48<17.75;
    const int State48=(!Open48||Storm48)?0:Sun48?2:1;
    if(State48!=BeachMode48||LastFront48!=Weather48.Front||LastWind48!=Weather48.WindOverride)
    {
        if(State48!=BeachMode48)
            for(auto& Guest48:BeachGuests48)if(Guest48)Island48->StreetPose(Guest48,FString(),FVector::ZeroVector,0,nullptr,0,false);
        LastFront48=Weather48.Front;LastWind48=Weather48.WindOverride;BeachMode48=State48;NextBeach48=0;
        for(int G48=0;G48<3;++G48)
            for(auto& Mesh48:BeachParts48[G48])if(Mesh48.IsValid())
            {
                const bool Show48=G48==1?!State48:State48>0;
                Mesh48->SetVisibility(Show48);
                Mesh48->SetCollisionEnabled(Show48&&G48==2?ECollisionEnabled::QueryAndPhysics:ECollisionEnabled::NoCollision);
            }
        UE_LOG(LogTemp,Display,TEXT("BEACH48 mode=%d front=%d wind=%.2f hour=%.2f"),State48,Weather48.Front,Weather48.Speed,Hour48);
    }
    const FVector At48=P.GetActorLocation();
    const double Second48=P.GetWorld()->GetTimeSeconds();
    static const FVector Mines48[]={
#include "MineSites48.inl"
    };
    if(Second48>=NextMine48)
        for(const auto& Cave48:Mines48)if(FVector::DistSquared(Cave48,At48)<FMath::Square(2800.))
        {
            NextMine48=Second48+9.+FMath::Fmod(Second48*3.1,15.);
            CueAt(P,Hour48<6||Hour48>19?TEXT("Whisper1"):TEXT("RustHinge"),Cave48,.63f,.84f,2900.f);
            break;
        }
    struct FBeachAnchor48 {double X,Y,Z,Yaw;};
    static const FBeachAnchor48 Spots48[]={
#include "Beds48.inl"
    };
    if(BeachGuests48.IsEmpty())BeachGuests48.SetNum(UE_ARRAY_COUNT(Spots48));
    if(Second48<NextBeach48)return;
    NextBeach48=Second48+.10;
    int Bathers48=0,Walking48=0;
    for(int J48=0;J48<BeachGuests48.Num();++J48)
    {
        auto& Visitor48=BeachGuests48[J48];
        const auto& Bed48=Spots48[J48];
        const FVector Site48(Bed48.X,Bed48.Y,Bed48.Z);
        const bool Seller48=J48==0;
        const uint32 Mix48=uint32(World.Seed)+uint32(J48)*137u+uint32(Day48)*59u;
        const bool Row48=J48>=22;
        const bool Bath48=!Row48&&Sun48&&!Seller48&&!Bedrooms.Poses.IsEmpty()&&(J48==1||(Mix48%5)<3);
        const bool Stroll48=!Seller48&&!Bath48&&(Row48||Mix48%3==0);
        if(!State48||(!Bath48&&!Stroll48&&!Seller48)||FVector::DistSquared2D(Site48,At48)>FMath::Square(CharacterRange::Beach.Cm(Visitor48.IsValid()))||
           Moves.IsEmpty()||ClipCount[ResidentPose::Idle]<=0)
        {
            if(Visitor48)Island48->StreetPose(Visitor48,FString(),Site48,0,nullptr,0,false);
            continue;
        }
        const FRotator Direction48(0,Bed48.Yaw,0);
        const int SwimId=13+int(Mix48%2);
        const bool Swimwear=!Seller48&&Island48->ResidentExtras.Contains(SwimId);
        if(Bath48)
        {
            const FVector Feet48=Site48+Direction48.RotateVector(FVector(60.85,-36,-6.0));
            const int Frame48=Bedrooms.Start[1]+int(Second48*30.+J48*11)%Bedrooms.Frames[1];
            Island48->StreetPose(Visitor48,ResidentPose::WithMesh(FString::Printf(TEXT("H%d0"),int(Mix48%3)),Swimwear?SwimId:0),Feet48,Bed48.Yaw,
                Bedrooms.Poses.GetData(),Frame48,true,0,142.7f,-1);
            ++Bathers48;
        }
        else
        {
            const double Phase48=FMath::Fmod(Second48*105.+83.*J48,1200.);
            FVector Feet48=Site48;
            if(!Seller48)Feet48+=Direction48.RotateVector(FVector((Phase48<600?Phase48:1200.-Phase48)-300.,Row48?0.:-421.,0.));
            FHitResult Surface48;
            FCollisionQueryParams Query48(NAME_None,false,&P);
            if(!P.GetWorld()->LineTraceSingleByChannel(Surface48,Feet48+FVector(0,0,153),Feet48-FVector(0,0,290),ECC_Visibility,Query48)||
                Surface48.ImpactNormal.Z<.77||Surface48.ImpactPoint.Z<5.)
            {
                if(Visitor48)Island48->StreetPose(Visitor48,FString(),Feet48,0,nullptr,0,false);
                continue;
            }
            const int Act48=Seller48?ResidentPose::Idle:ResidentPose::Walk;
            if(ClipCount[Act48]<=0)continue;
            const int Pose48=ClipStart[Act48]+int(Second48*30.+J48*7)%ClipCount[Act48];
            Island48->StreetPose(Visitor48,ResidentPose::WithMesh(FString::Printf(TEXT("Q%02d"),(J48*7+3)%15),Swimwear?SwimId:0),Surface48.ImpactPoint+FVector(0,0,1),Bed48.Yaw+(Seller48?-90.:Phase48<600?0.:180.),Moves.GetData(),Pose48,true);
            ++Walking48;
        }
    }
    if(LastBeachCount48!=Bathers48+Walking48*100)
    {
        LastBeachCount48=Bathers48+Walking48*100;
        UE_LOG(LogTemp,Display,TEXT("SHORE48 bathers=%d other=%d"),Bathers48,Walking48);
    }
}
