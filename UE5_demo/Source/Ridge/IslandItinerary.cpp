#include "IslandItinerary.h"
#include "Algo/Reverse.h"
#include "Misc/FileHelper.h"

namespace Isles
{
    namespace
    {
        constexpr int32 OldWidth=4096;
        using V2=FVector2D;
        constexpr int32 PortCount=UE_ARRAY_COUNT(Ports);
        int32 CentreKey(V2 Cm)
        {
            const int32 I=FMath::FloorToInt32(Cm.X*.01+1024.),J=FMath::FloorToInt32(Cm.Y*.01+1024.);
            return I>=0&&J>=0&&I<OldWidth&&J<OldWidth?I+J*OldWidth:INDEX_NONE;
        }
        V2 Landing(int32 Number){return V2(Ports[Number].Deck)*100.;}
        int32 WalkingEstimate(V2 Delta)
        {
            const double A=FMath::Abs(Delta.X),B=FMath::Abs(Delta.Y);
            return int32(.10*FMath::Max(A,B)+.04*FMath::Min(A,B));
        }
    }

    int32 Pier(const FVector& Cm,double Reach)
    {
        for(int32 J=0;J<PortCount;++J)
        {
            const FVector Offset=Cm*.01-Ports[J].Deck;
            if(FMath::Abs(Offset.Z)<3.25&&Offset.SizeSquared2D()<FMath::Square(Reach))return J;
        }
        return INDEX_NONE;
    }
    int32 Sailing(V2 FromCm,V2 ToCm)
    {
        for(int32 J=0;J<int32(UE_ARRAY_COUNT(Boats));++J)
        {
            const auto& Ship=Boats[J];
            for(int32 U:{Ship.From,Ship.To})
                if((FromCm-Landing(U)).SizeSquared()<700.*700.&&
                    (ToCm-Landing(Ship.Other(U))).SizeSquared()<700.*700.)return J;
        }
        return INDEX_NONE;
    }
    int32 FNetwork::Key(V2 Cm)
    {
        const int32 X=FMath::RoundToInt32((Cm.X*.01-Origin)/Pitch);
        const int32 Y=FMath::RoundToInt32((Cm.Y*.01-Origin)/Pitch);
        return X>0&&X<Edge-1&&Y>0&&Y<Edge-1?X+Y*Edge:INDEX_NONE;
    }
    V2 FNetwork::Point(int32 Index)
    {
        return V2(Origin+Index%Edge*Pitch,Origin+Index/Edge*Pitch)*100.;
    }

