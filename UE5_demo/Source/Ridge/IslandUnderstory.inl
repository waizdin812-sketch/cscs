// Close vegetation is spatially seeded. A crossed tile boundary adds a strip
// of instances beyond the cull range. Nothing is respawned in front of the
// player, and every return trip sees the same ground cover.
void ARidgeIsland::Understory(const FVector& Metres)
{
    if(GroundCover.Num()!=IslandSurfaces::Cells||Flora.IsEmpty())return;
    constexpr int32 Span=32;
    const int32 CX=FMath::FloorToInt32((Metres.X+1024.)/Span);
    const int32 CY=FMath::FloorToInt32((Metres.Y+1024.)/Span);
    const bool Airborne=BelowStreet()||Metres.Z-Elevation(float(Metres.X),float(Metres.Y))>48.;
    const FIntPoint Current=Airborne?FIntPoint(-4,-4):FIntPoint(CX,CY);
    if(Current==CoverOrigin)return;
    CoverOrigin=Current;
    for(auto It=Underbrush.CreateIterator();It;++It)
    {
        if(FMath::Abs(It.Key().X-Current.X)<=1&&FMath::Abs(It.Key().Y-Current.Y)<=1)continue;
        for(const auto& Weak:It.Value())if(auto* Set=Weak.Get())Set->DestroyComponent();
        It.RemoveCurrent();
    }
    if(Airborne)return;
    for(int32 J=CY-1;J<=CY+1;++J)
    for(int32 I=CX-1;I<=CX+1;++I)
    {
        const FIntPoint Key(I,J);
        if(uint32(I)>=4096/Span||uint32(J)>=4096/Span||Underbrush.Contains(Key))continue;
        auto& Sets=Underbrush.Add(Key);
        TArray<FTransform> SetsByType[IslandSurfaces::SpeciesLimit];
        FRandomStream Draw(17+J*32753+I*7919);
        for(int32 B=0;B<Span;++B)
        for(int32 A=0;A<Span;++A)
        {
            const int32 GX=Span*I+A,GY=Span*J+B;
            const uint8 Field=GroundCover[GX+4096*GY];
            if(!Field)continue;
            const int32 Zone=Field>>4;
            const float Lush=float(Field&15)/15.f;
            // Tufts, loose scree and pockets of woodland debris are denser
            // along concave banks than on a bare, sunlit ridge or strand.
            constexpr float Density[]={0.f,5.85f,4.78f,3.67f,.95f,.58f,4.35f,.25f,3.84f};
            if(Zone>=UE_ARRAY_COUNT(Density))continue;
            const int32 Count=FMath::FloorToInt32((.23f+.99f*Lush)*Density[Zone]+Draw.FRand());
            for(int32 K=0;K<Count;++K)
            {
                const float X=GX-1024+Draw.FRand(),Y=GY-1024+Draw.FRand();
                const float F=Draw.FRand(),Q=Draw.FRand();
                const bool Rock=Zone==5||Zone==7||F<(Zone==6?.51f:Zone==4?.59f:Zone==3?.22f:.051f);
                int32 MeshId;
                float H;
                if(Rock)
                {
                    MeshId=Q<.74f?21:Q<.914f?22:20;
                    const float Max=Zone==5?.69f:Zone==7?.032f:Zone==4?.12f:Zone==6?.082f:Zone==8?.045f:.127f;
                    H=.013f+FMath::Square(Draw.FRand())*Max;
                }
                else if(Zone==2&&Q<.132f)
                {
                    MeshId=Q<.017f?16:Q<.108f?4:5;
                    H=(MeshId==16?.58f:MeshId==4?.36f:.087f)*Draw.FRandRange(.61f,1.36f);
                }
                else if(Zone==1&&Q<.058f)
                {
                    MeshId=Q<.015f?7:6;
                    H=Draw.FRandRange(.082f,.18f);
                }
                else
                {
                    MeshId=Q<.36f?18:Q<.614f?17:Q<.76f?27:Q<.847f?0:Q<.913f?28:Q<.975f?19:25;
                    if(Zone==8)MeshId=Q<.65f?29:Q<.94f?27:25;
                    if(Zone==3||Zone==6)MeshId=Q<.33f?28:MeshId;
                    if(!Flora[MeshId])MeshId=18;
                    const float Strength=Zone==8?.38f:Zone==6?.66f:Zone==4?.54f:Zone==3?.86f:1.f;
                    H=(.166f+.196f*Lush)*Draw.FRandRange(.63f,1.39f)*Strength;
                    if(MeshId==17||MeshId==19)H*=1.32f;
                }
                if(!Flora[MeshId])continue;
                const float Z=Elevation(X,Y);
                if(OnStreet(FVector(X,Y,Z)))continue;
                const float SteepX=Elevation(X-.58f,Y)-Elevation(X+.58f,Y);
                const float SteepY=Elevation(X,Y-.58f)-Elevation(X,Y+.58f);
                const double Spin=Draw.FRand()*2.*UE_PI;
                const FVector Up(SteepX,SteepY,Rock?1.16:1.73);
                const auto Turn=FRotationMatrix::MakeFromZX(Up,FVector(FMath::Cos(Spin),FMath::Sin(Spin),0.)).ToQuat();
                const double Sink=Rock?.29*H:.012+.055*H;
                const double Spread=MeshId==27||MeshId==29?1.47:1.;
                const FVector Size(H*Spread*Draw.FRandRange(.91f,1.16f),H*Spread,H*(Rock?.76:1.));
                // Lots on the old shoreline have a separate clearance map.
                // Consume the same draws first so nearby ground cover stays put.
                if(Shores.OnApproach(FVector(X,Y,Z)))continue;
                SetsByType[MeshId].Emplace(Turn,FVector(X,Y,Z-Sink)*100.,Size);
            }
        }
        for(int32 Type=0;Type<IslandSurfaces::SpeciesLimit;++Type)
        {
            auto& Group=SetsByType[Type];
            if(Group.IsEmpty())continue;
            auto* Set=NewObject<UInstancedStaticMeshComponent>(this);
            Set->SetupAttachment(RootComponent);
            Set->SetStaticMesh(Flora[Type]);
            Set->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Set->SetGenerateOverlapEvents(false);
            Set->SetCanEverAffectNavigation(false);
            if(Type==21||Type==22||Type==29||Type==25)Set->SetCastShadow(false);
            Set->InstancingRandomSeed=151+I*3643+J*457+Type*13;
            Set->SetCullDistances(2260,2910);
            Set->AddInstances(Group,false,false,false);
            Set->RegisterComponent();
            Sets.Add(Set);
        }
    }
}
