#pragma once
#include "CoreMinimal.h"
#include "Serialization/MemoryReader.h"

// ResidentDaily.bin is frame-major. Each frame contains all four skinning palettes.
namespace ResidentPose
{
    constexpr int Models=4, Bones=64, Palette=Bones*12, Width=Models*Palette;
    enum EClip
    {
        Idle, Walk, Run, Talk, Strike, Reach, Sprint, Dead, Pickup, Cover, Crouch,
        Repair, Seated, SeatChat, SquatCycle, SeatConversation, RestCycle, CrouchWalk,
        SeatRest, Count
    };
    constexpr int Styles=8;
    inline int Style(int Seed,int Key,int Clip)
    {
        if(Clip<Idle||Clip>Run)return INDEX_NONE;
        const uint32 Roll=HashCombineFast(GetTypeHash(Seed),GetTypeHash(Key*3u+uint32(Clip)));
        FRandomStream Random(int32(Roll&0x7fffffffu));
        const int Pick=Random.RandRange(0,Clip==Idle?2:3);
        return Pick==0?INDEX_NONE:(Clip==Idle?0:Clip==Walk?2:5)+Pick-1;
    }
    inline bool AppendStyles(TArray<float>& Poses,int* Starts,int* Lengths)
    {
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/ResidentStyles.bin"))))return false;
        FMemoryReader In(Bytes);
        int32 Magic,Clips,Bodies;
        In<<Magic<<Clips<<Bodies;
        if(In.IsError()||Magic!=13402||Clips!=Styles||Bodies!=Models)return false;
        for(int I=0;I<Styles;++I)
        {
            int32 N=0;In<<N;
            if(In.IsError()||N<12||N>150||In.TotalSize()-In.Tell()<N*Width*4)return false;
            Starts[I]=Poses.Num()/Width;Lengths[I]=N;
            int Offset=Poses.AddUninitialized(N*Width);
            In.Serialize(Poses.GetData()+Offset,N*Width*4);
        }
        return !In.IsError()&&In.AtEnd();
    }
    inline int Model(int Id)
    {
        if(Id>=17&&Id<=19)return 3;
        if(Id==23)return 2;
        return Id%Models;
    }
    inline bool Load(TArray<float>& Output,int* Starts,int* Lengths,bool FirstTwo=false)
    {
        TArray<uint8> Raw;
        if(!FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Citizens/ResidentDaily.bin"))))return false;
        FMemoryReader In(Raw);
        int32 Magic=0,Clips=0,Variants=0;
        In<<Magic<<Clips<<Variants;
        if(In.IsError()||Magic!=12304||Clips!=Count||Variants!=Models)return false;
        TArray<float> Values;
        for(int Clip=0;Clip<(FirstTwo?2:Count);++Clip)
        {
            int32 Frames=0;
            In<<Frames;
            if(In.IsError()||Frames<3||Frames>360||In.TotalSize()-In.Tell()<int64(Frames)*Width*4)return false;
            Starts[Clip]=Values.Num()/Width;
            Lengths[Clip]=Frames;
            int Begin=Values.AddUninitialized(Frames*Width);
            In.Serialize(Values.GetData()+Begin,Frames*Width*4);
            if(In.IsError())return false;
        }
        if(!FirstTwo&&!In.AtEnd())return false;
        Output=MoveTemp(Values);
        return true;
    }
}