    bool FNetwork::Build(const FWorld& Land,const TArray<uint8>& Streets)
    {
        if(!Land.Active()||Streets.Num()!=OldWidth*OldWidth)return false;
        Walk.SetNumUninitialized(Edge*Edge);
        Centre.Init(false,Walk.Num());
        for(int32 K=0;K<Walk.Num();++K)Walk[K]=Land.Cells[K].Cost;
        // A road following the old shore can be narrower than one coarse
        // cell. Use the entrances' fine grid, including the installed deck
        // and corrected curbs. Never interpolate across a channel.
        constexpr int32 Base=(-1024-Origin)/Pitch;
        for(int32 J=0;J<OldWidth/Pitch;++J)for(int32 I=0;I<OldWidth/Pitch;++I)
        {
            const int32 K=Base+I+(Base+J)*Edge;
            uint8 Best=255;
            for(int32 Y=0;Y<Pitch;++Y)for(int32 X=0;X<Pitch;++X)
            {
                const int32 Index=I*Pitch+X+(J*Pitch+Y)*OldWidth;
                if(Streets[Index])Best=FMath::Min(Best,Streets[Index]);
            }
            if(Best<255){Centre[K]=true;Walk[K]=Best;}
        }
        // Sample the actual bridge centreline and platform grades. Avoid
        // cutting through the corner of e.g. a rock face on a hairpin.
        auto Paint=[this](V2 Where)
        {
            int32 K=Key(Where);
            if(K<0)return;
            Walk[K]=1;
            Centre[K]=false;
        };
        TArray<FString> Rows;
        if(!FFileHelper::LoadFileToStringArray(Rows,*(Root()/TEXT("Roads.tsv"))))return false;
        FString Previous;
        V2 Last(0.,0.);
        for(const FString& Record:Rows)
        {
            TArray<FString> Fields;
            if(Record.ParseIntoArrayWS(Fields)!=5)return false;
            const V2 To(FCString::Atod(*Fields[1])*100.,FCString::Atod(*Fields[2])*100.);
            if(To.ContainsNaN()||Key(To)<0)return false;
            if(Fields[0]==Previous)
            {
                const V2 Direction=(To-Last).GetSafeNormal();
                const V2 Lateral(-Direction.Y,Direction.X);
                const double Width=FCString::Atod(*Fields[4])*40.;
                for(int32 Q=0;Q<6;++Q)
                {
                    const auto Mark=FMath::Lerp(Last,To,Q/6.);
                    Paint(Mark);
                    Paint(Mark+Lateral*Width);
                    Paint(Mark-Lateral*Width);
                }
            }
            Paint(To);
            Previous=Fields[0];Last=To;
        }
        // Outdoor footprints are optional for saves made during the survey.
        TArray<uint8> Parcels;
        const FString Source=Root()/TEXT("Lots.bin");
        if(FPaths::FileExists(Source))
        {
            if(!Inflate(Source,Parcels,Walk.Num())||Parcels.Num()!=Walk.Num())return false;
            for(int32 J=0;J<Walk.Num();++J)
                if(Parcels[J]!=255){Walk[J]=Parcels[J];Centre[J]=false;}
        }
        for(int32 J=0;J<PortCount;++J)
        {
            const V2 Quay=Landing(J);
            const int32 K=Key(Quay);
            if(!Walk.IsValidIndex(K))return false;
            Quays.Add(K,J);
            Landings.Emplace(K,J);
            const V2 Direction=V2(1.,0.).GetRotated(Ports[J].Yaw);
            for(int32 Step=0;Step<15;++Step)
                Paint(Quay-Direction*(Step*100.));
        }
        // Trace the actual walkable component from the naval landing. An
        // unintended road or shallow-water braid must fail installation.
        Airfield.Init(false,Walk.Num());
        if(Land.Wards.Num()>=51)
        {
            TArray<int32> Next{Landings[8].X};
            Airfield[Next[0]]=true;
            for(int32 J=0;J<Next.Num();++J)
            {
                const int32 K=Next[J];
                for(int32 Step:{-1,1,-Edge,Edge})
                {
                    const int32 Q=K+Step;
                    if(!Walk.IsValidIndex(Q)||Airfield[Q]||!Walk[Q])continue;
                    if(FMath::Abs(Q%Edge-K%Edge)>1)continue;
                    if(Q==Landings[7].X||Next.Num()>220000)return false;
                    Airfield[Q]=true;Next.Add(Q);
                }
            }
            if(!Airfield[Key(V2(Land.Wards[50].Pin)*100.)])return false;
        }
        return true;
    }
    bool FNetwork::SeaTransfer(V2 Begin,V2 Finish) const
    {
        const int32 Start=Nearest(Begin),End=Nearest(Finish);
        return Start>=0&&End>=0&&Airfield[Start]!=Airfield[End];
    }
    int32 FNetwork::Nearest(V2 Where) const
    {
        const int32 K=Key(Where);
        if(K<0)return INDEX_NONE;
        int32 Result=INDEX_NONE;
        double Score=FMath::Square(2200.);
        for(int32 J=-5;J<=5;++J)for(int32 I=-5;I<=5;++I)
        {
            const int32 L=K+I+J*Edge;
            if(!Walk.IsValidIndex(L)||!Walk[L])continue;
            const double Dist=(Point(L)-Where).SizeSquared();
            if(Dist<Score){Score=Dist;Result=L;}
        }
        return Result;
    }
    TArray<V2> FNetwork::Plan(const TArray<uint8>& Streets,V2 Begin,V2 Finish,double Clock,bool Driving,FFinePath Fine,bool LandOnly) const
    {
        if(Walk.IsEmpty())return Fine(Streets,Begin,Finish);
        const int32 Source=Nearest(Begin),Goal=Nearest(Finish);
        if(Source<0||Goal<0)return {};
        const bool NeedsLaunch=Airfield[Source]!=Airfield[Goal];
        if(NeedsLaunch&&Driving)return {};
        const bool LaunchOnly=NeedsLaunch&&LandOnly;
        if(NeedsLaunch)LandOnly=false;
        auto OldShore=[&](int32 Index)
        {
            const int32* Port=Quays.Find(Index);
            return Centre[Index]||(Port&&(*Port==0||*Port==3));
        };
        const bool LocalStart=OldShore(Source);
        const bool LocalEnd=OldShore(Goal);
        if(LocalStart&&LocalEnd&&CentreKey(Begin)>=0&&CentreKey(Finish)>=0)
        {
            auto Short=Fine(Streets,Begin,Finish);
            if(!Short.IsEmpty())return Short;
        }
        // Time-dependent A*. Travel is measured in decimetres of equivalent
        // effort. The lower bound treats the next ferry as immediately
        // available, so waiting cannot make it overestimate a sea shortcut.
        const int32 UnitsPerMinute=Driving?340:104;
        const V2 Destination=Point(Goal);
        int32 Lower[PortCount];
        for(int32 J=0;J<PortCount;++J)Lower[J]=WalkingEstimate(Destination-Landing(J));
        for(int32 Step=0;!LandOnly&&Step<PortCount;++Step)
        {
            for(const auto& Line:Boats)
            {
                if(Driving&&!Line.Cars())continue;
                for(int32 A:{Line.From,Line.To})
                    Lower[A]=FMath::Min(Lower[A],UnitsPerMinute*Line.Minutes+Lower[Line.Other(A)]);
            }
            for(int32 A=0;A<PortCount;++A)for(int32 B=0;B<PortCount;++B)
                Lower[A]=FMath::Min(Lower[A],Lower[B]+WalkingEstimate(Landing(B)-Landing(A)));
        }
        auto Estimate=[&](int32 K)
        {
            const V2 From=Point(K);
            int32 D=WalkingEstimate(Destination-From);
            for(int32 I=0;!LandOnly&&I<PortCount;++I)
                if(Lower[I]<D&&(!Driving||Ports[I].Vehicle))D=FMath::Min(D,Lower[I]+WalkingEstimate(Landing(I)-From));
            return D;
        };
        struct FItem { int32 Index, Score, Distance; };
        auto Less=[](const FItem& A,const FItem& B)
        {
            return A.Score<B.Score||(A.Score==B.Score&&A.Distance>B.Distance);
        };
        struct FCost { int32 Distance=MAX_int32,Previous=INDEX_NONE; };
        struct FPage { FCost Cells[64*64]; };
        constexpr int32 Spans=(Edge+63)/64;
        TArray<TUniquePtr<FPage>> Pages;
        Pages.SetNum(Spans*Spans);
        auto Node=[&](int32 K)->FCost&
        {
            const int32 X=K%Edge,Y=K/Edge;
            auto& Page=Pages[(X>>6)+(Y>>6)*Spans];
            if(!Page)Page=MakeUnique<FPage>();
            return Page->Cells[(X&63)+(Y&63)*64];
        };
        TArray<FItem> Open;
        Open.HeapPush(FItem{Source,Estimate(Source),0},Less);
        Node(Source).Distance=0;
        while(!Open.IsEmpty())
        {
            FItem Item;
            Open.HeapPop(Item,Less,EAllowShrinking::No);
            const int32 K=Item.Index;
            if(Item.Distance!=Node(K).Distance)continue;
            if(K==Goal)break;
            auto Try=[&](int32 To,int32 Added)
            {
                const int32 New=Item.Distance+Added;
                FCost& State=Node(To);
                if(State.Distance<=New)return;
                State={New,K};
                Open.HeapPush(FItem{To,New+Estimate(To),New},Less);
            };
            if(const int32* Port=LandOnly?nullptr:Quays.Find(K))
            {
                const int32 Minutes=FMath::CeilToInt32(FMath::Fmod(Clock,86400.)/60.+double(Item.Distance)/UnitsPerMinute);
                for(const FFerry& Line:Boats)
                {
                    if(Line.From!=*Port&&Line.To!=*Port)continue;
                    if(LaunchOnly&&Line.To!=8)continue;
                    if((LocalStart||CentreKey(Begin)>=0)&&(LocalEnd||Goal==Landings[1].X))continue;
                    if(Driving&&!Line.Cars())continue;
                    const int32 Delay=Line.Wait(*Port,Minutes+1,Line.Cars()&&*Port==Line.To);
                    Try(Landings[Line.Other(*Port)].X,(Delay+Line.Minutes+2)*UnitsPerMinute);
                }
            }
            for(int32 J=-1;J<=1;++J)for(int32 I=-1;I<=1;++I)
            {
                if((!I&&!J)||K%Edge+I<0||K%Edge+I>=Edge)continue;
                const int32 L=K+I+J*Edge;
                if(!Walk.IsValidIndex(L)||!Walk[L])continue;
                if(I&&J&&(!Walk[K+I]||!Walk[K+J*Edge]))continue;
                const int32 Effort=Driving&&Walk[L]>=4?12:Walk[L];
                Try(L,(I&&J?14:10)*Pitch*Effort);
            }
        }
        if(Node(Goal).Distance==MAX_int32)return {};
        TArray<int32> Steps;
        for(int32 K=Goal;K!=INDEX_NONE;K=Node(K).Previous)Steps.Add(K);
        Algo::Reverse(Steps);
        Pages.Reset();
        TArray<V2> Route;
        auto Pin=[&](int32 K)
        {
            if(const int32* Quay=Quays.Find(K))return Landing(*Quay);
            return Point(K);
        };
        auto Join=[&](V2 To)
        {
            const V2 From=Route.IsEmpty()?Begin:Route.Last();
            const double Length=(To-From).Size();
            if(Length>2500.||Length<.01){Route.Add(To);return;}
            const int32 Count=FMath::Max(1,FMath::CeilToInt32(Length/134.));
            for(int32 I=1;I<=Count;++I)Route.Add(FMath::Lerp(From,To,double(I)/Count));
        };
        for(int32 I=0;I<Steps.Num();++I)
        {
            if(Centre[Steps[I]])
            {
                int32 End=I;
                while(End+1<Steps.Num()&&Centre[Steps[End+1]])++End;
                if(End-I>=3||I==0||End==Steps.Num()-1)
                {
                    auto Part=Fine(Streets,I==0?Begin:Pin(Steps[I]),End==Steps.Num()-1?Finish:Pin(Steps[End]));
                    if(!Part.IsEmpty())
                    {
                        Join(Part[0]);
                        if(Part.Num()>1)Route.Append(Part.GetData()+1,Part.Num()-1);
                        I=End;
                        continue;
                    }
                }
                for(;I<End;++I)Join(Pin(Steps[I]));
            }
            Join(Pin(Steps[I]));
        }
        if(!Centre[Goal]&&(Finish-Point(Goal)).SizeSquared()<300.*300.)Join(Finish);
        return Route;
    }
}

