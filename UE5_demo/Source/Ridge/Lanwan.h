#pragma once
#include "CoreMinimal.h"

class ARidgePawn;
class UCanvas;

// Time is measured in island seconds. Never use the host clock for deadlines.
struct FLanItem
{
    int64 Id=0;
    int Kind=0,Cell=0;
    int Loaded=0,Spare=0,Count=1,Durability=100;
    bool Vertical=false;
    friend FArchive& operator<<(FArchive& A,FLanItem& I){return A<<I.Id<<I.Kind<<I.Cell<<I.Vertical<<I.Loaded<<I.Spare<<I.Count<<I.Durability;}
};
struct FLanRunner
{
    FVector Position=FVector::ZeroVector;
    FRotator Face=FRotator::ZeroRotator;
    int Cash=0,Bank=0,Hp=100,Trust=0,Done=0,Spawn=-1,Size=0;
    float Food=88,Rest=95,Energy=100,Cold=0;
    double Due=0,Down=0,Return=0;
    int Destination=0;
    int64 Equipped=0,PackId=0,Armor=0,Helmet=0;
    int Mass() const;
    bool SwapPack(int Index);
    TArray<FLanItem> Bag,Vault,Remains;
    bool Put(FLanItem Item);
    int Find(int Kind) const {return Bag.IndexOfByPredicate([Kind](auto& I){return I.Kind==Kind;});}
    friend FArchive& operator<<(FArchive& A,FLanRunner& R)
    {
        return A<<R.Position<<R.Face<<R.Cash<<R.Bank<<R.Hp<<R.Trust<<R.Done<<R.Spawn<<R.Size
          <<R.Food<<R.Rest<<R.Energy<<R.Cold<<R.Due<<R.Down<<R.Return<<R.Destination<<R.Equipped<<R.PackId<<R.Armor<<R.Helmet<<R.Bag<<R.Vault<<R.Remains;
    }
};
struct FLanPeer
{
    FString Id;
    int From=1,To=0,Cash=0,Trust=0,Jobs=0;
    TArray<FLanItem> Collection;
    double Leave=0,Arrive=0;
    friend FArchive& operator<<(FArchive& A,FLanPeer& P)
    {return A<<P.Id<<P.From<<P.To<<P.Cash<<P.Trust<<P.Jobs<<P.Leave<<P.Arrive<<P.Collection;}
};
struct FLanInfected
{
    FVector Position=FVector::ZeroVector,Goal=FVector::ZeroVector;
    double NextHit=0,Alert=0;
    float Heading=0;
    int HP=90;
    friend FArchive& operator<<(FArchive& A,FLanInfected& Z)
    {return A<<Z.Position<<Z.Goal<<Z.NextHit<<Z.Alert<<Z.Heading<<Z.HP;}
};
struct FLanBody
{
    TWeakObjectPtr<class USkeletalMeshComponent> Mesh;
    TWeakObjectPtr<class UCapsuleComponent> Hit;
    int Pose=-1;
};

struct FLanWorld
{
    int64 Revision=0,Serial=0;
    FVector CarPos=FVector(231600,91400,750);
    float Yaw=180,Fuel=100;
    FString Driver;
    double Time=0,Next=60;
    int Cases=0,Reports=0,Closed=0,Site=0,SuspectHP=0;
    double Dispatch=0,NextCrime=2400;
    FVector Suspect=FVector::ZeroVector;
    int Seed=1,Orders=4,Stock=8,Weather=0,Route=0;
    float Elapsed=0,Wet=0,Frost=0;
    TMap<FString,FLanRunner> People;
    TArray<FLanPeer> Peers;
    TArray<FLanInfected> Wild;
    void Advance(double Seconds);
    void Archive(FArchive& A);
    bool Save();
    bool Load();
};
struct FLanwan
{
    FLanWorld World;
    TArray<FLanBody> Bodies;
    float WildClock=0;
    void InitWild(ARidgePawn& P);
    void WildTick(ARidgePawn& P,float Dt);
    void Shot(ARidgePawn& P,const FHitResult& Hit);
    FString Id,Notice,Filter;
    int64 ActiveGun=0;
    bool Playing=false,Blocked=false,Armed=false;
    void SyncGun(ARidgePawn& P);
    void Encounter(ARidgePawn& P);
    bool CanFire() const {return Armed && !Panel && !Blocked;}
    TWeakObjectPtr<class UProceduralMeshComponent> CarModel;
    TArray<TWeakObjectPtr<class UPointLightComponent>> Lamps;
    bool CarTried=false;
    float CarSpeed=0;
    void Car(ARidgePawn& P,APlayerController& PC,float Dt);
    double MapRadius=80000;
    int Panel=0,Cursor=0,Mark=0;
    float Interval=0,MessageTime=0,RestTime=0;
    TMap<TCHAR,int> Font;
    TArray<FString> Addresses;
    TArray<FVector> Doors;
    TArray<int> Results;
    void Open(ARidgePawn& P);
    void Enter(ARidgePawn& P);
    void Update(ARidgePawn& P,APlayerController& PC,float Dt);
    void Paint(ARidgePawn& P,UCanvas* C);
    bool Store(ARidgePawn& P);
    void Hurt(ARidgePawn& P,int Damage);
    void Say(const FString& S){Notice=S;MessageTime=5;}
    void Action(FLanRunner& R,int Key);
    void Search();
};
