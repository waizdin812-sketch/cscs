#include "Lanwan.h"
#include "Ridge.h"
#include "RidgeIsland.h"
#include "IslandSlots.h"
#include "GardenMargins.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"

// Source checkouts can have only the gzip parts. Packaged builds stage RidgeData.
bool ARidgeIsland::ReadDistrictSurfaces(const FString& Root, TArray<uint8>& Data)
{
    const FString File = Root / TEXT("DistrictSurfaces.bin");
    if (FPaths::FileExists(File))
        return FFileHelper::LoadFileToArray(Data, *File);

    FString Manifest;
    TArray<TSharedPtr<FJsonValue>> Entries;
    if (!FFileHelper::LoadFileToString(Manifest, *(Root / TEXT("DistrictSurfaces.parts.json"))) ||
        !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Manifest), Entries))
        return false;

    for (const auto& Value : Entries)
    {
        const auto Entry = Value->AsObject();
        FString Path;
        if (!Entry || !Entry->TryGetStringField(TEXT("path"), Path) ||
            Path != TEXT("UE5_demo/Content/RidgeData/DistrictSurfaces.bin"))
            continue;

        int32 Size = 0;
        const TArray<TSharedPtr<FJsonValue>>* Names = nullptr;
        if (!Entry->TryGetNumberField(TEXT("size"), Size) || Size <= 0 ||
            !Entry->TryGetArrayField(TEXT("parts"), Names))
            return false;

        // tools/asset_parts.py splits the uncompressed stream every 45 MB.
        for (const auto& NameValue : *Names)
        {
            const FString Name = NameValue->AsString();
            const int32 Count = FMath::Min(45000000, Size - Data.Num());
            TArray<uint8> Block;
            if (Count <= 0 || Name.Len() != 67 || !Name.EndsWith(TEXT(".gz")) ||
                Name.Contains(TEXT("/")) || Name.Contains(TEXT("\\")) ||
                !FFileHelper::LoadFileToArray(Block, *(Root / Name)) || Block.IsEmpty())
                return false;
            const int32 Offset = Data.AddUninitialized(Count);
            if (!FCompression::UncompressMemory(NAME_Gzip, Data.GetData() + Offset, Count,
                                                Block.GetData(), Block.Num()))
                return false;
        }
        return Data.Num() == Size;
    }
    return false;
}

