// Inside Lan. Catalog values are exchange budgets, not cash quotes.
// Quotes are built once, bottom up. Only cheaper, already priced components
// can be selected, so browsing a chain of recipes always terminates.
struct FQuote
{
    TArray<FNeed> Parts;
    int Total=0,Cash=0,FloorCost=0;
};
static int Retail(int Total){return (Total*13+9)/10;}
static int Budget(int K)
{
    if(IslandGear::Daily(K))return Catalog[K].Price;
    switch(K)
    {
        case 2:return 60;  // 45 HP
        case 30:return 38; // 30 HP
        case 17:return 110; // above the 105 delivery payout
        case 165:return 14; // multimeter
        case IslandGear::Para:return 19;
        default:break;
    }
    const auto& Item=Catalog[K];
    if(Item.Energy)return Item.Energy>=35?24:Item.Heat?18:Item.Food>=8?14:10;
    if(Item.Food)return FMath::Max(Item.Price,Item.Food/2+Item.Heat/4);
    return Item.Price?Item.Price:60;
}
// Cash limits follow the shop filters. Exotic SMGs, shotguns and rifles
// stay in their own filter's band even when they consume special ammo.
struct FGunBand { int Low,High; };
static FGunBand GunBand(int Group,int Pack,const FString& Model)
{
    if(Group==2)return {1500,3000};
    if(Group==3)return {1200,2500};
    if(Group==4)return {2500,4000};
    if(Pack==IslandGear::Grenade||Pack==IslandGear::Rocket||Pack==IslandGear::Special)
        return {5000,15000};
    if(Group==1)return {400,1200};
    if(Group==5)
    {
        if(Model.StartsWith(TEXT("sl8"))||Model.StartsWith(TEXT("svd"))||Model==TEXT("sg550")||
           Model==TEXT("g3sg1")||Model==TEXT("vssv")||Model==TEXT("psg1")||Model.StartsWith(TEXT("wa2000")))
            return {3000,4800};
        return {3500,7500};
    }
    if(Pack==IslandGear::BMG||Model.StartsWith(TEXT("m134")))return {5000,9000};
    return {3200,5600};
}
static int GunTarget(int Code,int Pack,const FString& Key,FGunBand Band)
{
    const int Group=Type(Code);
    const auto Stats=FRidgeBallistics::For(FName(*Key),Group-1);
    const float Cycle=Stats.Interval>0?Stats.Interval:Code<0?RidgeArmory()[-1-Code].Interval:.15f;
    // Reference ranges for a single shot, magazine and cyclic rate by class.
    struct FScale { float Weak,Strong,Capacity,Fast; };
    static constexpr FScale Scales[]={
        {25,60,30,.09f},{80,210,20,.16f},{18,35,64,.05f},
        {25,45,50,.06f},{60,155,20,.25f},{25,45,200,.055f}};
    const auto& Scale=Scales[Group-1];
    auto Unit=[](float Value){return FMath::Clamp(Value,0.f,1.f);};
    const float Impact=Unit((Stats.Damage*Stats.Pellets-Scale.Weak)/(Scale.Strong-Scale.Weak));
    const float Capacity=Unit(MagazineRounds(Code)/Scale.Capacity);
    const float Speed=Cycle>0?Unit((Scale.Fast/Cycle-.15f)/.85f):0.f;
    const float Control=Unit(1.f-Stats.Kick/4.f-Stats.Accuracy*10.f);
    float Score=.39f*Impact+.18f*Capacity+.19f*Speed+.08f*Control;
    if(Pack==IslandGear::Special||Pack==IslandGear::Grenade)Score+=.12f;
    if(Pack==IslandGear::Rocket)Score+=.42f;
    if(Pack==IslandGear::BMG)Score+=.22f;
    if(Pack==IslandGear::Lapua||Pack==IslandGear::Chey)Score+=.15f;
    if(Key.Contains(TEXT("gold"))||Key.Contains(TEXT("dragon")))Score+=.19f;
    else if(Key.Contains(TEXT("xmas"))||Key.Contains(TEXT("camo"))||Key.EndsWith(TEXT("red"))||
            Key.EndsWith(TEXT("blue"))||Key.EndsWith(TEXT("tiger"))||Key.EndsWith(TEXT("black")))Score+=.09f;
    // Named tiers separate models with shared fallback handling.
    FString Model=Key;
    Model.RemoveFromStart(TEXT("uni_"));
    static const TMap<FString,float> Adjust={
        {TEXT("usp"),-.26f},{TEXT("mac10"),-.28f},{TEXT("mp5navy"),-.13f},{TEXT("p90"),.27f},
        {TEXT("mp7a1"),.16f},{TEXT("m3"),-.17f},{TEXT("xm1014"),.19f},{TEXT("m1887"),-.09f},
        {TEXT("famas"),-.14f},{TEXT("galil"),-.19f},{TEXT("aug"),.10f},{TEXT("hk416"),.20f},
        {TEXT("scar"),.14f},{TEXT("scout"),-.16f},{TEXT("m24"),.06f},{TEXT("aw50"),.12f},
        {TEXT("m249"),-.09f},{TEXT("mg3"),.09f},{TEXT("m134"),.24f}};
    Score+=Adjust.FindRef(Model);
    // Spread the narrower performance ranges of these classes across their
    // bands. Fixed endpoints keep prices stable when the roster changes.
    if(Group==2)Score=(Score-.175f)*2.94f;
    if(Group==3)Score=(Score-.23f)*1.94f;
    if(Group==4)Score=(Score-.21f)*1.78f;
    return Band.Low+FMath::RoundToInt((Band.High-Band.Low)*Unit(Score));
}
static const FQuote& Quote(int K)
{
    static const auto Book=[]()
    {
        TArray<FQuote> Rows;
        Rows.SetNum(Products);
        // Cash anchors. No self-financing swaps between raw materials.
        for(int Part:{15,14,13,28,27})
            Rows[Part].Cash=Rows[Part].FloorCost=Catalog[Part].Price;
        TArray<int> Inputs={15,14,13,28};
        TArray<int> Order;
        for(int I=1;I<Products;++I)
            if(I!=18&&I!=Pass&&!IsArm(I)&&!Rows[I].Cash)Order.Add(I);
        Order.Sort([](int A,int B){return Budget(A)==Budget(B)?A<B:Budget(A)<Budget(B);});
        for(int I:Order)
        {
            auto& Row=Rows[I];
            const int Goal=FMath::Max(4,Budget(I));
            // Two lines fit in the recipe panel. Minimise overpayment, then
            // favour compact orders. Raw materials can make any sum >= 8.
            int Best=MAX_int32;
            auto Consider=[&](int A,int NA,int B,int NB)
            {
                const int Sum=NA*Rows[A].Cash+NB*Rows[B].Cash;
                if(Sum<Goal)return;
                const int Score=(Sum-Goal)*100000+(NA+NB)*10+(NB?1:0);
                if(Score>=Best)return;
                Best=Score;Row.Total=Sum;
                Row.Parts.Reset();Row.Parts.Add({A,NA});
                if(NB)Row.Parts.Add({B,NB});
                Row.FloorCost=NA*Rows[A].FloorCost+NB*Rows[B].FloorCost;
            };
            for(int A:Inputs)
            {
                if(A>=141&&((I>=141&&I<225)||I==3||I==16||I==17))continue;
                if(I==IslandGear::Para&&A!=165)continue;
                if(Rows[A].Cash>Goal)continue;
                const int Count=FMath::DivideAndRoundUp(Goal,Rows[A].Cash);
                Consider(A,Count,0,0);
                for(int B:{13,14,15,28})if(A!=B)
                    for(int N=1;N<Count;++N)
                        Consider(A,N,B,FMath::DivideAndRoundUp(Goal-N*Rows[A].Cash,Rows[B].Cash));
            }
            Row.Cash=Retail(Row.Total);
            if(I>=141&&I<225&&Type(I)==16)Inputs.Add(I);
        }
        return Rows;
    }();
    if(!IsArm(K))return Book[K];

    // Substitute equal-value workshop supplies without changing either price.
    static const auto Arms=[]()
    {
        TArray<FQuote> Rows;
        const auto& Guns=RidgeArmory();
        Rows.SetNum(Guns.Num()+5);
        struct FSwap { int Plates,Wires; TArray<int> Items; };
        TArray<FSwap> Options[4];
        // IDs are persistent. Build combinations in fixed order, never from
        // the armory index or FName's process-local comparison index.
        constexpr int Pool[]={13,14,15,141,142,143,145,146,151,156,158,159,165,167,188,190,200,205,208,209};
        const int Plate=Book[27].Cash,Wire=Book[28].Cash;
        auto Consider=[&](TArray<int> Items)
        {
            int Value=0;
            for(int Item:Items)Value+=Book[Item].Cash;
            for(int P=0;P<=3&&P*Plate<=Value;++P)
            {
                const int Rest=Value-P*Plate;
                if(Rest%Wire==0&&Rest/Wire<=3)
                {
                    const int Count=Items.Num();
                    Options[Count].Add(FSwap{P,Rest/Wire,MoveTemp(Items)});
                    return;
                }
            }
        };
        for(int A:Pool)
        {
            Consider({A});
            for(int B:Pool)if(B>A)
            {
                Consider({A,B});
                for(int C:Pool)if(C>B)Consider({A,B,C});
            }
        }
        auto Build=[&](int Code,FQuote& Row)
        {
            const int Pack=PackFor(Code);
            if(Pack)
            {
                const auto& Ammo=Book[Pack];
                const FString Key=Code<0?Guns[-1-Code].Key.ToString().ToLower():FString(Code==4?TEXT("usp"):TEXT("m4a1"));
                FString Model=Key;
                Model.RemoveFromStart(TEXT("uni_"));
                const auto Band=GunBand(Type(Code),Pack,Model);
                const int Low=FMath::Max3(Band.Low,20*Ammo.Cash,Retail(20*Ammo.Total));
                const int Target=FMath::Max(Low,GunTarget(Code,Pack,Key,Band));
                // Find the nearest payable quote. Leave at least three spare
                // units of each material for the equal-value substitutions.
                int Best=MAX_int32;
                for(int P=4;Retail(P*Plate+4*Wire)<=Band.High;++P)
                {
                    const int Below=FMath::Max(4,(Target*10/13-P*Plate)/Wire);
                    for(int W=Below;W<=Below+1;++W)
                    {
                        const int Cash=Retail(P*Plate+W*Wire);
                        if(Cash<Low||Cash>Band.High)continue;
                        const int Cost=FMath::Abs(Cash-Target)*1000+FMath::Abs(P-W);
                        if(Cost>=Best)continue;
                        Best=Cost;
                        Row.Parts={{27,P},{28,W}};
                    }
                }
                if(!ensureMsgf(Best!=MAX_int32,TEXT("No affordable recipe for %s"),*Key))
                {
                    // Future ammo may exceed an old band. Never issue a free weapon.
                    const int Pairs=FMath::DivideAndRoundUp(Low*10,13*(Plate+Wire));
                    Row.Parts={{27,Pairs},{28,Pairs}};
                }
                const uint32 Seed=FCrc::StrCrc32(*Key);
                const int Extra=Key==TEXT("usp")?1:Key==TEXT("m4a1")?2:Key==TEXT("ak47")?3:int(Seed%4);
                const auto& Choices=Options[Extra];
                if(!Choices.IsEmpty())
                {
                    const auto& SwapSet=Choices[int((Seed>>2)%uint32(Choices.Num()))];
                    const int Limit=FMath::Min3(3,(Row.Parts[0].Units-1)/FMath::Max(1,SwapSet.Plates),
                        (Row.Parts[1].Units-1)/FMath::Max(1,SwapSet.Wires));
                    if(Limit>0)
                    {
                        const int Copies=1+int((Seed>>16)%uint32(Limit));
                        Row.Parts[0].Units-=Copies*SwapSet.Plates;
                        Row.Parts[1].Units-=Copies*SwapSet.Wires;
                        for(int Item:SwapSet.Items)Row.Parts.Add({Item,Copies});
                    }
                }
            }
            else if(Type(Code)==8)
            {
                // Barter only. The generic station knife matches the armory knife.
                FString Blade=Code<0?Guns[-1-Code].Key.ToString().ToLower():FString(TEXT("knife"));
                Blade.RemoveFromStart(TEXT("uni_"));
                if(Blade==TEXT("knife"))Row.Parts={{27,2},{14,2}};
                else if(Blade==TEXT("jknife"))Row.Parts={{27,3},{13,2},{15,2}};
                else if(Blade==TEXT("zbs64knife"))Row.Parts={{27,4},{15,2}};
                else if(Blade==TEXT("combatknife"))Row.Parts={{27,4},{14,3},{15,3}};
                else if(Blade==TEXT("strong_knife"))Row.Parts={{27,5},{15,2}};
                else if(Blade==TEXT("bhdagger"))Row.Parts={{27,5},{13,2},{15,2}};
                else if(Blade==TEXT("sfknife"))Row.Parts={{27,5},{28,2},{14,2}};
                else if(Blade==TEXT("mastercombat"))Row.Parts={{27,6},{14,3},{15,2}};
                else if(Blade==TEXT("hdagger"))Row.Parts={{27,6},{13,3},{28,1}};
                else if(Blade==TEXT("knifedragon"))Row.Parts={{27,6},{28,3},{15,1}};
                else if(Blade==TEXT("zsh_machete"))Row.Parts={{27,7},{14,3},{15,2}};
                else if(Blade==TEXT("giantknife"))Row.Parts={{27,8},{13,3}};
                else if(Blade==TEXT("katana"))Row.Parts={{27,8},{13,2},{14,2},{15,2}};
                else if(Blade==TEXT("hammer"))Row.Parts={{27,8},{14,4},{15,4}};
                else if(Blade==TEXT("sfsword"))Row.Parts={{27,8},{28,3},{14,2}};
                else if(Blade==TEXT("axe"))Row.Parts={{27,9},{14,4},{28,2}};
                else if(Blade==TEXT("katana_gl"))Row.Parts={{27,10},{13,3},{14,3},{15,2}};
                else Row.Parts={{27,5},{14,2},{28,1}};
            }
            else Row.Parts={{27,1},{15,2}};
            for(const auto& Part:Row.Parts)
            {
                Row.Total+=Book[Part.K].Cash*Part.Units;
                Row.FloorCost+=Book[Part.K].FloorCost*Part.Units;
            }
            if(Pack)Row.Cash=Retail(Row.Total);
        };
        for(int I=0;I<Guns.Num();++I)Build(-1-I,Rows[I]);
        for(int KindId:{6,4,25,26})
        {
            int Model=KindId;
            if(KindId==4||KindId==6)
            {
                const FName Key(KindId==4?TEXT("usp"):TEXT("m4a1"));
                const int Found=Guns.IndexOfByPredicate([Key](const auto& Gun){return Gun.Key==Key;});
                if(Found>=0)Model=-1-Found;
            }
            auto& Generic=Rows[Guns.Num()+Weapon(KindId)];
            Build(Model,Generic);
        }
        return Rows;
    }();
    return Arms[K<0?-1-K:RidgeArmory().Num()+Weapon(K)];
}
static int Price(int K){return Quote(K).Cash;}
static TArray<FNeed> Recipe(int K){return Quote(K).Parts;}
static int Refund(int K)
{
    const int T=Type(K);
    if(T==12||K==0||K==18||K==Pass)return 0;
    return FMath::Max(1,Quote(K).FloorCost*(T==15?95:40)/100);
}
