#include "ShoreConflict.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "IslandClimate.h"
#include "ShoreCars.h"
#include "ShoreLife.h"
#include "Misc/AutomationTest.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeShoreOpeningLights,"Ridge.Survival.ShoreOpeningLights",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)

bool FRidgeShoreOpeningLights::RunTest(const FString&)
{
    auto Decode=[](int32 StartsAt,int32 FinishesAt)
    {
        return IslandClimate::ServiceCircuit(IslandClimate::ServiceLightFlag|(StartsAt<<8)|(FinishesAt<<13)|2);
    };
    for(int32 OldBits=0;OldBits<=255;++OldBits)
        TestTrue(TEXT("Legacy page flags have no shop programme"),IslandClimate::ServiceCircuit(OldBits)==0);
    TestTrue(TEXT("Invalid schedules use the original circuit"),Decode(26,24)==0&&Decode(8,31)==0);
    TestTrue(TEXT("A residential circuit still sleeps"),IslandClimate::RoomPower(3,20.81)==0.f);
    TestTrue(TEXT("The reading room is lit until closing"),IslandClimate::RoomPower(Decode(9,21),20.81)>.999f);
    TestTrue(TEXT("Tea counter stays open later"),IslandClimate::RoomPower(Decode(8,22),21.88)>.999f);
    const float ExitLight=IslandClimate::RoomPower(Decode(9,21),23.63);
    TestTrue(TEXT("Path light remains after closing"),ExitLight>.1f&&ExitLight<.2f);
    for(int32 HalfHour=0;HalfHour<48;++HalfHour)
    {
        const double LocalHour=double(HalfHour)*.5;
        TestTrue(TEXT("All night service"),IslandClimate::RoomPower(Decode(0,24),LocalHour)>.999f);
        const float NightLamp=IslandClimate::RoomPower(Decode(18,3),LocalHour);
        const bool OnDuty=LocalHour<=3.0||LocalHour>=18.0;
        TestTrue(TEXT("Shift crosses midnight"),OnDuty ? NightLamp>.999f : NightLamp<.2f);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeShoreTitleTest,"Ridge.Survival.ShoreMapTitles",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)

bool FRidgeShoreTitleTest::RunTest(const FString&)
{
    Isles::FSite Pin;
    Pin.Title=TEXT("风口避难屋");
    Pin.Code=2211;
    TestEqual(TEXT("Legacy sole destination"),Pin.MapTitle(false),Pin.Title);
    TestEqual(TEXT("Public refuge"),Pin.MapTitle(true),FString(TEXT("风口避难屋 · 应急")));
    Pin.Code=2240;
    TestEqual(TEXT("Inn address"),Pin.MapTitle(true),FString(TEXT("风口避难屋 · 住宿")));
    TestEqual(TEXT("Preserve registered name"),Pin.Title,FString(TEXT("风口避难屋")));
    const int32 Known[]={1510,680150,1711,1730,2211,2240,4910,680490,5410,5440};
    TSet<FString> Displayed;
    for(const int32 SiteNumber:Known)
    {
        Pin.Code=SiteNumber;
        Displayed.Add(Pin.MapTitle(true));
    }
    TestEqual(TEXT("Each shared address can be distinguished"),Displayed.Num(),10);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeShoreConflictTest,"Ridge.Survival.ShoreConflict",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)

bool FRidgeShoreConflictTest::RunTest(const FString&)
{
    using namespace Isles;
    FChronicle History;
    TSet<int32> Types;
    for(int32 GroupIndex=1;GroupIndex<=4;++GroupIndex)
    for(int32 DriverIndex=0;DriverIndex<=2;++DriverIndex)
    {
        auto Driver=Motorist(GroupIndex*100+DriverIndex);
        Types.Add(Driver.Sidearm);
        if(Driver.GuardArm>=0)Types.Add(Driver.GuardArm);
        TestEqual(TEXT("Guard draws the assigned long arm first"),FShoreConflict::Equipped(Driver),
            Driver.GuardArm>=0?Driver.GuardArm:Driver.Sidearm);
        History.Locals.Add(Driver.ID,Driver);
    }
    TestEqual(TEXT("The four motor pools cover six weapons"),Types.Num(),6);
    constexpr int32 ClerkKey=10007001;
    auto& Clerk=History.Locals.Add(ClerkKey);
    Clerk.ID=ClerkKey;
    Clerk.Employment=7001;
    Clerk.Sidearm=2;
    TestEqual(TEXT("Unattached shopkeeper cannot engage"),FShoreConflict::Equipped(Clerk),INDEX_NONE);
    auto& Escort=History.Locals.FindChecked(50100);
    Escort.NextMove=31.125;
    FShoreConflict Street;
    const FVector Position(0.,0.,8.);
    const FVector AimPoint(912.,0.,144.);
    const FVector Hand(11.,0.,141.);
    Street.Begin(History,335.,TEXT("observer"));
    Street.React(Escort,335.,false,true);
    TestTrue(TEXT("No unseen attacks"),Street.Alerts.IsEmpty());
    Street.Place(Escort.ID,Position,TEXT("Q12"),.0);
    Street.Place(Clerk.ID,FVector(516.,8.,8.),TEXT("Q13"),.0);
    TestTrue(TEXT("A bystander stops fire"),Street.Shielded(Escort.ID,Hand,AimPoint));
    Street.React(Clerk,335.,false,true);
    Street.React(Escort,335.,false,false);
    TestFalse(TEXT("Witness takes cover"),Street.Alerts.FindChecked(Clerk.ID).Defending(350.));
    TestFalse(TEXT("An unseen attacker is not targeted"),Street.Alerts.FindChecked(Escort.ID).Defending(350.));
    Street.React(Escort,337.,true,true);
    auto& Alarm=Street.Alerts.FindChecked(Escort.ID);
    TestFalse(TEXT("Initial stagger"),Alarm.Aiming(342.));
    TestFalse(TEXT("No instant response"),Alarm.CanFire(351.,0.,true));
    TestFalse(TEXT("A wall blocks the line of fire"),Alarm.CanFire(380.,0.,false));
    TestFalse(TEXT("Must turn to face the attacker"),Alarm.CanFire(380.,32.,true));
    TestTrue(TEXT("Ready to defend"),Alarm.CanFire(380.,.4,true));
    Alarm.Discharge(380.,.1f);
    TestFalse(TEXT("No firing twice in a tick"),Alarm.CanFire(380.,.4,true));
    TestFalse(TEXT("An unprovoked attack is always reported"),Alarm.Intervention(380.));
    Street.Place(Escort.ID,Position,TEXT("Q12"),.0,false,true);
    Street.React(Escort,380.,true,true);
    Street.Begin(History,381.,TEXT("observer"));
    Street.Place(Escort.ID,Position,TEXT("Q12"),.0);
    TestTrue(TEXT("A shot reported mid-burst keeps the intervention"),Street.Alerts.FindChecked(Escort.ID).Intervention(381.));
    {
        FStreetAlarm Finished=Street.Alerts.FindChecked(Escort.ID);
        Finished.Sequence=Finished.Limit();
        TestFalse(TEXT("After the last shot the weapon drops"),Finished.Aiming(391.));
        TestFalse(TEXT("The intervention stops with the threat"),Finished.Intervention(391.));
    }
    TestFalse(TEXT("Clear after bystander exits"),Street.Shielded(Escort.ID,Hand,AimPoint));
    Street.Place(Escort.ID,Position,TEXT("Q12"),.0,true);
    Street.React(Escort,381.,true,true);
    TestFalse(TEXT("Detainee remains disarmed"),Street.Alerts.Contains(Escort.ID));
    Street.Begin(History,730.,TEXT("observer"));
    TestTrue(TEXT("No backlog after sleeping"),Street.Alerts.IsEmpty());
    FFootway Bend;
    Bend.Cellar=4;
    Bend.Hinge=11.;
    Bend.From=11;
    Bend.To=19;
    Bend.Path.Nodes={{FVector(0.,0.,0.),0.,0.},{FVector(5.,0.,0.),5.,90.},{FVector(5.,10.,0.),15.,90.}};
    FRouteRecovery ReturnToPath;
    FWalkPose Walker;
    Walker.Locate(Bend,1.,false);
    ReturnToPath.Sample(Walker,.04,false,true);
    Walker.Locate(Bend,11.,false);
    ReturnToPath.Sample(Walker,.04,true,false);
    TestTrue(TEXT("Stay in cover at the last position"),Walker.Feet.Equals(FVector(1.,0.,0.),.001));
    TestEqual(TEXT("Cannot open a distant exit while stopped"),Walker.Door,0);
    for(int32 StepIndex=0;StepIndex<40;++StepIndex)
    {
        const FVector Last=Walker.Feet;
        Walker.Locate(Bend,13.,false);
        ReturnToPath.Sample(Walker,.1,false,false);
        TestTrue(TEXT("No catch-up teleport"),FVector::Dist(Walker.Feet,Last)<.328);
        TestTrue(TEXT("No cutting through the corner"),Walker.Feet.Y<.001||FMath::Abs(Walker.Feet.X-5.)<.001);
    }
    TestFalse(TEXT("Resume the schedule"),ReturnToPath.Delayed);
    TestEqual(TEXT("Exit used on approach"),Walker.Door,4);
    TestFalse(TEXT("Minor injury"),FShoreConflict::Injure(Escort,21,730.));
    TestEqual(TEXT("HP retained"),Escort.HP,79);
    TestTrue(TEXT("Medical leave"),FShoreConflict::Injure(Escort,111,731.));
    const double Scheduled=Escort.ReturnAt;
    TestFalse(TEXT("Repeat pellet discarded"),FShoreConflict::Injure(Escort,27,732.));
    TestEqual(TEXT("Medical time not extended"),Escort.ReturnAt,Scheduled);
    TArray<uint8> Save;
    FMemoryWriter Writer(Save);
    History.Archive(Writer);
    FMemoryReader Reader(Save);
    FChronicle Copy;
    Copy.Archive(Reader);
    TestTrue(TEXT("Existing record layout"),!Reader.IsError()&&Reader.AtEnd());
    auto* Patient=Copy.Locals.Find(50100);
    if(!TestNotNull(TEXT("Persistent crew identity"),Patient))return false;
    TestFalse(TEXT("Not discharged early"),FShoreConflict::Recover(*Patient,Scheduled-.1));
    TestTrue(TEXT("Release upon return"),FShoreConflict::Recover(*Patient,Scheduled));
    TestFalse(TEXT("No second discharge"),FShoreConflict::Recover(*Patient,Scheduled+1.));
    TestEqual(TEXT("Keep the same vehicle"),Patient->Vehicle,100);
    TestEqual(TEXT("Keep the driver's journey delay"),Patient->NextMove,31.125);
    TestEqual(TEXT("Keep the assigned firearm"),Patient->GuardArm,Escort.GuardArm);
    Clerk.HP=0;
    TestFalse(TEXT("Do not revive preexisting fatalities"),FShoreConflict::Recover(Clerk,Scheduled+1.));
    return true;
}
#endif

