#include "ShoreWork.h"

int32 Isles::WorkerKey(int32 PostId)
{
    return 10000000+PostId;
}

int32 Isles::UniformFor(int32 PostId,int32 WardNumber,const FServicePoint* Desk)
{
    // Original clothing of the resident bodies in the task 158 register.
    // The beach and patrol sets have their own contexts and animation rigs.
    const uint32 Mix=uint32(PostId)*2280176349u+uint32(WardNumber)*163491113u;
    const uint32 Look=Mix^(Mix>>16);
    if(Desk)
    {
        const FString& Trade=Desk->Trade;
        if(Trade==TEXT("triage")||Trade==TEXT("health")||Trade==TEXT("medical")||
           Trade==TEXT("pharmacy")||Trade==TEXT("pharma"))return 1+int32(Look%2u);
        if(Trade==TEXT("repair")||Trade==TEXT("machine")||Trade==TEXT("forge")||
           Trade==TEXT("weld")||Trade==TEXT("motor")||Trade==TEXT("tyre"))return 5+int32(Look%2u);
        if(Trade==TEXT("ranger")||Trade==TEXT("field")||Trade==TEXT("farm")||Trade==TEXT("grain")||
           Trade==TEXT("seed")||Trade==TEXT("fruit")||Trade==TEXT("dairy")||Trade==TEXT("orchard")||
           Trade==TEXT("harvest")||Trade==TEXT("mill"))return 16+int32(Look%2u);
        if(Trade==TEXT("hotel")||Trade==TEXT("guest")||Trade==TEXT("ticket")||
           Trade==TEXT("finance")||Trade==TEXT("bank")||Trade==TEXT("lounge")||
           Trade==TEXT("concert")||Trade==TEXT("study")||Trade==TEXT("report")||
           Trade==TEXT("jewel")||Trade==TEXT("pearl")||Trade==TEXT("theatre"))return 3+int32(Look%2u);
        if(Trade==TEXT("responder")||Trade==TEXT("rescue"))return 15;
    }
    if(PostId>=740000&&PostId<750000)return 3+int32(Look%2u);
    return 18+int32(Look%3u);
}

FString Isles::WorkMesh(int32 PostId,int32 WardNumber,const FServicePoint* Desk,const TSet<int32>* AvailableModels)
{
    const int32 Outfit=UniformFor(PostId,WardNumber,Desk);
    return ResidentPose::WithMesh(TEXT("Q12"),!AvailableModels||AvailableModels->Contains(Outfit)?Outfit:0);
}

int32 Isles::ChooseLodging(const FDirectory& Streets,const FSite& JobSite)
{
    // Pick a local home independently of the order of the address files.
    // Existing leases on older saves are retained by the caller.
    uint32 BestScore=0;
    int32 Selected=0;
    for(const auto& Address:Streets.Addresses)
    {
        if(Address.Ward!=JobSite.Ward||Address.Use!=TEXT("home"))continue;
        uint32 Score=uint32(Address.Code)*0x91e10da5u^uint32(JobSite.Code)*0xa24baed5u;
        Score=(Score^(Score>>16))*0x7feb352du;
        Score=(Score^(Score>>15))*0x846ca68bu;
        Score^=Score>>16;
        if(!Selected||Score>BestScore||(Score==BestScore&&Address.Code<Selected))
        {
            Selected=Address.Code;
            BestScore=Score;
        }
    }
    return Selected;
}

