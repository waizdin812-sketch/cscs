#pragma once
#include "CoreMinimal.h"

namespace Isles
{
    // Metres in the authored survey. The only conversions to centimetres
    // are at the actor, navigation, profile and line-trace boundaries.
    struct FSite
    {
        int32 Code=0, Ward=0, Storey=0;
        FString Use,Title,Tags;
        FVector Door=FVector::ZeroVector;
        double Facing=0., Opens=0., Closes=24.;
        // A hall and its outdoor court may share a sign. Keep the stored
        // title and office number stable, including on older island data.
        FString MapTitle(bool Repeated) const
        {
            if(!Repeated)return Title;
            const TCHAR* Caption=nullptr;
            switch(Code)
            {
            case 1510:Caption=TEXT("市集大厅");break;
            case 680150:Caption=TEXT("鲜果棚");break;
            case 1711:Caption=TEXT("山果蜂蜜");break;
            case 1730:Caption=TEXT("制酱作坊");break;
            case 2211:Caption=TEXT("应急");break;
            case 2240:Caption=TEXT("住宿");break;
            case 4910:Caption=TEXT("翼具工场");break;
            case 680490:Caption=TEXT("试飞坪");break;
            case 5410:Caption=TEXT("浴场");break;
            case 5440:Caption=TEXT("酒店");break;
            default:break;
            }
            return Title+TEXT(" · ")+(Caption?FString(Caption):FString::FromInt(Code));
        }
        FVector At(double U=0.,double V=0.,double H=0.) const
        {
            return Door+FRotator(0.,Facing,0.).RotateVector(FVector(U,V,H));
        }
        bool Open(double Seconds) const
        {
            const double Hour=FMath::Fmod(Seconds/3600.,24.);
            return Opens<=Closes?Hour>=Opens&&Hour<Closes:Hour>=Opens||Hour<Closes;
        }
    };
    struct FChamber
    {
        int32 Index=0;
        FString Name;
        FBox2D Bounds=FBox2D(ForceInit);
        uint32 Flag() const {return 1u<<uint32(Index);}
    };
    struct FDivider
    {
        FVector2D A=FVector2D::ZeroVector,B=FVector2D::ZeroVector;
        uint32 Visible=0;
        int32 Passage=0;
    };
    struct FCellar
    {
        int32 Key=0,Ward=0,Capacity=0;
        FString Name;
        FVector Paving=FVector::ZeroVector;
        double Depth=0.,Width=0.,Length=0.;
        TArray<FChamber> Rooms;
        TArray<FDivider> Walls;
        TArray<FVector> Trail;
        bool Near(double X,double Y) const
        {
            return FMath::Abs(Paving.X-X)<12.1&&FMath::Abs(Paving.Y-Y)<8.1;
        }
        const FChamber* Chamber(FVector Feet) const
        {
            if(!Near(Feet.X,Feet.Y)||Feet.Z>Paving.Z-.20||Feet.Z<Paving.Z-Depth-1.2)return nullptr;
            const FVector2D Local(Feet-Paving);
            return Rooms.FindByPredicate([&](const FChamber& Space)
            {
                const auto& Outline=Space.Bounds;
                return Local.X>=Outline.Min.X&&Local.X<=Outline.Max.X&&Local.Y>=Outline.Min.Y&&Local.Y<=Outline.Max.Y;
            });
        }
    };
    struct FCoach
    {
        FString Title;
        double Front=0.,Rear=0.,Nose=0.,Tail=0.,Side=0.,Tyre=0.,Roof=0.,Hinge=0.,Opening=0.;
        FVector Seat=FVector::ZeroVector;
        bool Bike() const {return Side<.6;}
        FVector Axle(int32 Index) const
        {
            return FVector(Index>=2?Rear:Front,Bike()?0.:(Index%2?1.:-1.)*(Side-.105),Tyre);
        }
        FVector Pivot(int32 Leaf) const {return FVector(Hinge,(Leaf?.924:-.924)*Side,0.);}
    };
    struct FLaneNode
    {
        FVector Feet=FVector::ZeroVector;
        double Along=0.,Facing=0.;
    };
    struct FDrive
    {
        TArray<FLaneNode> Nodes;
        double Length() const {return Nodes.IsEmpty()?0.:Nodes.Last().Along;}
        void Pose(double Along,FVector& Feet,double& Facing) const;
    };
    // Only resident cars need this additional timing table. The drive
    // nodes and walking records retain their previous file format.
    struct FFleetMotion
    {
        struct FSample
        {
            double At=0.,Speed=0.,Hold=0.;
        };
        TArray<FSample> Times;
        void Build(const FDrive& Drive,double Cruise);
        double Distance(const FDrive& Drive,double Seconds) const;
    };
    struct FFootway
    {
        int32 From=0,To=0,Ward=0,Cellar=0;
        FDrive Path;
        double Threshold=0.,Hinge=0.;
        double Outward=-1.,Inward=-1.;
        static bool RoadsideDoor(int32 Code) {return Code>=11000&&Code<18400;}
        static bool LaneDoor(int32 Code) {return (Code>=611500&&Code<616500)||RoadsideDoor(Code);}
        bool SideStreet() const {return Outward>=0.||Inward>=0.;}
        int32 NearbyDoor(double Metres,double Reach) const
        {
            if(Outward>=0.&&FMath::Abs(Metres-Outward)<Reach)return From;
            if(Inward>=0.&&FMath::Abs(Metres-Inward)<Reach)return To;
            return 0;
        }
        bool Interior() const {return Cellar!=0&&From==To;}
        void At(double Along,bool Inbound,FVector& Feet,double& Heading) const;
    };
    // Public approach points and staff places are separate. The public
    // address determines opening hours and the search result on the map.
    struct FServicePoint
    {
        int32 Office=0,Window=0,Staff=0;
        FString Trade;
    };
    struct FDuty
    {
        int32 Workplace=0,Customer=0;
        FDrive Lobby,Floor;
    };
    struct FMill
    {
        int32 Model=0,Mode=0;
        FVector Point=FVector::ZeroVector;
        double Heading=0.,Rpm=0.,Reach=0.;
    };
    struct FDirectory
    {
        TArray<FSite> Addresses;
        TMap<int32,int32> Index;
        TArray<FMill> Machines;
        TMap<int32,FCoach> Coaches;
        TMap<int32,FDrive> Drives;
        TMap<int32,FFleetMotion> MotorTimes;
        TMap<int32,FFootway> Footways;
        TMap<int32,int32> ExitsToShops;
        bool ReadFootways(const FString& Filename,bool Roadside=false);
        TArray<int32> Lodges;
        TMap<int32,FServicePoint> Services;
        TMap<int32,FDuty> Duties;
        bool LinkCounters();
        TMap<int32,TArray<int32>> GuestRooms;
        // Private anchors and moving pieces have stable service keys, but
        // never become public destinations in the map or its index.
        static bool Listed(const FString& Use)
        {
            return Use!=TEXT("guest")&&Use!=TEXT("clockwork")&&Use!=TEXT("desk")&&Use!=TEXT("shifts")&&
                Use!=TEXT("park")&&Use!=TEXT("activity")&&Use!=TEXT("vehicle")&&Use!=TEXT("animal");
        }
        TArray<FCellar> Cellars;
        // Public basements use ordinary addresses and circulation. They
        // never participate in secret-room exploration or local crime.
        struct FBelowGrade
        {
            FBox2D Limits=FBox2D(ForceInit);
            double Level=0.;
        };
        TArray<FBelowGrade> PublicFloors;
        bool Import(const FString& Source);
        const FSite* Find(int32 Code) const
        {
            const int32* K=Index.Find(Code);
            return K?&Addresses[*K]:nullptr;
        }
        const FCellar* Underground(FVector Feet) const
        {
            return Cellars.FindByPredicate([&](const FCellar& Vault){return Vault.Chamber(Feet)!=nullptr;});
        }
        double Excavate(double X,double Y,double Land) const
        {
            for(const auto& Cell:Cellars)
                if(Cell.Near(X,Y))return FMath::Min(Land,Cell.Paving.Z-Cell.Depth-1.33);
            for(const auto& Site:PublicFloors)
                if(Site.Limits.IsInsideOrOn(FVector2D(X,Y)))return FMath::Min(Land,Site.Level);
            return Land;
        }
    };
}
