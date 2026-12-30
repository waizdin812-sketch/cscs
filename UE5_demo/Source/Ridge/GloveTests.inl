#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "GloveExport.inl"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeFirstPersonGloves,"Ridge.FirstPerson.Gloves",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)

bool FRidgeFirstPersonGloves::RunTest(const FString&)
{
    using namespace RidgeGloves;
    using EPose=ARidgePawn::EHandStyle;
    auto* Arms=NewObject<UPoseableMeshComponent>();
    // Switch both across skeletons and between the two finishes that use
    // the same mesh. Re-selecting a glove must also clear the old overrides.
    for(EPose Chosen:{EPose::Grey,EPose::Ember,EPose::Male,EPose::Bare,EPose::Grey})
    {
        const FSource Source(Chosen);
        if(!TestTrue(TEXT("CSCS knife skeleton and hand mesh"),Source.Valid()))return false;
        const bool IsMale=Chosen==EPose::Male;
        const bool IsBare=Chosen==EPose::Bare;
        Source.Apply(*Arms);
        const FString Wanted=IsMale?TEXT("SK_knife_0"):IsBare?TEXT("SK_Bare_knife"):TEXT("SK_knife_1");
        if(!TestEqual(TEXT("Character hand style"),GetNameSafe(Arms->GetSkinnedAsset()),Wanted))return false;
        if(!IsBare)
        {
            TestTrue(TEXT("Gloves use the original CSCS mesh"),Arms->GetSkinnedAsset()==Source.Original);
            TestTrue(TEXT("Hide only the knife"),Arms->GetMaterial(0)==Source.Mask);
        }
        if(!FParse::Param(FCommandLine::Get(),TEXT("OriginalGloves")))
        {
            const FString Surface=IsMale?TEXT("M_Grip_Male"):IsBare?TEXT("M_Grip_Bare"):
                Chosen==EPose::Grey?TEXT("M_Grip_Grey"):TEXT("M_Grip_Ember");
            TestEqual(TEXT("Interaction material"),GetNameSafe(Arms->GetMaterial(IsBare?0:1)),Surface);
        }
        const auto& Ref=Source.Skin->GetRefSkeleton();
        if(!TestEqual(TEXT("Expected arm bone count"),Ref.GetNum(),IsMale?40:39))return false;
        TArray<FTransform> Bind;
        for(int I=0;I<39;++I)
        {
            const int Joint=RidgeHands::ArmBone(IsMale,I);
            auto Part=Ref.GetRefBonePose()[Joint];
            for(int Parent=Ref.GetParentIndex(Joint);Parent>=0;Parent=Ref.GetParentIndex(Parent))
                Part*=Ref.GetRefBonePose()[Parent];
            Bind.Add(Part);
        }
        auto Posed=Bind;
        const int Profile=IsMale?0:IsBare?2:1;
#if WITH_EDITOR
        if(FParse::Param(FCommandLine::Get(),TEXT("ExportGloveRig"))&&Chosen!=EPose::Ember)
            TestTrue(TEXT("Export original rig measurements"),ExportSource(*Source.Skin,Profile));
#endif
        FPair Hands(Posed,Bind,Profile);
        double LongestError=0.;
        auto CheckLengths=[&]()
        {
            for(int First:{5,23})
                for(int Offset=0;Offset<15;++Offset)
                {
                    const int Child=First+Offset;
                    const int Parent=Offset%3==0?First-(First==5?3:1):Child-1;
                    if(Posed[Child].ContainsNaN()||!Posed[Child].IsRotationNormalized()||
                        !Posed[Child].GetScale3D().Equals(Bind[Child].GetScale3D(),1.e-6))
                        return false;
                    auto Span=[&](const auto& Shape)
                    {
                        return FVector::Distance(Shape[Child].GetLocation(),Shape[Parent].GetLocation());
                    };
                    LongestError=FMath::Max(LongestError,FMath::Abs(Span(Posed)-Span(Bind)));
                }
            return true;
        };
        const FQuat Angle=FRotator(-9,-12,-6).Quaternion();
        const FVector RightAnchor(30,-6,-4),LeftAnchor(29,-6,-4);
        for(int Step=0;Step<=10;++Step)
        {
            const double Phase=Step*.1;
            Hands.Place(true,Phone[Profile],RightAnchor,Angle,{3,-30,-26});
            Hands.Dial(LeftAnchor,Angle,Phase);
            if(!TestTrue(TEXT("Dial rotations and scales"),CheckLengths()))return false;
            auto CheckPair=[&](const FGrip& MainGrip,const FGrip& OffGrip)
            {
                Hands.Place(true,MainGrip,RightAnchor,Angle,{4,-29,-18});
                Hands.Place(false,OffGrip,LeftAnchor,Angle,{5,30,-13});
                return CheckLengths();
            };
            const FGrip OpenPalm=Blend(Rest[Profile],Brace[Profile],Phase);
            const FGrip Pointer=Blend(Hover[Profile],Press[Profile],Phase);
            const FGrip ParcelRight=Blend(ParcelR[Profile],OpenR[Profile],Phase);
            const FGrip ParcelLeft=Blend(ParcelL[Profile],OpenL[Profile],Phase);
            if(!TestTrue(TEXT("Bandage, card, phone, bottle, food, parcel and signature"),
                CheckPair(Dress[Profile],OpenPalm)&&CheckPair(Blend(Offer[Profile],Card[Profile],Phase),OpenPalm)&&
                CheckPair(Receiver[Profile],Pointer)&&CheckPair(Flashlight[Profile],OpenPalm)&&
                CheckPair(Blend(Bottle[Profile],Release[Profile],Phase),Lid[Profile])&&
                CheckPair(Blend(Fruit[Profile],Release[Profile],Phase),OpenPalm)&&CheckPair(ParcelRight,ParcelLeft)&&
                CheckPair(Biro[Profile],Folder[Profile])))return false;
        }
        TestTrue(TEXT("Preserve knuckle spacing and finger lengths"),LongestError<.0001);
    }
    return true;
}
#endif
