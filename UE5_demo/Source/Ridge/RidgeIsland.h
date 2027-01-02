#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CoastRail.h"
#include "CoastAir.h"
#include "FiveIsles.h"
#include "IslandFerries.h"
#include "CrowdPose.h"
#include "RidgeIsland.generated.h"

class UProceduralMeshComponent;
class UMaterialInstanceDynamic;
class ARidgePawn;
namespace Isles { struct FLocalState; }

namespace IslandRooms
{
    struct FLoadedLamps
    {
        TArray<FVector> Fixtures;
        int32 Circuit=0;
    };
}

UCLASS()
class ARidgeIsland : public AActor
{
    GENERATED_BODY()
public:
    friend struct FLanwan;
    friend struct FIslandBedrooms;
    ARidgeIsland();
    bool Enter(ARidgePawn* Player,bool UseTide);
    virtual void Tick(float Delta) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    FString Status() const;
    bool PineCounter(bool bUse);
    bool BreakWindow(const FHitResult& Hit);
    TArray<TPair<FVector,FVector>> Shattered;
    bool StartOnPass=false;
    void JumpPass(bool ToPass);
    bool IsArchipelago() const { return Tide; }
    Isles::FWorld Shores;
    float LandHeight(double X,double Y) const {return Elevation(float(X),float(Y));}
    static bool VehicleRoof(const FHitResult& Contact);
    bool BelowStreet() const { return Passenger.Underground(); }
    bool OnTrain() const { return Passenger.Riding(); }
    bool OnBus() const { return Passenger.Riding()&&Passenger.Bus; }
    bool OnFlight() const { return Departure!=INDEX_NONE; }
    bool OnWheel() const { return WheelSeat!=INDEX_NONE; }
    bool OnBoat() const { return Passage!=INDEX_NONE; }
    bool OnScenicRide() const { return OnWheel()||OnFlight()||OnBoat(); }
    bool BoatView(struct FMinimalViewInfo& Out) const;
    bool WheelView(struct FMinimalViewInfo& Out) const;
    bool ExteriorFlight() const { return OnFlight()&&AirCamera==0; }
    bool AirView(struct FMinimalViewInfo& Out) const;
    static FVector PassOrigin() { return FVector(32000,16000,5100); }
private:

    friend struct FPineClerk;
    UPROPERTY() TMap<FString,TObjectPtr<UMaterialInstanceDynamic>> ResidentMaterials;
    TMap<FString,TSharedPtr<const struct FCitizenRig>> ResidentRigs;
    TArray<FString> RecentOperators;
    TSharedPtr<struct FAdventurerClips> OperatorActions;
    const float* OperatorFrame(const struct FAdventurerPose& Pose,int32& Frame);
    void ShowOperator(TSharedPtr<struct FPineClerk>& Figure,const FString& Identity,
        const FVector& Feet,float Yaw,const struct FAdventurerPose& Pose,bool Refresh);
    TSet<int32> ResidentExtras;
    TArray<TSharedPtr<struct FPineClerk>> Clerks;
    FCrowdPoseBudget CrowdPoses;
    TWeakObjectPtr<class UPointLightComponent> StreetBounce;
    TArray<float> Idle;
    int PineWalkStart=0,PineWalkLength=0;
    FString ServiceHint;
    float Available[3]={};
    bool RecentlyVisible(const TSharedPtr<FPineClerk>& Actor)const;
    void StreetPose(TSharedPtr<FPineClerk>& Actor,const FString& Skin,const FVector& Ground,
                    float Heading,const float* Data,int Frame,bool Refresh,float AimPitch=0,float Mattress=142.7f,int Linen=0,
                    const Isles::FLocalState* Kit=nullptr,bool RaiseSidearm=false,const FQuat* Bank=nullptr);
    TMap<int,TWeakObjectPtr<class UProceduralMeshComponent>> TurnedBack;
    void BedLinen(const struct FIslandBedrooms& Rooms,const FVector& Here);
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> CafeAtlas;
    // Per island, not per household. Distant rooms only need their furniture.
    UPROPERTY(Transient) TObjectPtr<class UMediaPlayer> Tuner;
    UPROPERTY(Transient) TObjectPtr<class UMediaTexture> Picture;
    UPROPERTY(Transient) TObjectPtr<class UMediaSoundComponent> Speakers;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Phosphor;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> PanelMesh;
    struct FProgramme
    {
        FString File;
        int32 Width=0,Height=0;
        bool Continuation=false,Audio=false;
    };
    TArray<FProgramme> Listings;
    int32 Household=-1,Channel=-1,BadChannels=0;
    float TuningAt=0,QuietUntil=0;
    bool Tuned=false,KnownStations=false;
    void TuneIn(const struct FHomeTelevision* Set,int32 Viewer,int32 DayIndex,bool ClearSound);
    void CloseTuner();
    bool ShowProgramme(const struct FHomeTelevision& Set);
    void ScanChannels();
    // The cinema projectors and outdoor screens share the silent city channel.
    // The separate player keeps an occupied flat's TV and speakers independent.
    struct FStreetDisplay
    {
        FVector Centre;
        FVector Frontage;
        float Heading=0.f,Width=0.f;
        bool Auditorium=false;
    };
    TArray<FStreetDisplay> Displays;
    TArray<int32> VisibleDisplays;
    UPROPERTY(Transient) TObjectPtr<class UMediaPlayer> CityPlayer;
    UPROPERTY(Transient) TObjectPtr<class UMediaTexture> CityTexture;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CitySignal;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ProjectorSignal;
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> DisplayPanels;
    int32 CityClip=-1,CitySkips=0;
    float NextDisplayCheck=0.f,CityOpened=0.f,CityRetry=0.f;
    bool CityPlaying=false;
    void ReadDisplays(const FString& Root);
    FVector PlazaTreePosition(const FVector& SurveyPosition) const;
    void UpdateDisplays();
    void StopDisplays();
    void AimDisplays();
    void LoadCafeAtlas();
    void CafeScreen(const TSharedPtr<FPineClerk>& Figure,int Cell,const FVector& At=FVector::ZeroVector,
                    float View=0,float W=0,float H=0);
    void WorkCase(const TSharedPtr<FPineClerk>& Figure,int Kind,const FVector& Feet,float Heading);
    void PrepareResidents(bool AtWork,bool AtHome);
    void PineLife();
    struct FTile
    {
        int32 Kind,X,Y,Count,Offset;
        TArray<TWeakObjectPtr<UPrimitiveComponent>> Parts;
        TArray<FIntPoint> Slices;
        bool Loaded=false,Solid=false,Deep=false,ParkedHull=false,WardGate=false;
        bool FarBuilding=false,FarForest=false;
        uint8 Relief=0;
        uint8 CoastDetail=0;
        uint16 ServiceLight=0;
        int32 Bank=INDEX_NONE,RecordOffset=0;
        TWeakObjectPtr<class ARidgeDoor> CoastDoor;
        bool WasOpen=false,RoomDoor=false,Reversed=false;
    };
    struct FModel { int32 Count,Indices,Offset,Bank=INDEX_NONE; };
    // The legacy stream is already larger than 1 GiB. Keep external
    // segments addressable independently on all platforms.
    TArray<TArray<uint8>> CoastBanks;
    const uint8* TileRecords(const FTile& Page) const
    {
        return Page.Bank==INDEX_NONE?Bytes.GetData()+Page.Offset:CoastBanks[Page.Bank].GetData()+Page.RecordOffset;
    }
    const uint8* VerticesFor(const FModel& Shape) const
    {
        return (Shape.Bank==INDEX_NONE?Bytes.GetData():CoastBanks[Shape.Bank].GetData())+Shape.Offset;
    }
    TArray<uint8> Bytes;
    TArray<FTile> Tiles;
    TMap<int32,FTile> MovingTypes;
    UPrimitiveComponent* MovingPart(int32 ModelType,bool Physical=false);
    TWeakObjectPtr<UPrimitiveComponent> Vessels[UE_ARRAY_COUNT(Isles::Boats)];
    int32 Passage=INDEX_NONE,Boarding=INDEX_NONE,ShipView=0,PreferredFerry=INDEX_NONE;
    bool WithCar=false;
    double LeavesAt=0.,MoorAt=0.;
    FTransform Cabin=FTransform::Identity;
    FVector TerminalPosition(int32 Port,bool Driving) const;
    bool Sail(bool Use,bool Skip);
    void Disembark(int32 Which);
    void MerchantFleet(double When);
    CoastRail::FLine Metro,BusLine;
    CoastRail::FPassenger Passenger;
    TMap<int32,FTile> RollingStock;
    struct FIslandRotor
    {
        TWeakObjectPtr<UPrimitiveComponent> Part;
        TWeakObjectPtr<class USpotLightComponent> Beacon;
        FVector Pivot=FVector::ZeroVector;
        FQuat Mount=FQuat::Identity;
        double ReachSquared=0.,Angle=0.;
        float Scale=1.f,Rpm=0.f,Drive=0.f;
        int32 Model=0,Mode=0;
    };
    TArray<FIslandRotor> Machinery;
    FTransform WheelBase=FTransform::Identity;
    bool HasWheel=false;
    int32 WheelSeat=INDEX_NONE;
    double WheelFinish=0.;
    bool WheelInput(bool Use,bool Skip);
    FVector WheelEntrance() const;
    void LeaveWheel();
    void UpdateMachinery(float Delta);
    // One visible consist in each tunnel. Schedule all services independent of streaming.
    struct FConsist
    {
        TArray<TWeakObjectPtr<UPrimitiveComponent>> Panels;
        bool Visible=false;
    };
    FConsist Trains[2];
    struct FCoach : FConsist
    {
        TSharedPtr<FPineClerk> Crew[4];
    };
    TArray<FCoach> Shuttles;
    CoastAir::FSchedule Flight;
    CoastAir::FTrip Airframe;
    FConsist Commuter;
    TSharedPtr<FPineClerk> AirCrew[7];
    int32 Departure=INDEX_NONE,AirCamera=0;
    double AirHeading=0.,FlightEnd=0.;
    bool AdvanceFlight(bool Use,bool Skip);
    void ShowFlight(const CoastAir::FTrip& Trip);
    void AirLanding(int32 Gate);
    FVector AirEntrance(int32 Gate) const;
    void SeatView(int32 View);
    void ShowBus(FCoach& Group,int32 Number,const CoastRail::FService* Trip);
    bool BusInput(bool Use,bool Skip);
    void BusLanding(int32 Stop,bool Upstairs,bool RideExit);
    TArray<TSharedPtr<FPineClerk>> RailExtras[3];
    struct FRailAudio
    {
        TWeakObjectPtr<class UAudioComponent> Unit;
        TWeakObjectPtr<class USoundWaveProcedural> Audio;
        uint32 Random=0xa5760919u;
        float Fan=0,Rumble=0,Body=0,Rail=0,Gain=0,Air=0,Wheel=0;
    };
    FRailAudio RailAudio;
    void RailPeople(int32 Slot,const CoastRail::FFrame* Frame,int32 Seed);
    void RailSound(double Speed,double Valves);
    bool ReadRail(const FString& Root,uint32 Check,CoastRail::FLine& RouteData);
    void ShowTrain(int32 Side,const CoastRail::FService* Service);
    bool AdvanceMetro(bool Use,bool Skip);
    void Concourse(int32 Stop,bool Entering,bool ViaHall=false);
    void Platform(int32 SideIndex);
    void RailLights();
    FVector SafeEntrance() const;
    // Metre cells shared by the initial stream and all subsequent foliage pages.
    TBitArray<> StreetClearance;
    bool OnStreet(const FVector& Metres) const;
    void ClearStreetPlants();
    TArray<FModel> Models;
    struct FOpenPorch
    {
        FVector Sill;
        FVector2D Outward;
        FVector Upper=FVector::ZeroVector;
        FVector Lower=FVector::ZeroVector;
    };
    TArray<FOpenPorch> VillagePorches;
    struct FDistrictPost
    {
        int32 Door=0,Kind=0,Job=-1;
        FVector A=FVector::ZeroVector,B=FVector::ZeroVector;
        float Heading=0;
    };
    TArray<FDistrictPost> DistrictDuty;
    TArray<int32> DistrictHeights;
    int32 FabricBase=0;
    int32 FabricVersion=0;
    uint32 FabricChecksum=0;
    bool ClassicFittings=false;
    uint32 ClassicKit=0;
    TMap<int32,IslandRooms::FLoadedLamps> RoomLights;
    TMap<int32,TArray<FVector>> StreetEmitters;
    UPROPERTY() TMap<int32,TObjectPtr<UMaterialInstanceDynamic>> IslandFinishes;
    TArray<FVector> Lamps;
    TWeakObjectPtr<ARidgePawn> Walker;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Surfaces;
    UPROPERTY() TMap<int32,TObjectPtr<UMaterialInstanceDynamic>> RoomCircuits;
    UPROPERTY() TArray<TObjectPtr<class UStaticMesh>> Trees;
    UPROPERTY() TArray<TObjectPtr<class UAudioComponent>> Loops;
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> LocalLights;
    UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> AccentLights;
    void LandmarkLighting(const FVector& View,float Night);
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> LocalAtmosphere;
    TWeakObjectPtr<class UCameraComponent> Lens;
    bool VeilEnabled=false;
    void EnableVeil(bool Enable);
    UPROPERTY() TObjectPtr<class USpotLightComponent> TaskPendant;
    UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Sun;
    UPROPERTY() TObjectPtr<class USkyLightComponent> Sky;
    UPROPERTY() TObjectPtr<class UExponentialHeightFogComponent> Fog;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Drops;
    int StepGroup(const UPrimitiveComponent* Floor,const FVector& At) const;
    static float StepGain(int Group){return Group==1?.55f:Group==5?.7f:.5f;}
    void Footstep(float Gain);
    float WalkDistance=0;
    FVector PreviousStep=FVector::ZeroVector;
    TArray<uint8> StepPCM;
    TArray<int> StepStarts;
    int StepSide=0;
    float StepWait=0;
    FVector LastPage=FVector(1e7);
    float LandingSpeed=0, Hour=9.4f, Rain=0, Mist=0, WeatherTime=0, Age=0, AmbientTime=0;
    int32 Location=0,Weather=0,TourFrame=0;
    bool Tour=false;
    bool Tide=false;
    int32 Stops() const;
    bool Decode();
    // District meshes, road reservations and terrain are tied to one survey.
    // Keep the edits separate until both base checksums have matched.
    static bool ReadDistrictSurfaces(const FString& Root,TArray<uint8>& Data);
    bool LoadRegion(const FString& Root);
    uint32 RegionCheck=0;
    // Position of a broken partition and the recess on its far side.
    struct FBreach { FVector Lip,Recess; };
    TArray<FBreach> Breaches;
    int32 RegionSurvey=0;
    TWeakObjectPtr<UProceduralMeshComponent> Estuary;
    TArray<uint8> DistrictData;
    TMap<int32,TArray<uint8>> ReplacedFaces;
    TArray<uint8> LaneEdit,RoofEdit,GroundCover;
    TBitArray<> LotClearance;
    struct FSiteFootprint { int32 Height,XY[8]; };
    TArray<FSiteFootprint> NewFootprints;
    UPROPERTY() TArray<TObjectPtr<class UStaticMesh>> Flora;
    FIntPoint CoverOrigin=FIntPoint(-8,-8);
    TMap<FIntPoint,TArray<TWeakObjectPtr<class UInstancedStaticMeshComponent>>> Underbrush;
    void Understory(const FVector& Metres);
    // Independent tree and ground-cover cells use the outlying terrain
    // survey. No seed or species index is shared with the centre flora.
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMesh>> Woodland;
    UPROPERTY(Transient) TObjectPtr<UStaticMesh> TreeHull;
    UPROPERTY(Transient) TMap<FName,TObjectPtr<UMaterialInstanceDynamic>> PlantLayers;
    TArray<uint8> Planting;
    // Planted specimens use surveyed roots, even on raised beds. Index them
    // separately from wild stands, at both rendering and collision scales.
    struct FGardenPlant
    {
        FVector RootMetres;
        double Bearing,Spread,Rise;
        int32 Cultivar;
    };
    TMap<FIntPoint,TArray<FGardenPlant>> GardenCrowns,GardenBeds;
    bool ReadGardens();
    struct FStand
    {
        TArray<TWeakObjectPtr<class UInstancedStaticMeshComponent>> Groups;
        bool Shadow=false;
    };
    TMap<FIntPoint,FStand> Copse,GroundPlants;
    FIntPoint LastCopse=FIntPoint(-77,-77),LastPatch=FIntPoint(-77,-77);
    void ReadForest();
    void StreamForest(const FVector& Here,bool High);
    void GrowPatch(FStand& Group,FIntPoint Grid,bool Ground);
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> CampusLetters;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> CoastalRelief;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> FiveRelief;
    bool HasTerrainScans=false;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> SnowCover;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> SnowPrints;
    Isles::FSurfaceState WeatherMap;
    bool OpenIslands();
    bool ReadCoastObjects(const FString& Asset);
    void ReliefTile(FTile& Page,bool Collision);
    void PrepareCoastMaterials();
    void Snowfield(float Delta);
    void LoadIslandSurfaces();
    void Load(FTile& Page,bool Collision);
    void Stream(bool Force);
    void Warp(int Index);
    void Climate(float Delta);
    void Rainfall(FVector Camera);
    void Surroundings();
    float Elevation(float X,float Y) const;
};

