static bool CutPane(FProcMeshSection& Mesh,FVector Centre,FVector Normal)
{
    if(FMath::Abs(Normal.Z)>.5||Mesh.SectionLocalBox.ComputeSquaredDistanceToPoint(Centre)>200.*200.)return false;
    const FVector Side=(Normal^FVector::UpVector).GetSafeNormal();
    const FVector Axes[]={Side,-Side,FVector::UpVector,-FVector::UpVector,Normal,-Normal};
    const double Limits[]={80,80,111,111,12,12};
    TArray<uint32> Result;bool Changed=false;
    auto& V=Mesh.ProcVertexBuffer;auto& Ids=Mesh.ProcIndexBuffer;
    for(int I=0;I<Ids.Num();I+=3)
    {
        TArray<uint32,TInlineAllocator<12>> Polygon={Ids[I],Ids[I+1],Ids[I+2]};
        int Base=Result.Num(),Count=V.Num();
        for(int A=0;A<6&&Polygon.Num();++A)
        {
            TArray<uint32,TInlineAllocator<12>> Inside,Outside;
            auto Distance=[&](uint32 J){return ((V[J].Position-Centre)|Axes[A])-Limits[A];};
            uint32 Prev=Polygon.Last();
            for(uint32 Next:Polygon)
            {
                double L=Distance(Prev),R=Distance(Next);
                if((L>0)!=(R>0))
                {
                    FProcMeshVertex W=V[Prev];double Alpha=L/(L-R);
                    W.Position=FMath::Lerp(W.Position,V[Next].Position,Alpha);
                    W.UV0=FMath::Lerp(W.UV0,V[Next].UV0,Alpha);
                    int Index=V.Add(W);Inside.Add(Index);Outside.Add(Index);
                }
                (R>0?Outside:Inside).Add(Next);Prev=Next;
            }
            for(int K=2;K<Outside.Num();++K)
            {
                auto P=Outside[0],Q=Outside[K-1],R=Outside[K];
                if(((V[Q].Position-V[P].Position)^(V[R].Position-V[P].Position)).SizeSquared()>.001)
                {Result.Add(P);Result.Add(Q);Result.Add(R);}
            }
            Polygon=MoveTemp(Inside);
        }
        if(Polygon.Num()>=3)Changed=true;
        else
        {
            V.SetNum(Count,EAllowShrinking::No);Result.SetNum(Base,EAllowShrinking::No);
            Result.Append(Ids.GetData()+I,3);
        }
    }
    if(Changed)Ids=MoveTemp(Result);
    return Changed;
}
bool ARidgeIsland::BreakWindow(const FHitResult& Hit)
{
    auto* Part=Cast<UProceduralMeshComponent>(Hit.GetComponent());
    if(!Part||Part->GetOwner()!=this||Hit.FaceIndex<0)return false;
    int Section=-1;auto* Material=Part->GetMaterialFromCollisionFaceIndex(Hit.FaceIndex,Section);
    if(!Material||!Surfaces.IsValidIndex(19))return false;
    if(Material!=Surfaces[11]&&Material!=Surfaces[18]&&Material!=Surfaces[19]&&
       Material!=IslandFinishes.FindRef(IslandRooms::ClearGlass).Get())return false;
    auto* Mesh=Part->GetProcMeshSection(Section);if(!Mesh)return false;
    FProcMeshSection Copy=*Mesh;
    if(!CutPane(Copy,Hit.ImpactPoint,Hit.ImpactNormal))return false;
    Part->SetProcMeshSection(Section,Copy);
    Shattered.Emplace(Hit.ImpactPoint,Hit.ImpactNormal);return true;
}
