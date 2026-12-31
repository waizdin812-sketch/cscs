#pragma once
#include "CoreMinimal.h"
#include "Serialization/MemoryReader.h"

// ResidentDaily.bin is frame-major. Each frame contains all four skinning palettes.
namespace ResidentPose
{
    // Mesh IDs are independent of the four interleaved motion palettes.
    constexpr int ExtraCount=20;
    inline int ExtraPalette(int Number){return Number>=7&&Number<=12?3:0;}
    inline FString WithMesh(const FString& Identity,int MeshId)
    {
        if(MeshId<1||MeshId>ExtraCount)return Identity;
        FString Result=Identity.Left(3);
        Result.AppendChar(TCHAR('A'+MeshId-1));
        return Result;
    }
    inline int MeshId(const FString& Identity)
    {
        return Identity.Len()==4&&Identity[3]>='A'&&Identity[3]<'A'+ExtraCount?Identity[3]-'A'+1:0;
    }
    constexpr int Models=4, Bones=64, Palette=Bones*12, Width=Models*Palette;
    enum EClip
    {
        Idle, Walk, Run, Talk, Strike, Reach, Sprint, Dead, Pickup, Cover, Crouch,
        Repair, Seated, SeatChat, SquatCycle, SeatConversation, RestCycle, CrouchWalk,
        SeatRest, Count
    };
    // Bed clips have a separate bank and a mattress-relative vertical origin.
    constexpr int Bed=84,Bread=85,Cabin=86,Stairs=87,Chair=88,Prepare=89;
    constexpr int Styles=8;
    // Measure net progress over a short window. Two opposite corrections
    // may each be longer than a normal step without advancing the walker.
    struct FStrideProgress
    {
        FVector Anchor=FVector::ZeroVector,Previous=FVector::ZeroVector;
        double Started=-1.,LastSample=-1.,Travel=0.;
        bool Waiting=false;
        bool Stationary(const FVector& Position,double Seconds)
        {
            const bool Restart=LastSample<0.||Seconds<LastSample||Seconds-LastSample>.6;
            LastSample=Seconds;
            const double Step=FVector::Dist2D(Position,Previous);
            Previous=Position;
            const double Net=FVector::Dist2D(Position,Anchor);
            if(Restart||Step>135.||(Waiting&&Net>=20.))
            {
                Anchor=Position;
                Started=Seconds;
                Travel=0.;
                Waiting=false;
            }
            else if(!Waiting)
            {
                Travel+=Step;
                if(Seconds-Started>=.24)
                {
                    Waiting=Net<8.||Net<Travel*.38;
                    Anchor=Waiting?(Anchor+Position)*.5:Position;
                    Started=Seconds;
                    Travel=0.;
                }
            }
            return Waiting;
        }
    };
    inline int Style(int Seed,int Key,int Clip)
    {
        // Only the daily gait bank has the fitted 30/24-frame foot support.
        if(Clip!=Idle)return INDEX_NONE;
        const uint32 Roll=HashCombineFast(GetTypeHash(Seed),GetTypeHash(Key*3u+uint32(Clip)));
        FRandomStream Random(int32(Roll&0x7fffffffu));
        return Random.RandRange(0,2)-1;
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
            if(I>=2){Starts[I]=Lengths[I]=0;In.Seek(In.Tell()+N*Width*4);continue;}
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

