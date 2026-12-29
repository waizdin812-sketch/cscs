// Seats and poles use the same offsets as the car body, including on curves.
// Keep riders in each consist when the player steps aboard or changes trains.
void ARidgeIsland::RailPeople(int32 Slot,const CoastRail::FFrame* Frame,int32 Seed)
{
    auto& People=RailExtras[Slot];
    const auto& Life=Walker->Lan;
    auto Release=[this](TSharedPtr<FPineClerk>& Figure)
    {
        if(Figure)StreetPose(Figure,FString(),FVector::ZeroVector,0,nullptr,0,false);
    };
    if(!Frame||Life.Moves.IsEmpty())
    {
        for(auto& Figure:People)Release(Figure);
        People.Reset();
        return;
    }
    // X/Y metres at shoes, in car or station coordinates. Each passenger has
    // a clear aisle on the way to the nearest door or the nearest elevator.
    struct FPlace { double X,Y,Yaw;int32 Clip; };
    constexpr FPlace Saloon[]={
        {2*.564,-.708,90,ResidentPose::Seated}, {-4*.564,.708,-90,ResidentPose::SeatChat},
        {10*.564,.708,-90,ResidentPose::Seated}, {-11*.564,-.708,90,ResidentPose::Seated},
        {-.564,.708,-90,ResidentPose::Seated}, {4*.564,.459,154,ResidentPose::Idle},
        {-9*.564,-.41,19,ResidentPose::Idle}};
    constexpr FPlace Landing[]={
        {-15.187,.683,90,ResidentPose::Seated},{7.875,-.683,-90,ResidentPose::Seated},
        {-7.875,-.683,-90,ResidentPose::SeatChat},{14.633,.683,90,ResidentPose::SeatChat},
        {-5.814,2.604,68,ResidentPose::Idle},{12.258,-2.43,-124,ResidentPose::Idle},
        {19.116,2.571,106,ResidentPose::Idle},{-13.824,-2.42,-75,ResidentPose::Idle}};
    const bool InCar=Slot<2;
    const int32 Count=InCar?UE_ARRAY_COUNT(Saloon):UE_ARRAY_COUNT(Landing);
    People.SetNum(Count);
    const double Facing=Frame->Yaw();
    const FVector EyeLevel=Walker->GetActorLocation();
    const int32 CreatedLimit=InCar?2:1;
    int32 Created=0;
    for(int32 I=0;I<Count;++I)
    {
        auto& Figure=People[I];
        const auto& Place=InCar?Saloon[I]:Landing[I];
        const int32 Clip=Place.Clip;
        const double Offset=Clip==ResidentPose::Idle?0.:(InCar?.086:-.027);
        const auto Site=Frame->World(Place.X,Place.Y+FMath::Sign(Place.Y)*Offset,Clip==ResidentPose::Idle?.012:.018);
        const double Distance=FVector::DistSquared(Site,EyeLevel);
        if(Distance>FMath::Square(Figure?3570.:3130.)||Life.ClipCount[Clip]<1||
            (I>=4&&((Seed+I*3)%5==0||Hour<5.f||Hour>23.f)))
        {
            Release(Figure);
            continue;
        }
        if(!Figure&&Created++>=CreatedLimit)continue;
        // Use commuters in street clothes. Reserve swimwear, emergency
        // responders and military uniforms for the relevant assignments.
        constexpr int32 Civilians[]={18,4,20,3,19,16,4,19,18,20,3,5,17};
        const int32 Index=Civilians[(Seed*7+I*5+Slot*3)%UE_ARRAY_COUNT(Civilians)];
        const auto Skin=ResidentPose::WithMesh(FString::Printf(TEXT("Q%02d"),(Seed+I)%3),
            ResidentExtras.Contains(Index)?Index:0);
        const int32 Pose=Life.ClipStart[Clip]+(int32(Age*29.f)+I*43+Seed*5)%Life.ClipCount[Clip];
        StreetPose(Figure,Skin,Site,float(Facing+Place.Yaw),Life.Moves.GetData(),Pose,true);
    }
}

// Filtered track-bed and fan noise. Pneumatics follow the actual door phase.
// Feed a short PCM queue from the game thread so a skip does not leave a long
// sample playing after the train has braked or the player has left the line.
void ARidgeIsland::RailSound(double Speed,double Valves)
{
    auto& A=RailAudio;
    if(!BelowStreet()&&!OnBus())
    {
        if(A.Unit.IsValid())A.Unit->DestroyComponent();
        A={};
        return;
    }
    if(!GetWorld()->AllowAudioPlayback())return;
    constexpr int32 Rate=24000;
    bool Start=false;
    if(!A.Unit.IsValid()||!A.Audio.IsValid())
    {
        auto* Speaker=NewObject<UAudioComponent>(this);
        auto* Wave=NewObject<USoundWaveProcedural>(Speaker);
        Wave->SetSampleRate(Rate);
        Wave->NumChannels=1;
        Wave->Duration=INDEFINITELY_LOOPING_DURATION;
        Speaker->bAutoActivate=false;
        Speaker->bAllowSpatialization=false;
        Speaker->bStopWhenOwnerDestroyed=true;
        Speaker->SetSound(Wave);
        Speaker->RegisterComponent();
        Speaker->SetVolumeMultiplier(.59f);
        A.Unit=Speaker;
        A.Audio=Wave;
        Start=true;
    }
    auto* Wave=A.Audio.Get();
    int32 Queued=Wave->GetAvailableAudioByteCount()/2;
    // A stalled output can neither grow this queue unboundedly nor block travel.
    if(Queued>1800)return;
    const float Rolling=float(FMath::Clamp(Speed/CoastRail::Maximum,0.,1.));
    const float Valve=float(Valves);
    int16 Samples[512];
    while(Queued<3400)
    {
        for(int16& Value:Samples)
        {
            A.Random=1664525u*A.Random+1013904223u;
            const float White=float(A.Random>>8)*(.5f/4194304.f)-1.f;
            A.Fan+=.0125f*(White-A.Fan);
            A.Rumble+=.045f*(White-A.Rumble);
            A.Body+=.009f*(A.Rumble-A.Body);
            A.Rail+=.266f*(White-A.Rail);
            A.Gain+=.001f*(Rolling-A.Gain);
            A.Air+=.003f*(Valve-A.Air);
            A.Wheel+=A.Gain*float(CoastRail::Maximum/Rate);
            if(A.Wheel>=24.f)A.Wheel-=24.f;
            const float Joint=FMath::Max(0.f,1.f-FMath::Min(A.Wheel,FMath::Abs(A.Wheel-2.43f))*1.6f);
            const float Signal=A.Fan*.163f+(A.Rumble-A.Body)*(.09f+A.Gain*1.49f)
                +A.Rail*(.008f+A.Gain*(.092f+Joint*Joint*.481f))+(White-A.Rail)*A.Air*.134f;
            Value=int16(FMath::Clamp(Signal,-.98f,.98f)*32767.f);
        }
        Wave->QueueAudio(reinterpret_cast<uint8*>(Samples),sizeof(Samples));
        Queued+=UE_ARRAY_COUNT(Samples);
    }
    if(Start||!A.Unit->IsPlaying())A.Unit->Play();
}
