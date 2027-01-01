#pragma once

#include "IslandChronicle.h"

struct FPineClerk;

namespace Isles
{
    // Contacts are registered by the existing pose passes, after stepping
    // out of a car and before returning to a seat. Positions are in cm,
    // in the same frame as CitizenHit. No hidden resident can be targeted.
    struct FStreetContact
    {
        FVector Feet=FVector::ZeroVector;
        FString Costume;
        double Yaw=0.;
        bool Restrained=false;
        bool ArmedIncident=false;
    };
    struct FStreetAlarm
    {
        int32 Weapon=INDEX_NONE;
        int32 Sequence=0;
        double Ready=0.,Until=0.,NextShot=0.,Stagger=0.,InterventionUntil=-1.;
        bool Defending(double Now) const {return Weapon>=0&&Now<Until;}
        int32 Limit() const {return Weapon>=3?9:4;}
        bool Aiming(double Now) const {return Defending(Now)&&Now>=Stagger&&Sequence<Limit();}
        bool Intervention(double Now) const
        {
            return Now<InterventionUntil&&Now<Until&&Sequence<Limit();
        }
        bool CanFire(double Now,double Error,bool Clear) const;
        void Discharge(double Now,float Interval);
    };
    struct FResidentAid
    {
        FStreetContact Patient;
        TSharedPtr<FPineClerk> Body;
        double Start=0.;
    };
    struct FShoreConflict
    {
        TMap<int32,FStreetContact> Contacts;
        TMap<int32,FStreetAlarm> Alerts;
        TMap<int32,FResidentAid> Fallen;
        double Time=-1.,HealthAt=-1.;
        FString VisitorName;
        void Begin(FChronicle& Ledger,double Now,const FString& VisitorId);
        void Place(int32 Key,const FVector& Point,const FString& Attire,double Yaw,
                   bool Detained=false,bool Threatening=false);
        void React(const FLocalState& Local,double Now,bool Assaulted,bool SawAssailant);
        bool Shielded(int32 Source,const FVector& Start,const FVector& End) const;
        static int32 Equipped(const FLocalState& Local);
        static bool Injure(FLocalState& Local,int32 Loss,double Now);
        static bool Recover(FLocalState& Local,double Now);
        static bool InCare(const FLocalState& Local);
    };
}

