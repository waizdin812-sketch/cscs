#pragma once
#include "CoreMinimal.h"
// Keep model-specific UV materials (shop labels, furniture screens, safety
// glass, etc.) and world-space stone / timber apart. Slots 51+ are private
// to the new geometry layer, including its clean fallback on partial installs.
namespace IslandSurfaces
{
    enum EExtra : int32
    {
        Stucco=51, Paver=52, Salt=53, Sand=54, Corrugated=55, Gravel=56,
        Grass=57, RockFace=58, Painted=59,
        Apron=60, Lane=61, Furrow=62, Sign=63, RedSport=64, Lawn=65,
        StreetLamp=66, RoomLamp=67, Brushed=68, Enamel=69, SafetyGlass=70, Silk=71,
        Oxbow=72, Thermal=73, Vapor=74, Mooring=75, Canopy=76,
        Bristle=77, Twill=78, Last=Twill
    };
}
