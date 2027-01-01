#pragma once

// Metres. Load outside the protected radius, release farther away, and
// keep a recently rendered figure through another band at the boundary.
namespace CharacterRange
{
    struct FBand
    {
        double Original;
        constexpr double Protected()const{return Original*2.;}
        constexpr double Radius(bool Loaded,bool OnScreen=false)const
        {
            return Protected()+(Loaded?(OnScreen?40.:22.):12.);
        }
        constexpr double Cm(bool Loaded,bool OnScreen=false)const{return Radius(Loaded,OnScreen)*100.;}
    };
    inline constexpr FBand Adventurer{36.},Street{76.},Commuter{85.5},Interior{34.},Guest{43.};
    inline constexpr FBand IslandPost{84.},Shore{91.},Counter{88.},Beach{66.},Fallen{43.};
    inline constexpr FBand Sleeper{19.8},Motorist{104.},Infected{84.};
}
