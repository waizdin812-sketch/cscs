// Sample the same metre grid as pedestrian routing. The entire extraction
// radius must be outside the roof mask, with a walkable approach at its centre.
TArray<FVector> FLanwan::OutdoorSites(ARidgePawn& P,FRandomStream& Draw,int Stride,int Margin) const
{
    TArray<FVector> Sites;
    if(!P.Island.IsValid()||!Cost||Cost->Num()!=Lan::N*Lan::N||Roof.Num()!=Cost->Num())return Sites;
    for(int Row=0;Row<Lan::N;Row+=Stride)for(int Col=0;Col<Lan::N;Col+=Stride)
    {
        const int X=Col+Draw.RandRange(Margin,Stride-1-Margin);
        const int Y=Row+Draw.RandRange(Margin,Stride-1-Margin);
        const int Cell=Y*Lan::N+X;
        if(!(*Cost)[Cell]||Roof[Cell])continue;
        bool Free=true;
        for(int V=-Margin;Free&&V<=Margin;++V)for(int U=-Margin;U<=Margin;++U)
        {
            const int K=Cell+V*Lan::N+U;
            if(Roof[K]||(!(*Cost)[K]&&FMath::Abs(U)<=1&&FMath::Abs(V)<=1)){Free=false;break;}
        }
        if(!Free)continue;
        const FVector2D XY=Lan::Point(Cell);
        const double Z=P.Island->Elevation(XY.X*.01,XY.Y*.01);
        if(Z>=1.2)Sites.Emplace(XY,Z*100+2);
    }
    return Sites;
}

void FLanwan::ChooseExits(ARidgePawn& P)
{
    const int Day=FMath::FloorToInt(World.Time/86400.);
    if(World.ExitDay==Day&&World.ExitSites.Num()==10)return;
    FRandomStream Draw(HashCombineFast(World.Seed,Day));
    auto Pool=OutdoorSites(P,Draw,64,7);
    if(Pool.Num()<10)Pool=OutdoorSites(P,Draw,32,7);
    if(Pool.Num()<10){Blocked=true;UE_LOG(LogTemp,Error,TEXT("Insufficient outdoor exit sites"));return;}
    TArray<FVector> Sites;
    // Spread across the actual land mass, without assuming rectangular coastlines.
    while(Sites.Num()<10)
    {
        int Pick=0;
        double Best=-1;
        for(int J=0;J<Pool.Num();++J)
        {
            double Distance=110000.*110000.;
            for(const FVector& At:Sites)Distance=FMath::Min(Distance,FVector::DistSquared2D(At,Pool[J]));
            const double Score=Distance*Draw.FRandRange(.55f,1.f);
            if(Score>Best){Best=Score;Pick=J;}
        }
        Sites.Add(Pool[Pick]);Pool.RemoveAtSwap(Pick);
    }
    if(Navigating&&World.Exits.Contains(TargetDoor))
    {
        Navigating=false;TargetDoor=0;++Generation;Path.Reset();
        Say(TEXT("撤离点已更新，请重新选择"));
    }
    World.ExitSites=MoveTemp(Sites);World.ExitDay=Day;
    World.Exits.Reset();
    for(int J=1;J<=10;++J)World.Exits.Add(-J);
    if(Panel==2&&!ChartTab)Search();
    for(auto& Pair:World.Runs)if(Pair.Value.Leaving){Pair.Value.Goal=0;Pair.Value.Think=0;}
    PeerWalks.Reset();
}

void FLanwan::ReportOperator(int Slot,bool Dead)
{
    const auto& C=World.Town[Slot];
    if(Dead)
    {
        World.Fallen.Add(C.Skin,{C.Feet,C.Facing,World.Time+FLanWorld::Recovery});
        if(Street[Slot].Performer)
            FallenMeshes.Add(C.Skin,MoveTemp(Street[Slot].Performer));
        if(World.Driver==C.Skin){World.Driver.Reset();CarSpeed=0;}
    }
    FString Label=Names.FindRef(C.Skin);
    if(Label.IsEmpty())Label=C.Skin;
    ReportsHUD.Add({World.OperatorCode(C.Skin)+TEXT("  ")+Label+(Dead?TEXT("  已死亡"):TEXT("  已撤离")),Dead,6.f});
}