Isles::FActivityPose Isles::WorkDay(const FDuty& Role,const FSite& Post,const FSite& Unit,
    FWorkerView& Current,FLocalState& Local,double Seconds,bool Serving,bool Interrupted)
{
    // On the island one real second corresponds to 24 clock seconds.
    // A customer walking up to a clerk on a round makes them retrace their
    // steps. Neither the figure nor the interaction snaps across the desk.
    FActivityPose Result;
    Result.Ground=Post.Door;Result.Heading=Post.Facing;
    const double Delta=Seconds-Local.Clock;
    const bool Reset=Current.LastPose<0.||Delta<0.||Delta>180.;
    const double Stride=1.13+.057*double(Post.Code%5);
    const bool HasLobby=!Role.Lobby.Nodes.IsEmpty();
    const bool HasAisle=!Role.Floor.Nodes.IsEmpty();
    const double Hours=FMath::Fmod(Seconds/3600.,24.);
    const double SinceOpen=FMath::Fmod(24.+Hours-Unit.Opens,24.)*150.;
    const double SinceClose=FMath::Fmod(24.+Hours-Unit.Closes,24.)*150.;
    const double ToOpen=3600.-SinceOpen;
    const double TripSeconds=HasLobby?Role.Lobby.Length()/Stride:0.;
    const bool Trading=Unit.Open(Seconds)&&!Interrupted;
    const bool Leaving=!Trading&&!Interrupted&&SinceClose<TripSeconds+2.5;
    const bool Reporting=!Trading&&!Interrupted&&ToOpen<TripSeconds+3.;
    const uint32 Mix=uint32(Post.Code)*315337393u;
    const double Rotation=49.+double((Mix>>14)%37u);
    const double Phase=FMath::Fmod(Seconds/24.+double(Mix%641u),Rotation);
    const bool WindowBusy=Serving||Seconds<Current.HoldUntil;
    const bool Tour=HasAisle&&!WindowBusy&&Trading&&SinceOpen>8.;
    if(Serving)Current.HoldUntil=Seconds+129.;
    if(Reset)
    {
        Current.Travel=0.;Current.Trip=0;Current.ComingBack=false;
        if(Reporting||Leaving)
        {
            Current.Trip=1;Current.ComingBack=Reporting;
            Current.Travel=FMath::Clamp((Reporting?ToOpen:SinceClose)*Stride,0.,Role.Lobby.Length());
        }
        else if(Tour)
        {
            const double Full=Role.Floor.Length();
            const double Out=Phase*Stride;
            if(Out<2.*Full+2.7)
            {
                Current.Trip=2;
                Current.ComingBack=Out>Full+2.7;
                Current.Travel=FMath::Clamp(FMath::Min(Out,2.*Full+2.7-Out),0.,Full);
            }
        }
        Current.Yaw=Post.Facing;
    }
    const double Before=Current.Travel;
    const double Step=Stride*FMath::Clamp(Delta/24.,0.,6.);
    if((Leaving||Reporting)&&HasLobby&&Current.Trip==0)
    {
        Current.Trip=1;
        Current.Travel=Reporting?Role.Lobby.Length():0.;
        Current.ComingBack=Reporting;
    }
    if(Current.Trip==0&&Tour&&Phase<1.)
    {
        Current.Trip=2;Current.Travel=0.;Current.ComingBack=false;
    }
    if(Current.Trip!=0)
    {
        const bool VisitFloor=Current.Trip==2;
        const auto& Course=VisitFloor?Role.Floor:Role.Lobby;
        const double Reach=Course.Length();
        if(VisitFloor&&(!Tour||Phase*Stride>=Reach+2.7))Current.ComingBack=true;
        if(!VisitFloor&&(Trading||Reporting))Current.ComingBack=true;
        if(!Reset)Current.Travel=FMath::Clamp(Current.Travel+(Current.ComingBack?-Step:Step),0.,Reach);
        Course.Pose(Current.Travel,Result.Ground,Result.Heading);
        const double NearBy=Current.ComingBack?Current.Travel-.148:Current.Travel+.148;
        FVector Ahead=Result.Ground;
        double Bearing=0.;
        Course.Pose(FMath::Clamp(NearBy,0.,Reach),Ahead,Bearing);
        if(!Ahead.Equals(Result.Ground,.001))Result.Heading=(Ahead-Result.Ground).Rotation().Yaw;
        else if(Current.ComingBack)Result.Heading+=180.;
        Result.Clip=FMath::Abs(Before-Current.Travel)>.0001?ResidentPose::Walk:
            VisitFloor?ResidentPose::Reach:ResidentPose::Idle;
        if(Current.ComingBack&&Current.Travel<.002)
        {
            Current.Trip=0;Current.ComingBack=false;Result.Heading=Post.Facing;
        }
    }
    if(!Current.Trip)
    {
        const double MotionTime=FMath::Fmod(Seconds/24.+double(Mix%137u),23.);
        Result.Clip=WindowBusy?ResidentPose::Talk:MotionTime<2.47?ResidentPose::Reach:
            MotionTime>18.3&&Unit.Use==TEXT("works")?ResidentPose::Repair:ResidentPose::Idle;
    }
    Result.Active=(Trading||Leaving||Reporting)&&Local.HP>0;
    Result.Here=Trading&&Current.Travel<.46&&Local.HP>0;
    Local.Feet=Result.Ground;
    Local.Clock=Seconds;
    Local.State=Result.Active?(Result.Here?1:2):0;
    Current.LastPose=Seconds;
    return Result;
}
