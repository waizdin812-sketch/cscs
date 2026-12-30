#include "IslandSlots.h"
namespace IslandSurfaces
{
    static const struct FBinding { int32 Slot; const TCHAR* Asset; int32 Base; } Palette[]={
        {0,TEXT("Masonry"),0},{1,TEXT("Brick"),1},{3,TEXT("Plaster"),3},{4,TEXT("Timber"),4},
        {5,TEXT("Tile"),5},{6,TEXT("Oak"),6},{7,TEXT("Setts"),7},{8,TEXT("Tar"),8},
        {9,TEXT("Metal"),9},{10,TEXT("Rock"),10},{16,TEXT("Tide"),16},{20,TEXT("Satin"),20},
        {22,TEXT("Porcelain"),22},{28,TEXT("Roadbed"),28},
        {33,TEXT("Boards"),6},{36,TEXT("Loam"),27},{38,TEXT("Glazed"),22},
        {IslandRooms::Concourse,TEXT("Concourse"),5},
        {Stucco,TEXT("Stucco"),3},{Paver,TEXT("Paver"),7},{Salt,TEXT("Salt"),3},
        {Sand,TEXT("Sand"),14},{Corrugated,TEXT("Corrugated"),9},{Gravel,TEXT("Gravel"),10},
        {Grass,TEXT("Green"),13},{RockFace,TEXT("Rock"),10},{Painted,TEXT("Painted"),3},
        {Apron,TEXT("Apron"),28},{Lane,TEXT("Lane"),8},{Furrow,TEXT("Furrow"),27},
        {Sign,nullptr,29},{RedSport,TEXT("Sport"),3},{Lawn,TEXT("Lawn"),13},
        {StreetLamp,nullptr,12},{RoomLamp,nullptr,12},
        {Brushed,TEXT("Brushed"),20},{Enamel,TEXT("Enamel"),3},{SafetyGlass,TEXT("SafetyGlass"),19},
        {15,TEXT("Estuary"),15},{Silk,TEXT("Silk"),59},
        {Oxbow,TEXT("Oxbow"),15},{Thermal,TEXT("Thermal"),15},
        {Vapor,TEXT("Vapor"),19},{Mooring,TEXT("Mooring"),4},
        {Canopy,TEXT("Canopy"),Grass},
        {Bristle,TEXT("Bristle"),3},{Twill,TEXT("Twill"),3}
    };
    static float Course(const FVector& Origin)
    {
        const int32 I=FMath::RoundToInt32(Origin.X*0.5);
        const int32 J=FMath::RoundToInt32(Origin.Y*0.5);
        return float(GetTypeHash(FIntPoint(I,J))%251u+2u)/255.f;
    }
}

void ARidgeIsland::LoadIslandSurfaces()
{
    while(Surfaces.Num()<=IslandSurfaces::Last)Surfaces.Add(Surfaces[0].Get());
    int32 LoadedCount=0;
    for(const auto& Binding:IslandSurfaces::Palette)
    {
        if(Binding.Slot>=33 && Binding.Slot<=IslandRooms::SurfaceLast && FabricVersion!=IslandRooms::Version)continue;
        if(Binding.Slot>IslandRooms::SurfaceLast)Surfaces[Binding.Slot]=Surfaces[Binding.Base];
        if(!Binding.Asset)continue;
        const FString Package=FString::Printf(TEXT("/Game/Weathered/M_%s"),Binding.Asset);
        if(!FPackageName::DoesPackageExist(Package))continue;
        const FString ObjectName=Package+TEXT(".M_")+Binding.Asset;
        auto* Parent=LoadObject<UMaterialInterface>(nullptr,*ObjectName);
        if(!Parent)continue;
        IslandFinishes.Add(Binding.Slot,UMaterialInstanceDynamic::Create(Parent,this));
        ++LoadedCount;
        if(Binding.Slot==16)HasTerrainScans=true;
    }
    if(CampusLetters)Surfaces[IslandSurfaces::Sign]=CampusLetters;
    UE_LOG(LogTemp,Display,TEXT("ISLAND surfaces=%d terrain=%d"),LoadedCount,int32(HasTerrainScans));
}
