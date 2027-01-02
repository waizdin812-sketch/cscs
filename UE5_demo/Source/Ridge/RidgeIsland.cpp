#include "RidgeIsland.h"
#include "IslandClimate.h"
#include "GardenMargins.h"
#include "StreetCourts.h"
#include "Async/Async.h"
#include "IslandMoods.h"
#include "Camera/CameraComponent.h"
#include "Ridge.h"
#include "RidgeActions.h"
#include "RidgeLobby.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Serialization/MemoryReader.h"
#include "ImageUtils.h"
#include "RidgeDoor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "ProceduralMeshComponent.h"
#include "EngineUtils.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Sound/SoundWaveProcedural.h"
#include "TimerManager.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"
#include "Sound/SoundBase.h"
#include "UnrealClient.h"

namespace Coast
{
struct FStop { const TCHAR* Name; float X,Y,Height,Yaw,Pitch,Hour; int Weather; };
static const FStop TideRoute[]={
    {TEXT("Tenements"),1684.0430f,108.2853f,0.9150f,171.8074f,8.5881f,13.3000f,0},
    {TEXT("Aurora"),2444.0000f,737.0000f,73.0000f,180.0000f,-2.0000f,11.3200f,0},
    {TEXT("Highway"),1778.0000f,-112.1700f,0.1600f,179.9637f,-1.9420f,15.6000f,0},
    {TEXT("CENTRAL"),1931.8874f,270.2648f,0.4850f,173.0144f,7.6663f,15.0000f,0},
    {TEXT("ARCADE"),2018.8567f,912.2069f,0.0750f,171.1209f,2.9547f,17.9700f,0},
    {TEXT("Lodge"),-248.6807f,1434.7061f,1.1450f,173.5441f,3.5242f,14.6400f,0},
    {TEXT("Smithy"),-153.4259f,1902.2915f,0.3350f,-77.0133f,12.7496f,13.1800f,0},
    {TEXT("COMMUNITY"),2640.6922f,2561.7856f,23.8462f,-149.6714f,-26.1210f,16.8500f,0},
    {TEXT("Sound"),950.0000f,-155.0000f,54.5200f,36.5525f,0.0000f,17.5300f,0},
    {TEXT("Wharf"),915.0000f,1988.0000f,1.1825f,107.0205f,1.5314f,16.3900f,0},
    {TEXT("Harp"),-171.3912f,1896.8200f,0.8050f,35.2513f,8.7372f,15.0000f,0},
    {TEXT("Chalet"),509.4092f,1265.8121f,0.6550f,142.8552f,6.4524f,16.3400f,0},
    {TEXT("MEDICALCENTER"),1920.9628f,542.8115f,14.4450f,166.7449f,2.7136f,13.6000f,0},
    {TEXT("Emergency"),1895.1499f,503.6874f,22.4450f,114.8294f,-7.1374f,15.0000f,0},
    {TEXT("Terminal"),2665.0129f,2731.7789f,7.4450f,-122.9389f,-1.8802f,18.0600f,0},
    {TEXT("Chandelier"),2483.0447f,983.2668f,0.3450f,116.7758f,11.8353f,16.5000f,0},
    {TEXT("Delta"),2408.0000f,1080.0000f,87.0000f,175.0000f,6.0000f,11.4800f,0},
    {TEXT("Atrium"),2354.0000f,914.0000f,6.6000f,186.0000f,7.9000f,16.7600f,0},
    {TEXT("Wonderland"),437.0453f,-519.2466f,0.4450f,179.1335f,9.9455f,14.0000f,0},
    {TEXT("GrandHotel"),2493.8099f,799.9704f,3.0250f,147.4052f,8.2469f,17.4800f,0},
    {TEXT("Subway"),1975.2122f,798.0494f,0.1027f,-163.0114f,2.4987f,16.5000f,0},
    {TEXT("WOODSHED"),-282.0924f,813.2581f,0.3850f,-170.8885f,3.9326f,15.8300f,0},
    {TEXT("LOFT"),2336.0575f,1277.1303f,0.4850f,158.6904f,7.6663f,15.0000f,0},
    {TEXT("Fountain"),17.6691f,35.3574f,1.4450f,131.1385f,2.6836f,15.0000f,0},
    {TEXT("Gate"),-185.1491f,-66.3467f,0.1750f,-131.3656f,3.1231f,15.0000f,0},
    {TEXT("HEALTH"),2030.2231f,1222.4794f,1.5950f,-137.8996f,1.7184f,15.0000f,0},
    {TEXT("SOLANA"),2440.9267f,919.5874f,0.4850f,174.4467f,7.6663f,15.0000f,0},
    {TEXT("History"),-91.3943f,2011.4510f,1.0550f,-167.4119f,7.5950f,13.7000f,0},
    {TEXT("POLICE"),2081.5750f,248.7483f,1.5950f,-159.6720f,5.9287f,15.0000f,0},
    {TEXT("BAYCOFFEE"),808.8574f,2005.4693f,0.3850f,-148.3161f,2.0538f,14.7300f,0},
    {TEXT("Broadway"),2149.9131f,795.3788f,0.5450f,-176.6131f,6.2610f,15.0000f,0},
    {TEXT("MERCURY"),2234.3945f,777.5124f,10.7102f,-156.3511f,12.2453f,16.6200f,0},
    {TEXT("GalleryRail"),2437.3407f,912.8375f,4.0550f,142.2573f,-2.4047f,16.0000f,0},
    {TEXT("Court"),2495.6555f,820.8891f,0.8050f,-163.6714f,6.8113f,18.0400f,0},
    {TEXT("Splice"),2239.2874f,989.2538f,5.6710f,-143.6947f,18.0169f,15.5800f,0},
    {TEXT("Meadow"),408.6132f,617.2768f,0.5416f,-174.6344f,0.5125f,15.2800f,0},
    {TEXT("Pool"),81.0884f,226.4717f,4.4450f,177.3609f,-10.4634f,14.0000f,0},
    {TEXT("Piazza"),13.7415f,49.9716f,0.7850f,-174.3992f,12.3307f,13.5200f,0},
    {TEXT("Crescent"),-512.1661f,2681.6827f,91.6672f,-158.1309f,-37.1953f,16.0000f,0},
    {TEXT("PINECONE"),-79.6369f,951.4322f,0.3150f,160.9742f,-1.2045f,16.0000f,0},
    {TEXT("Arena"),2116.5123f,539.6142f,3.6938f,-127.7990f,7.6931f,15.0000f,0},
    {TEXT("BATHHOUSE"),1848.7193f,1123.0283f,4.0446f,176.8282f,5.9258f,17.3400f,0},
    {TEXT("PINNACLE"),2256.0000f,1059.0000f,7.0000f,167.0000f,25.7000f,15.6500f,0},
    {TEXT("Lofts"),2088.9487f,792.6651f,1.2550f,-144.4864f,23.9750f,14.0000f,0},
    {TEXT("Neon"),2043.5690f,917.3350f,0.3109f,-167.8676f,3.7478f,19.2000f,0},
    {TEXT("Florist"),2060.8039f,1069.5127f,0.2450f,-136.2993f,7.7877f,15.0000f,0},
    {TEXT("Viaduct"),436.0000f,939.0000f,82.2878f,127.4054f,-23.1330f,15.2100f,0},
    {TEXT("Port"),932.0000f,1815.0000f,62.7211f,129.9279f,-25.8015f,16.6600f,0},
    {TEXT("Sycamore"),2085.2576f,788.2942f,0.2850f,28.6006f,10.2403f,16.4200f,0},
    {TEXT("READINGROOM"),1936.4517f,1162.4529f,0.1450f,-139.9953f,3.1292f,14.7300f,0},
    {TEXT("Stop"),2155.1528f,836.6369f,0.2450f,-131.0762f,-0.3190f,15.0000f,0},
    {TEXT("COMMONS"),1633.5655f,2129.8935f,5.7450f,-155.7642f,-7.1968f,14.8000f,0},
    {TEXT("Lumina"),2400.3070f,1196.3933f,2.5450f,-168.4581f,12.9882f,18.3700f,0},
    {TEXT("GuildLane"),-143.8814f,1896.3590f,0.2050f,168.3734f,13.6728f,14.6800f,0},
    {TEXT("Services"),2637.8272f,2548.1550f,9.8462f,-173.4352f,-3.1189f,15.6100f,0},
    {TEXT("Outpost"),2648.4881f,2306.1261f,8.4450f,-176.7000f,-1.4457f,16.9000f,0},
    {TEXT("Corner"),2088.5651f,797.9111f,0.4450f,-33.1214f,11.1426f,16.0000f,0},
    {TEXT("Abbey"),-182.2585f,-73.0284f,0.7850f,-174.3992f,12.3307f,13.5200f,0},
    {TEXT("ELEVATOR"),831.7640f,2080.3719f,0.4850f,170.2639f,16.0210f,15.0000f,0},
    {TEXT("Switchback"),-362.0000f,911.0000f,32.0000f,23.0000f,-29.0000f,10.2000f,0},
    {TEXT("PALMS"),2489.4500f,984.8361f,0.4850f,152.3879f,7.6663f,15.0000f,0},
    {TEXT("Apothecary"),-193.5039f,1909.1499f,0.2450f,155.0474f,9.8511f,16.1800f,0},
    {TEXT("GRANDLIFT"),-653.1909f,2471.2203f,0.4850f,-177.1310f,16.0210f,15.0000f,0},
    {TEXT("GrandStair"),-651.9415f,2474.0641f,0.1850f,-160.2553f,15.7578f,15.0000f,0},
    {TEXT("Necropolis"),-507.9116f,1504.4717f,0.4450f,177.3609f,7.0536f,14.0000f,2},
    {TEXT("Majestic"),2078.5188f,798.1791f,0.4450f,-99.0579f,12.9005f,17.3100f,0},
    {TEXT("Belvedere"),-521.8398f,2615.0163f,74.5481f,166.9502f,-34.8966f,12.5900f,0},
    {TEXT("Oculus"),2439.1301f,922.0589f,0.2650f,-167.7674f,19.7372f,14.0000f,0},
    {TEXT("Precinct"),2080.8547f,205.7427f,9.4450f,141.3238f,-4.8438f,15.0000f,0},
    {TEXT("Clockmaker"),-219.7170f,1921.9121f,0.2450f,162.0676f,12.1157f,14.0000f,0},
    {TEXT("BISTRO"),2057.6004f,877.6957f,0.1350f,160.0244f,2.8247f,14.7300f,0},
    {TEXT("Interchange"),1960.4290f,156.9630f,91.9735f,-165.1031f,-32.9223f,16.2400f,0},
    {TEXT("BOTANICA"),2441.8077f,1077.7508f,0.4850f,170.7225f,7.6663f,15.0000f,0},
    {TEXT("Deli"),1671.7368f,112.5932f,0.5450f,-127.3495f,9.1064f,15.0000f,0},
    {TEXT("Design"),2168.9299f,595.4687f,0.3650f,133.0328f,6.8279f,15.0000f,0},
    {TEXT("Chestnut"),2060.3832f,1064.4310f,0.2750f,161.5712f,7.9043f,15.0000f,0},
    {TEXT("Oaks"),2065.3329f,1067.1698f,0.5450f,166.7274f,6.6164f,16.5000f,0},
    {TEXT("Derelict"),-676.5908f,393.8121f,0.6550f,142.8552f,6.4524f,15.0000f,2},
    {TEXT("FoundryLane"),1696.9904f,114.3980f,2.3450f,-152.2011f,7.6673f,15.0000f,0},
    {TEXT("Refectory"),-16.9969f,45.9530f,0.2250f,-178.8917f,10.2859f,16.8400f,0},
    {TEXT("Hollow"),614.5193f,1572.0222f,0.7850f,174.7241f,12.0429f,13.5200f,2},
    {TEXT("Crossing"),2081.0240f,791.3436f,0.2450f,-175.8174f,8.1301f,16.7800f,0},
    {TEXT("Rooflight"),2444.8687f,1084.6205f,7.9850f,-164.5097f,-4.8011f,15.0000f,0},
    {TEXT("Apron"),2676.3462f,2661.8535f,1.8950f,-158.1328f,5.3892f,15.0000f,0},
    {TEXT("Elysian"),2343.6210f,529.5702f,64.2448f,-156.2963f,-24.6936f,14.0600f,0},
    {TEXT("Westminster"),-322.2585f,625.9716f,0.7850f,-174.3992f,12.3307f,13.5200f,2},
    {TEXT("Birch"),-498.5908f,1025.8121f,0.6550f,142.8552f,-0.1836f,16.3400f,0},
    {TEXT("Mason"),2091.2891f,788.0836f,1.4450f,52.9967f,15.7599f,15.0000f,0},
    {TEXT("OLDQUAY"),1400.9914f,1166.2317f,0.2250f,-155.1883f,2.5731f,14.7300f,0},
    {TEXT("Atrium"),2354,914,6.6f,186,7.9f,16.54f,0},
    {TEXT("Arrival"),2307,910,0,162,4,16.94f,0},
    {TEXT("Boulevard"),2333,914,0,197,9.5f,16.62f,0},
    {TEXT("Arcade"),2299.6f,913.8f,0,174,0,14,0},
    {TEXT("Stairs"),2293.42f,914.97f,0,162,2,13,0},
    {TEXT("Skywalk"),2306.5f,929.5f,15.3f,191,0,16,0},
    {TEXT("Studio"),2296,915.91f,19.13f,104,-7,16,0},
    {TEXT("Terrace"),2301.4f,913,15.6f,-13,-14,16,0},
    {TEXT("Diagonal"),2377,981,85,222,-38,15,0},
    {TEXT("BlueHour"),2349,914,7.35f,187,8.4f,18.4f,0},
    {TEXT("Galleria"),2349,914,7.35f,187,8.4f,16.94f,0},
    {TEXT("Flight"),2283.8f,916,1.99f,-18,1,14,0},
    {TEXT("Aurora"),2444,737,73,180,-2,11.32f,0},
    {TEXT("Delta"),2408,1080,87,175,6,11.48f,0},
    {TEXT("Needle"),2328,765,0,180,52,16.15f,0},
    {TEXT("WestLobby"),2302,765,0,180,3,14,0},
    {TEXT("Gallery"),2285.6f,1097,114.22f,268,0,15,0},
    {TEXT("Skyline"),2510,1060,173,210,-31,15,0},
    {TEXT("Archipelago"),1024,1024,4020,-90,-89,12,0},
    {TEXT("Pass"),192,220,0,-52,-3,9,0},
    {TEXT("West"),-320,520,515,-86,-50,9,0},
    {TEXT("Estuary"),160,2320,380,-95,-37,16,0},
    {TEXT("East"),2288,944,620,-107,-53,10,0},
    {TEXT("Gulf"),1374,1178,270,151,-30,16,0},
    {TEXT("South"),1840,2274,365,23,-32,9,0},
    {TEXT("Bend"),-338,920,0,24,-2,9,0}
};
static const FStop Route[]={
    {TEXT("Slum"),700,1518,0,-142,13,10,0},
    {TEXT("Twin"),1010,1177,42,-90,13,9,0},
    {TEXT("Parkway"),-30,838,0,-90,0,10,0},
    {TEXT("Canopy"),240,490,0,-90,18,11,0},
    {TEXT("Arcade"),313,480,0,-46,3,12,0},
    {TEXT("Forest"),473,934,0,-101,8,9.7f,0},
    {TEXT("Gables"),400,1663,0,-80,10,9,0},
    {TEXT("Gallery"),827,911,6,-127,-6,16.62f,0},
    {TEXT("Strait"),322,1423,28,-141,0,17.4f,0},
    {TEXT("Wharf"),848,2037,0,-19,7,9,0},
    {TEXT("Inn"),608,1521,0,-64,10,17.7f,0},
    {TEXT("Loft"),237,1672,0,-50,7,9,0},
    {TEXT("Hospital"),617,1851,8,-47,6,10,0},
    {TEXT("Emergency"),664,1845,0,-135,18,11,0},
    {TEXT("Terminal"),1112,2238,0,-63,7,16,0},
    {TEXT("Atrium"),392,483,0,-52,5,10,0},
    {TEXT("Crossing"),1010,1164,36,-90,20,11,0},
    {TEXT("Plaza"),933,935,6,-38,7,10,0},
    {TEXT("Park"),277,1876,0,-77,14,9.6f,0},
    {TEXT("Resort"),1111,1089,0,-60,21,17.32f,0},
    {TEXT("Subway"),785,1519,0,-98,4,10,0},
    {TEXT("Workshop"),474,484,0,-69,8,9,0},
    {TEXT("Courtyard"),554,486,0,-64,7,10,0},
    {TEXT("Piazza"),394,1787,0,-60,4,10,0},
    {TEXT("Garden"),267,1768,0,-66,3,10,0},
    {TEXT("Clinic"),1292,1331,18,-49,-12,10,0},
    {TEXT("Mall"),640,492,4,-90,6,11,0},
    {TEXT("Memorial"),769,1853,0,-53,11,10,0},
    {TEXT("Police"),911,1844,0,-61,11,9.5f,0},
    {TEXT("Cafe"),235,568,0,-58,4,11,0},
    {TEXT("Western"),581,1601,0,-16,4,15,0},
    {TEXT("Office"),1200,1094,0,-55,26,10,0},
    {TEXT("Balcony"),645,575,6,-107,-7,10,0},
    {TEXT("Hotel"),1121,1088,0,-66,7,17.35f,0},
    {TEXT("Fin"),1261,937,0,-59,23,10,0},
    {TEXT("Barn"),382,1885,0,-45,2,11,0},
    {TEXT("Pool"),474,578,7,-64,-26,11,0},
    {TEXT("Cathedral"),420,1780,0,-90,10,8.6f,0},
    {TEXT("Ring"),402,705,129,-90,-54,10,0},
    {TEXT("Lounge"),559,572,0,-75,1,10,0},
    {TEXT("Centre"),1307,1841,0,-130,10,10,0},
    {TEXT("Portico"),1348,1333,18,-56,-10,16.7f,0},
    {TEXT("Summit"),1210,1006,0,-90,40,10,0},
    {TEXT("Brick"),665,1523,0,-51,19,10,0},
    {TEXT("Neon"),723,1599,0,39,9,17.95f,0},
    {TEXT("Mercer"),581,1515,0,-21,5,10,0},
    {TEXT("Cable"),725,982,76,-102,-22,9,0},
    {TEXT("Container"),1339,2012,62,-136,-27,10,0},
    {TEXT("Crosswalk"),641,1520,0,-10,7,9,0},
    {TEXT("Studio"),233,663,0,-55,1,10,0},
    {TEXT("Bus"),835,1520,0,-76,0,10,0},
    {TEXT("Commons"),726,1330,18,-53,-11,10,0},
    {TEXT("Cinema"),1060,1854,0,-48,11,17.9f,0},
    {TEXT("Lane"),557,1638,0,2,10,10,0},
    {TEXT("Hall"),790,1330,16,-57,-8,10,0},
    {TEXT("Battle"),311,1871,0,-59,4,11,0},
    {TEXT("Corner"),739,1520,0,-46,12,10,0},
    {TEXT("Chapel"),404,1776,0,-57,13,10,0},
    {TEXT("Elevator"),321,663,0,-88,17,10,0},
    {TEXT("Bends"),543,891,74,-67,-64,10,0},
    {TEXT("Skylight"),632,576,0,-65,17,10,0},
    {TEXT("Passage"),609,1636,0,177,12,14,0},
    {TEXT("Lift"),474,664,0,-62,14,9,0},
    {TEXT("LiftWest"),486,664,0,-118,15,10,0},
    {TEXT("Rubble"),342,1868,0,-79,3,9,0},
    {TEXT("Marquee"),1080,1839,0,-90,15,17.65f,0},
    {TEXT("Radial"),399,643,78,-90,-46,9,0},
    {TEXT("Galleria"),636,489,0,-79,10,10,0},
    {TEXT("Precinct"),944,1846,0,-133,8,11,0},
    {TEXT("Alley"),591,1638,0,-178,13,9,0},
    {TEXT("Bistro"),554,660,0,-64,1,10,0},
    {TEXT("Loops"),63,1007,108,-142,-37,10,0},
    {TEXT("Escalator"),638,664,0,-88,7,10,0},
    {TEXT("Tenements"),723,1521,0,-129,12,9,0},
    {TEXT("Desk"),232,752,0,-54,2,10,0},
    {TEXT("Residential"),803,1600,0,-8,8,10,0},
    {TEXT("ResidentialEast"),816,1601,0,-10,9,9,0},
    {TEXT("Derelict"),319,1666,0,-71,5,10,0},
    {TEXT("Backyard"),623,1639,6,-166,6,10,0},
    {TEXT("Nave"),320,761,0,-90,10,10,0},
    {TEXT("Ruin"),480,760,0,-89,10,9,0},
    {TEXT("Broadway"),879,1520,0,-6,5,11,0},
    {TEXT("Vault"),240,482,0,-90,32,9,0},
    {TEXT("Airport"),1152,2235,0,-122,7,10,0},
    {TEXT("Terraces"),921,919,32,-135,-26,9,0},
    {TEXT("Abbey"),480,751,0,-80,17,12,0},
    {TEXT("Villa"),521,1666,0,-50,3,16.91f,0},
    {TEXT("Facades"),658,1518,0,64,14,10,0},
    {TEXT("Taproom"),634,753,0,-53,0,9,0},
    {TEXT("Carpark"),1154,1079,0,-90,-14,10,0},
    {TEXT("Basement"),1154,1039,-4.2f,177,1,10,0},
    {TEXT("Marina"),1288,1349,18,-174,-12,9,0},
    {TEXT("Beach"),1413,1552,0,-70,0,9,0},
    {TEXT("Rain"),584,1518,0,-17,5,13,1},
    {TEXT("Mist"),465,935,0,-75,8,9,2},
    {TEXT("Dusk"),469,932,0,-85,7,17.9f,0},
    {TEXT("Station"),966,1764,0,-58,11,10,0},
    {TEXT("Platform"),1017,1731,0,-176,4,9,0},
    {TEXT("Apron"),1045,2192,4,-50,2,9,0},
    {TEXT("Pine Ridge"),320,157.32f,0,0,-5,9.4f,0},
    {TEXT("Mill Street"),507,141,0,-3,3,10,0},
    {TEXT("Pine Square"),582,138,0,-156,2,16,0},
    {TEXT("Cooper Lane"),671,199,0,-179,2,15,0},
    {TEXT("East Gate"),680,400,0,90,0,12,0},
    {TEXT("Pine Valley"),615,296,144,-123,-39,11,0},
    {TEXT("West Pass"),200,242,0,-85,2,10,0}
};
struct FRecord { int32 Model,Finish; float Scale,R,G,B,V[16]; };
struct FPoint { float X,Y,Z,NX,NY,NZ,R,G,B,U,V; };
static_assert(sizeof(FRecord)==88 && sizeof(FPoint)==44);
static UProceduralMeshComponent* Surface(AActor* Who,bool Solid,bool DeferRegistration=false)
{
    auto* M=NewObject<UProceduralMeshComponent>(Who);
    M->SetupAttachment(Who->GetRootComponent());
    M->SetMobility(EComponentMobility::Movable);
    M->bUseComplexAsSimpleCollision=true;
    M->SetCollisionObjectType(ECC_WorldStatic);
    M->SetCollisionEnabled(Solid?ECollisionEnabled::QueryAndPhysics:ECollisionEnabled::NoCollision);
    M->SetGenerateOverlapEvents(false);
    if(!DeferRegistration)M->RegisterComponent();
    return M;
}
}
using namespace Coast;
#include "Pine.inl"
#include "ResidentRigTest.inl"
#include "IslandRooms.inl"
#include "IslandSurfaces.inl"
#include "CoastWheel.h"
#include "IslandRegion.inl"
#include "IslesGeography.inl"
#include "IslesWeather.inl"
#include "CoastAmbient.inl"
#include "BusLine.inl"
#include "AirService.inl"
#include "ObservationWheel.inl"
#include "FerryCrossings.inl"
#include "IslandMachinery.inl"
#include "CoastRail.inl"
ARidgeIsland::ARidgeIsland()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Island")));
}
int32 ARidgeIsland::Stops() const
{
    return Tide?UE_ARRAY_COUNT(TideRoute):UE_ARRAY_COUNT(Route);
}
bool ARidgeIsland::Decode()
{
    // Split compressed tiles keep individual staged files well below 100 MiB.
    int32 Written=0;
    for(int32 Part=0;Part<16;Part++)
    {
        const FString File=FPaths::ProjectContentDir()/FString::Printf(TEXT("RidgeData/%s%02d.rdg"),Tide?TEXT("Union/Map"):TEXT("Pine"),Part);
        TArray<uint8> Block;
        if(!FFileHelper::LoadFileToArray(Block,*File)||Block.Num()<9)return false;
        int32 Total,Size;
        FMemory::Memcpy(&Total,Block.GetData(),4);
        FMemory::Memcpy(&Size,Block.GetData()+4,4);
        if(Total<16 || Total>1024*1024*1024 || Size<=0 || Size>64*1024*1024 || Size>Total-Written)return false;
        if(Part==0)Bytes.Reserve(Total+4096*1024);
        Bytes.AddUninitialized(Size);
        if(!FCompression::UncompressMemory(NAME_Zlib,Bytes.GetData()+Written,Size,Block.GetData()+8,Block.Num()-8))return false;
        Written+=Size;
        if(Written==Total)break;
    }
    int64 Cursor=0;
    auto Read=[&]()->int32{
        int32 V=-1;
        if(Cursor+4<=Bytes.Num()){ FMemory::Memcpy(&V,Bytes.GetData()+Cursor,4); Cursor+=4; }
        return V;
    };
    if(Read()!=6505)return false;
    const int32 N=Read(),T=Read(),L=Read();
    if(N<1 || N>50000 || T<1 || T>60000 || L<0 || L>100000)return false;
    Cursor+=2049*2049*4;
    if(Cursor+L*12>Bytes.Num())return false;
    for(int i=0;i<L;i++)
    {
        FVector3f V;FMemory::Memcpy(&V,Bytes.GetData()+Cursor,12);Cursor+=12;
        Lamps.Emplace(V.X*100,V.Z*100,V.Y*100);
    }
    for(int i=0;i<N;i++)
    {
        int32 V=Read(),I=Read();
        if(V<0 || I<0 || I%3)return false;
        Models.Add({V,I,int32(Cursor)});
        Cursor+=int64(V)*sizeof(FPoint)+int64(I)*4;
        if(Cursor>Bytes.Num())return false;
    }
    for(int i=0;i<T;i++)
    {
        FTile Page;
        Page.Kind=Read();Page.X=Read();Page.Y=Read();Page.Count=Read();Page.Offset=Cursor;
        if(Page.Count<0 || Page.Kind<0 || Page.Kind>(Tide?13:8))return false;
        Cursor+=int64(Page.Count)*sizeof(FRecord);
        if(Cursor>Bytes.Num())return false;
        Tiles.Add(MoveTemp(Page));
    }
    UE_LOG(LogTemp,Display,TEXT("CAPE models=%d pages=%d lamps=%d"),N,T,L);
    if(Cursor!=Bytes.Num())return false;

    auto UseJoinery=[](int Slot,int Kind){return Kind==13 && Slot%3==0;};
    // Apply the furniture pack to the original island pages. Validate tile identity before replacing records.
    if(Tide)
    {
        TArray<uint8> Pack;
        if(!FFileHelper::LoadFileToArray(Pack,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Furniture.rdg")))||Pack.Num()<8)return false;
        int32 Size=0;FMemory::Memcpy(&Size,Pack.GetData(),4);
        if(Size<16||Size>160*1024*1024)return false;
        Bytes.AddUninitialized(Size);
        if(!FCompression::UncompressMemory(NAME_Zlib,Bytes.GetData()+Cursor,Size,Pack.GetData()+4,Pack.Num()-4))return false;
        if(Read()!=8114||Read()!=N)return false;
        int Extra=Read(),Pages=Read();
        if(Extra<1||Extra>500||Pages<1||Pages>T)return false;
        for(int J=0;J<Extra;++J)
        {
            int V=Read(),I=Read();
            if(V<1||I<3||I%3)return false;
            Models.Add({V,I,int32(Cursor)});
            Cursor+=int64(V)*sizeof(FPoint)+int64(I)*4;
            if(Cursor>Bytes.Num())return false;
        }
        for(int J=0;J<Pages;++J)
        {
            int Slot=Read();
            if(!Tiles.IsValidIndex(Slot))return false;
            auto& Page=Tiles[Slot];
            if(Read()!=Page.Kind||Read()!=Page.X||Read()!=Page.Y||Read()!=Page.Count)return false;
            const int32 PriorOffset=Page.Offset,PriorCount=Page.Count;
            Page.Count=Read();Page.Offset=Cursor;
            if(Page.Count<1)return false;
            Cursor+=int64(Page.Count)*sizeof(FRecord);
            if(UseJoinery(Slot,Page.Kind))
            {
                Page.Offset=PriorOffset;
                Page.Count=PriorCount;
            }
            if(Cursor>Bytes.Num())return false;
        }
        if(Cursor!=Bytes.Num())return false;
    }

    if(Tide)
    {
        TArray<uint8> Pack;
        if(!FFileHelper::LoadFileToArray(Pack,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Streetcraft.rdg")))||Pack.Num()<8)return false;
        int32 Size;FMemory::Memcpy(&Size,Pack.GetData(),4);
        if(Size<16||Size>150*1024*1024)return false;
        Bytes.AddUninitialized(Size);
        if(!FCompression::UncompressMemory(NAME_Zlib,Bytes.GetData()+Cursor,Size,Pack.GetData()+4,Pack.Num()-4))return false;
        if(Read()!=8116)return false;
        const int32 ModelCount=Read(),PageCount=Read(),BaseIndex=Models.Num();
        if(ModelCount<1||ModelCount>3000||PageCount<1||PageCount>30000)return false;
        for(int32 J=0;J<ModelCount;++J)
        {
            const int32 V=Read(),I=Read();
            if(V<1||I<3||I%3)return false;
            Models.Add({V,I,int32(Cursor)});
            Cursor+=int64(V)*sizeof(FPoint)+int64(I)*4;
            if(Cursor>Bytes.Num())return false;
            const auto* Idx=reinterpret_cast<const uint32*>(Bytes.GetData()+Cursor-I*4);
            for(int32 K=0;K<I;++K)if(Idx[K]>=uint32(V))return false;
        }
        for(int J=0;J<PageCount;++J)
        {
            FTile Page;
            Page.Kind=Read();Page.X=Read();Page.Y=Read();Page.Count=Read();Page.Offset=Cursor;
            if(Page.Kind<14||Page.Kind>16||Page.Count<1)return false;
            Cursor+=int64(Page.Count)*sizeof(FRecord);
            if(Cursor>Bytes.Num())return false;
            auto* Records=reinterpret_cast<FRecord*>(Bytes.GetData()+Page.Offset);
            for(int K=0;K<Page.Count;++K)
            {
                auto& Rec=Records[K];
                if(Rec.Model<0||Rec.Model>=ModelCount||Rec.Finish<0||Rec.Finish>30)return false;
                Rec.Model+=BaseIndex;
            }
            Tiles.Add(MoveTemp(Page));
        }
        if(Cursor!=Bytes.Num())return false;
        UE_LOG(LogTemp,Display,TEXT("STREETCRAFT models=%d pages=%d"),ModelCount,PageCount);
    }

    FabricBase=Models.Num();
#include "IslandFabric.inl"
#include "IslandBorough.inl"
#include "ClassicFurniture.inl"
    if(Tide)
    {
        const FString LandRoot=FPaths::ProjectContentDir()/TEXT("RidgeData");
        if(FPaths::FileExists(LandRoot/TEXT("Weathered/Island.rdg")))
        {
            if(!ReadDistrictSurfaces(LandRoot,DistrictData))return false;
            if(!LoadRegion(LandRoot))
                UE_LOG(LogTemp,Warning,TEXT("ISLAND incompatible geography, keeping the original district"));
            Cursor=Bytes.Num();
        }
    }
#include "IslandBatches.inl"
    TArray<uint8> Solids;
    if(!FFileHelper::LoadFileToArray(Solids,*(FPaths::ProjectContentDir()/(Tide?TEXT("RidgeData/Union/Town.hulls"):TEXT("RidgeData/Pine.hulls")))))return false;
    Bytes.Append(Solids);
    if(Read()!=6511)return false;
    int32 Groups=Read();if(Groups<1 || Groups>65536)return false;
    for(int i=0;i<Groups;i++)
    {
        FTile Page;
        Page.Kind=9;Page.X=Read();Page.Y=Read();Page.Count=Read();Page.Offset=Cursor;
        if(Page.Count<0)return false;
        Cursor+=int64(Page.Count)*36;
        if(Cursor>Bytes.Num())return false;
        Tiles.Add(MoveTemp(Page));
    }
    if(Cursor!=Bytes.Num())return false;
    return !Tide||OpenIslands();
}
float ARidgeIsland::Elevation(float X,float Y) const
{
    const double WorldX=X,WorldY=Y;
    auto* H=reinterpret_cast<const float*>(Bytes.GetData()+16);
    X=FMath::Clamp((X+1024)*.5f,0.f,2047.999f);Y=FMath::Clamp((Y+1024)*.5f,0.f,2047.999f);
    int32 K=int32(Y)*2049+int32(X);
    const float Old=FMath::Lerp(FMath::Lerp(H[K],H[K+1],FMath::Frac(X)),FMath::Lerp(H[K+2049],H[K+2050],FMath::Frac(X)),FMath::Frac(Y));
    return Shores.Active()?Shores.Elevation(WorldX,WorldY,Isles::FWorld::InCentre(WorldX,WorldY)?Old:-30.f):Old;
}
#include "Glazing.inl"
#include "IslandUnderstory.inl"
#include "IslandWoods.inl"
static const FName ParkedVehicleTag(TEXT("IslandParkedBody"));

bool ARidgeIsland::VehicleRoof(const FHitResult& Contact)
{
    const UPrimitiveComponent* Part=Contact.GetComponent();
    return Part&&Part->ComponentHasTag(ParkedVehicleTag);
}

// The two retail blocks were built from full rectangular road slabs.
// Some of their later gutter strips run several metres across the side
// streets. Return the walk at the back of the zebra crossing, keeping
// the original slab, entrance heights, drains and parking references.
static void DropCityKerb(FVector& Vertex)
{
    const double East=Vertex.X;
    const double North=Vertex.Y;
    // The diagonal edge of the old walk continues through S1's eastern
    // abutment, then reappears through the four-space parking apron.
    // Lower the shared masonry and tile vertices on that side only.
    if(East>2360.32&&East<2382.08&&North>108.5&&North<115.4&&
       Vertex.Z>8.59&&Vertex.Z<8.97)
    {
        const double Gutter=111.09+.20*(East-2363.5);
        if(North>Gutter-2.14&&North<Gutter+.61)
        {
            const double RunIn=FMath::Max(0.,2363.38-East);
            const double Deck=8.642+.0065*(East-2363.5)+.014*RunIn;
            Vertex.Z=FMath::Min(Vertex.Z,Deck);
        }
        return;
    }
    // The winding approach to the northern pass crosses the end of
    // an older straight walk. Lower its raised edge and the matching
    // paving blocks together, with a ramp at either end of the cut.
    if(East>417.5&&East<441.5&&North>163.54&&North<165.35&&Vertex.Z>6.8&&Vertex.Z<7.96)
    {
        const double EndRise=FMath::Max(0.,FMath::Abs(East-429.5)-6.);
        const double Deck=7.091+.0416*(East-423.5)-.004*(North-163.54);
        Vertex.Z=FMath::Min(Vertex.Z,Deck+.021*EndRise);
        return;
    }
    // The park has two entrances on one continuous sandstone kerb.
    if(East>731.6&&East<733.91&&North>5.4&&North<20.6&&Vertex.Z>6.10&&Vertex.Z<6.28)
    {
        Vertex.Z=FMath::Min(Vertex.Z,6.159+.027*FMath::Max(0.,FMath::Abs(North-13.)-4.5));
        return;
    }
    if(Vertex.Z<7.34||Vertex.Z>7.661)return;
    double Limit=Vertex.Z;
    if(East>2225.5&&East<2342.5)
    {
        // The first and last three stations are inside the crossing.
        // The following two form the ramp up to the unchanged pavement.
        const double Side=FMath::Min(East-2231.62,2336.38-East);
        if(Side<2.72&&(FMath::Abs(North-677.5)<1.36||FMath::Abs(North-798.5)<1.36||
                     FMath::Abs(North-1028.5)<1.36||FMath::Abs(North-1149.5)<1.36))
            Limit=7.479+.072*FMath::Max(0.,Side);
        // Lower the full side of the parcel exit, not just the single
        // vertex at the centre of its opening.
        if(FMath::Abs(North-1160.5)<1.36&&FMath::Abs(East-2302.6)<5.4)
            Limit=7.472+.095*FMath::Max(0.,FMath::Abs(East-2302.6)-2.82)-
                .049*FMath::Max(0.,North-1160.769);
    }
    // Side streets meet a raised walk on both sides of the avenue.
    const double Corner=FMath::Min(FMath::Abs(North-846.),FMath::Abs(North-973.));
    if(Corner<7.2&&FMath::Min(FMath::Abs(East-2347.5),FMath::Abs(East-2220.5))<2.99)
        Limit=7.478+.064*FMath::Max(0.,Corner-3.96);
    // There are two rows on this block. Keep the full-height walk
    // between them and taper the last two paving stones at each end.
    if(North>838.54&&North<840.31&&East>2226.1&&East<2336.)
    {
        const double Away=FMath::Max(0.,FMath::Min(East-2287.6,FMath::Abs(East-2320.5)-13.8));
        Limit=7.469+.013*(North-838.54)+.065*Away;
    }
    if(FMath::Abs(East-2206.015)<1.36&&FMath::Abs(North-906.81)<6.2)
        Limit=7.467+.092*FMath::Max(0.,FMath::Abs(North-906.81)-3.47);
    Vertex.Z=FMath::Min(Vertex.Z,Limit);
}

void ARidgeIsland::Load(FTile& Page,bool Collision)
{
    if(Page.Relief){ReliefTile(Page,Collision);return;}
    // The source stores separate oriented solids for doors, stairs and furniture.
    // Batch them into a single invisible collision surface per 32 m tile.
    if(Page.Kind==9)
    {
        const auto* Raw=reinterpret_cast<const float*>(Bytes.GetData()+Page.Offset);
        TArray<FVector> Points;
        TArray<int32> Faces;
        Points.Reserve(8*Page.Count);
        Faces.Reserve(36*Page.Count);
        static constexpr int32 Quads[]={0,1,3,2, 4,6,7,5, 0,4,5,1, 2,3,7,6, 0,2,6,4, 1,5,7,3};
        for(int j=0;j<Page.Count;j++)
        {
            const auto* D=Raw+9*j;
            const FVector O(D[0]*100,D[2]*100,D[1]*100);
            const FVector X=FVector(D[6],-D[7],0)*(D[3]*50);
            const FVector Y=FVector(D[7]*D[5],D[6]*D[5],D[8]*D[5])*50;
            const FVector Z=(X^Y).GetSafeNormal()*(D[4]*50);
            int32 Base=Points.Num();
            for(int k=0;k<8;k++)Points.Add(O+((k&1)?X:-X)+((k&2)?Y:-Y)+((k&4)?Z:-Z));
            for(int k=0;k<24;k+=4)
            {
                const int32* Q=Quads+k;
                Faces.Append({Base+Q[0],Base+Q[1],Base+Q[2],Base+Q[0],Base+Q[2],Base+Q[3]});
            }
        }
        auto* M=Surface(this,true);M->SetVisibility(false);M->SetCastShadow(false);
        M->CreateMeshSection_LinearColor(0,Points,Faces,{},{},{},{},true,false);
        Page.Parts.Add(M);Page.Loaded=true;return;
    }
    auto* Rec=reinterpret_cast<const FRecord*>(TileRecords(Page));
    TMap<int32,FProcMeshSection> Batches;
    TMap<int32,TArray<FTransform>> Plants;
    ARidgeDoor* Hinge=nullptr;
    if(Page.Kind==12 && Page.Count>1)
    {
        // Separate render geometry and a simple movable collision body at the hinge.
        const float* V=Rec->V;
        FTransform Pose(FRotator(0,FMath::RadiansToDegrees(FMath::Atan2(V[8],V[0])),0),FVector(V[3],V[11],V[7])*100.);
        if(Page.Bank!=INDEX_NONE)
        {
            // The transform at a hinge also carries the surveyed reveal
            // size. Its collision box and all attached trim scale together.
            const double WidthRatio=FMath::Sqrt(double(V[2])*V[2]+double(V[10])*V[10]);
            Pose.SetScale3D(FVector(1.,FMath::Clamp(WidthRatio,.55,1.25),FMath::Clamp(double(V[5]),.82,1.2)));
        }
        Hinge=GetWorld()->SpawnActorDeferred<ARidgeDoor>(ARidgeDoor::StaticClass(),Pose,this,nullptr,ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
        if(!Hinge)return;
        Hinge->Leaf->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
        Hinge->Leaf->SetVisibility(false);
        Hinge->Leaf->SetCastShadow(false);
        Hinge->Leaf->SetRelativeScale3D(FVector(.078,1.47,2.48));
        Hinge->Leaf->SetRelativeLocation(FVector(0,74,125));
        Hinge->OpenDegrees=-102;
        if(Page.WardGate)
        {
            Hinge->Tags.Add(TEXT("IronWard"));
            Hinge->DegreesPerSecond=56.f;
            Hinge->OpenDegrees=-94.f;
        }
        Hinge->FinishSpawning(Pose);
        if(Page.Bank!=INDEX_NONE)
        {
            Page.CoastDoor=Hinge;
            Hinge->Tags.Add(Page.RoomDoor?TEXT("InsideLeaf"):TEXT("StreetLeaf"));
            if(Page.WasOpen)Hinge->RestoreOpen(Page.Reversed);
        }
    }
    int32 Slice=0,Remaining=Page.Count-(Hinge?1:0);
    if(Hinge)++Rec;
    // Repeated chairs and metalwork share one section per finish. Count
    // their spans first so a growing section never needs to relocate the
    // vertices of all the previous desks. Keep the source insertion order.
    auto KeyForRecord=[&](const FRecord& R)
    {
        const bool Trim=R.Scale<0 || (Page.Kind==16 && (R.Finish==30 || R.Finish==12 || R.Finish==22));
        int32 Finish=R.Finish;
        if(FabricVersion==IslandRooms::Version&&Page.Kind==10&&R.Model<FabricBase&&
            (Finish==22||Finish==23))
        {
            const auto& Model=Models[R.Model];
            const auto* Points=reinterpret_cast<const FPoint*>(VerticesFor(Model));
            if(IslandRooms::StoreySheet(Points,Model.Count))Finish=Finish==22?IslandRooms::Concourse:41;
        }
        return Trim?-1-Finish:Finish;
    };
    const bool Expanded=FabricVersion==IslandRooms::Version;
    bool AtriumWindows=false;
    auto Canopy=[&](const FRecord& R)->int32
    {
        if(R.Finish!=24||Flora.IsEmpty()||!Tide)return INDEX_NONE;
        int32 SpeciesIndex=INDEX_NONE;
        // These IDs belong to the base survey, before Fabric adds its
        // suites. Keep their authored trunks and planting beds in place.
        switch(R.Model)
        {
            case 23:case 73:case 113:case 114:SpeciesIndex=13+R.Model%3;break;
            case 30:case 31:case 32:SpeciesIndex=R.Model==31?2:16;break;
            case 1403:SpeciesIndex=6;break;
            case 1406:SpeciesIndex=24;break;
            case 1408:case 2148:SpeciesIndex=26;break;
            case 1410:SpeciesIndex=2;break;
            default:return INDEX_NONE;
        }
        return Flora[SpeciesIndex]?SpeciesIndex:INDEX_NONE;
    };
    constexpr int32 Half=IslandSurfaces::Last+1;
    struct FSpanSize {int32 Vertices=0,Indices=0;};
    FSpanSize Sizes[Half*2];
    const bool Preallocate=Expanded&&(Remaining>=10||!Page.Slices.IsEmpty());
    if(Preallocate)
    {
        auto Measure=[&](const FRecord* Records,int32 Count)
        {
            for(int32 J=0;J<Count;++J)
            {
                const auto& R=Records[J];
                if(!Models.IsValidIndex(R.Model)||!Surfaces.IsValidIndex(R.Finish)||Canopy(R)!=INDEX_NONE)continue;
                auto& Span=Sizes[Half+KeyForRecord(R)];
                Span.Vertices+=Models[R.Model].Count;
                Span.Indices+=Models[R.Model].Indices;
            }
        };
        Measure(Rec,Remaining);
        for(const auto& Piece:Page.Slices)
            Measure(reinterpret_cast<const FRecord*>(Bytes.GetData()+Piece.X),Piece.Y);
    }
    while(Remaining>0||Slice<Page.Slices.Num())
    {
        if(!Remaining)
        {
            const FIntPoint& Span=Page.Slices[Slice++];
            Rec=reinterpret_cast<const FRecord*>(Bytes.GetData()+Span.X);
            Remaining=Span.Y;
            continue;
        }
        --Remaining;
        const auto& R=*Rec++;
        const float* V=R.V;
        FVector O(V[3],V[11],V[7]);
        if(!Displays.IsEmpty()&&
           ((Page.Kind==1&&((R.Model==991&&R.Finish==4)||(R.Model==992&&R.Finish==6)||
               (R.Finish==24&&(R.Model==23||R.Model==73||R.Model==113||R.Model==114))))||
            (Page.Kind==7&&R.Model==-3)))
            O=PlazaTreePosition(O);
        if(Page.Bank==INDEX_NONE&&(Page.Kind==1||Page.Kind==14)&&Shores.Active()&&
           !StreetCourts::Adjust(Page.Kind,R.Model,R.Finish,FabricBase,O))continue;
        const int32 CrownIndex=Canopy(R);
        // Remove vegetation strictly on the surveyed approaches. Keep
        // planted boxes in indoor records and all existing structural walls.
        if(Page.Bank==INDEX_NONE&&(R.Model<0||(CrownIndex!=INDEX_NONE&&Page.Kind==1))&&Shores.OnApproach(O))continue;
        if(CrownIndex!=INDEX_NONE)
        {
            const bool Tall=CrownIndex>=13&&CrownIndex<=15;
            const bool Box=R.Model==1403;
            const bool Pot=R.Model>=1406;
            const double Height=FMath::Abs(V[5])*(Tall?1.947:Box?.458:Pot?1.02:.933);
            const double Radius=Height*(Tall?1.14:Box?1.14:CrownIndex==26?.48:Pot?1.03:1.38);
            const double BaseOffset=Tall?0.:Box?-1.:Pot?56.*FMath::Abs(V[5]):4.;
            const auto Angle=FMath::RadiansToDegrees(FMath::Atan2(V[8],V[0]))+R.Model*39.;
            Plants.FindOrAdd(100+CrownIndex).Emplace(FRotator(0,Angle,0),
                O*100+FVector(0,0,BaseOffset),FVector(Radius,Box?Height*.69:Radius,Height));
            continue;
        }
        if(R.Model<0)
        {
            if(R.Model< -IslandSurfaces::PlantBase)
            {
                const int32 PlantIndex=-1-IslandSurfaces::PlantBase-R.Model;
                if(Page.Bank==INDEX_NONE&&Page.Kind==1&&PlantIndex>=4&&PlantIndex<=6&&
                   Shores.Active()&&GardenMargins::Remove(O,false))continue;
                if(Flora.IsValidIndex(PlantIndex)&&Flora[PlantIndex])
                {
                    // Foreign geometry stores axes X, up, Y. Preserve the
                    // slope of strata and fallen stones as well as yaw.
                    const FVector InstanceAxis(V[0],V[8],V[4]);
                    const FVector InstanceSide(V[2],V[10],V[6]);
                    const FVector InstanceUp(V[1],V[9],V[5]);
                    const FVector InstanceSize(InstanceAxis.Size(),InstanceSide.Size(),InstanceUp.Size());
                    if(InstanceSize.GetMin()<=UE_SMALL_NUMBER)continue;
                    const FQuat InstanceTurn=FRotationMatrix::MakeFromXZ(InstanceAxis,InstanceUp).ToQuat();
                    Plants.FindOrAdd(100+PlantIndex).Emplace(InstanceTurn,O*100,InstanceSize);
                }
                continue;
            }
            int32 Id=-R.Model-1;
            static const TArray<uint8> Clear132=[](){
                TArray<uint8> Result;
                if(!FFileHelper::LoadFileToArray(Result,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Cleared.bin"))) || Result.Num()!=4096*4096)
                    UE_LOG(LogTemp,Error,TEXT("Invalid district tree mask"));
                return Result;
            }();
            const int32 CX132=FMath::FloorToInt(O.X)+1024, CY132=FMath::FloorToInt(O.Y)+1024;
            if(uint32(CX132)<4096&&uint32(CY132)<4096&&LotClearance.Num()&&LotClearance[CY132*4096+CX132])continue;
            if(uint32(CX132)<4096 && uint32(CY132)<4096 && Clear132.Num()==4096*4096 && Clear132[CY132*4096+CX132])continue;
            if(!Trees.IsValidIndex(Id)||OnStreet(O))continue;
            float S=FMath::Clamp(FMath::Abs(V[5]),.17f,1.68f);
            double Foot=Id==4?2.:6.;
            int32 Group=Id;
            // Only measured shrub/tuft records in the new layer carry a
            // negative reference height. The original forest uses factors.
            if(Expanded&&(Id==2||Id==4)&&Trees[Id]&&V[15]<-.1f&&V[15]>=-1.5f)
            {
                const auto Bounds=Trees[Id]->GetBoundingBox();
                const double H=Bounds.GetSize().Z;
                if(H>.01)
                {
                    S*=float((-100.*V[15])/H);
                    Foot+=Bounds.Min.Z*S;
                    Group+=Trees.Num();
                }
            }
            Plants.FindOrAdd(Group).Emplace(FRotator(0,FMath::RadiansToDegrees(FMath::Atan2(V[8],V[0])),0),
                O*100-FVector(0,0,Foot),FVector(S));
            continue;
        }
        if(!Models.IsValidIndex(R.Model)||!Surfaces.IsValidIndex(R.Finish))continue;
        // Original suite IDs are replaced by the joinery layer; the other layouts
        // keep their scanned props, furniture and collision in the same page.
        if(Tide && (Page.Kind==3||Page.Kind==13) &&
            ((R.Model>=19&&R.Model<=21)||(R.Model>=25&&R.Model<=29)||
             (R.Model>=51&&R.Model<=54)||(R.Model>=68&&R.Model<=71)))continue;
        const auto& Model=Models[R.Model];
        // IslandFabric driveway slabs own the collision. IslandRealism
        // adds a separate soft shoulder at the very same lip and heading.
        // Retire both where S1 replaces the lay-by. On the older paved
        // retail walk keep the slab but omit gravel and grass above it.
        const bool GravelSlab=Page.Kind==10&&R.Finish==36&&R.Scale>0.f&&Model.Indices==186&&
            (Model.Count==108||Model.Count==110);
        const bool SoftShoulder=Page.Kind==1&&R.Scale<0.f&&
            (R.Finish==36||(R.Finish==27&&FabricVersion!=IslandRooms::Version))&&
            Model.Count>=1800&&Model.Count<=2140&&Model.Indices>=2120&&Model.Indices<=2532;
        if(Page.Bank==INDEX_NONE&&R.Model>=FabricBase&&(GravelSlab||SoftShoulder)&&Shores.Active())
        {
            const FVector BayCentre=O+FVector(V[0],V[8],V[4])*3.35;
            const bool EastRow=BayCentre.X>2367.6&&BayCentre.X<2382.3&&BayCentre.Y>106.5&&BayCentre.Y<112.4;
            const bool WestRow=BayCentre.X>1434.8&&BayCentre.X<1441.1&&BayCentre.Y>201.1&&BayCentre.Y<208.9;
            if((EastRow||WestRow)&&Shores.OnApproach(BayCentre))continue;
            if(SoftShoulder&&O.X>2225.&&O.X<2343.&&FMath::Abs(O.Y-678.)<.1&&
               FMath::Abs(O.Z-7.31)<.04&&V[8]>.999f)continue;
        }
        // River-bank stones in Fabric are small, non-blocking clusters
        // of 71-vertex rocks. A new fork cuts through part of the old
        // bank. Keep its footing, railings and all stonework off the lane.
        if(Page.Bank==INDEX_NONE&&Page.Kind==14&&R.Model>=FabricBase&&R.Finish==35&&R.Scale<0&&
           Model.Count>0&&Model.Count%71==0&&Model.Indices==99*(Model.Count/71)&&Shores.OnApproach(O))continue;
        // Tall glazed station and atrium shells share a 28-panel outer
        // frame. Keep the original pane section for shot and save handling.
        if(RegionCheck&&Page.Kind==10&&R.Finish==18&&Model.Count==112&&R.Model<FabricBase)
            AtriumWindows=true;
        const auto* Points=reinterpret_cast<const FPoint*>(VerticesFor(Model));
        const auto* Indices=reinterpret_cast<const uint32*>(Points+Model.Count);
        // Only small decorative scans carry a negative scale marker. Keep desks and seats solid.
        const int32 Key=KeyForRecord(R);
        const bool InteriorSheet=(Key<0?-1-Key:Key)!=R.Finish;
        auto& Section=Batches.FindOrAdd(Key);
        auto& Vert=Section.ProcVertexBuffer;
        if(Preallocate&&Vert.IsEmpty())
        {
            Vert.Reserve(Sizes[Half+Key].Vertices);
            Section.ProcIndexBuffer.Reserve(Sizes[Half+Key].Indices);
        }
        const int32 Base=Vert.AddUninitialized(Model.Count);
        FVector A(V[0],V[8],V[4]),B(V[1],V[9],V[5]),C(V[2],V[10],V[6]);
        const bool Mirror=FVector::DotProduct(A^B,C)>0;
        FVector NA=A/FMath::Max(A.SizeSquared(),.000001),NB=B/FMath::Max(B.SizeSquared(),.000001),NC=C/FMath::Max(C.SizeSquared(),.000001);
        const double LengthA=A.Size(),LengthB=B.Size(),LengthC=C.Size();
        // The lantern on the legacy cast-iron post is a separate component.
        // Take its real centre once per stream, including the rotated copies.
        if(Tide&&((R.Finish==12&&R.Model==2758&&Page.Kind==1&&Model.Count==32)||
            R.Finish==IslandSurfaces::StreetLamp||R.Finish==IslandSurfaces::Silk||
            (Page.Bank!=INDEX_NONE&&Page.Kind==10&&R.Finish==110&&V[15]>.1f)))
        {
            FBox Bounds(ForceInit);
            for(int32 K=0;K<Model.Count;++K)Bounds+=O+A*Points[K].X+B*Points[K].Y+C*Points[K].Z;
            auto& Sources=StreetEmitters.FindOrAdd(Page.Offset);
            Sources.Add(Bounds.GetCenter()*100.-FVector(0.,0.,21.));
        }
        const FVector Anchor=Model.Count?O+A*Points[0].X+B*Points[0].Y+C*Points[0].Z:O;
        const FVector2D PavingOrigin(FMath::GridSnap(Anchor.X,24.),FMath::GridSnap(Anchor.Y,24.));
        const float CourseTint=Tide?IslandSurfaces::Course(O):1.f;
        const bool StandardWall=Tide&&Page.Kind==10&&(R.Finish==1||R.Finish==3)&&
            (Model.Count==480||Model.Count==456)&&FMath::IsNearlyEqual(Points[0].X,-7.f,.001f);
        const double DrainEdge=StandardWall&&Points[1].X<-6.8f?
            FMath::Max(0.,double(Points[24].X+5.6f)):0.;
        const bool EntryLanding=Tide&&Page.Kind==14&&R.Model>=FabricBase&&R.Finish==0&&Model.Count==120;
        // Only the 32 m verge meshes use this upright frame at datum
        // zero. Do not move the roadway or a nearby building's facade.
        const bool CityKerb=Page.Bank==INDEX_NONE&&Page.Kind==10&&(R.Finish==0||R.Finish==7)&&
            R.Model>=FabricBase&&Shores.Active()&&
            ((O.X>=2176.&&O.X<=2368.&&O.Y>=640.&&O.Y<=1184.)||
             (O.X==2368.&&O.Y==128.)||
             (O.X>=704.&&O.X<=768.&&O.Y>=0.&&O.Y<=32.)||
             (O.X>=384.&&O.X<=448.&&O.Y>=128.&&O.Y<=192.))&&
            FMath::IsNearlyZero(O.Z)&&FMath::IsNearlyZero(O.X-FMath::GridSnap(O.X,32.))&&
            FMath::IsNearlyZero(O.Y-FMath::GridSnap(O.Y,32.))&&A.Equals(FVector::ForwardVector)&&
            B.Equals(FVector::UpVector)&&C.Equals(FVector::RightVector);
        for(int32 k=0;k<Model.Count;k++)
        {
            const auto& P=Points[k];
            FVector Pos=O+A*P.X+B*P.Y+C*P.Z;
            if(CityKerb)DropCityKerb(Pos);
            if(Page.Kind==5&&Page.Bank==INDEX_NONE&&!Shores.Directory.Cellars.IsEmpty())
                Pos.Z=Shores.Directory.Excavate(Pos.X,Pos.Y,Pos.Z);
            const FVector Normal=(NA*P.NX+NB*P.NY+NC*P.NZ).GetSafeNormal(UE_SMALL_NUMBER,FVector::UpVector);
            FProcMeshVertex& W=Vert[Base+k];
            W.Position=Pos*100;W.Normal=Normal;
            const bool Flat=FMath::Abs(Normal.Z)>.68;
            const bool FacingX=FMath::Abs(Normal.X)>FMath::Abs(Normal.Y);
            FVector U=Flat||!FacingX?FVector::ForwardVector:FVector::RightVector;
            W.Tangent=FProcMeshTangent((U-Normal*(U|Normal)).GetSafeNormal(),!Flat);
            W.UV0=FVector2D(P.U,P.V);
            W.UV1=FVector2D((Pos.X+1024)/4096,(Pos.Y+1024)/4096);
            W.UV2=W.UV3=FVector2D::ZeroVector;
            FLinearColor Tint(P.R*R.R*V[12],P.G*R.G*V[13],P.B*R.B*V[14]);
            if(Tide && (R.Finish==1||R.Finish==4||R.Finish==5||R.Finish==6||R.Finish==33||R.Finish==38))Tint.A=CourseTint;
            if(R.Finish==11)
            {
                const float Variation=.79f+.21f*FMath::Cos(O.X*3.3+O.Z*.72+O.Y);
                Tint*=Variation;
            }
            if(R.Finish==16)
            {
                W.UV0=FVector2D(Pos.X+.88*FMath::Sin(Pos.Y*.26+Pos.X*.09),Pos.Y+1.13*FMath::Cos(Pos.X*.187-Pos.Y*.12))/4.35;
                W.UV2=FVector2D(.76*Pos.X-.65*Pos.Y+2.41*FMath::Cos(Pos.Y*.21),.65*Pos.X+.76*Pos.Y+2.18*FMath::Sin(Pos.X*.15))/9.67;
                if(!Tide)Tint*=.84f+.14f*FMath::Sin(.14f*P.X)*FMath::Cos(.09f*P.Z);
            }
#include "IslandFinish.inl"
            if(R.Finish>=Isles::FirstFinish)
            {
                const bool Enclosed=Page.Kind==13||Page.Kind>=15||(R.Finish>=112&&R.Finish<=118);
                const double WeatherScale=Enclosed?0.:((R.Finish==106||R.Finish==120)?1.86:1.);
                W.UV2=FVector2D(P.U,P.V);
                W.UV3=FVector2D(WeatherScale*FMath::Clamp(double(V[15]),0.,1.),P.Y);
            }
            W.Color=Tint.ToFColor(false);
            Section.SectionLocalBox+=W.Position;
        }
        auto& Buf=Section.ProcIndexBuffer;
        const int32 Offset=Buf.AddUninitialized(Model.Indices);
        for(int k=0;k<Model.Indices;k+=3)
        {
            Buf[Offset+k]=Base+Indices[k];Buf[Offset+k+1]=Base+Indices[k+(Mirror?2:1)];
            Buf[Offset+k+2]=Base+Indices[k+(Mirror?1:2)];
        }
    }
    if(Batches.Num())
    {
        auto* Part=Surface(Hinge?static_cast<AActor*>(Hinge):this,Collision,true);
        if(Page.FarForest)Part->SetCastShadow(false);
        if(Page.Kind==5)Part->ComponentTags.Add(TEXT("Ground"));
        if(Page.ParkedHull)Part->ComponentTags.Add(ParkedVehicleTag);
        if(Page.Kind==10||Page.Kind==13||Page.Kind==16||Page.Kind==IslandRooms::Solid)Part->ComponentTags.Add(TEXT("Interior"));
        Page.Parts.Add(Part);
        // Install whole sections before registration. Allocate the section array
        // on an empty component. Move all large buffers directly into their final
        // slots, then set the smallest one to update bounds and cook collision
        // exactly once with the complete page. Never hold a section pointer
        // across a call that might grow the array.
        if(Batches.Num()>1)Part->SetProcMeshSection(Batches.Num()-1,FProcMeshSection());
        int32 CommitIndex=0;
        FProcMeshSection* Commit=nullptr;
        int32 Index=0;
        for(auto& Batch:Batches)
        {
            if(!Hinge&&(Batch.Key==11||Batch.Key==18||Batch.Key==19))
                for(const auto& Hole:Shattered)CutPane(Batch.Value,Hole.Key,Hole.Value);
            const bool Physical=Collision && Batch.Key>=0 && Batch.Key!=15;
            const bool InteriorLamp=(FabricVersion==IslandRooms::Version &&
                ((Batch.Key==-13&&(Page.Kind==IslandRooms::Close||Page.Kind==13))||
                 Batch.Key==-1-IslandSurfaces::RoomLamp))||
               (Page.Bank!=INDEX_NONE&&Batch.Key==-111&&(Page.Kind==13||Page.Kind==IslandRooms::Close));
            const int32 SupplyCircuit=Page.ServiceLight!=0?int32(Page.ServiceLight):IslandClimate::RoomCircuit(Page.Offset);
            if(InteriorLamp)
            {
                auto& TrackedLamps=RoomLights.FindOrAdd(Page.Offset);
                TrackedLamps.Circuit=SupplyCircuit;
                IslandRooms::Diffusers(Batch.Value,TrackedLamps.Fixtures);
            }
            if(Physical)
            {
                auto& Ids=Batch.Value.ProcIndexBuffer;
                const auto& Verts=Batch.Value.ProcVertexBuffer;
                int32 Write=0;
                for(int32 J=0;J+2<Ids.Num();J+=3)
                {
                    const FVector3f A(Verts[Ids[J]].Position);
                    const FVector3f B(Verts[Ids[J+1]].Position);
                    const FVector3f C(Verts[Ids[J+2]].Position);
                    // Chaos stores world-space positions as floats. Reject collapsed
                    // seam faces after rounding without welding neighbouring edges.
                    if(((B-A)^(C-A)).SizeSquared()<.0001f)continue;
                    if(Write!=J){Ids[Write]=Ids[J];Ids[Write+1]=Ids[J+1];Ids[Write+2]=Ids[J+2];}
                    Write+=3;
                }
                Ids.SetNum(Write,EAllowShrinking::No);
            }
            Batch.Value.bEnableCollision=Physical;
            const int32 Slot=Batch.Key<0?-1-Batch.Key:Batch.Key;
            // Keep legacy surfaces for vehicles, scanned objects, pane interaction and UI.
            // Interior panes retain slot 18 for cuts, contacts and saved
            // holes. A sky reflection appropriate to a curtain wall obscures
            // a person behind a transaction window only 1 m away.
            const bool Clear=Slot==18&&(Page.Kind==IslandRooms::Solid||
                Page.Kind==IslandRooms::Close||Page.Kind==12||Page.Kind==13||Page.Kind==15);
            auto* Built=IslandFinishes.Find(Clear?IslandRooms::ClearGlass:Slot);
            if(Slot==18&&AtriumWindows&&IslandFinishes.Contains(IslandSurfaces::SafetyGlass))
                Built=IslandFinishes.Find(IslandSurfaces::SafetyGlass);
            if(Tide&&Slot==32)Batch.Value.bSectionVisible=false;
            auto* FinishForPage=Built?Built->Get():Surfaces[Slot].Get();
            if(FinishForPage&&(InteriorLamp||(Slot==11&&FabricVersion==IslandRooms::Version)))
            {
                // The original material is shared with street lamps and vehicles.
                const int32 CircuitKey=Slot*IslandClimate::CircuitSlots+SupplyCircuit;
                auto& CircuitMaterial=RoomCircuits.FindOrAdd(CircuitKey);
                if(!CircuitMaterial)
                {
                    CircuitMaterial=UMaterialInstanceDynamic::Create(FinishForPage->Parent,this);
                    CircuitMaterial->CopyParameterOverrides(FinishForPage);
                }
                FinishForPage=CircuitMaterial.Get();
            }
            Part->SetMaterial(Index,FinishForPage);
            if(!Commit||Batch.Value.ProcVertexBuffer.Num()<Commit->ProcVertexBuffer.Num())
            {
                if(Commit)*Part->GetProcMeshSection(CommitIndex)=MoveTemp(*Commit);
                Commit=&Batch.Value;
                CommitIndex=Index;
            }
            else *Part->GetProcMeshSection(Index)=MoveTemp(Batch.Value);
            ++Index;
        }
        check(Commit);
        Part->SetProcMeshSection(CommitIndex,*Commit);
        Part->RegisterComponent();
    }
    for(auto& Batch:Plants)
    {
        if(Batch.Key>=100)
        {
            const int32 SpeciesIndex=Batch.Key-100;
            auto* Set=NewObject<UInstancedStaticMeshComponent>(this);
            Set->SetupAttachment(RootComponent);
            Set->SetStaticMesh(Flora[SpeciesIndex]);
            Set->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Set->SetGenerateOverlapEvents(false);
            Set->SetCanEverAffectNavigation(false);
            if(SpeciesIndex<10)Set->SetCullDistances(8800,11500);
            Set->AddInstances(Batch.Value,false,false,false);
            Set->RegisterComponent();
            Page.Parts.Add(Set);
            continue;
        }
        // A detailed tuft has a much shorter useful range than a mature pine.
        // Keep the legacy tree pages unchanged. Cull native instances directly
        // on the GPU instead of rebuilding pages around each footstep.
        const int32 Species=Batch.Key%Trees.Num();
        auto* M=NewObject<UInstancedStaticMeshComponent>(this);
        M->SetupAttachment(RootComponent);M->SetStaticMesh(Trees[Species]);
        if(Batch.Key>=Trees.Num())
            M->SetCullDistances(Species==4?2930:5460,Species==4?4170:7670);
        for(int32 Slot=0;Slot<M->GetNumMaterials();Slot++)
        {
            auto* Original=M->GetMaterial(Slot);if(!Original)continue;
            const FString Path=TEXT("/Game/Coast/")+Original->GetName();
            if(auto* Mat=LoadObject<UMaterialInterface>(nullptr,*Path))M->SetMaterial(Slot,Mat);
        }
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->RegisterComponent();M->AddInstances(Batch.Value,false,false,false);
        Page.Parts.Add(M);
    }
    Page.Loaded=true;
}
bool ARidgeIsland::OnStreet(const FVector& Metres) const
{
    if(!StreetClearance.Num())return false;
    const int X=FMath::FloorToInt(Metres.X)+1024,Y=FMath::FloorToInt(Metres.Y)+1024;
    return X>=0&&X<4096&&Y>=0&&Y<4096&&StreetClearance[X+4096*Y];
}
void ARidgeIsland::ClearStreetPlants()
{
    // Warp streams the landing before the precinct file has been decoded.
    for(auto& Page:Tiles)if(Page.Loaded)
    for(auto& Part:Page.Parts)
    {
        auto* Set=Cast<UInstancedStaticMeshComponent>(Part.Get());
        if(!Set)continue;
        TArray<int> Trim;
        for(int I=Set->GetInstanceCount()-1;I>=0;--I)
        {
            FTransform T;
            if(Set->GetInstanceTransform(I,T,true)&&OnStreet(T.GetLocation()*.01))Trim.Add(I);
        }
        if(!Trim.IsEmpty())Set->RemoveInstances(Trim,true);
    }
}
void ARidgeIsland::Stream(bool Force)
{
    FVector Here=Walker->GetActorLocation()/100;
    const bool AtAltitude=OnFlight()&&Here.Z>105.;
    if(!Force && FVector::DistSquared(Here,LastPage)<(AtAltitude?100.:(Tide?6.25:64.)))return;
    LastPage=Here;
    const bool High=Here.Z>85;
    const double Range[]={High?1640.:1050.,169,64,High?123.:88.,High?631.:437.,228,High?(Tide?5500.:3300.):2010.,73,High?1320.:760.,(Tour && Location!=89 && Location!=90)?0.:98.,422.,422.,10000.,54.,112.,63.,42.,21.,31.};
    static_assert(UE_ARRAY_COUNT(Range)==IslandRooms::Solid+1);
    TArray<int32> Add;
    for(int32 i=0;i<Tiles.Num();i++)
    {
        auto& P=Tiles[i];
        double D=FMath::Square(Here.X-P.X)+FMath::Square(Here.Y-P.Y);
        // Closed front doors must render as long as their detailed facades.
        // A facade's 60 m cell centre can be up to 43 m from the hinge.
        bool Want=P.Deep==BelowStreet()&&D<FMath::Square(P.Deep?FMath::Min(154.,Range[P.Kind]):Range[P.Kind]);
        if(P.Kind==12)
        {
            if(P.Bank==INDEX_NONE)Want=true;
            else if(P.RoomDoor)
            {
                const auto* Pivot=reinterpret_cast<const FRecord*>(TileRecords(P));
                Want=!AtAltitude&&D<FMath::Square(Range[13]+15.)&&
                    IslandRooms::OnLevel(13,Here.Z-Pivot->V[7]);
            }
            else Want=D<FMath::Square(Range[10]+44.);
        }
        // Far pages use the same origin as the matching facade, apron or
        // bridge deck. Switch at exactly its outer boundary, with no flicker
        // from drawing both levels of the same pavement at once.
        if(P.FarBuilding)
            Want=!BelowStreet()&&D>=FMath::Square(Range[11])&&D<FMath::Square(High?3360.:1440.);
        if(P.FarForest)
            Want=!BelowStreet()&&IslandFinishes.Contains(IslandSurfaces::Canopy)&&
                D>=FMath::Square(Range[4]-47.)&&D<FMath::Square(High?2740.:1240.);
        if(AtAltitude&&(P.Kind==2||P.Kind==3||P.Kind==9||P.Kind==13||P.Kind==14||
            P.Kind==15||P.Kind==16||P.Kind==IslandRooms::Close||P.Kind==IslandRooms::Solid))Want=false;
        if(P.Kind==8 && D<FMath::Square(Range[3]))Want=false;
        if(P.Kind==6 && D<FMath::Square(Range[5]))Want=false;
        if(P.Relief)
        {
            const double BlockX=FMath::FloorToDouble((P.X-Isles::Origin)/512.)*512.+Isles::Origin+256.;
            const double BlockY=FMath::FloorToDouble((P.Y-Isles::Origin)/512.)*512.+Isles::Origin+256.;
            const double BlockDist=FMath::Square(Here.X-BlockX)+FMath::Square(Here.Y-BlockY);
            const bool Nearby=BlockDist<1240.*1240.;
            Want=!BelowStreet()&&(P.Relief==3?(!Nearby&&BlockDist<FMath::Square(High?5610.:3260.)):
                (Nearby&&((P.Relief==1)==(D<FMath::Square(274.)))));
        }
        if(P.CoastDetail==1)Want=!BelowStreet()&&D<102.*102.;
        if(P.CoastDetail==2)Want=!BelowStreet()&&D<288.*288.&&D>=102.*102.;
        if(P.CoastDetail==3)Want=!BelowStreet()&&D<1310.*1310.&&D>=288.*288.;
        if(P.CoastDetail==4)Want=!BelowStreet()&&D<62.*62.;
        if(Want && (P.Kind==13||P.Kind==15||P.Kind==16||P.Kind==IslandRooms::Close||P.Kind==IslandRooms::Solid) && P.Count)
        {
            const auto* R=reinterpret_cast<const FRecord*>(TileRecords(P));
            Want=IslandRooms::OnLevel(P.Kind,Here.Z-R->V[7]);
        }
        const bool Solid=((P.Kind==10 && D<255.*255.) || P.Kind==13 || P.Kind==16 || P.Kind==IslandRooms::Solid) || ((!Tour || Tide || Location==89 || Location==90) && (P.Kind==9 || (P.Kind==5 && D<FMath::Square(129.)) ));
        const bool Detailed=Solid && !AtAltitude && !(Tour && Tide && TideRoute[Location].Height>0);
        if(P.Loaded && (!Want || P.Solid!=Detailed))
        {
            RoomLights.Remove(P.Offset);
            StreetEmitters.Remove(P.Offset);
            if(auto* Exterior=P.CoastDoor.Get())
            {
                P.WasOpen=Exterior->Opening;
                P.Reversed=Exterior->OpenDegrees>0.f;
                Exterior->Destroy();
                P.CoastDoor.Reset();
            }
            else for(auto Part:P.Parts)if(Part.IsValid())Part->DestroyComponent();
            P.Parts.Reset();P.Loaded=false;
        }
        if(Want && !P.Loaded){P.Solid=Detailed;Add.Add(i);}
    }
    for(auto Index:Add)Load(Tiles[Index],Tiles[Index].Solid);
    if(Tide&&!AtAltitude)Understory(Here);
    if(Tide&&!Planting.IsEmpty())StreamForest(Here,AtAltitude);
}
bool ARidgeIsland::Enter(ARidgePawn* Player,bool UseTide)
{
    Tide=UseTide;
    if(!Decode())return false;
    Walker=Player;
    Lens=Player->FindComponentByClass<UCameraComponent>();
    Player->SetBase(nullptr);
    Tour=FParse::Param(FCommandLine::Get(),TEXT("CoastTour"));
    for(const TCHAR* N:{TEXT("Masonry"),TEXT("Brick"),TEXT("Heart"),TEXT("Plaster"),TEXT("Timber"),TEXT("Tile"),
        TEXT("Oak"),TEXT("Setts"),TEXT("Tar"),TEXT("Metal"),TEXT("Rock"),TEXT("Glass"),TEXT("Lantern"),
        TEXT("Green"),TEXT("Shore"),TEXT("Swell"),TEXT("Way"),TEXT("RainFX")})
    {
        if(Tide && FCString::Strcmp(N,TEXT("Way"))==0)N=TEXT("Tide");
        const bool Shared=FCString::Strcmp(N,TEXT("RainFX"))==0 || FCString::Strcmp(N,TEXT("Swell"))==0;
        auto* Source=LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/%s/M_%s.M_%s"),Shared?TEXT("Coast"):TEXT("Cape"),N,N));
        if(!Source)return false;
        Surfaces.Add(UMaterialInstanceDynamic::Create(Source,this));
    }
    if(Tide)
    {
        for(const TCHAR* N:{TEXT("HarborGlass"),TEXT("HarborPane"),TEXT("Satin"),TEXT("Cove"),TEXT("Porcelain"),TEXT("Linen"),TEXT("Laurel"),TEXT("Cascade"),TEXT("Graphite")})
        {
            auto* Source=LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/Cape/M_%s.M_%s"),N,N));
            if(!Source)return false;
            Surfaces.Add(UMaterialInstanceDynamic::Create(Source,this));
        }
    }
    {
        for(const TCHAR* N:{TEXT("Soil"),TEXT("Roadbed")})
        {
            auto* Mat=LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/Field/M_%s.M_%s"),N,N));
            if(!Mat)return false;
            Surfaces.Add(UMaterialInstanceDynamic::Create(Mat,this));
        }
    }
    if(Tide)
    {
        TArray<uint8> Image;
        // The street overlay preserves the original address UV cells. Older
        // layouts and installations without shop names keep their old signs.
        if(!RegionSurvey||!FFileHelper::LoadFileToArray(Image,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Weathered/Addresses.png"))))
        {
            if(!FFileHelper::LoadFileToArray(Image,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Addresses.png"))))return false;
        }
        auto* Labels=FImageUtils::ImportBufferAsTexture2D(Image);
        auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan"));
        if(!Parent||!Labels||Surfaces.Num()!=29)return false;
        auto* Sign=UMaterialInstanceDynamic::Create(Parent,this);
        Sign->SetTextureParameterValue(TEXT("Albedo"),Labels);
        Surfaces.Add(Sign);
        Image.Reset();
        if(!FFileHelper::LoadFileToArray(Image,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Weave.png"))))return false;
        auto* Cloth=FImageUtils::ImportBufferAsTexture2D(Image);
        if(!Cloth)return false;
        auto* Rug=UMaterialInstanceDynamic::Create(Parent,this);
        Rug->SetTextureParameterValue(TEXT("Albedo"),Cloth);
        Surfaces.Add(Rug);
        Image.Reset();
        if(!FFileHelper::LoadFileToArray(Image,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Shops.png"))))return false;
        auto* Boards=FImageUtils::ImportBufferAsTexture2D(Image);
        if(!Boards)return false;
        auto* Market=UMaterialInstanceDynamic::Create(Parent,this);
        Market->SetTextureParameterValue(TEXT("Albedo"),Boards);
        Surfaces.Add(Market);
        Surfaces.Add(Surfaces[0].Get()); // 32 is a hidden collision surface for stairs.
        if(FabricVersion==IslandRooms::Version||!DistrictHeights.IsEmpty())
            while(Surfaces.Num()<=IslandRooms::SurfaceLast)Surfaces.Add(Surfaces[0].Get());
        // Load optional scans first. A scan does not depend on the older Built package.
#include "Real154.inl"
        LoadIslandSurfaces();
        if(Shores.Active())
        {
            PrepareCoastMaterials();
            ReadForest();
        }
        static const struct { int32 Slot; const TCHAR* Label; int32 BaseSlot=-1; } Finishes[]={
            {0,TEXT("Masonry")},{1,TEXT("Brick")},{3,TEXT("Plaster")},{4,TEXT("Timber")},
            {5,TEXT("Tile")},{6,TEXT("Oak")},{7,TEXT("Setts")},{8,TEXT("Tar")},{9,TEXT("Metal")},
            {16,TEXT("Tide")},{20,TEXT("Satin")},{22,TEXT("Porcelain")},{26,TEXT("Graphite")},
            {28,TEXT("Roadbed")},{33,TEXT("Boards"),6},{34,TEXT("Upholstery"),23},
            {35,TEXT("Tuff"),10},{36,TEXT("Loam"),27},{37,TEXT("Refractory"),1},{38,TEXT("Glazed"),22},
            {39,TEXT("Console"),26},{40,TEXT("LoopPile"),23},{41,TEXT("Acoustic"),3},
            {42,TEXT("Worktop"),6},{43,TEXT("Webbing"),23},{44,TEXT("Plot"),27},
            {IslandRooms::Concourse,TEXT("Concourse"),5},
            {IslandRooms::Tablet,TEXT("Tablet"),10},{IslandRooms::Forest,TEXT("Forest"),13},
            {IslandRooms::Bark,TEXT("Bark"),4},{IslandRooms::Sedge,TEXT("Sedge"),24},
            {IslandRooms::ClearGlass,TEXT("ClearGlass"),18}
        };
        for(const auto& Finish:Finishes)
        {
            if(Finish.Slot>=33 && FabricVersion!=IslandRooms::Version&&DistrictHeights.IsEmpty())continue;
            if(IslandFinishes.Contains(Finish.Slot))continue;
            const bool Ground=Finish.Slot==16 || Finish.Slot==28 || Finish.Slot==7 || Finish.Slot==8;
            const FString Asset=Ground
                ? FString::Printf(TEXT("/Game/Ground142/M_%s142.M_%s142"),Finish.Label,Finish.Label)
                : FString::Printf(TEXT("/Game/Cape/Lanwan/M_%sBuilt.M_%sBuilt"),Finish.Label,Finish.Label);
            auto* Source=FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Asset))
                ? LoadObject<UMaterialInterface>(nullptr,*Asset) : nullptr;
            if(Source)
            {
                IslandFinishes.Add(Finish.Slot,UMaterialInstanceDynamic::Create(Source,this));
                continue;
            }
            const int32 BaseIndex=Finish.BaseSlot<0?Finish.Slot:Finish.BaseSlot;
            if(!Surfaces.IsValidIndex(BaseIndex)||!Surfaces[BaseIndex])
            {
                UE_LOG(LogTemp,Error,TEXT("No base surface %d for %s"),BaseIndex,*Asset);
                return false;
            }
            UE_LOG(LogTemp,Warning,TEXT("Missing finish %s, slot %d uses base surface %d"),*Asset,Finish.Slot,BaseIndex);
            if(BaseIndex!=Finish.Slot)Surfaces[Finish.Slot]=Surfaces[BaseIndex];
        }
        for(const auto& Pair142 : {TPair<int32,FString>(60,TEXT("Apron")),TPair<int32,FString>(61,TEXT("Lane")),TPair<int32,FString>(62,TEXT("Furrow"))})
        {
            if(IslandFinishes.Contains(Pair142.Key))continue;
            const FString Path142=FString::Printf(TEXT("/Game/Ground142/M_%s142.M_%s142"),*Pair142.Value,*Pair142.Value);
            auto* Master142=FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Path142))
                ? LoadObject<UMaterialInterface>(nullptr,*Path142) : nullptr;
            if(Master142)
                IslandFinishes.Add(Pair142.Key,UMaterialInstanceDynamic::Create(Master142,this));
            else
            {
                // District batches access these three entries directly, outside Surfaces.
                const int32 GroundBaseSlot=Pair142.Key==62?27:Pair142.Key==61?8:28;
                IslandFinishes.Add(Pair142.Key,Surfaces[GroundBaseSlot].Get());
                UE_LOG(LogTemp,Warning,TEXT("Missing finish %s, using base surface %d"),*Path142,GroundBaseSlot);
            }
            UE_LOG(LogTemp,Display,TEXT("GROUND142 loaded %s"),*Path142);
        }
    }
    for(const TCHAR* N:{TEXT("Spruce0"),TEXT("Spruce1"),TEXT("Brush"),TEXT("Spruce2"),TEXT("Tuft")})
        Trees.Add(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Field/%s.%s"),N,N)));
    if(Tide&&!GroundCover.IsEmpty())
    {
        int32 AvailableSpecies=0;
        for(int32 J=0;J<IslandSurfaces::SpeciesLimit;++J)
        {
            const FString PlantName=FString::Printf(TEXT("SM_Ground%02d"),J);
            const FString Package=TEXT("/Game/Weathered/Meshes/")+PlantName;
            UStaticMesh* PlantMesh=FPackageName::DoesPackageExist(Package)?
                LoadObject<UStaticMesh>(nullptr,*(Package+TEXT(".")+PlantName)):nullptr;
            Flora.Add(PlantMesh);
            if(PlantMesh)++AvailableSpecies;
        }
        UE_LOG(LogTemp,Display,TEXT("ISLAND field species=%d"),AvailableSpecies);
    }
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Mesh=It->GetStaticMeshComponent();
        const FVector Local=It->GetActorLocation();
        const UStaticMesh* Asset=Mesh->GetStaticMesh();
        // Keep the authored convoy, asphalt, utilities and close vegetation. The
        // old 1 km valley and distant tree line are replaced by Cape terrain.
        if(Asset && Asset->GetPathName().StartsWith(TEXT("/Game/Field/")) &&
           Asset->GetFName()!=TEXT("Valley") && Local.SizeSquared2D()<10000.*10000. && Local.X>-7300)
        {
            const FVector WorldPlacement=Local+PassOrigin()+FVector(Tide?-89600:0,0,0);
            // Vegetation in the original pass also exists as individual
            // level actors. Apply the same street clearance as for the
            // instanced forest after translating into the island survey.
            if(Tide&&LotClearance.Num()==4096*4096)
            {
                const int32 CellX=FMath::FloorToInt32(WorldPlacement.X*.01)+1024;
                const int32 CellY=FMath::FloorToInt32(WorldPlacement.Y*.01)+1024;
                const bool Throat=Shores.OnApproach(WorldPlacement*.01);
                if(Throat||(uint32(CellX)<4096&&uint32(CellY)<4096&&LotClearance[CellX+4096*CellY]))
                {
                    static const TSet<FName> Vegetation={TEXT("Spruce0"),TEXT("Spruce1"),
                        TEXT("Spruce2"),TEXT("Brush"),TEXT("Tuft"),TEXT("Stone")};
                    if(Vegetation.Contains(Asset->GetFName())||
                       (Throat&&Asset->GetName().StartsWith(TEXT("Grass"))))
                    {
                        It->SetActorHiddenInGame(true);
                        It->SetActorEnableCollision(false);
                        continue;
                    }
                }
            }
            Mesh->SetMobility(EComponentMobility::Movable);
            It->SetActorLocation(WorldPlacement,false,nullptr,ETeleportType::TeleportPhysics);
            Mesh->SetMobility(EComponentMobility::Static);
            // Moving a baked mesh can recreate its physics state. Match the
            // authored collision list so grass cards and smoke never block a lane.
            static const TSet<FName> Colliders={TEXT("Road"),TEXT("Carrier"),TEXT("Stone"),
                TEXT("Hedgehog"),TEXT("Sack"),TEXT("Case"),TEXT("Freight"),TEXT("Depot"),TEXT("Tower")};
            if(!Colliders.Contains(Asset->GetFName()))
            {
                Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                It->SetActorEnableCollision(false);
            }
        }
        else {It->SetActorHiddenInGame(true);It->SetActorEnableCollision(false);}
    }
    for(TActorIterator<ADirectionalLight> It(GetWorld());It;++It)Sun=It->FindComponentByClass<UDirectionalLightComponent>();
    for(TActorIterator<ASkyLight> It(GetWorld());It;++It)Sky=It->FindComponentByClass<USkyLightComponent>();
    for(TActorIterator<AExponentialHeightFog> It(GetWorld());It;++It)Fog=It->FindComponentByClass<UExponentialHeightFogComponent>();
    if(Fog)Fog->SetMobility(EComponentMobility::Movable);
    for(int i=0;i<(Tide?(Metro.Operational()?17:14):26);i++)
    {
        auto* Lamp=NewObject<UPointLightComponent>(this);
        Lamp->SetupAttachment(RootComponent);Lamp->SetCastShadows(false);
        Lamp->SetAttenuationRadius(1150);Lamp->SetLightColor(FLinearColor(1,.58,.31));
        Lamp->SetIntensity(0);Lamp->RegisterComponent();LocalLights.Add(Lamp);
    }
    if(Tide&&FabricVersion==IslandRooms::Version)
    {
        // This takes over a point light in the occupied room. A single
        // downward shadow frustum covers the table, feet and chair base.
        auto* KeyLight=NewObject<USpotLightComponent>(this);
        KeyLight->SetupAttachment(RootComponent);
        KeyLight->SetRelativeRotation(FRotator(-90,0,0));
        KeyLight->SetMobility(EComponentMobility::Movable);
        KeyLight->SetIntensityUnits(ELightUnits::Unitless);
        KeyLight->SetAttenuationRadius(472.f);
        KeyLight->SetOuterConeAngle(67.f);
        KeyLight->SetInnerConeAngle(34.f);
        KeyLight->SetSourceRadius(8.f);
        KeyLight->SetSoftSourceRadius(21.f);
        KeyLight->SetCastShadows(true);
        KeyLight->ShadowResolutionScale=.34f;
        KeyLight->SetShadowBias(.374f);
        KeyLight->SetLightColor(FLinearColor(1.f,.908f,.793f));
        KeyLight->SetIntensity(0.f);
        KeyLight->RegisterComponent();
        TaskPendant=KeyLight;
    }
    for(const TCHAR* N:{TEXT("Breeze"),TEXT("Town"),TEXT("Surf"),TEXT("Rain")})
    {
        auto* Audio=NewObject<UAudioComponent>(this);
        Audio->SetupAttachment(RootComponent);Audio->bAutoActivate=false;
        Audio->SetSound(LoadObject<USoundBase>(nullptr,*FString::Printf(TEXT("/Game/Coast/%s.%s"),N,N)));
        Audio->SetVolumeMultiplier(.001f);Audio->RegisterComponent();Audio->Play();
        Loops.Add(Audio);
    }
    if(!FFileHelper::LoadFileToArray(StepPCM,*(FPaths::ProjectContentDir()/TEXT("RidgeData/Union/Steps.bin"))))return false;
    FMemoryReader Bank(StepPCM);
    while(!Bank.AtEnd()&&StepStarts.Num()<32)
    {
        StepStarts.Add(Bank.Tell());
        int32 Rate=0,Length=0;Bank<<Rate<<Length;
        if(Bank.IsError()||Rate<8000||Length<2||Length%2||Bank.TotalSize()-Bank.Tell()<Length)return false;
        Bank.Seek(Bank.Tell()+Length);
    }
    if(StepStarts.Num()!=32)return false;
    Drops=Surface(this,false);Drops->SetCastShadow(false);Drops->SetMaterial(0,Surfaces[17]);
    auto* Water=Surface(this,false);
    Water->SetCastShadow(false);Water->SetMaterial(0,Surfaces[15]);
    TArray<FVector> V,N;TArray<int32> I;TArray<FVector2D> UV;TArray<FLinearColor> Colors;
    if(Tide&&IslandFinishes.Contains(15))
    {
        Estuary=Water;
        Water->SetMaterial(0,IslandFinishes.FindChecked(15));
        // Refine the near sea around the observer. Outer rows grow smoothly
        // toward the horizon. The wave phase is in absolute world coordinates
        // so a change of the grid origin never drags a crest along with it.
        constexpr int32 HalfSea=128,RowSea=HalfSea*2+1;
        auto OceanAxis=[](int32 Index)
        {
            const double NearIndex=FMath::Abs(Index);
            const double FarIndex=FMath::Max(NearIndex-73.,0.);
            const double Middle=FMath::Max(NearIndex-48.,0.);
            // Keep the coastal wave grid and extend only its last rings.
            // The original 6 km square ended inside the cockpit view.
            const double Outer=FMath::Max(NearIndex-110.,0.);
            return FMath::Sign(Index)*(.714*NearIndex+.0175*Middle*Middle+
                .00066*FMath::Square(FarIndex*FarIndex)+.371*FMath::Square(Outer*Outer));
        };
        V.Reserve(RowSea*RowSea);N.Reserve(RowSea*RowSea);I.Reserve(6*(RowSea-1)*(RowSea-1));
        for(int32 YSea=0;YSea<RowSea;++YSea)for(int32 XSea=0;XSea<RowSea;++XSea)
        {
            V.Emplace(100.*OceanAxis(XSea-HalfSea),100.*OceanAxis(YSea-HalfSea),-6.);
            N.Add(FVector::UpVector);
            const int32 Corner=YSea*RowSea+XSea;
            if(XSea&&YSea)I.Append({Corner,Corner-RowSea,Corner-1,Corner-1,Corner-RowSea,Corner-RowSea-1});
        }
        Water->SetCanEverAffectNavigation(false);
    }
    else for(int y=0;y<=96;y++)for(int x=0;x<=96;x++)
    {
        V.Emplace((x-48)*8400.,(y-48)*8400.,-6);
        N.Add(FVector::UpVector);if(Tide)UV.Emplace(x*2.37+FMath::Sin(y*.49)*.84+FMath::Cos(x*.21+y*.27)*1.36,y*2.51+FMath::Sin(x*.35+y*.63)*.73);
        else UV.Emplace(x*5.17+y*1.53+FMath::Sin(y*.26)*.16,y*6.35-x*1.67+FMath::Cos(x*.71)*.21);
        Colors.Emplace(.009,.073,.099);
        int j=y*97+x;if(x&&y)I.Append({j,j-97,j-1,j-1,j-97,j-98});
    }
    Water->CreateMeshSection_LinearColor(0,V,I,N,UV,Colors,{},false,false);
    if(Tour)Walker->SetActorHiddenInGame(true);
    int32 Start=Tour?0:(Tide?90:(StartOnPass?int32(UE_ARRAY_COUNT(Route))-7:5));FParse::Value(FCommandLine::Get(),TEXT("CoastStart="),Start);Warp(Start);
    return true;
}
void ARidgeIsland::JumpPass(bool ToPass)
{
    if(!Tide && Walker.IsValid())Warp(ToPass || Location==5?UE_ARRAY_COUNT(Route)-7:5);
}
void ARidgeIsland::Warp(int Index)
{
    if(BelowStreet())
    {
        ShowTrain(0,nullptr);ShowTrain(1,nullptr);
        Passenger={};
    }
    Location=((Index%Stops())+Stops())%Stops();
    const auto& Stop=(Tide?TideRoute:Route)[Location];
    auto* Move=Walker->GetCharacterMovement();
    Move->StopMovementImmediately();
    Move->SetMovementMode((Tour || Stop.Height>0)?MOVE_Flying:MOVE_Walking);
    Move->MaxFlySpeed=3750;
    if(Tide && Age==0)Hour=Stop.Hour;
    if(Tour){ Hour=Stop.Hour;Weather=Stop.Weather;Rain=Weather==1;Mist=Weather==2; }
    float Floor=Elevation(Stop.X,Stop.Y);
    FVector Pos(Stop.X*100,Stop.Y*100,(Floor+Stop.Height)*100+94);
    Walker->SetActorLocation(Pos,false,nullptr,ETeleportType::TeleportPhysics);
    if(Walker->GetController())Walker->GetController()->SetControlRotation(FRotator(Stop.Pitch,Stop.Yaw,0));
    Stream(true);
    if((!Tour || Tide) && Stop.Height==0)
    {
        FHitResult Hit;
        if(GetWorld()->LineTraceSingleByChannel(Hit,Pos+FVector(0,0,65),Pos-FVector(0,0,265),ECC_Visibility,FCollisionQueryParams(NAME_None,true,Walker.Get())))
        {
            Walker->SetActorLocation(Hit.ImpactPoint+FVector(0,0,91));
            if(Tide)UE_LOG(LogTemp,Display,TEXT("ISLAND_GROUND %s %.2f"),Stop.Name,Hit.ImpactPoint.Z);
        }
    }
    Climate(0);Surroundings();
    UE_LOG(LogTemp,Display,TEXT("COAST_ARRIVAL %s floor=%.2f"),Stop.Name,Floor);
}
#include "LandmarkLighting.inl"
void ARidgeIsland::EnableVeil(bool Enable)
{
    if(!Lens.IsValid()||VeilEnabled==Enable)return;
    if(Enable&&!LocalAtmosphere)
    {
        if(!FPackageName::DoesPackageExist(TEXT("/Game/Weathered/M_Deadwood")))return;
        auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Weathered/M_Deadwood.M_Deadwood"));
        if(!Parent)return;
        LocalAtmosphere=UMaterialInstanceDynamic::Create(Parent,this);
    }
    auto& Blendables=Lens->PostProcessSettings.WeightedBlendables.Array;
    if(Enable)Blendables.Add(FWeightedBlendable(1.f,LocalAtmosphere.Get()));
    else Blendables.RemoveAll([this](const FWeightedBlendable& Layer){return Layer.Object.Get()==LocalAtmosphere.Get();});
    VeilEnabled=Enable;
}
void ARidgeIsland::Surroundings()
{
    if(BelowStreet())
    {
        for(auto& Ambient:Loops)if(Ambient)Ambient->SetVolumeMultiplier(0.f);
        for(auto& Accent:AccentLights)Accent->SetIntensity(0.f);
        return;
    }
    const FVector Here=Walker->GetActorLocation();
    TArray<FVector> Near;
    for(const auto& L:Lamps)if(FVector::DistSquared(Here,L)<1.6e7)Near.Add(L);
    Near.Sort([Here](const FVector& A,const FVector& B){return FVector::DistSquared(Here,A)<FVector::DistSquared(Here,B);});
    const float Dusk=Tide?1.f-FMath::SmoothStep(-.128f,.23f,FMath::Sin((Hour-6)*PI/12)):0.f;
    if(RegionCheck)LandmarkLighting(Here,Dusk);
    TArray<FVector,TInlineAllocator<24>> Posts;
    if(Dusk>.012f)
    {
        for(const auto& Source:StreetEmitters)for(const FVector& Stand:Source.Value)
            if(FVector::DistSquared(Here,Stand)<FMath::Square(7920.)&&FMath::Abs(Stand.Z-Here.Z)<1940.)
                Posts.Add(Stand);
        Posts.Sort([Here](const FVector& A,const FVector& B){return FVector::DistSquared(Here,A)<FVector::DistSquared(Here,B);});
        // Select distinct stretches of pavement. Closely strung lanterns
        // must not consume the entire light budget over a single table.
        int32 Kept=0;
        for(int32 J=0;J<Posts.Num()&&Kept<11;++J)
        {
            bool Adjacent=false;
            for(int32 K=0;K<Kept;++K)
                if(FVector::DistSquared(Posts[K],Posts[J])<FMath::Square(675.)){Adjacent=true;break;}
            if(!Adjacent)Posts[Kept++]=Posts[J];
        }
        Posts.SetNum(Kept,EAllowShrinking::No);
    }
    const int32 Lit=FMath::Min(Posts.Num(),LocalLights.Num()-4);
    for(int i=0;i<LocalLights.Num();i++)
    {
        if(i<Lit)
        {
            auto* Light=LocalLights[i].Get();
            const FVector& LampAt=Posts[i];
            const float Fade=1.f-FMath::SmoothStep(4690.f,7920.f,float(FVector::Dist(Here,LampAt)));
            Light->SetWorldLocation(LampAt);
            // Tall apron and quay masts use a broad, neutral beam. Blend
            // the height response so a step or kerb cannot switch it.
            const float HighMast=FMath::SmoothStep(850.f,1410.f,float(LampAt.Z-Here.Z));
            Light->SetLightColor(FMath::Lerp(FLinearColor(1.f,.748f,.497f),FLinearColor(1.f,.918f,.823f),HighMast));
            Light->SetAttenuationRadius(2070.f+HighMast*2230.f);
            const float Plinth=IslandMoods::Zone(LampAt,2037.637,660.,6.f,7.1f);
            Light->SetIntensity((22800.f+HighMast*145000.f)*Dusk*Fade*(1.f-.76f*Plinth));
            continue;
        }
        if(!Tide && Near.IsValidIndex(i) && Near[i].X>48000 && Near[i].X<71000 && Near[i].Y<23300)
        {
            auto* Light=LocalLights[i].Get();
            const bool Street=Near[i].Z>5500;
            const float Darkness=1-FMath::SmoothStep(-.09f,.21f,FMath::Sin((Hour-6)*PI/12));
            Light->SetWorldLocation(Near[i]);
            Light->SetAttenuationRadius(Street?1570:635);
            Light->SetLightColor(Street?FLinearColor(1,.69,.42):FLinearColor(1,.79,.61));
            Light->SetIntensity(Street?Darkness*14500:2400+Darkness*2450);
            continue;
        }
        if(i>=14){LocalLights[i]->SetIntensity(0);continue;}
        LocalLights[i]->SetAttenuationRadius(1150);
        if(Near.IsValidIndex(i-Lit))LocalLights[i]->SetWorldLocation(Near[i-Lit]);
        const bool Indoor=Tide || (Here.Z>4900 && Here.Z<6450 && Here.X>19700 && Here.X<68100 && Here.Y>41000 && Here.Y<80000);
        const bool Underground=Here.Z<1660 && Here.X>110000 && Here.Y<107500;
        LocalLights[i]->SetLightColor(Indoor && Here.X>30200 && Here.X<34000 && Here.Y<49500 ? FLinearColor(.27f,.3f,1.f) : FLinearColor(1,.68,.43));
        const float Strength=Tide?1140.f+Dusk*2950.f:(Indoor?3800.f:((Hour>17.2 || Hour<6.6 || Underground)?1220.f:340.f));
        LocalLights[i]->SetIntensity(Near.IsValidIndex(i-Lit)?Strength:0.f);
    }
    if(FabricVersion==IslandRooms::Version||Shores.Active())
        IslandRooms::RoomLighting(*GetWorld(),Walker.Get(),Hour,RoomLights,LocalLights,TaskPendant.Get());
    float Water=0;
    for(int i=0;i<16;i++)
    {
        float Angle=i*PI/8;
        for(float R:{12.f,32.f,69.f,130.f})
            if(Elevation(Here.X*.01+R*FMath::Cos(Angle),Here.Y*.01+R*FMath::Sin(Angle))<.1)
                Water=FMath::Max(Water,1-R/145.f);
    }
    const float Closed=Walker->Lan.Playing?Walker->Lan.Enclosure:(Walker->Atmosphere.Covered?1.f:0.f);
    const float Outside=1-.83f*Closed;
    for(auto* LoopObject : {Loops[0].Get(),Loops[2].Get(),Loops[3].Get()})
    {
        LoopObject->SetLowPassFilterEnabled(true);
        LoopObject->SetLowPassFilterFrequency(18500.f*FMath::Pow(.048f,Closed));
    }
    // Keep ambient wind below nearby footsteps even on exposed stretches.
    const float Bed=(Walker->Lan.Playing?.46f:1.f)*(1.f-.82f*IslandMoods::Cypress(Here));
    Loops[0]->SetVolumeMultiplier((.06f+.017f*Walker->Atmosphere.Speed+.032f*Mist)*Outside*Bed);
    if(Walker->Lan.Playing)
    {
        if(Loops[1]->IsPlaying())Loops[1]->Stop();
    }
    else Loops[1]->SetVolumeMultiplier(.002f+.16f*FMath::Min(1.f,Near.Num()*.11f));
    Loops[2]->SetVolumeMultiplier((.002f+.47f*Water*Outside*Bed)*(1.f-IslandMoods::Cypress(Here)));
    Loops[3]->SetVolumeMultiplier(.002f+.46f*Rain*Outside);
}
void ARidgeIsland::Climate(float Delta)
{
    const FVector PositionOnMap=Walker->GetActorLocation();
    const bool SurfaceZone=RegionCheck&&!BelowStreet();
    const float Swamp=SurfaceZone?IslandMoods::Cypress(PositionOnMap):0.f;
    const float Wood=SurfaceZone?IslandMoods::Infirmary(PositionOnMap):0.f;
    const float Wreckage=SurfaceZone?IslandMoods::Derelict(PositionOnMap):0.f;
    const float Sombre=FMath::Max3(Swamp*.76f,Wood*.83f,Wreckage*.34f);
    // The hill fog is also visible looking into the grove from the bend.
    // The audible wildlife and indoor lighting still use the inner radius.
    const bool ViewOfGrove=SurfaceZone&&IslandMoods::Zone(PositionOnMap,488.,1848.,165.f,258.f)>.0001f;
    EnableVeil(Sombre>.001f||ViewOfGrove);
    Hour=Walker->Lan.Playing?float(FMath::Fmod(Walker->Lan.World.Time,86400.)/3600.):FMath::Fmod(Hour+Delta/100.f,24.f);
    if(BelowStreet())
    {
        if(Sun)Sun->SetIntensity(0.f);
        if(Sky)Sky->SetIntensity(.41f);
        if(Fog)Fog->SetFogDensity(.015f);
        Rain=Mist=0.f;
        Surfaces[12]->SetScalarParameterValue(TEXT("Glow"),1.69f);
        RailLights();
        return;
    }
    if(!Tour)
    {
        Rain=Walker->Atmosphere.Rain;
        Mist=Walker->Atmosphere.Fog;
    }
    else
    {
    WeatherTime+=Delta;
    if(WeatherTime>210){WeatherTime=0;Weather=(Weather+1)%3;}
    Rain=FMath::FInterpConstantTo(Rain,Weather==1?1.f:0.f,Delta,.19f);
    Mist=FMath::FInterpConstantTo(Mist,Weather==2?1.f:0.f,Delta,.16f);
    }
    const float Overcast=Tour?(.76f*Rain+.43f*Mist):(.91f*Walker->Atmosphere.Cloud);
    float Arc=FMath::Sin((Hour-6)*PI/12);
    float Day=FMath::SmoothStep(-.11f,.24f,Arc);
    const float Azimuth=Tide?(12+(Hour-17.4f)*14):(-44+(Hour-9)*14);
    // Match the authored Pine Ridge direct / diffuse balance at a 25 degree
    // sun. Keep the island's solar track, noon light and night transition.
    const float PineLight=FMath::SmoothStep(.16f,.5f,Arc)*(1.f-FMath::SmoothStep(.5f,.85f,Arc));
    if(Sun)
    {
        Sun->SetWorldRotation(FRotator(-FMath::Max(Arc*50.f,4.f+(1-Day)*24.f),Azimuth,0));
        if(Tide)for(int32 K:{18,19,25})
        {
            Surfaces[K]->SetScalarParameterValue(TEXT("DayVal"),Day*(1.f-.5f*Rain));
            Surfaces[K]->SetVectorParameterValue(TEXT("SunVec"),FLinearColor(-Sun->GetForwardVector().X,-Sun->GetForwardVector().Y,-Sun->GetForwardVector().Z,1.f));
        }
        const auto Warm=FLinearColor::LerpUsingHSV(FLinearColor(1,.47,.23),FLinearColor(1,.895,.766),FMath::SmoothStep(.02f,.52f,Arc));
        const auto PineSun=FLinearColor::FromSRGBColor(FColor(255,240,216));
        const auto Solar=FMath::Lerp(Warm,PineSun,PineLight);
        const auto Moon=Tide?FLinearColor(.32f,.464f,.775f):FLinearColor(.19f,.32f,.62f);
        const auto White=FMath::Lerp(Moon,Solar,Day);
        Sun->SetLightColor(White*FMath::Lerp(FLinearColor::White,FLinearColor(.761f,.911f,.818f),Sombre));
        const float Beam=Tide?5.58f+.58f*PineLight:6.05f;
        Sun->SetIntensity((Day*Beam+(1-Day)*(Tide?.23f:.36f))*(1-Overcast)*(1.f-1.081f*Sombre));
    }
    if(Sky)Sky->SetIntensity(Tide?(.22f+Day*(1.171f-.092f*PineLight+.26f*Rain))*(1.f-.697f*Sombre):.42f+Day*(1.04f-.12f*PineLight+.28f*Rain));
    if(VeilEnabled)LocalAtmosphere->SetScalarParameterValue(TEXT("Night"),1.f-Day);
    if(const auto* VaporMaterial=IslandFinishes.Find(IslandSurfaces::Vapor))
        (*VaporMaterial)->SetScalarParameterValue(TEXT("Night"),1.f-Day);
    if(const auto* CanopyMaterial=IslandFinishes.Find(IslandSurfaces::Canopy))
    {
        // The canopy plates already include their own shade. Trees below a
        // ridge still receive very little direct light at sunrise and sunset.
        const float Exposure=.036f+.858f*FMath::SmoothStep(.18f,.63f,Arc);
        (*CanopyMaterial)->SetScalarParameterValue(TEXT("DayVal"),
            Exposure*Day*(1.f-.47f*Overcast)*(1.f-.82f*Sombre));
    }
    const float Haze=Tide?.024f+.012f*PineLight:.034f;
    if(Fog)Fog->SetFogDensity(Tour?Haze+Rain*.085f+Mist*.53f:Haze+Walker->Atmosphere.Precip*.05f+Mist*.37f+.51f*FMath::Square(Walker->Atmosphere.Snow)+.09f*Rain*Rain);
    Surfaces[11]->SetScalarParameterValue(TEXT("Glow"),.091f+(1-Day)*.27f);
    Surfaces[12]->SetScalarParameterValue(TEXT("Glow"),1.25f+(1-Day)*3.3);
    for(const auto& CircuitEntry:RoomCircuits)
    {
        const float Supply=IslandClimate::RoomPower(CircuitEntry.Key%IslandClimate::CircuitSlots,Hour);
        const int32 CircuitSlot=CircuitEntry.Key/IslandClimate::CircuitSlots;
        const float Bright=CircuitSlot==11?.091f+(1-Day)*.155f:1.25f+(1-Day)*1.45f;
        CircuitEntry.Value->SetScalarParameterValue(TEXT("Glow"),Supply*Bright);
        // Lantern material emits Base * (.16 + 3.7 * Light).
        if(CircuitSlot==110)
            CircuitEntry.Value->SetScalarParameterValue(TEXT("Light"),FMath::Lerp(-.16f/3.7f,(1-Day)*.64f,Supply));
    }
    if(const auto* SilkMaterial=IslandFinishes.Find(IslandSurfaces::Silk))
        (*SilkMaterial)->SetScalarParameterValue(TEXT("Night"),1.f-Day);
    if(const auto* OceanMaterial=IslandFinishes.Find(15))
        (*OceanMaterial)->SetScalarParameterValue(TEXT("Chop"),Tour?.33f:FMath::Clamp(Walker->Atmosphere.Speed/15.f,.06f,1.f));
    for(auto& Finish:IslandFinishes)
        Finish.Value->SetScalarParameterValue(TEXT("Dry"),(Finish.Key==16&&!HasTerrainScans?.8f:1.f)*(1-.62f*(Tour?Rain:Walker->Atmosphere.Wet)));
    for(int i:{0,1,2,3,4,5,6,7,8,9,10,13,14,16})
        Surfaces[i]->SetScalarParameterValue(TEXT("Dry"),(i==16?.8f:1.f)*(1-.62f*(Tour?Rain:Walker->Atmosphere.Wet)));
}
void ARidgeIsland::Rainfall(FVector Camera)
{
    if(Rain<.02f){Drops->SetVisibility(false);return;}
    FHitResult Ceiling;
    if(GetWorld()->LineTraceSingleByChannel(Ceiling,Camera,Camera+FVector(0,0,8000),ECC_Visibility,
        FCollisionQueryParams(NAME_None,true,Walker.Get()))){Drops->SetVisibility(false);return;}
    Drops->SetVisibility(true);
    TArray<FVector> V,N;TArray<int32> I;TArray<FLinearColor> Colors;
    FRandomStream Rand(821);
    for(int j=0;j<2610*Rain;j++)
    {
        FVector A(Rand.FRandRange(-710.f,710.f),Rand.FRandRange(-710.f,710.f),
            FMath::Fmod(Rand.FRand()*1000+Age*945,1000.)-500);
        A.Z=-A.Z;
        FVector Q=FVector(-A.Y,A.X,0).GetSafeNormal()*.59;
        int First=V.Num();
        V.Append({A-Q,A+Q,A+FVector(4,1,-23)});
        for(int i=0;i<3;i++){N.Add(FVector::UpVector);Colors.Emplace(.61,.74,.88);}
        I.Append({First,First+1,First+2});
    }
    Drops->SetWorldLocation(Camera);
    Drops->CreateMeshSection_LinearColor(0,V,I,N,{},Colors,{},false,false);
}
FString ARidgeIsland::Status() const
{
    if(!ServiceHint.IsEmpty())return ServiceHint;
    if(!Tour && !Tide && Walker.IsValid())
    {
        const FVector P=Walker->GetActorLocation()*.01;
        const TCHAR* Region=Route[Location].Name;
        if(P.Y<420 && P.X>135 && P.X<730)
            Region=P.X>487 && P.Y<231?TEXT("Pine Town"):TEXT("Pine Ridge");
        else if(Location>=Stops()-7)Region=TEXT("Cape Oriole");
        return FString::Printf(TEXT("%s   %02d:%02d"),Region,int(Hour),int(Hour*60)%60);
    }
    if(!Tour)return FString::Printf(TEXT("%s   %02d:%02d"),(Tide?TideRoute:Route)[Location].Name,int(Hour),int(Hour*60)%60);
    return FString::Printf(TEXT("%s   %02d:%02d   %s"),(Tide?TideRoute:Route)[Location].Name,int(Hour),int(Hour*60)%60,Weather==1?TEXT("Rain"):Weather==2?TEXT("Fog"):TEXT("Clear"));
}
void ARidgeIsland::Tick(float Delta)
{
    Super::Tick(Delta);
    if(!Walker.IsValid())return;
    auto* PC=Cast<APlayerController>(Walker->GetController());
    if(!PC)return;
    Age+=Delta;
    PineLife();
    UpdateDisplays();
    auto* Move=Walker->GetCharacterMovement();
    if(!Walker->Lan.Playing)
    {
    if(PC->WasInputKeyJustPressed(EKeys::F7))Warp(Location-1);
    if(PC->WasInputKeyJustPressed(EKeys::F8))Warp(Location+1);
    if(PC->WasInputKeyJustPressed(EKeys::F9))Move->SetMovementMode(Move->IsFlying()?MOVE_Falling:MOVE_Flying);
    if(PC->WasInputKeyJustPressed(EKeys::T))Hour=FMath::Fmod(Hour+3,24.f);
    }
    if(!Tour)Walker->Atmosphere.Advance(*Walker.Get(),*PC,Delta,true,Hour);
    if(Shores.Active())Snowfield(Delta);
    Stream(false);
    UpdateMachinery(Delta);
    const FVector Here=Walker->GetActorLocation();
    const bool Sealed=Shores.InsideTunnel(Here*.01);
    if(auto* SeaSurface=Estuary.Get())
    {
        const bool OpenWater=!Sealed||Here.Z>850.;
        if(SeaSurface->IsVisible()!=OpenWater)SeaSurface->SetVisibility(OpenWater);
        const FVector NewOrigin(FMath::GridSnap(Here.X,1428.),FMath::GridSnap(Here.Y,1428.),0.);
        if(!SeaSurface->GetComponentLocation().Equals(NewOrigin,1.))SeaSurface->SetWorldLocation(NewOrigin);
    }
    const bool Beyond=Shores.Active()?!Isles::FWorld::Inside(Here.X*.01,Here.Y*.01):
        (Here.X<-102400||Here.Y<-102400||Here.X>307200||Here.Y>307200);
    if(!Tour&&!BelowStreet()&&((Here.Z<-80&&!Sealed)||Beyond))Warp(Location);
    if(!Tour)
    {
        // Ground friction is updated by the shared weather simulation.
        Move->BrakingDecelerationWalking=2048.f-830.f*Rain;
        if(Walker->GetVelocity().Z<-570)LandingSpeed=-Walker->GetVelocity().Z;
        if(Move->IsMovingOnGround() && LandingSpeed>0)
        {
            Footstep(FMath::Clamp(LandingSpeed/680.f,1.f,1.6f));StepWait=.3f;
            LandingSpeed=0;
        }
    }
    Climate(Tour?0:Delta);
    if((AmbientTime-=Delta)<=0){Surroundings();AmbientTime=.45f;}
    StepWait-=Delta;
    const float Speed=Move->Velocity.Size2D();
    const float Travel=FVector::Dist2D(Here,PreviousStep);
    PreviousStep=Here;
    if(!Tour&&Move->IsMovingOnGround()&&Walker->Health>0&&Speed>35&&Travel<170&&
        (!Walker->Lan.Playing||!Walker->Lan.InCar()))
    {
        const float Stride=FMath::Clamp(47.f+.195f*Speed,58.f,172.f);
        WalkDistance+=Travel;
        if(StepWait<=0&&WalkDistance>=Stride)
        {
            WalkDistance=FMath::Fmod(WalkDistance,Stride);
            Footstep(FMath::Clamp(.44f+Speed*.0012f,.5f,1.08f));
            StepWait=.16f;
        }
    }
    else WalkDistance=0;
    if(Tour)Rainfall(Here+FVector(0,0,73));
    if(!Tour)return;
    ++TourFrame;
    if(TourFrame==(Tide?(Location==0?95:14):(Location==0?168:24)))
    {
        if(!Tide && (Location==89 || Location==90))
        {
            for(int J=0;J<=8;J++){
                FHitResult Hit;
                const float Y=(1078-J*4)*100.f;
                const bool Ok=GetWorld()->LineTraceSingleByChannel(Hit,FVector(115400,Y,1850),FVector(115400,Y,1200),ECC_Visibility,FCollisionQueryParams(NAME_None,true,Walker.Get()));
                UE_LOG(LogTemp,Display,TEXT("GARAGE_FLOOR y=%.0f hit=%d z=%.1f"),Y,Ok,Hit.ImpactPoint.Z);
            }
        }
        const FString File=FString::Printf(TEXT("%02d_%s.png"),Location+1,(Tide?TideRoute:Route)[Location].Name);
        FScreenshotRequest::RequestScreenshot(FPaths::ScreenShotDir()/File,false,false);
        UE_LOG(LogTemp,Display,TEXT("COAST_CAPTURE %s"),*File);
    }
    if(TourFrame>=(Tide?(Location==0?99:18):(Location==0?172:28)))
    {
        int32 End=Stops();FParse::Value(FCommandLine::Get(),TEXT("CoastEnd="),End);
        int32 Next=Location+1;
        if(Next>=FMath::Min<int32>(End,Stops()))
        {
            UE_LOG(LogTemp,Display,TEXT("COAST_END"));
            FPlatformMisc::RequestExit(false);
        }
        else {Warp(Next);TourFrame=0;}
    }
}











int ARidgeIsland::StepGroup(const UPrimitiveComponent* Floor,const FVector& At) const
{
    const auto& State=Walker->Lan;
    const int X=FMath::FloorToInt(At.X*.01+1024),Y=FMath::FloorToInt(At.Y*.01+1024);
    const bool Soil=Floor&&Floor->ComponentHasTag(TEXT("Ground"));
    const int Cell=State.Cost&&X>=0&&Y>=0&&X<4096&&Y<4096?(*State.Cost)[X+4096*Y]:0;
    int Group=Soil&&Cell==4?1:0;
    if(Floor)
    {
        const FString Name=Floor->GetName();
        if(Floor->ComponentHasTag(TEXT("Interior")))Group=4;
        if(Name.Contains(TEXT("Steel"))||Name.Contains(TEXT("Metal")))Group=2;
        if(Name.Contains(TEXT("Grate")))Group=3;
        if(Name.Contains(TEXT("Duct")))Group=5;
    }
    if(Soil&&At.Z<120)Group=6;
    if(Tide&&Soil&&At.Z<=1037.&&IslandMoods::Cypress(At)>.3f)return 6;
    if(Tide&&At.Z<2580.&&At.Z>1300.&&IslandMoods::Infirmary(At)>.8f)return 0;
    if(Shores.Active())
    {
        const auto& Patch=Shores.Near(At.X*.01,At.Y*.01);
        if(Soil&&Patch.Ward>=15&&Patch.Cost>=4)Group=Patch.Material==101||Patch.Material==104?6:1;
        if(!Walker->Atmosphere.Covered&&(Soil||Patch.Ward>=15||Shores.OnApproach(At*.01))&&
            Walker->Atmosphere.SnowDepthCm>1.5f)Group=7;
    }
    else if(Soil&&!Walker->Atmosphere.Covered&&State.World.Frost>.2f)Group=7;
    return Group;
}

void ARidgeIsland::Footstep(float Gain)
{
    auto* Move=Walker->GetCharacterMovement();
    auto* Floor=Move->CurrentFloor.HitResult.GetComponent();
    const FVector At=Walker->GetActorLocation();
    const int Group=StepGroup(Floor,Move->CurrentFloor.bBlockingHit?Move->CurrentFloor.HitResult.ImpactPoint:
        At-FVector(0,0,Walker->GetSimpleCollisionHalfHeight()));
    int I=Group*4+StepSide*2+FMath::RandRange(0,1);StepSide^=1;
    if(!StepStarts.IsValidIndex(I))return;
    int32 Rate,BytesCount;
    auto* Data=StepPCM.GetData()+StepStarts[I];
    FMemory::Memcpy(&Rate,Data,4);FMemory::Memcpy(&BytesCount,Data+4,4);
    auto* Sample=NewObject<USoundWaveProcedural>(this);
    Sample->SetSampleRate(Rate);Sample->NumChannels=1;Sample->Duration=BytesCount/(2.f*Rate);
    Sample->QueueAudio(Data+8,BytesCount);
    if(auto* Voice=UGameplayStatics::SpawnSound2D(this,Sample,Gain*StepGain(Group)))
    {
        FTimerHandle Stop;
        GetWorld()->GetTimerManager().SetTimer(Stop,Voice,&UAudioComponent::Stop,Sample->Duration+.08f,false);
    }
}
