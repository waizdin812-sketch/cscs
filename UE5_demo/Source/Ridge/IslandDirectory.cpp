#include "IslandDirectory.h"
#include "Misc/FileHelper.h"
#include "FiveIsles.h"

bool Isles::FDirectory::Import(const FString& Source)
{
    if(!FPaths::FileExists(Source))return true;
    TArray<FString> Rows;
    if(!FFileHelper::LoadFileToStringArray(Rows,*Source)||Rows.Num()>120000)return false;
    TArray<FString> Fields;
    auto I=[&](int32 K){return FCString::Atoi(*Fields[K]);};
    auto D=[&](int32 K){return FCString::Atod(*Fields[K]);};
    auto P=[&](int32 K){return FVector(D(K),D(K+1),D(K+2));};
    for(const auto& Line:Rows)
    {
        Fields.Reset();
        Line.ParseIntoArray(Fields,TEXT("\t"),false);
        if(Fields.Num()<2)return false;
        const auto& Type=Fields[0];
        if(Type==TEXT("site"))
        {
            if(Fields.Num()!=13||I(1)<=0||Index.Contains(I(1)))return false;
            FSite Place;
            Place.Code=I(1);Place.Ward=I(2);Place.Use=Fields[3];Place.Title=Fields[4];
            Place.Door=P(5);Place.Facing=D(8);Place.Tags=Fields[9];Place.Opens=D(10);Place.Closes=D(11);
            Place.Storey=I(12);
            if(Place.Door.ContainsNaN()||!FWorld::Inside(Place.Door.X,Place.Door.Y)||
               Place.Ward<1||Place.Ward>65||Place.Title.IsEmpty()||Place.Use.IsEmpty()||
               Place.Opens<0.||Place.Closes>24.)return false;
            Index.Add(Place.Code,Addresses.Num());
            Addresses.Add(MoveTemp(Place));
            continue;
        }
        if(Type==TEXT("basement"))
        {
            if(Fields.Num()!=7||I(1)<1||I(1)>65||PublicFloors.Num()>=32)return false;
            const double X=D(2),Y=D(3),DX=D(4),DY=D(5),Z=D(6);
            if(!FMath::IsFinite(X+Y+DX+DY+Z)||DX<=0.||DY<=0.||DX>55.||DY>55.||Z<0.||
                !FWorld::Inside(X-DX,Y-DY)||!FWorld::Inside(X+DX,Y+DY))return false;
            PublicFloors.Add(FBelowGrade{FBox2D(FVector2D(X-DX,Y-DY),FVector2D(X+DX,Y+DY)),Z});
            continue;
        }
        FCellar* Room=Cellars.FindByPredicate([&](const FCellar& Area){return Area.Key==I(1);});
        if(Type==TEXT("cut"))
        {
            if(Fields.Num()!=11||Room||I(1)<1||I(1)>5)return false;
            FCellar& Added=Cellars.AddDefaulted_GetRef();
            Added.Key=I(1);Added.Ward=I(2);Added.Name=Fields[3];Added.Paving=P(4);
            Added.Depth=D(7);Added.Width=D(8);Added.Length=D(9);Added.Capacity=I(10);
            if(Added.Paving.ContainsNaN()||Added.Depth<2.9||Added.Depth>4.3||Added.Capacity<1||Added.Capacity>32||
                !FWorld::Inside(Added.Paving.X,Added.Paving.Y)||Added.Paving.Z-Added.Depth<.8)return false;
            continue;
        }
        if(!Room)return false;
        if(Type==TEXT("room"))
        {
            if(Fields.Num()!=8||I(2)<0||I(2)>=31||D(6)<=D(4)||D(7)<=D(5))return false;
            FChamber& Chamber=Room->Rooms.AddDefaulted_GetRef();
            Chamber.Index=I(2);Chamber.Name=Fields[3];
            Chamber.Bounds=FBox2D(FVector2D(D(4),D(5)),FVector2D(D(6),D(7)));
        }
        else if(Type==TEXT("wall"))
        {
            if(Fields.Num()!=8)return false;
            FDivider& RoomDivider=Room->Walls.AddDefaulted_GetRef();
            RoomDivider.Visible=uint32(I(2));RoomDivider.Passage=I(3);
            RoomDivider.A=FVector2D(D(4),D(5));RoomDivider.B=FVector2D(D(6),D(7));
        }
        else if(Type==TEXT("step"))
        {
            if(Fields.Num()!=5||P(2).ContainsNaN())return false;
            Room->Trail.Add(P(2));
        }
        else return false;
    }
    for(const auto& Space:Cellars)
        if(Space.Rooms.IsEmpty()||Space.Trail.Num()<4||Space.Walls.IsEmpty())return false;
    UE_LOG(LogTemp,Display,TEXT("ISLES address book %d parcels %d cellars"),Addresses.Num(),Cellars.Num());
    return true;
}
