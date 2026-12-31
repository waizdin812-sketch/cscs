#pragma once
#include "CoreMinimal.h"

namespace Isles
{
    struct FDelivery
    {
        int32 Source=0,Destination=0,Reward=0;
        double Issued=0.,Due=0.;
        friend FArchive& operator<<(FArchive& A,FDelivery& V)
        {
            return A<<V.Source<<V.Destination<<V.Reward<<V.Issued<<V.Due;
        }
    };
    struct FTravellerNotes
    {
        TMap<int32,uint32> Visited;
        TMap<int32,int32> Best,Progress;
        TMap<int32,double> LastJob;
        int32 Delivered=0;
        FDelivery Parcel;
        friend FArchive& operator<<(FArchive& A,FTravellerNotes& V)
        {
            return A<<V.Visited<<V.Best<<V.Progress<<V.LastJob<<V.Delivered<<V.Parcel;
        }
    };
    struct FLocalState
    {
        int32 ID=0, Home=0, Employment=0, Crew=0, Vehicle=0, Sidearm=0, GuardArm=0, Routine=0;
        int32 HP=100,State=0;
        FVector Feet=FVector::ZeroVector;
        double ReturnAt=0.,Clock=0.,NextMove=0.;
        friend FArchive& operator<<(FArchive& A,FLocalState& V)
        {
            return A<<V.ID<<V.Home<<V.Employment<<V.Crew<<V.Vehicle<<V.Sidearm<<V.GuardArm<<V.Routine
                    <<V.HP<<V.State<<V.Feet<<V.ReturnAt<<V.Clock<<V.NextMove;
        }
    };
    struct FVehicleState
    {
        int32 Key=0,Model=0,Owner=0,Driver=0,Park=0;
        FVector Feet=FVector::ZeroVector;
        double Yaw=0.,Updated=0.;
        friend FArchive& operator<<(FArchive& A,FVehicleState& V)
        {
            return A<<V.Key<<V.Model<<V.Owner<<V.Driver<<V.Park<<V.Feet<<V.Yaw<<V.Updated;
        }
    };
    struct FReport
    {
        int32 Member=0,Witness=0,Responding=0,Stage=0;
        double Start=0.,Next=0.,Recovery=0.;
        bool Called=false,Compensated=false;
        friend FArchive& operator<<(FArchive& A,FReport& V)
        {
            return A<<V.Member<<V.Witness<<V.Responding<<V.Stage<<V.Start<<V.Next<<V.Recovery<<V.Called<<V.Compensated;
        }
    };
    struct FChronicle
    {
        // People who live on a shore have stable, local identities. Their
        // records are never merged into a visitor or adventurer's profile.
        TMap<FString,FTravellerNotes> Books;
        TMap<int32,FLocalState> Locals;
        TMap<int32,FVehicleState> Fleet;
        TMap<int32,FReport> Reports;
        TMap<int32,int32> Stock;
        TMap<int32,double> Closed,Restock;
        TSet<int32> Completed;
        int32 Shift=-1, Day=-1, NextCase=0, Emergency=0;
        double CheckAt=0.,LastShipment=0.;
        bool RoadOnly=true;
        void Archive(FArchive& A)
        {
            A<<Books<<Locals<<Fleet<<Reports<<Stock<<Closed<<Restock<<Completed
             <<Shift<<Day<<NextCase<<Emergency<<CheckAt<<LastShipment<<RoadOnly;
            if(!A.IsLoading()||A.IsError())return;
            if(Locals.Num()>20000||Fleet.Num()>5000||Reports.Num()>2000||!FMath::IsFinite(CheckAt))A.SetError();
            for(const auto& Item:Locals)
                if(Item.Key!=Item.Value.ID||Item.Value.Feet.ContainsNaN()||!FMath::IsFinite(Item.Value.Clock))
                    A.SetError();
            for(const auto& Item:Fleet)
                if(Item.Key!=Item.Value.Key||Item.Value.Feet.ContainsNaN()||!FMath::IsFinite(Item.Value.Yaw))
                    A.SetError();
            for(const auto& Item:Books)
            {
                const auto& Cargo=Item.Value.Parcel;
                if(!FMath::IsFinite(Cargo.Due)||Cargo.Reward<0||Cargo.Reward>20000||
                    Cargo.Source<0||Cargo.Source>65||Cargo.Destination<0||Cargo.Destination>65)
                    A.SetError();
            }
        }
    };
}
