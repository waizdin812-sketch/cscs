// Display filters are independent of Lan::Type, which also drives rewards,
// barter recipes and resale. Market codes below zero refer to armory models.
namespace IslandPhone { static bool Handset(int Kind); }

namespace MarketSections
{
    enum ESection : int
    {
        All,Life,Equipment,Items,
        Food,Drinks,Clothing,Medical,Phones,
        Packs,Weapons,Ammo,Helmets,Vests,
        Materials,Other,TradeGoods,Collectibles,
        Pistols,Shotguns,SubmachineGuns,Rifles,Snipers,MachineGuns,Throwables,Melee,
        PistolAmmo,ShotgunAmmo,SubmachineAmmo,RifleAmmo,SniperAmmo,MachineAmmo,SpecialAmmo,UniversalAmmo,Count
    };
    static constexpr const TCHAR* Labels[]={
        TEXT("全部"),TEXT("生活"),TEXT("装备"),TEXT("物品"),
        TEXT("食物"),TEXT("饮品"),TEXT("衣服"),TEXT("医疗"),TEXT("通讯"),
        TEXT("背包"),TEXT("武器"),TEXT("弹药"),TEXT("头盔"),TEXT("防弹衣"),
        TEXT("材料"),TEXT("普通物品"),TEXT("交易品"),TEXT("收藏品"),
        TEXT("手枪"),TEXT("霰弹枪"),TEXT("冲锋枪"),TEXT("步枪"),TEXT("狙击枪"),TEXT("机枪"),TEXT("投掷物"),TEXT("近战"),
        TEXT("手枪弹"),TEXT("霰弹枪弹"),TEXT("冲锋枪弹"),TEXT("步枪弹"),TEXT("狙击枪弹"),TEXT("机枪弹"),TEXT("特种弹"),TEXT("通用弹")
    };
    static_assert(UE_ARRAY_COUNT(Labels)==Count);
    constexpr int Left=90,Top=160,Width=220;
    constexpr int Parent(int Section)
    {
        return Section<Food?Section:Section<Packs?Life:Section<Materials?Equipment:
            Section<Pistols?Items:Section<PistolAmmo?Weapons:Ammo;
    }
    constexpr int RootOf(int Section){return Parent(Parent(Section));}
    // Index shared packs once. A caliber can serve several classes without
    // duplicating products, prices or vault slots.
    static int AmmoMask(int Pack)
    {
        static const auto Masks=[]()
        {
            TMap<int,int> Result;
            for(int I=0;I<RidgeArmory().Num();++I)
                if(const int Key=Lan::PackFor(-1-I))
                    Result.FindOrAdd(Key)|=1<<RidgeArmory()[I].Group;
            return Result;
        }();
        return Masks.FindRef(Pack);
    }
    static bool Matches(int Filter,int Section,int Code)
    {
        if(Filter>=PistolAmmo)
        {
            if(Section!=Ammo)return false;
            if(Filter==UniversalAmmo)return Code==IslandGear::Universal;
            if(Filter==SpecialAmmo)return Code==IslandGear::Special||Code==IslandGear::Rocket||
                Code==IslandGear::Grenade||(Code!=IslandGear::Universal&&!AmmoMask(Code));
            return Code==IslandGear::Universal||(AmmoMask(Code)&(1<<(Filter-PistolAmmo)))!=0;
        }
        return Filter==All||Filter==Section||Filter==Parent(Section)||Filter==RootOf(Section);
    }
    struct FRow
    {
        int Section,Y,Height;
        bool Child() const{return Section>=Food;}
    };
    // The selected filter determines which children are visible, including
    // after a direct link from a recipe, a weapon or a warehouse item.
    static auto Sidebar(int Filter)
    {
        TArray<FRow,TInlineAllocator<18>> Rows;
        int Y=Top;
        for(int Group=All;Group<=Items;++Group)
        {
            Rows.Add({Group,Y,55});Y+=62;
            if(Group==All||Group!=RootOf(Filter))continue;
            for(int Child=Food;Child<Pistols;++Child)if(Parent(Child)==Group)
            {
                Rows.Add({Child,Y,44});Y+=46;
                if(Child!=Filter&&Child!=Parent(Filter))continue;
                for(int Leaf=Pistols;Leaf<Count;++Leaf)if(Parent(Leaf)==Child)
                {
                    Rows.Add({Leaf,Y,36});Y+=38;
                }
            }
            Y+=6;
        }
        return Rows;
    }
    struct FPartLayout
    {
        int Top,Pitch,Height,Font;
        int Row(int Index)const{return Top+Index*Pitch;}
    };
    static constexpr FPartLayout PartLayout(int Count)
    {
        // Keep the last hit box above the cash button at y=799.
        return Count>=5?FPartLayout{650,29,27,19}:Count==4?FPartLayout{654,35,33,21}:
            Count==3?FPartLayout{657,46,43,23}:FPartLayout{666,57,46,24};
    }
    constexpr int AmmoLeft=1274,AmmoTop=568,AmmoWidth=518,AmmoHeight=40;
    static bool OverAmmo(FVector2D Point)
    {
        return Point.X>=AmmoLeft&&Point.X<AmmoLeft+AmmoWidth&&Point.Y>=AmmoTop&&Point.Y<AmmoTop+AmmoHeight;
    }
    static int LinkWidth(int K,int Font=24)
    {
        double W=0;
        for(auto C:Lan::Label(K))W+=C<128?13.68:24.;
        return FMath::Min(208,FMath::CeilToInt(W*Font/24.));
    }
    static bool OverLink(FVector2D Point,int Y,int K,const FPartLayout& Layout)
    {
        return Point.X>=1328&&Point.X<1336+LinkWidth(K,Layout.Font)&&Point.Y>=Y&&Point.Y<Y+Layout.Height;
    }

    static ESection ForCode(int Code)
    {
        const int Type=Lan::Type(Code);
        if(Type>=1&&Type<=8)return ESection(Pistols+Type-1);
        if(Lan::Healing(Code))return Medical;
        if(IslandGear::Ammo(Code))return Ammo;
        if((Code>=13&&Code<=15)||Code==27||Code==28)return Materials;
        if(IslandPhone::Handset(Code))return Phones;
        switch(Type)
        {
            case 9:return Packs;
            case 10:return Helmets;
            case 11:return Vests;
            case 12:return Lan::Catalog[Code].Energy?Drinks:Food;
            case 13:return Clothing;
            case 14:return TradeGoods;
            case 15:return Collectibles;
            default:return Other;
        }
    }
}
