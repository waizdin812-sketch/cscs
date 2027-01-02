// Runtime state is keyed by roster id, never by the transient street slot.
struct FIslandRun
{
    FLanRunner Kit;
    int Rival=-2;
    int Absorb(int Damage,bool Head)
    {
        if(Damage>=8)for(auto& Item:Kit.Bag)
            if(Item.Id==(Head?Kit.Helmet:Kit.Armor)&&Item.Durability>0)
            {
                float Rate=IslandGear::Rating(Item.Kind)*.01f;
                Damage-=FMath::RoundToInt(FMath::Min(Damage,Item.Durability)*Rate);
                Item.Durability=FMath::Max(0,Item.Durability-Damage);
                break;
            }
        return Damage;
    }
    TSet<int64> Issued;
    TMap<FString,int> Bonds;
    int Goal=0,Completed=0,Search=0,StartItems=0;
    bool Leaving=false,Exited=false,Dead=false;
    float Debt=0;
    double Since=0,Think=0,Fire=0,Social=0,Pause=0;
    int64 Seen=0;
    int LootScore(const FLanItem& Item, float Distance,const FLanWorld* State=nullptr) const;
    bool HasProfit(int Nerve) const;
    bool Eat();
    static bool IsFood(int Kind);
    // Only navigation and encounter state expire with the map.
    // Keep the operator's own decision to search or head for an exit.
    void Suspend()
    {
        if(Dead||Exited)return;
        Goal=0;Seen=0;Rival=-2;
        Think=Fire=Pause=Social=0;
        Last=FVector::ZeroVector;
    }
    FVector Last=FVector::ZeroVector;
    friend FArchive& operator<<(FArchive& A,FIslandRun& X)
    {
        return A<<X.Kit<<X.Kit.Illness<<X.Issued<<X.Bonds<<X.Goal<<X.Completed<<X.Search<<X.StartItems
          <<X.Leaving<<X.Exited<<X.Dead<<X.Debt<<X.Since<<X.Think<<X.Fire<<X.Social<<X.Pause<<X.Seen<<X.Last;
    }
    void Start(FLanPeer& Peer,double Now,const FLanWorld* State=nullptr)
    {
        auto Old=MoveTemp(Bonds);
        *this=FIslandRun{};
        Bonds=MoveTemp(Old);Since=Now;Kit.Cash=Peer.Cash;
        // Stock is the only source of equipment. Failed placements stay in stock.
        for(int Pass=0;Pass<3;++Pass)
        for(int J=Peer.Collection.Num()-1;J>=0;--J)
        {
            const auto Item=Peer.Collection[J];
            int K=Item.Kind;
            if(K>=19&&K<=24&&Kit.Size==0&&!Pass)
            {
                Kit.Size=K-18;Kit.PackId=Item.Id;Peer.Collection.RemoveAt(J);continue;
            }
            if(!Pass)continue;
            bool Gun=K==4||K==6;
            if((Pass==1)!=Gun)continue;
            if(Gun?Kit.Equipped!=0:!(IsFood(K)||K==2||IslandGear::Aid(K)||IslandGear::Ammo(K)||(IslandGear::Gear(K))||K==30))continue;
            if(IsFood(K)&&Kit.Bag.ContainsByPredicate([](const FLanItem& I){return IsFood(I.Kind);}))continue;
            if((IslandGear::Ammo(K))&&Lan::AmmoTarget(State,Kit,K)<0)continue;
            if(IslandGear::Gear(K)&&(!Item.Durability||(IslandGear::Head(K)?Kit.Helmet:Kit.Armor)))continue;
            if(!Gun&&Kit.Find(K)>=0)continue;
            if(!Kit.Put(Item))continue;
            if(Gun)Kit.Equipped=Item.Id;
            Peer.Collection.RemoveAt(J);
        }
        StartItems=Kit.Bag.Num();
        if(Kit.Size)Issued.Add(Kit.PackId);
        for(const auto& Item:Kit.Bag)Issued.Add(Item.Id);
    }
    void Settle(FLanPeer& Peer,TArray<FLanDrop>& Drops,FVector Feet,bool Success,int64& WorldSerial)
    {
        if(Exited||Dead)return;
        Exited=Success;Dead=!Success;
        if(!Success)Peer.Cash=0;
        if(Kit.Size)Kit.Bag.Add({Kit.PackId,Kit.Size+18});
        if(Success)Peer.Collection.Append(Kit.Bag);
        else if(!Kit.Bag.IsEmpty())
        {
            auto& D=Drops.AddDefaulted_GetRef();
            // A display-only bag has its own ID. The actual pack can be taken independently.
            D.Item={++WorldSerial,18};
            D.Pos=Feet+FRotator(0,Drops.Num()*137.,0).Vector()*38.;
            D.Contents=MoveTemp(Kit.Bag);
        }
        Kit=FLanRunner{};
    }
};

