#include "FiveIsles.h"
#include "Misc/FileHelper.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"

namespace Isles
{
    FString Root()
    {
        return FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Isles");
    }

    bool Inflate(const FString& File,TArray<uint8>& Data,int32 Ceiling)
    {
        TArray<uint8> Source;
        if(!FFileHelper::LoadFileToArray(Source,*File)||Source.Num()<13)return false;
        int32 Header[3];
        FMemory::Memcpy(Header,Source.GetData(),12);
        if(Header[0]!=Version||Header[1]<4||Header[1]>Ceiling)return false;
        Data.SetNumUninitialized(Header[1]);
        if(!FCompression::UncompressMemory(NAME_Zlib,Data.GetData(),Data.Num(),Source.GetData()+12,Source.Num()-12)||
            FCrc::MemCrc32(Data.GetData(),Data.Num())!=uint32(Header[2]))
        {
            Data.Reset();
            return false;
        }
        return true;
    }

    bool FWorld::Load()
    {
        TArray<uint8> Raw;
        const int32 Count=Edge*Edge;
        if(!Inflate(Root()/TEXT("Terrain.rdg"),Raw,Count*8)||Raw.Num()!=Count*8)return false;
        constexpr int32 Bits=4096*4096/8;
        const FString Mask=Root()/TEXT("Clearance.bin");
        if(FPaths::FileExists(Mask)&&(!Inflate(Mask,Approach,Bits)||Approach.Num()!=Bits))return false;
        TArray<FString> Rows;
        if(!FFileHelper::LoadFileToStringArray(Rows,*(Root()/TEXT("Districts.tsv")))||
            (Rows.Num()!=33&&Rows.Num()!=41&&Rows.Num()!=51))return false;
        for(const auto& Row:Rows)
        {
            TArray<FString> Fields;
            if(Row.ParseIntoArray(Fields,TEXT("\t"))!=6)return false;
            FWard W;
            W.Key=FCString::Atoi(*Fields[0]);
            W.Name=Fields[1];W.Landmark=Fields[2];
            W.Pin=FVector(FCString::Atod(*Fields[3]),FCString::Atod(*Fields[4]),FCString::Atod(*Fields[5]));
            if(W.Key!=15+Wards.Num()||W.Pin.ContainsNaN()||!Inside(W.Pin.X,W.Pin.Y))return false;
            Wards.Add(MoveTemp(W));
        }
        if(Wards.Num()>=51)
        {
            if(!FFileHelper::LoadFileToStringArray(Rows,*(Root()/TEXT("Tunnels.tsv")))||Rows.Num()>2500)return false;
            FString Link;
            FVector LastPoint=FVector::ZeroVector;
            for(const FString& Record:Rows)
            {
                TArray<FString> Parts;
                if(Record.ParseIntoArray(Parts,TEXT("\t"))!=5)return false;
                const FVector Here(FCString::Atod(*Parts[1]),FCString::Atod(*Parts[2]),FCString::Atod(*Parts[3]));
                const double Width=FCString::Atod(*Parts[4]);
                if(Here.ContainsNaN()||!Inside(Here.X,Here.Y)||!(Width>2.&&Width<12.))return false;
                if(Link==Parts[0])
                {
                    if(FVector::DistSquared(LastPoint,Here)>100.)return false;
                    Bores.Add(FBore{LastPoint,Here,Width});
                }
                Link=Parts[0];
                LastPoint=Here;
            }
            if(Bores.IsEmpty())return false;
        }
        const FString DirectoryFile=Root()/TEXT("Directory.tsv");
        if(!Directory.Import(DirectoryFile))
        {
            UE_LOG(LogTemp,Error,TEXT("ISLES invalid map directory %s"),*DirectoryFile);
            return false;
        }
        Cells.SetNumUninitialized(Count);
        FMemory::Memcpy(Cells.GetData(),Raw.GetData(),Raw.Num());
        for(const auto& Cell:Cells)
        {
            if(Cell.Valid()&&(Cell.Material<FirstFinish||Cell.Material>=Inscription||Cell.Ward>14+Wards.Num()))
            {
                Cells.Reset();return false;
            }
        }
        for(int32 J=0;J<ClimateSide;++J)
            for(int32 I=0;I<ClimateSide;++I)
            {
                const double X=Origin+(I+.5)*Extent/ClimateSide,Y=Origin+(J+.5)*Extent/ClimateSide;
                ClimateSites.Emplace(X,Y,Elevation(X,Y,0.f));
            }
        return true;
    }

    bool FWorld::InsideTunnel(FVector Metres) const
    {
        if(Metres.Y>-1550.||Metres.Z>33.||Metres.Z< -16.)return false;
        for(const FBore& Span:Bores)
        {
            if(FMath::Abs(Span.A.X-Metres.X)>18.||FMath::Abs(Span.A.Y-Metres.Y)>18.)continue;
            const FVector Axis=Span.B-Span.A;
            const double Station=FMath::Clamp(FVector2D::DotProduct(FVector2D(Metres-Span.A),FVector2D(Axis))/
                FMath::Max(.0001,Axis.SizeSquared2D()),0.,1.);
            const FVector Delta=Metres-(Span.A+Axis*Station);
            if(Delta.Z>=-.55&&Delta.Z<6.22&&Delta.SizeSquared2D()<=Span.Radius*Span.Radius)return true;
        }
        return false;
    }

    float FWorld::Elevation(double X,double Y,float Fallback) const
    {
        if(!Active()||!Inside(X,Y))return Fallback;
        const double U=(X-Origin)/Pitch,V=(Y-Origin)/Pitch;
        const int32 I=int32(U),J=int32(V);
        const auto& A=At(I,J);
        const auto& B=At(I+1,J);
        const auto& C=At(I,J+1);
        const auto& D=At(I+1,J+1);
        if(!A.Valid()&&!B.Valid()&&!C.Valid()&&!D.Valid())return Fallback;
        const float S=float(U-I),T=float(V-J);
        const float Z=S+T<=1.f ? A.Z()+(B.Z()-A.Z())*S+(C.Z()-A.Z())*T :
            D.Z()+(C.Z()-D.Z())*(1.f-S)+(B.Z()-D.Z())*(1.f-T);
        return InCentre(X,Y)?FMath::Max(Z,Fallback):Z;
    }
}