bool FLanwan::LoadDistrictSurfaces(ARidgePawn& P)
{
    auto& Island=P.Island;
    BeachGuests48.Reset();
    for(auto& Parts:BeachParts48)Parts.Reset();
    BeachMode48=LastBeachCount48=-1;
    NextBeach48=NextMine48=0;
    const FString SiteRoot=FPaths::ProjectContentDir()/TEXT("RidgeData");
    TArray<uint8> Data132=MoveTemp(Island->DistrictData),PNG132;
    if (Data132.IsEmpty()&&!ARidgeIsland::ReadDistrictSurfaces(SiteRoot,Data132))
    {
        UE_LOG(LogTemp, Error, TEXT("Cannot read DistrictSurfaces.bin or its parts in RidgeData"));
        return false;
    }
    if(!(FFileHelper::LoadFileToArray(PNG132,*(SiteRoot/TEXT("SitePrint.png")))))return false;
    auto* Print132=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan")),Island.Get());
    Print132->SetTextureParameterValue(TEXT("Albedo"),FImageUtils::ImportBufferAsTexture2D(PNG132));
    TArray<uint8> SaltData48;
    if(!(FFileHelper::LoadFileToArray(SaltData48,*(SiteRoot/TEXT("Salt.png")))))return false;
    auto* Stucco48=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan")),Island.Get());
    Stucco48->SetTextureParameterValue(TEXT("Albedo"),FImageUtils::ImportBufferAsTexture2D(SaltData48));
    TArray<UMaterialInstanceDynamic*> Finish142;
    auto* Master142=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review142/M_Wear142.M_Wear142"));
    if(!(Master142))return false;
    for(const TCHAR* Type142 : {TEXT("Render"),TEXT("Oak"),TEXT("Iron"),TEXT("Paver"),TEXT("Salt"),TEXT("Sand"),TEXT("Canvas")})
    {
        static constexpr int32 SiteSlots[]={IslandSurfaces::Stucco,4,9,IslandSurfaces::Paver,IslandSurfaces::Salt,IslandSurfaces::Sand,INDEX_NONE};
        if(auto* Coating=Island->IslandFinishes.Find(SiteSlots[Finish142.Num()]))
        {
            Finish142.Add(Coating->Get());
            continue;
        }
        // Task 154 scans are projected in world space, so they replace the 142 UV sheets directly.
        const TCHAR* Real154=FCString::Strcmp(Type142,TEXT("Render"))==0?TEXT("Plaster"):FCString::Strcmp(Type142,TEXT("Oak"))==0?TEXT("Timber"):
            FCString::Strcmp(Type142,TEXT("Iron"))==0?TEXT("Metal"):FCString::Strcmp(Type142,TEXT("Paver"))==0?TEXT("Setts"):nullptr;
        if(Real154 && FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/Real154/M_%s154"),Real154)))
            if(auto* Scan154=LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/Real154/M_%s154.M_%s154"),Real154,Real154)))
            {
                Finish142.Add(UMaterialInstanceDynamic::Create(Scan154,Island.Get()));
                continue;
            }
        auto* Instance142=UMaterialInstanceDynamic::Create(Master142,Island.Get());
        for(const TCHAR* Map142 : {TEXT("Pigment"),TEXT("Relief")})
        {
            TArray<uint8> Bytes142;
            if(!(FFileHelper::LoadFileToArray(Bytes142,*(SiteRoot/(FString(Type142)+Map142+TEXT(".png"))))))return false;
            auto* Tex142=FImageUtils::ImportBufferAsTexture2D(Bytes142);
            if(!(Tex142))return false;
            Tex142->AddressX=TA_Wrap; Tex142->AddressY=TA_Wrap;
            Tex142->UpdateResource();
            Instance142->SetTextureParameterValue(FName(Map142),Tex142);
        }
        Finish142.Add(Instance142);
    }
    UE_LOG(LogTemp,Display,TEXT("WEAR142 loaded %d pairs"),Finish142.Num());
    for(int32 Ground142=60;Ground142<=62;++Ground142)
    {
        if(!Island->IslandFinishes.Contains(Ground142))return false;
        Finish142.Add(Island->IslandFinishes.FindChecked(Ground142).Get());
    }
    FMemoryReader Reader132(Data132);
    int32 DistrictBatch=0;
    while(Reader132.Tell()<Reader132.TotalSize())
    {
        if(Reader132.TotalSize()-Reader132.Tell()<12)return false;
        int32 Mat132,NV132,NF132;
        Reader132<<Mat132<<NV132<<NF132;
        const int Group48=Mat132/100;Mat132%=100;
        if(NV132<=0 || NF132<=0 || NF132%3 || 44LL*NV132+4LL*NF132>Reader132.TotalSize()-Reader132.Tell() ||
            Mat132>=53+Finish142.Num() || (Mat132<51 && !Island->Surfaces.IsValidIndex(Mat132)))return false;
        TArray<FVector> V132,Normals132;
        TArray<FVector2D> UV132;
        TArray<FColor> Colours132;
        TArray<int32> Faces132;
        for(int32 J132=0;J132<NV132;++J132)
        {
            float B132[11];Reader132.Serialize(B132,44);
            V132.Emplace(B132[0],B132[1],B132[2]);
            Normals132.Emplace(B132[3],B132[4],B132[5]);
            Colours132.Add(FLinearColor(B132[6],B132[7],B132[8]).ToFColor(false));
            UV132.Emplace(B132[9],B132[10]);
        }
        Faces132.SetNum(NF132);
        Reader132.Serialize(Faces132.GetData(),4*NF132);
        for(int32 Index:Faces132)if(!V132.IsValidIndex(Index))return false;
        const int32 SurveyBatch=DistrictBatch++;
        const auto* Replaced=Island->ReplacedFaces.Find(SurveyBatch);
        const bool Garden=Island->Shores.Active()&&
            ((SurveyBatch==7&&Mat132==54)||(SurveyBatch==8&&Mat132==62));
        if(Replaced||Garden)
        {
            int32 Kept=0;
            for(int32 Tri=0;Tri<NF132/3;++Tri)
            {
                if(Replaced&&((*Replaced)[Tri>>3]&(1u<<(Tri&7))))continue;
                if(Garden)
                {
                    // Use a point just inside the bed, so both end
                    // caps on a boundary belong to their own cells.
                    const int32 FirstVertex=Faces132[Tri*3];
                    const FVector Centre=(V132[FirstVertex]+V132[Faces132[Tri*3+1]]+
                        V132[Faces132[Tri*3+2]])/300.;
                    if(GardenMargins::Remove(Centre-Normals132[FirstVertex]*.04,SurveyBatch==7))continue;
                }
                for(int32 Corner=0;Corner<3;++Corner)Faces132[Kept++]=Faces132[Tri*3+Corner];
            }
            NF132=Kept;
            if(!NF132)continue;
            Faces132.SetNum(NF132,EAllowShrinking::No);
        }
        auto* Mesh132=NewObject<UProceduralMeshComponent>(Island.Get());
        Mesh132->SetMobility(EComponentMobility::Static);
        Mesh132->SetCollisionProfileName(TEXT("BlockAll"));
        TArray<FProcMeshTangent> Tangents142;
        if(Mat132>=53 && Mat132<53+Finish142.Num())
        {
            Tangents142.SetNum(NV132);
            for(int32 I142=0;I142<NF132;I142+=3)
            {
                const int32 A142=Faces132[I142],B142=Faces132[I142+1],C142=Faces132[I142+2];
                const FVector2D U142=UV132[B142]-UV132[A142],V142=UV132[C142]-UV132[A142];
                const double Det142=U142.X*V142.Y-U142.Y*V142.X;
                if(FMath::Abs(Det142)<1.e-12)continue;
                const FVector E142=V132[B142]-V132[A142],F142=V132[C142]-V132[A142];
                const FVector X142=(E142*V142.Y-F142*U142.Y)/Det142;
                const FVector Y142=(F142*U142.X-E142*V142.X)/Det142;
                for(int32 K142 : {A142,B142,C142})
                {
                    const FVector N142=Normals132[K142].GetSafeNormal();
                    const FVector T142=(X142-N142*(X142|N142)).GetSafeNormal();
                    if(!T142.IsNearlyZero())Tangents142[K142]=FProcMeshTangent(T142,((N142^T142)|Y142)<0);
                }
            }
        }
        Mesh132->CreateMeshSection(0,V132,Faces132,Normals132,UV132,Colours132,Tangents142,true);
        if(Tangents142.Num())Mesh132->SetMaterial(0,Finish142[Mat132-53]);else if(Mat132==52)Mesh132->SetMaterial(0,Stucco48);else if(Mat132==51)Mesh132->SetMaterial(0,Print132);
        else if(auto* LocalFinish=Island->IslandFinishes.Find(Mat132))Mesh132->SetMaterial(0,LocalFinish->Get());
        else Mesh132->SetMaterial(0,Island->Surfaces[Mat132].Get());
        Mesh132->RegisterComponent();
        if(Group48>=2&&Group48<=4){BeachParts48[Group48-2].Add(Mesh132);BeachMode48=-1;}
    }
    if(!(!Reader132.IsError()))return false;
    Island->ReplacedFaces.Empty();
#include "IslandWayfinding.inl"
#include "CoastalChart.inl"
#include "Convoy142.inl"
    return true;
}
