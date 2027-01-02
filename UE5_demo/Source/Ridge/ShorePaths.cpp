#include "IslandDirectory.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Isles
{
    static bool AppendWalk(FDrive& Chain,const FVector& Point)
    {
        if(Point.ContainsNaN()||FMath::Abs(Point.X)>7400.||FMath::Abs(Point.Y)>7400.||
            Point.Z< -10.||Point.Z>1600.||Chain.Nodes.Num()>=512)return false;
        FLaneNode Marker;
        Marker.Feet=Point;
        if(!Chain.Nodes.IsEmpty())
        {
            FLaneNode& Last=Chain.Nodes.Last();
            const FVector Delta=Point-Last.Feet;
            const double Length=Delta.Size();
            if(Length<.025)return true;
            if(Length>21.||FMath::Abs(Delta.Z)>Length*.54+.185)return false;
            Marker.Along=Last.Along+Length;
            Marker.Facing=Last.Facing=Delta.Rotation().Yaw;
        }
        Chain.Nodes.Add(Marker);
        return true;
    }

    static bool FromCellar(FFootway& Way,const FCellar& Home)
    {
        if(Home.Trail.Num()<6)return false;
        Way.Cellar=Home.Key;
        for(int32 J=Home.Trail.Num()-1;J>=0;--J)
        {
            if(!AppendWalk(Way.Path,Home.Trail[J]))return false;
            if(J==1)Way.Hinge=Way.Path.Length()-1.46;
        }
        Way.Threshold=Way.Path.Length();
        return true;
    }
}

void Isles::FFootway::At(double Along,bool Inbound,FVector& Feet,double& Heading) const
{
    const double Position=FMath::Clamp(Along,0.,Path.Length());
    Path.Pose(Position,Feet,Heading);
    FVector Ahead,Behind;
    double UnusedYaw=0.;
    Path.Pose(Position+.41,Ahead,UnusedYaw);
    Path.Pose(Position-.41,Behind,UnusedYaw);
    // Ease over each turn for only the last part of a stride. A long
    // straight walk should not yaw gradually towards the next street.
    if(FVector::DistSquared2D(Ahead,Behind)>.0001)
        Heading=(Inbound?Behind-Ahead:Ahead-Behind).Rotation().Yaw;
    else if(Inbound)Heading=FRotator::NormalizeAxis(Heading+180.);
}

