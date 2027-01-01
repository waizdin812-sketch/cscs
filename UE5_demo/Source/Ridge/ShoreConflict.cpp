#include "ShoreConflict.h"

namespace Isles
{
    namespace ShoreMedical
    {
        // The original archive has integer State/HP and a ReturnAt time.
        // Reserve one state, so a past death or a detention cannot turn
        // into a discharge from hospital at the next clock jump.
        constexpr int32 Infirmary=9;
        constexpr double Day=86400.;
    }

    bool FStreetAlarm::CanFire(double Now,double Error,bool Clear) const
    {
        return Clear&&Aiming(Now)&&Now>=Ready&&Now>=NextShot&&FMath::Abs(Error)<=6.;
    }

    void FStreetAlarm::Discharge(double Now,float Interval)
    {
        ++Sequence;
        const double Cycle=FMath::Clamp(double(Interval),.091,.817)*24.;
        const bool Burst=Weapon>=3;
        const double Pause=Burst?(Sequence%3==0?31.2:3.31):24.7;
        // Start from this clock, without replaying any missed shots after
        // fast-forward, a frame hitch, or returning to the neighbourhood.
        NextShot=Now+FMath::Max(Cycle,Pause);
    }

    bool FShoreConflict::InCare(const FLocalState& Local)
    {
        return Local.State==ShoreMedical::Infirmary&&Local.HP==0;
    }

    bool FShoreConflict::Recover(FLocalState& Local,double Now)
    {
        if(!InCare(Local)||Now<Local.ReturnAt||!FMath::IsFinite(Local.ReturnAt))return false;
        Local.HP=100;
        Local.State=0;
        // Leave ReturnAt as the lower bound on a new departure. Old
        // appointments cannot be replayed to create a second resident.
        return true;
    }

    bool FShoreConflict::Injure(FLocalState& Local,int32 Loss,double Now)
    {
        if(Loss<=0||Local.HP<=0||Local.ReturnAt>Now)return false;
        Local.HP=FMath::Max(0,Local.HP-Loss);
        if(Local.HP>0)return false;
        Local.State=ShoreMedical::Infirmary;
        Local.ReturnAt=FMath::Max(Local.ReturnAt,Now+1.35*ShoreMedical::Day);
        Local.Clock=Now;
        return true;
    }

    int32 FShoreConflict::Equipped(const FLocalState& Local)
    {
        if(Local.Crew<1||Local.Crew>4||Local.HP<=0)return INDEX_NONE;
        if(Local.GuardArm>=3&&Local.GuardArm<=5)return Local.GuardArm;
        return Local.Sidearm>=0&&Local.Sidearm<=2?Local.Sidearm:INDEX_NONE;
    }

    void FShoreConflict::Begin(FChronicle& Ledger,double Now,const FString& VisitorId)
    {
        Contacts.Reset();
        if(VisitorName!=VisitorId||Time>Now||Time+180.<Now)
        {
            Alerts.Reset();
            HealthAt=-1.;
            for(auto& Record:Fallen)Record.Value.Start=-1000.;
            VisitorName=VisitorId;
        }
        Time=Now;
        if(Now>=HealthAt)
        {
            HealthAt=Now+1.;
            for(auto& Person:Ledger.Locals)Recover(Person.Value,Now);
        }
        for(auto It=Alerts.CreateIterator();It;++It)
        {
            const auto* Local=Ledger.Locals.Find(It.Key());
            if(It.Value().Until<=Now||!Local||Local->HP<=0||Local->ReturnAt>Now)
                It.RemoveCurrent();
        }
    }

    void FShoreConflict::Place(int32 Key,const FVector& Point,const FString& Attire,double Yaw,
                               bool Detained,bool Threatening)
    {
        if(Detained)Alerts.Remove(Key);
        Contacts.Add(Key,FStreetContact{Point,Attire,Yaw,Detained,Threatening});
    }

    void FShoreConflict::React(const FLocalState& Local,double Now,bool Assaulted,bool SawAssailant)
    {
        const FStreetContact* Sight=Contacts.Find(Local.ID);
        if(!Sight||Sight->Restrained||Local.HP<=0||Local.ReturnAt>Now)return;
        auto& Response=Alerts.FindOrAdd(Local.ID);
        const int32 Choice=SawAssailant?Equipped(Local):INDEX_NONE;
        if(!Response.Defending(Now)&&Choice>=0)
        {
            Response.Weapon=Choice;
            Response.Sequence=0;
            Response.Ready=Now+(Assaulted?23.5:31.)+double(Local.ID%5);
            Response.NextShot=Response.Ready;
        }
        if(Assaulted)Response.Stagger=Now+8.4;
        Response.Until=FMath::Max(Response.Until,Now+(Response.Weapon>=0?154.:68.));
        // The first hit on an armed extortionist calls the patrol. That
        // immediately changes the case phase, even in the middle of a
        // burst. Preserve only that victim's brief intervention window.
        if(Assaulted&&Sight->ArmedIncident)
            Response.InterventionUntil=Now+(Choice>=0?154.:19.);
    }

    bool FShoreConflict::Shielded(int32 Source,const FVector& Start,const FVector& End) const
    {
        const FVector Segment=End-Start;
        const double Span=Segment.SizeSquared();
        if(Span<1.)return true;
        for(const auto& Site:Contacts)
        {
            if(Site.Key==Source)continue;
            const FVector Chest=Site.Value.Feet+FVector(0.,0.,94.);
            const double Fraction=FMath::Clamp((Chest-Start).Dot(Segment)/Span,0.,1.);
            const FVector Offset=Chest-Start-Fraction*Segment;
            if(Offset.SizeSquared2D()<FMath::Square(39.)&&FMath::Abs(Offset.Z)<99.)return true;
        }
        return false;
    }
}

