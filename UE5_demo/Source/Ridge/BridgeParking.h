#pragma once

#include "IslandTransit.h"
#include "FiveIsles.h"
#include "Misc/Crc.h"
#include "Serialization/MemoryReader.h"

namespace IslandTransit
{
// The old city survey predates the two viaduct abutments. The optional
// supplement replaces only geometry at the affected addresses. Leave
// the original resident, stop, link and appointment indices intact.
struct FBridgeParking
{
    TMap<int32,FStop> Spaces;
    TMap<int32,FLink> Manoeuvres;

    bool Read(const TArray<uint8>& Original,int32 SpaceCount,int32 LinkCount)
    {
        const FString File=Isles::Root()/(IslandLayout::Survey()?TEXT("BaysSurvey.bin"):TEXT("Bays.bin"));
        TArray<uint8> Data;
        if(!FPaths::FileExists(File))return true;
        if(!Isles::Inflate(File,Data,4*1024*1024)||Data.Num()<16)return false;
        FMemoryReader Input(Data);
        int32 Version=0,Bays=0,Drives=0;
        uint32 Source=0;
        Input<<Version<<Source<<Bays<<Drives;
        if(Version!=18301||Source!=FCrc::MemCrc32(Original.GetData(),Original.Num())||
           Bays<1||Bays>16||Drives<2||Drives>96)return false;
        for(int32 I=0;I<Bays;++I)
        {
            int32 Index=0,Count=0;
            FStop Change;
            FVector3f Centre;
            Input<<Index<<Change.Door<<Change.Bay<<Count<<Change.Entrance<<Change.Landing;
            Input.Serialize(&Centre,12);
            Input<<Change.Heading;
            if(Input.IsError()||Index<0||Index>=SpaceCount||Spaces.Contains(Index)||
               Count<2||Count>800||Change.Entrance<0||Change.Entrance>=Count||
               Change.Landing< -1||Change.Landing>=Count||Centre.ContainsNaN()||
               !FMath::IsFinite(Change.Heading)||Input.TotalSize()-Input.Tell()<Count*12)return false;
            Change.At=FVector(Centre);
            Change.Line.SetNumUninitialized(Count);
            Input.Serialize(Change.Line.GetData(),Count*12);
            Spaces.Add(Index,MoveTemp(Change));
        }
        for(int32 I=0;I<Drives;++I)
        {
            int32 Index=0,Count=0;
            FLink Change;
            Input<<Index<<Change.Start<<Change.End<<Count;
            if(Input.IsError()||Index<0||Index>=LinkCount||Manoeuvres.Contains(Index)||
               (!Spaces.Contains(Change.Start)&&!Spaces.Contains(Change.End))||
               Count<2||Count>5500||Input.TotalSize()-Input.Tell()<int64(Count)*int64(sizeof(FPoint)))return false;
            Change.Curve.SetNumUninitialized(Count);
            Input.Serialize(Change.Curve.GetData(),int64(Count)*sizeof(FPoint));
            Manoeuvres.Add(Index,MoveTemp(Change));
        }
        return Input.AtEnd()&&!Input.IsError();
    }
};
}