bool Isles::FDirectory::ReadFootways(const FString& Filename,bool Roadside)
{
    if(!Roadside)
    {
        Footways.Reset();
        ExitsToShops.Reset();
    }
    if(!FPaths::FileExists(Filename))return true;
    TArray<FString> Rows;
    if(!FFileHelper::LoadFileToStringArray(Rows,*Filename)||Rows.Num()>240000||Rows.IsEmpty())return false;
    TMap<int32,FFootway> Entries;
    TMap<int32,int32> Passage;
    TArray<FString> Parts;
    TMap<int32,int32> Cursor;
    for(const FString& Line:Rows)
    {
        Line.ParseIntoArray(Parts,TEXT("\t"),false);
        if(Parts.Num()!=7)return false;
        int32 RouteId=0,OriginSiteId=0,End=0,Position=0;
        FVector Step=FVector::ZeroVector;
        if(!LexTryParseString(RouteId,*Parts[0])||!LexTryParseString(OriginSiteId,*Parts[1])||
            !LexTryParseString(End,*Parts[2])||!LexTryParseString(Position,*Parts[3])||
            !LexTryParseString(Step.X,*Parts[4])||!LexTryParseString(Step.Y,*Parts[5])||
            !LexTryParseString(Step.Z,*Parts[6])||Step.ContainsNaN()||RouteId<=0||RouteId>=66000||
            Position!=Cursor.FindOrAdd(RouteId)++)return false;
        auto& Way=Entries.FindOrAdd(RouteId);
        if(Position==0)
        {
            const FSite* A=Find(OriginSiteId);
            const FSite* B=Find(End);
            if(!A||!B||A->Ward!=B->Ward||A->Ward!=RouteId/1000)return false;
            if(Roadside)
            {
                if(Footways.Contains(RouteId)||RouteId%1000<800||A->Use!=TEXT("home")||
                    !FFootway::RoadsideDoor(OriginSiteId)||!FFootway::RoadsideDoor(End)||OriginSiteId/10!=End/10)return false;
                const FServicePoint* ShopCounter=Services.Find(2000000+End*10);
                if(!ShopCounter||ShopCounter->Office!=End||ShopCounter->Staff==0)return false;
            }
            if(A==B)
            {
                if(A->Use!=TEXT("cellar")||RouteId%1000<401||RouteId%1000>403)return false;
            }
            else if(FVector::DistSquared(A->Door,Step)>12.*12.)return false;
            Way.From=OriginSiteId;
            Way.To=End;
            Way.Ward=A->Ward;
            if(A->Use==TEXT("cellar"))
            {
                const FCellar* Source=Cellars.FindByPredicate([OriginSiteId](const FCellar& Cell){return Cell.Key==OriginSiteId-8000;});
                if(!Source)return false;
                if(A==B)Way.Cellar=Source->Key;
                else if(!FromCellar(Way,*Source)||FVector::DistSquared(Way.Path.Nodes.Last().Feet,Step)>2.6*2.6)return false;
                if(B->Use==TEXT("shop")||B->Use==TEXT("yard"))
                {
                    const int32* Earlier=Passage.Find(Way.Cellar);
                    if(!Earlier||RouteId<*Earlier)Passage.Add(Way.Cellar,RouteId);
                }
            }
        }
        if(Way.From!=OriginSiteId||Way.To!=End||!AppendWalk(Way.Path,Step))return false;
    }
    if(Entries.Num()>(Roadside?448:1600))return false;
    for(auto& Pair:Entries)
    {
        FFootway& Walk=Pair.Value;
        if(Walk.Path.Nodes.Num()<2||Walk.Path.Length()>1100.)return false;
        if(Walk.Interior())
        {
            if(Walk.Path.Length()<.82||Walk.Path.Length()>21.)return false;
            const FCellar* Room=Cellars.FindByPredicate([&Walk](const FCellar& Cell){return Cell.Key==Walk.Cellar;});
            if(!Room)return false;
            for(const auto& Node:Walk.Path.Nodes)
                if(!Room->Chamber(Node.Feet))return false;
        }
        else if(Walk.Path.Length()<2.||FVector::DistSquared(Walk.Path.Nodes.Last().Feet,Find(Walk.To)->Door)>12.*12.)
            return false;
        // New lanes contain explicit doorstep samples. The front-desk
        // address is 0.912 m inside the room. This offset is specific
        // to the new shells and must never be applied to the old coast.
        if(!Walk.Cellar)
        {
            for(int32 Code:{Walk.From,Walk.To})
            {
                if(!FFootway::LaneDoor(Code))continue;
                const FVector Sill=Find(Code)->At(-.912);
                for(const auto& Station:Walk.Path.Nodes)
                {
                    if(FVector::DistSquared(Station.Feet,Sill)>.015*.015)continue;
                    if(Code==Walk.From)Walk.Outward=Station.Along;
                    else Walk.Inward=Station.Along;
                    break;
                }
            }
        }
        if(Roadside&&(Walk.Outward<0.||Walk.Inward<=Walk.Outward))return false;
    }
    if(Roadside)
    {
        // Only attach after every route, counter and sill has been checked.
        // An interrupted content transfer must leave the old walks intact.
        UE_LOG(LogTemp,Display,TEXT("ISLES roadside errands=%d"),Entries.Num());
        Footways.Append(MoveTemp(Entries));
    }
    else
    {
        Footways=MoveTemp(Entries);
        ExitsToShops=MoveTemp(Passage);
    }
    UE_LOG(LogTemp,Display,TEXT("ISLES footways=%d departures=%d"),Footways.Num(),ExitsToShops.Num());
    return true;
}
