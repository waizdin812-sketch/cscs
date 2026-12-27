#include "RidgeBallistics.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "RidgeLobby.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeBallisticsTest,"Ridge.Combat.Ballistics",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRidgeBallisticsTest::RunTest(const FString& Parameters)
{
    const auto Rifle=FRidgeBallistics::For(TEXT("m4a1"),3);
    const auto AK=FRidgeBallistics::For(TEXT("uni_ak47"),3);
    const auto Scope=FRidgeBallistics::For(TEXT("awp"),4);
    const auto Pump=FRidgeBallistics::For(TEXT("m3"),1);
    const float Still=Rifle.Spread(0,0,false,false,false,0);
    TestTrue(TEXT("Crouch tightens cone"),Rifle.Spread(0,0,false,true,false,0)<Still);
    TestTrue(TEXT("Moving shot"),Rifle.Spread(584,0,false,false,false,0)>Still);
    TestTrue(TEXT("Air penalty"),Rifle.Spread(0,0,true,false,false,0)>Still);
    TestTrue(TEXT("Sustained fire"),Rifle.Spread(0,5,false,false,false,0)>Still);
    TestTrue(TEXT("Scoped accuracy"),Scope.Spread(0,0,false,false,true,1)<Still);
    TestTrue(TEXT("Hip sniper penalty"),Scope.Spread(0,0,false,false,true,0)>Still);
    TestTrue(TEXT("AK profile"),AK.Damage>Rifle.Damage && AK.Kick>Rifle.Kick && AK.Speed<Rifle.Speed);
    TestTrue(TEXT("Tube-fed multiple pellets"),Pump.Tube && Pump.Pellets>1);
    TestTrue(TEXT("Falloff"),Pump.Loss(3000,1,1)<Pump.Loss(0,1,1));
    TestTrue(TEXT("Partial cover"),Rifle.Loss(0,1,.48f)<Rifle.Loss(0,1,1));
    TestEqual(TEXT("Head"),Rifle.Loss(0,FRidgeBallistics::HeightZone(155),1),128);
    TestEqual(TEXT("Chest"),Rifle.Loss(0,FRidgeBallistics::HeightZone(120),1),32);
    TestEqual(TEXT("Abdomen"),Rifle.Loss(0,FRidgeBallistics::HeightZone(90),1),40);
    TestEqual(TEXT("Leg"),Rifle.Loss(0,FRidgeBallistics::HeightZone(52),1),24);
    TestEqual(TEXT("Recoil capped"),FRidgeBallistics::Recover(7,4,.016f),8.f);
    for(int Rate:{30,60,144})
    {
        float Angle=8;
        for(int I=0;I<Rate;++I)Angle=FRidgeBallistics::Recover(Angle,0,1.f/Rate);
        TestEqual(TEXT("Return to neutral"),Angle,0.f);
    }
    int Matched=0,Firearms=0;
    for(const auto& Weapon:RidgeArmory())
    {
        const auto Stats=FRidgeBallistics::For(Weapon.Key,Weapon.Group);
        if(Weapon.Group<6)++Firearms;
        if(Stats.Catalogued)
        {
            ++Matched;
            TestTrue(TEXT("Weapon cycle and reload duration"),Stats.Interval>0 && Stats.ReloadSeconds>0);
        }
        TestTrue(Weapon.Key.ToString(),Stats.Speed>0 && Stats.Damage>0 && Stats.Pellets>=1
            && Stats.Retention>0 && Stats.Retention<=1);
    }
    UE_LOG(LogTemp,Display,TEXT("Ridge firearm profiles: catalog=%d total=%d"),Matched,Firearms);
    TestTrue(TEXT("Imported CSCS firearm catalogue"),Matched>=120);
    const auto Skin=FRidgeBallistics::For(TEXT("uni_awp_space"),3);
    TestTrue(TEXT("AWP variant keeps bolt timing"),Skin.Precision && Skin.Interval==Scope.Interval && !Skin.Automatic);
    const auto KSG=FRidgeBallistics::For(TEXT("uni_ksg12"),1);
    TestTrue(TEXT("KSG individual shells"),KSG.Tube && KSG.Pellets==8 && KSG.ReloadSeconds>0);
    TestTrue(TEXT("M200 is single press"),FRidgeBallistics::For(TEXT("uni_m200_bsqj"),3).SinglePress);
    TestFalse(TEXT("Drum shotgun reload"),FRidgeBallistics::For(TEXT("uni_mk3a1"),1).Tube);
    TestTrue(TEXT("Semi-auto sniper unaffected by bolt delay"),FRidgeBallistics::For(TEXT("sg550"),4).Automatic);
    TestFalse(TEXT("Pump reload must not auto-fire"),Pump.Automatic);
    TestEqual(TEXT("Pump pellets"),Pump.Pellets,9);
    TestEqual(TEXT("Automatic shotgun pellets"),FRidgeBallistics::For(TEXT("usas"),1).Pellets,6);
    return true;
}
#endif
