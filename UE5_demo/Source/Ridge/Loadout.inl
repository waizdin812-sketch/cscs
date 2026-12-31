// Included inside Lan after Code(). Preserve 7/8 for old USP/M4 saves.
struct FPackRow { int Kind; const TCHAR* Keys; };
static constexpr FPackRow Packs[]={
#define RIDGE_PACK(Symbol,Id,Name,Mass,Price,Models) {Id,Models},
#include "AmmoTypes.inl"
#undef RIDGE_PACK
};
static const TMap<FName,int>& ModelPacks()
{
    static const auto Lookup=[]()
    {
        TMap<FName,int> Result;
        for(const auto& Row:Packs)
        {
            TArray<FString> Keys;
            FString(Row.Keys).ParseIntoArrayWS(Keys);
            for(const auto& Key:Keys)Result.Add(FName(*Key),Row.Kind);
        }
        return Result;
    }();
    return Lookup;
}
static int PackFor(int Model)
{
    if(Model>=0)return Model==4?7:Model==6?8:0;
    const auto& Gun=RidgeArmory()[-1-Model];
    if(Gun.Group>=6)return 0;
    const int Pack=ModelPacks().FindRef(Gun.Key);
    return Pack?Pack:int(IslandGear::Special);
}
static constexpr int GroupsPerPack=5;
static int MagazineRounds(int Model)
{
    if(Model>=0)return Model==4?12:Model==6?30:0;
    const auto& Gun=RidgeArmory()[-1-Model];
    return Gun.Group<6?int(Gun.Rounds):0;
}
static int PackRounds(int Model){return GroupsPerPack*MagazineRounds(Model);}
int AmmoTarget(const FLanWorld* State,const FLanRunner& Runner,int Pack)
{
    int First=INDEX_NONE;
    for(int J=0;J<Runner.Bag.Num();++J)
    {
        const auto& It=Runner.Bag[J];
        if(It.Kind!=4&&It.Kind!=6)continue;
        const int Match=PackFor(State?Code(*State,It):It.Kind);
        if(!Match||(Pack!=IslandGear::Universal&&Pack!=Match))continue;
        if(It.Id==Runner.Equipped)return J;
        if(First==INDEX_NONE)First=J;
    }
    return First;
}
// Apply to the stored gun. The caller mirrors the delta into the active pawn
// and consumes the pack only after a successful match.
static int Supply(const FLanWorld& State,FLanRunner& Runner,int Pack,int& Target,bool Conserve=false)
{
    Target=AmmoTarget(&State,Runner,Pack);
    if(Target==INDEX_NONE)return 0;
    auto& Gun=Runner.Bag[Target];
    const int Model=Code(State,Gun);
    const int Amount=PackRounds(Model);
    if(Conserve&&Gun.Spare>=2*MagazineRounds(Model))return 0;
    Gun.Spare+=Amount;
    return Amount;
}
static void Drink(FLanRunner& Runner,const FProduct& Spec)
{
    if(Spec.Energy)Runner.Rest=FMath::Min(100.f,Runner.Rest+IslandGear::Spirit(Spec.Energy));
}
static void ApplyAid(FLanRunner& Runner,int& Health,int K)
{
    const auto& Item=Catalog[K];
    Health=FMath::Min(100,Health+Item.Heal);
    Runner.Energy=FMath::Min(100.f,Runner.Energy+Item.Boost);
    Runner.Rest=FMath::Min(100.f,Runner.Rest+Item.Focus);
}
static int ArtKind(int K)
{
    if(IslandGear::Daily(K))return IslandGear::Aid(K)?(Catalog[K].Heal>=35?2:5):(Catalog[K].Heat?613:616);
    if(K<=Pass)return K;
    if(IslandGear::Ammo(K))return K==IslandGear::Para||K==IslandGear::AE?7:8;
    if(IslandGear::Head(K))return K==IslandGear::Light?9:10;
    return K==IslandGear::SoftVest?11:12;
}
static FString Specs(int K)
{
    if(Healing(K))
    {
        const auto& Item=Catalog[K];
        FString Result=FString::Printf(TEXT("生命 +%d"),Healing(K));
        if(Item.Boost)Result+=FString::Printf(TEXT("   体力 +%d"),Item.Boost);
        if(Item.Focus)Result+=FString::Printf(TEXT("   精神 +%d"),Item.Focus);
        return Result;
    }
    if(const int Pack=PackFor(K))return TEXT("   /   ")+Label(Pack);
    if(IslandGear::Ammo(K))return FString::Printf(TEXT("   /   %s   /   每包 %d 组   /   每组满弹容量"),
        K==IslandGear::Universal?TEXT("所有枪械"):TEXT("适配枪械"),GroupsPerPack);
    if(IslandGear::Gear(K))
    {
        const TCHAR* Effect=K==IslandGear::Cap?TEXT("视野完整"):K==10?TEXT("防弹玻璃"):
            K==IslandGear::Heavy?TEXT("重度黑边"):IslandGear::Head(K)?TEXT("轻度黑边"):TEXT("");
        return FString::Printf(TEXT("   /   %s防护 %d%%   %s"),IslandGear::Head(K)?TEXT("头部"):TEXT("身体"),IslandGear::Rating(K),Effect);
    }
    if(K>=18&&K<=24)
    {
        const int N=K-18;
        return FString::Printf(TEXT("   /   %dx%d%s  %d格  %dkg  移速 -%d%%"),Width[N],Height[N],
            N==4?TEXT(" 双层"):TEXT(""),Width[N]*Height[N],IslandGear::Kg[N],IslandGear::Slow[N]);
    }
    return FString();
}

// 8 x 5, in the same order as Tools/LoadoutIcons.py.
static int IconIndex(int K)
{
    if(K==5)return 39;
    if(K==7||K==8)return K-7;
    return K>=IslandGear::Para&&K<=IslandGear::HeavyVest?K-IslandGear::Para+2:INDEX_NONE;
}
