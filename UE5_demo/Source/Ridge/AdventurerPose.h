#pragma once
#include "CoreMinimal.h"

// An action selects an entry in RidgeData/Actions.tsv. The name of the
// character never selects a resident palette or a different mesh.
struct FAdventurerPose
{
    FName Action=NAME_None;
    int32 Weapon=INDEX_NONE;
    double Seconds=0.;
    // A normalized sample is used for distance-driven steps and one-shot
    // actions whose end must match the simulation (e.g. changing a magazine).
    double Phase=-1.;
    bool Once=false;
    bool InCar=false;
    bool Raised=false,Reloading=false;

    static FAdventurerPose Fallen(double Age)
    {
        FAdventurerPose Result;
        Result.Action=TEXT("Death.Default");Result.Seconds=Age;Result.Once=true;
        return Result;
    }
    static FAdventurerPose Driver(double Elapsed=0.)
    {
        FAdventurerPose Result;
        Result.Action=TEXT("Unarmed.SitIdle");Result.InCar=true;Result.Seconds=Elapsed;
        return Result;
    }
    static FName Select(const TCHAR* Family,const TCHAR* Motion)
    {
        return FName(*FString::Printf(TEXT("%s.%s"),Family,Motion));
    }
    // Travel per full source clip in cm, measured from the supporting ankle.
    // Daily Walk/Run/Sprint/CrouchWalk contain 3/4/5/2 gait cycles, whereas
    // each armed clip contains one. Keep the audio clock in gait cycles.
    static double Travel(bool Armed,bool Running,bool Sprinting=false,bool Crouched=false)
    {
        if(Armed)return Running?154.:119.;
        return Crouched?188.:Sprinting?905.:Running?587.:336.;
    }
    static const TCHAR* Family(int32 Group,FName Variant)
    {
        if(Variant==TEXT("ak47"))return TEXT("Ak47");
        if(Variant==TEXT("m4a1"))return TEXT("Carbine");
        switch(Group)
        {
            case 0:return TEXT("Pistol");
            case 1:return TEXT("Shotgun");
            case 2:return TEXT("Smg");
            case 3:case 4:return TEXT("Rifle");
            case 5:return TEXT("MachineGun");
            case 6:return TEXT("Grenade");
            case 7:return TEXT("Knife");
            default:return TEXT("Unarmed");
        }
    }
};

// Transient action timing only. No ammunition, inventory or save data.
struct FAdventurerPlayback
{
    enum class EEvent : uint8 { None, Shoot, Reload, Pickup, Use };
    EEvent Event=EEvent::None;
    double Since=0.,Length=0.,Stride=0.;
    void Begin(EEvent Next,double Now,double Duration)
    {
        Event=Next;Since=Now;Length=Duration;
    }
    bool UsingHands(double Now)const
    {
        return (Event==EEvent::Pickup||Event==EEvent::Use)&&Now>=Since&&Now<Since+Length;
    }
    FAdventurerPose Sample(double Now,double IdleTime,int32 Weapon,int32 Group,FName Variant,
        double Distance,bool Running,bool Talking,bool Resting,bool Aiming)
    {
        FAdventurerPose Result;
        Result.Seconds=IdleTime;
        const bool Moving=Distance>.01&&Distance<=135.;
        if(Now<Since||Now>=Since+Length)Event=EEvent::None;
        if(Resting&&!Moving)
        {
            Result.Action=TEXT("Unarmed.Crouch");
            return Result;
        }
        Result.Weapon=Weapon;
        Result.Reloading=Event==EEvent::Reload;
        Result.Raised=!Result.Reloading&&(Aiming||Event==EEvent::Shoot);
        const TCHAR* Set=FamilyFor(Weapon,Group,Variant);
        if(Moving)
        {
            const bool Armed=Weapon!=INDEX_NONE;
            const double Cycles=Armed?1.:Running?4.:3.;
            Stride=FMath::Fmod(Stride+Distance*Cycles/FAdventurerPose::Travel(Armed,Running),12.);
            Result.Phase=FMath::Frac(Stride/Cycles);
        }
        if((Event==EEvent::Reload||(!Moving&&Event==EEvent::Shoot))&&Weapon!=INDEX_NONE&&Group<6)
        {
            Result.Action=FAdventurerPose::Select(Set,Event==EEvent::Reload?TEXT("Reload"):TEXT("Shoot"));
            Result.Once=true;Result.Phase=(Now-Since)/Length;
        }
        else if(Moving)
        {
            const bool Shooting=Weapon!=INDEX_NONE&&Event==EEvent::Shoot;
            Result.Action=FAdventurerPose::Select(Set,Running?
                (Shooting?TEXT("RunShoot"):TEXT("Run")):(Shooting?TEXT("WalkShoot"):TEXT("Walk")));
        }
        else if(Event==EEvent::Pickup||Event==EEvent::Use)
        {
            Result.Action=Event==EEvent::Pickup?TEXT("Unarmed.Pickup"):TEXT("Unarmed.Interact");
            Result.Weapon=INDEX_NONE;
            Result.Once=true;Result.Phase=(Now-Since)/Length;
        }
        else if(Talking&&Weapon==INDEX_NONE)Result.Action=TEXT("Unarmed.Talk");
        else Result.Action=FAdventurerPose::Select(Set,Weapon!=INDEX_NONE&&Aiming?TEXT("Aim"):TEXT("Idle"));
        return Result;
    }
private:
    static const TCHAR* FamilyFor(int32 Weapon,int32 Group,FName Variant)
    {
        return Weapon==INDEX_NONE?TEXT("Unarmed"):FAdventurerPose::Family(Group,Variant);
    }
};