void FLanwan::OperatorTick(ARidgePawn& P)
{
    if(!P.Island.IsValid())return;
    ChooseExits(P);
    if(Blocked)return;
    const bool CheckRoster=World.Time>=NextRosterCheck;
    auto* Island=P.Island.Get();
    const FVector Here=P.GetActorLocation();
    for(auto It=World.Fallen.CreateIterator();It;++It)
    {
        const auto& Body=It.Value();
        const double Age=FMath::Max(0.,World.Time+FLanWorld::Recovery-Body.Until);
        if(!CheckRoster&&Age>24.*4.)continue;
        const bool Expired=World.Time>=Body.Until;
        if(Expired||FVector::DistSquared2D(Here,Body.Feet)>FMath::Square(CharacterRange::Fallen.Cm(FallenMeshes.Contains(It.Key()))))
        {
            if(auto* Mesh=FallenMeshes.Find(It.Key()))
            {
                if(*Mesh)Island->StreetPose(*Mesh,FString(),Body.Feet,0,nullptr,0,false);
                FallenMeshes.Remove(It.Key());
            }
            if(Expired)It.RemoveCurrent();
            continue;
        }
        Island->ShowOperator(FallenMeshes.FindOrAdd(It.Key()),It.Key(),Body.Feet,Body.Facing,FAdventurerPose::Fallen(Age/24.),true);
    }
    if(!CheckRoster)return;
    NextRosterCheck=World.Time+6.;
    TSet<FString> Occupied;
    TArray<int> Vacant;
    for(int I=Quay::Count;I<Street.Num();++I)
    {
        const auto& Skin=World.Town[I].Skin;
        const auto& Run=World.Sortie(Skin);
        Occupied.Add(Skin);
        if(Run.Dead||Run.Exited)Vacant.Add(I);
    }
    if(Vacant.Num()>10)World.Refilling=true;
    if(!World.Refilling)return;
    if(Vacant.IsEmpty()){World.Refilling=false;return;}
    TArray<int> Reserve;
    for(int J=0;J<World.Peers.Num();++J)
    {
        const auto& Skin=World.Peers[J].Id;
        if(Skin!=Id&&!Occupied.Contains(Skin)&&!World.Fallen.Contains(Skin)&&Names.Contains(Skin))
            Reserve.Add(J);
    }
    if(Reserve.IsEmpty()&&!Vacant.ContainsByPredicate([&](int I)
        {return World.Town[I].Skin!=Id&&!World.Fallen.Contains(World.Town[I].Skin);}))return;
    FRandomStream Draw(HashCombineFast(World.Edition,int(World.Time)));
    auto Pool=OutdoorSites(P,Draw,64,2);
    for(int I:Vacant)
    {
        // A departed operator may use its old slot if everyone else is cooling down.
        const int Previous=Street[I].Peer;
        if(Reserve.IsEmpty()&&(World.Fallen.Contains(World.Town[I].Skin)||World.Town[I].Skin==Id))continue;
        FVector Spawn=FVector::ZeroVector;
        while(Pool.Num())
        {
            const int Pick=Draw.RandRange(0,Pool.Num()-1);
            const FVector Candidate=Pool[Pick];Pool.RemoveAtSwap(Pick);
            if(PeerPaths&&PeerPaths->Ready()&&PeerRegion(Candidate)!=PeerPaths->Main)continue;
            if(FVector::DistSquared2D(Candidate,Here)<FMath::Square(CharacterRange::Adventurer.Cm(true)))continue;
            if(World.Town.ContainsByPredicate([&](const auto& C){return FVector::DistSquared2D(C.Feet,Candidate)<2000.*2000.;}))continue;
            Spawn=Candidate;break;
        }
        if(Spawn.IsZero())break;
        int Index=Previous;
        if(!Reserve.IsEmpty())
        {
            const int Pick=Draw.RandRange(0,Reserve.Num()-1);
            Index=Reserve[Pick];Reserve.RemoveAtSwap(Pick);
        }
        auto& Peer=World.Peers[Index];
        auto& S=Street[I];auto& C=World.Town[I];
        if(S.Performer)Island->StreetPose(S.Performer,FString(),C.Feet,0,nullptr,0,false);
        S=FLanStreet{};S.Peer=Index;
        C=FLanCitizen{};C.Skin=Peer.Id;C.Feet=Spawn;C.Facing=Draw.FRandRange(-180.f,180.f);
        Peer.From=Peer.To=0;
        World.Contracts.Remove(I);World.Injuries.Remove(I);World.FatalAt.Remove(I);
        World.Converted.Remove(I);World.Meals.Remove(I);World.Purses.Remove(I);
        Fear.Remove(I);Cover.Remove(I);Threat.Remove(I);Hail.Remove(I);GuardFire.Remove(I);
        ReactionUntil.Remove(I);Passing.Remove(I);PassUntil.Remove(I);
        PeerWalks.Remove(I);RoomSearches.Remove(I);
        NextPain.Remove(I);Sources.Remove(I);
        if(FocusTown==I)FocusTown=-1;
        if(Listener==I)Listener=-1;
        for(auto& Pair:World.Runs)if(Pair.Value.Rival==I)Pair.Value.Rival=-2;
        for(auto& Body:Bodies)if(Body.SwingTarget==I)Body.SwingTarget=-2;
        auto& Run=World.Runs.FindOrAdd(World.OperatorCode(Peer.Id));
        if(Run.Dead)World.ShopAI(Peer);
        Run.Start(Peer,World.Time);
    }
    World.Refilling=false;
    for(int I:Vacant)
    {
        const auto& Run=World.Sortie(World.Town[I].Skin);
        if(Run.Exited||Run.Dead){World.Refilling=true;break;}
    }
}
