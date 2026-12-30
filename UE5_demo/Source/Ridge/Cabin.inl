// Classic cars ship as one mesh. Separate each front door on first use.
// Keep the source template intact for subsequent vehicle spawns.
void FLanwan::Swing(ARidgePawn& P,UProceduralMeshComponent* Body,IslandActions::FDoor& Door,int Side,double Open)
{
    if(!Body)return;
    if(!Door.Prepared&&Open>0.)
    {
        Door.Prepared=true;
        auto* Leaf=NewObject<UProceduralMeshComponent>(Body->GetOwner());
        Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        const FVector Pivot=IslandActions::FTransfer::Hinge(Side);
        Leaf->SetupAttachment(Body);
        Leaf->SetRelativeLocation(Pivot);
        Leaf->RegisterComponent();
        Door.Leaf=Leaf;
        for(int M:{9,19})
        {
            auto* Src=Body->GetProcMeshSection(M);
            if(!Src)continue;
            FProcMeshSection DoorSection,Fixed=*Src;
            Fixed.ProcIndexBuffer.Reset();
            TMap<uint32,uint32> Reindex;
            for(int K=0;K+2<Src->ProcIndexBuffer.Num();K+=3)
            {
                const auto* Tri=Src->ProcIndexBuffer.GetData()+K;
                FVector C=FVector::ZeroVector;
                for(int J=0;J<3;++J)C+=Src->ProcVertexBuffer[Tri[J]].Position/3.;
                if(C.Y*Side<70||C.X< -18||C.X>81||C.Z<31||C.Z>148)
                {Fixed.ProcIndexBuffer.Append(Tri,3);continue;}
                for(int J=0;J<3;++J)
                {
                    const uint32 Index=Tri[J];
                    if(!Reindex.Contains(Index))
                    {
                        auto V=Src->ProcVertexBuffer[Index];
                        V.Position-=Pivot;
                        DoorSection.SectionLocalBox+=V.Position;
                        Reindex.Add(Index,DoorSection.ProcVertexBuffer.Add(V));
                    }
                    DoorSection.ProcIndexBuffer.Add(Reindex.FindChecked(Index));
                }
            }
            if(!DoorSection.ProcIndexBuffer.IsEmpty())
            {
                Leaf->SetProcMeshSection(M,DoorSection);
                Leaf->SetMaterial(M,Body->GetMaterial(M));
                Body->SetProcMeshSection(M,Fixed);
            }
        }
    }
    if(auto* Leaf=Door.Leaf.Get())
    {
        Leaf->SetRelativeRotation(IslandActions::FTransfer::Rotation(Side,Open));
        if((Door.Last>.035)!=(Open>.035))
            CueAt(P,Open>.035?TEXT("Latch"):TEXT("Shut"),Leaf->GetComponentLocation()+FVector(0,0,86),.49f);
    }
    Door.Last=Open;
}

void FLanwan::Rider(ARidgePawn& P,FIslandTraveller& A,TSharedPtr<FPineClerk>& Person,
                    const FString& Skin,const FVector& At,double Yaw,double Phase,int Side,const FVector& Outside)
{
    if(Cabin.IsEmpty())return;
    const IslandActions::FTransfer Step(Phase,Side);
    if(!A.Gear)Swing(P,A.Vehicle.Get(),A.Leaves[Side>0],Side,Step.Open);
    const FVector Seat=At+FRotator(0,Yaw,0).RotateVector(FVector(10,Side*38,1));
    P.Island->StreetPose(Person,Skin,Step.At(Outside,Seat),Yaw-Side*89*(1-Step.Turn),
        Cabin.GetData(),Step.Frame,true);
}

