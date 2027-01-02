#pragma once
#include "IslandChronicle.h"
#include "IslandDirectory.h"

class UBoxComponent;
class UPrimitiveComponent;
struct FPineClerk;
namespace StreetYield {struct FDrivewayTraffic;}
namespace Isles
{
    struct FCarView
    {
        TWeakObjectPtr<UPrimitiveComponent> Shell,FrontDoors[2],Rims[4];
        TWeakObjectPtr<UBoxComponent> Hull;
        TSharedPtr<FPineClerk> Owner;
        // A view-local prediction only, never copied to the save file.
        TSharedPtr<StreetYield::FDrivewayTraffic> Outlook;
        int32 Grade=-1;
        double Turns=0.,LightAt=0.,Heading=0.;
        double Advance=0.; // signed cm per second, independent of saved vehicle state
        bool OnRoad=false;
        void DropParts();
    };
    struct FCarPose
    {
        FVector Feet=FVector::ZeroVector;
        double Yaw=0.,Pitch=0.,Steering=0.,Transfer=0.,Travel=0.;
        int32 Park=0;
        bool Driving=false;
        int32 Course=0;
        double DriveTime=0.;
    };

    // The motor pool is explicit. Proximity to the address doesn't give
    // a customer a criminal affiliation. Weapons use indices in RangeKeys.
    inline FLocalState Motorist(int32 Number)
    {
        const int32 Group=Number/100,Member=Number%100;
        constexpr int32 Flats[]={0,3670,4012,2573,1872};
        constexpr int32 Club[]={0,3620,4010,2571,1870};
        constexpr int32 Pistols[][2]={{0,0},{1,2},{0,1},{0,2},{0,1}};
        constexpr int32 Escort[][2]={{0,0},{4,5},{3,4},{3,5},{4,4}};
        check(Group>0&&Group<=4);
        FLocalState Person;
        Person.ID=50000+Number;
        Person.Crew=Group;
        Person.Home=Flats[Group]+(Group==1?Member:(Group==4&&Member==2?1:0));
        Person.Employment=Club[Group];
        Person.Vehicle=Number;
        Person.Sidearm=Pistols[Group][Member%2];
        Person.GuardArm=Member%3==1?-1:Escort[Group][(Member/2)%2];
        Person.Routine=Group*100+Member;
        return Person;
    }
    inline double Morning(int32 Number)
    {
        constexpr double Starts[]={0.,10.5,15.4,11.7,6.4};
        return Starts[Number/100]*3600.+(Number%100)*1159.;
    }
    inline double Evening(int32 Number)
    {
        constexpr double Ends[]={0.,20.5,21.9,20.2,17.4};
        return Ends[Number/100]*3600.+(Number%100)*1231.;
    }
    FCarPose Journey(const FDirectory& Gazetteer,int32 Number,double Seconds);
}
