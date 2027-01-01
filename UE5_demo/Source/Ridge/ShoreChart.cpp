#include "Lanwan.h"
#include "FiveIsles.h"
#include "ImageUtils.h"
#include "Engine/Texture2D.h"
#include "HAL/FileManager.h"
#include "Misc/Crc.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

namespace Isles::LocalChart
{
    constexpr int32 VersionId=0x314D3549;
    constexpr int32 Columns=24;
    constexpr int32 BandSize=4*Columns;
    constexpr double Span=51200.;
    constexpr int32 CentralOffset=8;

    // A truncated or missing optional chart cannot invalidate a journey.
    // Read just one compressed PNG when crossing a sector boundary.
    bool TileBytes(int32 TileIndex,TArray<uint8>& Png)
    {
        if(TileIndex<0||TileIndex>=Columns*Columns)return false;
        const int32 Strip=TileIndex/BandSize;
        const FString Source=Root()/FString::Printf(TEXT("Seaway%d.bin"),Strip);
        TUniquePtr<FArchive> File(IFileManager::Get().CreateFileReader(*Source,FILEREAD_Silent));
        constexpr int64 TableSize=8+BandSize*12;
        if(!File||File->TotalSize()<TableSize)return false;
        int32 Signature=0,Section=0;
        *File<<Signature<<Section;
        if(Signature!=VersionId||Section!=Strip)return false;
        File->Seek(8+12*(TileIndex%BandSize));
        int32 Position=0,Bytes=0;
        uint32 Expected=0;
        *File<<Position<<Bytes<<Expected;
        if(File->IsError()||Position<TableSize||Bytes<24||Bytes>3800000||
           int64(Position)+Bytes>File->TotalSize())return false;
        Png.SetNumUninitialized(Bytes);
        File->Seek(Position);
        File->Serialize(Png.GetData(),Bytes);
        if(File->IsError()||FCrc::MemCrc32(Png.GetData(),Bytes)!=Expected)return false;
        constexpr uint8 Mark[]={137,80,78,71,13,10,26,10};
        if(FMemory::Memcmp(Png.GetData(),Mark,sizeof(Mark))!=0)return false;
        const auto ExtentAt=[&Png](int32 Start)
        {
            return (uint32(Png[Start])<<24)|(uint32(Png[Start+1])<<16)|
                   (uint32(Png[Start+2])<<8)|uint32(Png[Start+3]);
        };
        const uint32 Width=ExtentAt(16);
        return (Width==512u||Width==1024u)&&ExtentAt(20)==Width;
    }
}

bool FLanwan::LoadShoreFronts()
{
    TArray<uint8> SurveyBytes;
    const FString SurveyFilename=Isles::Root()/TEXT("Fronts.bin");
    if(!FPaths::FileExists(SurveyFilename)||!FFileHelper::LoadFileToArray(SurveyBytes,*SurveyFilename)||
       SurveyBytes.Num()<8)return false;
    FMemoryReader SurveyReader(SurveyBytes);
    int32 Signature=0,TotalSites=0;
    SurveyReader<<Signature<<TotalSites;
    if(Signature!=Isles::LocalChart::VersionId||TotalSites<=0||TotalSites>60000||
       SurveyBytes.Num()!=8+40*TotalSites)return false;
    TArray<FMapBlock> Additions;
    Additions.Reserve(TotalSites);
    int32 LastSite=0;
    for(int32 SiteIndex=0;SiteIndex<TotalSites;++SiteIndex)
    {
        auto& BuildingRecord=Additions.AddDefaulted_GetRef();
        int32 SiteCode=0;
        SurveyReader<<SiteCode<<BuildingRecord.Height;
        if(SiteCode<=LastSite||BuildingRecord.Height<1||BuildingRecord.Height>1000)return false;
        LastSite=SiteCode;
        for(int32 Corner=0;Corner<4;++Corner)
        {
            int32 Easting=0,Northing=0;
            SurveyReader<<Easting<<Northing;
            if(!Isles::FWorld::Inside(Easting*.01,Northing*.01))return false;
            BuildingRecord.Outline.Emplace(Easting,Northing);
            BuildingRecord.Center+=BuildingRecord.Outline.Last()*.25;
        }
        for(const auto& Point:BuildingRecord.Outline)
            BuildingRecord.Radius=FMath::Max(BuildingRecord.Radius,(Point-BuildingRecord.Center).Size());
        if(BuildingRecord.Radius<30.||BuildingRecord.Radius>28000.)return false;
        BuildingRecord.Indices={0,1,2,0,2,3};
    }
    if(SurveyReader.IsError()||!SurveyReader.AtEnd())return false;
    Blocks.Append(MoveTemp(Additions));
    return true;
}

FVector2D FLanwan::ChartTileOrigin(int32 TileKey)
{
    if(TileKey<64)return FVector2D(TileKey%8,TileKey/8)*51200.-FVector2D(102400.,102400.);
    const int32 IndexInAtlas=TileKey-64;
    return FVector2D(IndexInAtlas%Isles::LocalChart::Columns,IndexInAtlas/Isles::LocalChart::Columns)*
        Isles::LocalChart::Span+FVector2D(Isles::Origin*100.,Isles::Origin*100.);
}

void FLanwan::CacheChartTiles(const FVector2D& FocusCM,double RangeCM,bool UseShores,bool IncludeCore)
{
    constexpr int32 GridSize=Isles::LocalChart::Columns;
    const auto CellIndex=[](double Coordinate)
    {
        return FMath::FloorToInt((Coordinate-Isles::Origin*100.)/Isles::LocalChart::Span);
    };
    const int32 West=FMath::Max(0,CellIndex(FocusCM.X-RangeCM));
    const int32 East=FMath::Min(GridSize-1,CellIndex(FocusCM.X+RangeCM));
    const int32 North=FMath::Max(0,CellIndex(FocusCM.Y-RangeCM));
    const int32 South=FMath::Min(GridSize-1,CellIndex(FocusCM.Y+RangeCM));
    TSet<int32> Required;
    auto LoadImage=[this,&Required](int32 TileKey)
    {
        Required.Add(TileKey);
        if(Tiles.Contains(TileKey))return;
        TArray<uint8> Encoded;
        const bool Loaded=TileKey<64?
            FFileHelper::LoadFileToArray(Encoded,*(FPaths::ProjectContentDir()/
                FString::Printf(TEXT("RidgeData/Lanwan/Relief/%d.png"),TileKey))):
            Isles::LocalChart::TileBytes(TileKey-64,Encoded);
        // A null entry is an empty overlap tile or an unavailable image.
        // Cache it only until the viewer leaves the current area.
        UTexture2D* Image=Loaded?FImageUtils::ImportBufferAsTexture2D(Encoded):nullptr;
        Tiles.Add(TileKey,TStrongObjectPtr<UTexture2D>(Image));
    };
    for(int32 YCell=North;YCell<=South;++YCell)
    for(int32 XCell=West;XCell<=East;++XCell)
    {
        const int32 OldX=XCell-Isles::LocalChart::CentralOffset;
        const int32 OldY=YCell-Isles::LocalChart::CentralOffset;
        if(IncludeCore&&OldX>=0&&OldX<8&&OldY>=0&&OldY<8)LoadImage(OldY*8+OldX);
        if(UseShores)LoadImage(64+YCell*GridSize+XCell);
    }
    for(auto It=Tiles.CreateIterator();It;++It)
        if(!Required.Contains(It.Key()))It.RemoveCurrent();
}
