#pragma once
#include "CoreMinimal.h"

namespace IslandGear
{
    enum : int
    {
#define RIDGE_PACK(Symbol,Id,Name,Mass,Price,Models) Symbol=Id,
#include "AmmoTypes.inl"
#undef RIDGE_PACK
        Light=Universal+1,Heavy,SoftVest,HeavyVest,
        Cola,Yogurt=Cola+2,FirstAid=Cola+11,LastAid=FirstAid+11,
        Cap=87,Card=921
    };
    constexpr bool Daily(int K){return K>=Cola&&K<=LastAid;}
    constexpr bool Aid(int K){return K>=FirstAid&&K<=LastAid;}
    constexpr bool Ammo(int K){return K==ACP||K==Nato556||(K>Card&&K<=Universal);}
    constexpr bool Head(int K){return K==Cap||K==9||K==10||K==Light||K==Heavy;}
    constexpr bool Body(int K){return K==11||K==12||K==SoftVest||K==HeavyVest;}
    constexpr bool Gear(int K){return Head(K)||Body(K);}
    constexpr int Rating(int K)
    {
        switch(K)
        {
            case Cap:return 5;
            case Light:return 20;
            case 9:return 34;
            case 10:return 62;
            case Heavy:return 75;
            case SoftVest:return 15;
            case 11:return 23;
            case 12:return 44;
            case HeavyVest:return 60;
            default:return 0;
        }
    }
    constexpr int Kg[]={32,33,35,38,40,44,48};
    constexpr int Slow[]={0,1,3,5,6,8,12};
    constexpr float Pace(int Size){return 1.f-.01f*Slow[Size];}
    constexpr int Spirit(int Energy){return Energy>=50?30:Energy>=35?20:Energy>=25?15:Energy>0?10:0;}
}
