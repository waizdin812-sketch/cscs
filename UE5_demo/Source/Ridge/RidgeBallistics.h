#pragma once
#include "CoreMinimal.h"

// Tangent of the dispersion cone, speed in GoldSrc units/s, distance in cm.
struct FRidgeBallistics
{
    float Damage=32, Kick=1, Speed=230, Retention=.98f, Accuracy=.005f;
    int Pellets=1;
    bool Tube=false;
    float ReloadSeconds=0,Interval=0;
    bool Automatic=false,Catalogued=false;
    bool SinglePress=false,Precision=false;
    float InfectedForce=1;
    // CSCS bio.knockback is keyed by base weapon, independently of camera recoil.
    static float Force(FName Model,int Group)
    {
        static const TMap<FName,float> Values={
            {TEXT("p228"),2.4f},{TEXT("scout"),6.5f},{TEXT("xm1014"),8},{TEXT("mac10"),2.3f},
            {TEXT("aug"),5},{TEXT("elite"),2.4f},{TEXT("fiveseven"),2},{TEXT("ump45"),2.4f},
            {TEXT("sg550"),5.3f},{TEXT("galil"),5.5f},{TEXT("famas"),5.5f},{TEXT("usp"),2.2f},
            {TEXT("glock18"),2},{TEXT("awp"),10},{TEXT("mp5navy"),2.5f},{TEXT("m249"),5.2f},
            {TEXT("m3"),8},{TEXT("m4a1"),5},{TEXT("tmp"),2.4f},{TEXT("g3sg1"),6.5f},
            {TEXT("deagle"),5.3f},{TEXT("sg552"),5},{TEXT("ak47"),6},{TEXT("p90"),2},
            {TEXT("guitar"),5.5f},{TEXT("m24"),6.5f},{TEXT("lugerg"),2},{TEXT("waterpistol"),2},
            {TEXT("anaconda"),5.3f},{TEXT("m79"),5.3f},{TEXT("ddeagle"),2.4f},
            {TEXT("kriss"),2.4f},{TEXT("thompson_gold"),2.4f},{TEXT("wa2000"),6.5f},
            {TEXT("nagant"),6.5f},{TEXT("sl8g"),5.3f},{TEXT("crossbow"),5.3f},
            {TEXT("trg42g"),10},{TEXT("trg42"),10},{TEXT("m95"),10},{TEXT("m400"),10},{TEXT("r93"),10},
            {TEXT("aw50"),10},{TEXT("sl8"),6.5f},{TEXT("svd"),6.5f},{TEXT("svdex"),6.5f},
            {TEXT("ak47gold"),6},{TEXT("ak47dragon"),6},{TEXT("ak47knife"),6},{TEXT("golden_ak47"),6},
            {TEXT("ak47laucher"),6},{TEXT("ak47black"),6},{TEXT("cv47"),6},{TEXT("fnc"),5.5f},
            {TEXT("k1a"),5.5f},{TEXT("k1ase"),5.5f},{TEXT("k1ases"),5.5f},{TEXT("deaglegold"),5.3f},
            {TEXT("cartred"),2},{TEXT("cartblue"),2},{TEXT("mp5tiger"),2.5f},{TEXT("mp5_m203"),2.5f},
            {TEXT("dualkriss"),2},{TEXT("watergun"),2},{TEXT("m14"),5.5f}
        };
        if(const float* Found=Values.Find(Model))return *Found;
        constexpr float Category[]={2.4f,8,2.4f,5,10,5.2f};
        return Group>=0&&Group<int(UE_ARRAY_COUNT(Category))?Category[Group]:1.f;
    }
    float ImpactSpeed(float Multiplier) const
    {
        if(InfectedForce<=0||Multiplier<=0)return 0;
        // Keep the CSCS weapon / strain ordering. Use a short grounded impulse
        // for the island, where a single patrol pistol can fire a whole magazine.
        return 26.f*FMath::Clamp(FMath::Sqrt(InfectedForce*Multiplier),1.2f,5.5f);
    }
    static float ImpactTime(float SpeedCm){return FMath::Clamp(.018f+SpeedCm*.0005f,.03f,.09f);}
    static FRidgeBallistics For(FName Key,int Group)
    {
        // These skins share the base weapon's mechanism. Preserve special-edition
        // magazine sizes, animations and models from the armory.
        FString Model=Key.ToString().ToLower();
        Model.RemoveFromStart(TEXT("uni_"));
        const FName Original(*Model);
        struct FAlias {FName Skin,Base;};
        static const FAlias Skins[]={
            {TEXT("awp_space"),TEXT("awp")},{TEXT("scoutred"),TEXT("scout")},
            {TEXT("m4a1blue"),TEXT("m4a1")},{TEXT("m4a1red"),TEXT("m4a1")},
            {TEXT("ak47red"),TEXT("ak47")},{TEXT("deaglered"),TEXT("deagle")},
            {TEXT("uspred"),TEXT("usp")},{TEXT("glockred"),TEXT("glock18")},
            {TEXT("xm1014red"),TEXT("xm1014")},{TEXT("m249xmas"),TEXT("m249")},
            {TEXT("m249camo"),TEXT("m249")},{TEXT("mg3desert"),TEXT("mg3")},
            {TEXT("mg3_paintmei"),TEXT("mg3")},{TEXT("mg3_paintyuri"),TEXT("mg3")},
            {TEXT("p90lapin"),TEXT("p90")},{TEXT("mp5g"),TEXT("mp5navy")}
        };
        FName Base=Original;
        for(const auto& Skin:Skins)if(Skin.Skin==Original){Base=Skin.Base;break;}
        auto Result=Handling(Base,Group);
        Result.Precision=Group==4||Base==TEXT("awp")||Base==TEXT("scout")||
            Model.Contains(TEXT("m200"))||Model.Contains(TEXT("pgm"))||Model.Contains(TEXT("cheytac"))||
            Model.StartsWith(TEXT("xm2010"))||Model.StartsWith(TEXT("m95"))||Model==TEXT("m82");
        if(Result.Precision && Group!=4)Result.SinglePress=true;
        Result.InfectedForce=Force(Base,Result.Pellets>1?1:Result.Precision?4:Group);
        if(Result.Tube)Result.ReloadSeconds=.48f;
        struct FEntry { FName Id; float Damage,Speed,Kick,Reload,Cycle; int Count; bool Auto,Tube; };
        static const FEntry Rows[]={
#include "CombatCatalog.inl"
        };
        for(const auto& Row:Rows)
        {
            if(Row.Id!=Base)continue;
            Result.Damage=Row.Damage;
            Result.Speed=Row.Speed;
            Result.Kick*=Row.Kick;
            Result.ReloadSeconds=Row.Reload>0?Row.Reload:(Row.Tube?.48f:1.65f);
            Result.Interval=Row.Cycle;
            Result.Pellets=Row.Count;
            Result.Automatic=Row.Auto;
            Result.Tube=Row.Tube;
            Result.Catalogued=true;
            break;
        }
        return Result;
    }
    static FRidgeBallistics Handling(FName Key,int Group)
    {
        FString Id=Key.ToString().ToLower();
        Id.RemoveFromStart(TEXT("uni_"));
        if(Id.StartsWith(TEXT("ksg12"))||Id.StartsWith(TEXT("m1887"))||Id==TEXT("m870")||
            Id==TEXT("uts15g")||Id.StartsWith(TEXT("spas12"))||Id==TEXT("auto5")||Id==TEXT("xm1014m"))
            return {19,1.81f,232,.68f,.042f,8,true};
        if(Id.Contains(TEXT("m200"))||Id.Contains(TEXT("pgm"))||Id.Contains(TEXT("cheytac"))||Id==TEXT("xm2010"))
            return {116,3.48f,209,.992f,.024f};
        if(Id==TEXT("m700")||Id==TEXT("enfield4")||Id==TEXT("m1903")||Id==TEXT("cn53")||Id==TEXT("zhongzheng"))
            return {89,2.62f,224,.982f,.006f};
        if(Id==TEXT("m1garand")||Id==TEXT("m14ebrgold")||Id==TEXT("g43")||Id==TEXT("svt40")||Id==TEXT("mini14")||Id==TEXT("sl8ex"))
            return {53,1.67f,226,.978f,.006f};
        if(Id.StartsWith(TEXT("m16"))||Id==TEXT("nzqlar15"))return {33,1.03f,228,.97f,.0051f};
        if(Id==TEXT("mg3"))return {29,1.48f,210,.95f,.008f};
        if(Id.StartsWith(TEXT("mg36"))||Id==TEXT("mg42"))return {32,1.24f,205,.969f,.007f};
        if(Id.StartsWith(TEXT("pkm"))||Id.StartsWith(TEXT("m60"))||Id==TEXT("dp28"))return {41,1.67f,193,.98f,.007f};
        if(Id.StartsWith(TEXT("m1911")))return {38,1.26f,250,.81f,.0075f};
        if(Id.Contains(TEXT("bizon"))||Id.Contains(TEXT("bison")))return {27,.74f,245,.84f,.006f};
        if(Id.StartsWith(TEXT("ak47")) || Id==TEXT("akm") || Id==TEXT("ak74u"))
            return {36,1.42f,221,.98f,.0055f};
        if(Id.StartsWith(TEXT("m4a1")))return {32,.95f,230,.97f,.005f};
        if(Id.StartsWith(TEXT("mp5")) || Id==TEXT("hkmp5"))return {26,.63f,250,.83f,.006f};
        if(Id.StartsWith(TEXT("deagle")) || Id.Contains(TEXT("kingcobra")))return {54,2.2f,250,.82f,.007f};
        if(Id.StartsWith(TEXT("usp")))return {34,1.05f,250,.79f,.008f};
        if(Id.StartsWith(TEXT("glock")))return {25,.71f,250,.78f,.009f};
        if(Id.StartsWith(TEXT("m249")))return {32,1.36f,220,.97f,.007f};
        if(Id==TEXT("m2")||Id==TEXT("m2n"))return {41,1.7f,193,.98f,.007f};
        if(Id.Contains(TEXT("scout")))return {75,2.6f,260,.98f,.025f};
        if(Id.Contains(TEXT("mosin")))return {103,2.86f,223,.985f,.021f};
        if(Id.Contains(TEXT("as50"))||Id.Contains(TEXT("psg1"))||Id.Contains(TEXT("wa2000")))
            return {77,1.72f,218,.977f,.017f};
        if(Id.Contains(TEXT("m82"))||Id.Contains(TEXT("m95")))return {153,4.3f,186,.99f,.027f};
        if(Id==TEXT("awp"))return {115,3.4f,210,.99f,.025f};
        if(Id==TEXT("zb26"))return {38,1.54f,215,.98f,.006f};
        if(Id==TEXT("type38")||Id==TEXT("kar98k")||Id==TEXT("mosiniron"))return {87,2.55f,226,.98f,.004f};
        if(Id==TEXT("aug"))return {32,1.05f,240,.96f,.0045f};
        if(Id==TEXT("p90"))return {21,.69f,245,.88f,.007f};
        if(Id==TEXT("vssv"))return {40,1.22f,230,.94f,.025f};
        if(Id==TEXT("xm1014"))return {15,1.5f,240,.63f,.042f,6,true};
        if(Id==TEXT("m3"))return {17,2.f,230,.67f,.042f,9,true};
        switch(Group)
        {
        case 0:return {32,1.1f,250,.8f,.008f};
        case 1:return {15,1.8f,230,.65f,.042f,8,false};
        case 2:return {24,.76f,245,.84f,.007f};
        case 4:return {115,3.4f,210,.99f,.025f};
        case 5:return {30,1.5f,205,.96f,.008f};
        case 6:case 7:return {55,0,250,1,0};
        default:return {};
        }
    }
    float Spread(float Velocity,float Pressure,bool Air,bool Duck,bool Scoped,float Aim) const
    {
        const float Run=FMath::Clamp(Velocity/584.2f,0.f,1.f);
        float Cone=Pellets>1?Accuracy+.016f*Run:
            (Scoped?FMath::Lerp(.025f,.001f,Aim):Accuracy*(1-.38f*Aim))+.021f*Run+.003f*Pressure;
        return Air?Cone+.032f:Duck?Cone*.72f:Cone;
    }
    int Loss(float Distance,float Zone,float Power) const
    {
        return FMath::Max(1,FMath::RoundToInt(Damage*Zone*Power*FMath::Pow(Retention,Distance/1270.f)));
    }
    static float HeightZone(double Z)
    {
        return Z>=146?4.f:Z>=103?1.f:Z>=76?1.25f:.75f;
    }
    static float Recover(float Angle,float Added,float Dt)
    {
        return FMath::Min(8.f,FMath::Max(0.f,Angle-(8+.5f*Angle)*Dt)+Added);
    }
};
