#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "ImageUtils.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Serialization/MemoryReader.h"
#include "Misc/FileHelper.h"
#include "Misc/Compression.h"

struct FUniView
{
    struct FPart {
        TArray<int32> PositionBones,NormalBones;
        TArray<FVector> Points,Normals,P,N;
        TArray<FVector2D> UV;
        TArray<int32> Faces;
    };
    struct FTrack { int32 Frames; float FPS; TArray<FTransform> Samples; };
    FTrack Tracks[5];
    TArray<FPart> Parts;
    TArray<FTransform> Pose;
    int32 Active=0;
    float Time=0,Rate=1;
    UProceduralMeshComponent* Target=nullptr;

    bool Play(FName Name,float Duration=0)
    {
        Active=Name==TEXT("draw")?1:Name==TEXT("shoot")?2:Name==TEXT("reload")?3:Name==TEXT("pullpin")?4:0;
        auto& T=Tracks[Active];
        Time=0;
        Rate=Duration>0?T.Frames/Duration:T.FPS;
        return T.Frames>1;
    }
    // The source stores one insert between opening and closing the bolt.
    void LoadRounds(int32 Count)
    {
        auto& T=Tracks[3];
        check(T.Frames>=93 && Count>=1 && Count<=5);
        const int32 N=Pose.Num();
        TArray<FTransform> Sequence;
        Sequence.Append(T.Samples.GetData(),24*N);
        for(int32 Round=0;Round<Count;++Round)
            Sequence.Append(T.Samples.GetData()+24*N,16*N);
        Sequence.Append(T.Samples.GetData()+(T.Frames-53)*N,53*N);
        T.Samples=MoveTemp(Sequence);
        T.Frames=77+16*Count;
    }
    void Advance(float Dt,bool Init=false,bool Hidden=false)
    {
        Time+=Dt*Rate;
        if(Time>=Tracks[Active].Frames)Play(TEXT("idle"));
        if(Hidden&&!Init)return;
        auto& T=Tracks[Active];
        const int A=int(Time),B=FMath::Min(A+1,T.Frames-1);
        for(int i=0;i<Pose.Num();++i)
            Pose[i].Blend(T.Samples[A*Pose.Num()+i],T.Samples[B*Pose.Num()+i],Time-A);
        for(int i=0;i<Parts.Num();++i){
            auto& S=Parts[i];
            for(int j=0;j<S.P.Num();++j){
                S.P[j]=Pose[S.PositionBones[j]].TransformPosition(S.Points[j]);
                S.N[j]=Pose[S.NormalBones[j]].TransformVector(S.Normals[j]);
            }
            if(Init)Target->CreateMeshSection(i,S.P,S.Faces,S.N,S.UV,{}, {},false);
            else Target->UpdateMeshSection(i,S.P,S.N,S.UV,{}, {});
        }
    }
    bool Load(UProceduralMeshComponent* Mesh,FName Id,int Style)
    {
        Target=Mesh;
        FString Dir=FPaths::ProjectContentDir()/TEXT("RidgeData/University");
        TArray<uint8> Data,Raw;
        if(!FFileHelper::LoadFileToArray(Data,*(Dir/(Id.ToString().ToLower().Mid(4)+TEXT(".bin"))))||Data.Num()<5)return false;
        int32 Size;FMemory::Memcpy(&Size,Data.GetData(),4);
        if(Size<12||Size>128*1024*1024)return false;
        Raw.SetNumUninitialized(Size);
        if(!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Size,Data.GetData()+4,Data.Num()-4))return false;
        FMemoryReader R(Raw);
        int32 Version,Count;R<<Version<<Count;
        if(Version!=941||Count<=0||Count>1024)return false;
        Pose.SetNum(Count);
        for(auto& T:Tracks){
            R<<T.Frames<<T.FPS;
            if(T.Frames<=0||T.Frames>(Size-R.Tell())/(28*Count))return false;
            for(int j=0;j<T.Frames*Count;++j){
                float V[7];R.Serialize(V,sizeof V);
                T.Samples.Emplace(FQuat(V[3],V[4],V[5],V[6]).GetNormalized(),FVector(V[0],V[1],V[2]));
            }
        }
        auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/CSCS/University/M_Uni"));
        if(!Mat)return false;
        int32 Total;R<<Total;
        for(int i=0;i<Total;++i){
            int32 Role,N,F;char Key[21]={};R<<Role;R.Serialize(Key,20);R<<N<<F;
            int64 Bytes=40LL*N+4LL*F;
            if(N<0||F<0||Bytes>Size-R.Tell())return false;
            if(Role && (!Style||(Role!=Style&&Role!=3))){R.Seek(R.Tell()+Bytes);continue;}
            auto& S=Parts.AddDefaulted_GetRef();
            for(int j=0;j<N;++j){
                int32 A,B;R<<A<<B;
                if(!Pose.IsValidIndex(A)||!Pose.IsValidIndex(B))return false;
                S.PositionBones.Add(A);S.NormalBones.Add(B);
                float V[8];R.Serialize(V,sizeof V);
                S.Points.Emplace(V[0],V[1],V[2]);S.Normals.Emplace(V[3],V[4],V[5]);S.UV.Emplace(V[6],V[7]);
            }
            S.P.SetNum(N);S.N.SetNum(N);S.Faces.SetNum(F);R.Serialize(S.Faces.GetData(),4LL*F);
            TArray<uint8> PNG;
            if(!FFileHelper::LoadFileToArray(PNG,*(Dir/(FString(ANSI_TO_TCHAR(Key))+TEXT(".png")))))return false;
            auto* Tex=FImageUtils::ImportBufferAsTexture2D(PNG);
            if(!Tex)return false;
            auto* MID=UMaterialInstanceDynamic::Create(Mat,Mesh);
            MID->SetTextureParameterValue(TEXT("Albedo"),Tex);
            Mesh->SetMaterial(Parts.Num()-1,MID);
        }
        if(R.IsError()||Parts.IsEmpty())return false;
        Play(TEXT("idle")); Advance(0,true);
        return true;
    }
};
