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
    const FQuat Level=FRotator(0,Yaw,0).Quaternion();
    const FQuat Frame=A.Gear&&A.Vehicle.IsValid()?A.Vehicle->GetComponentQuat():Level;
    const FVector Seat=At+Frame.RotateVector(FVector(10.,Side*38.,1.+(A.Gear?A.Gear->SeatLift:0.f)));
    FQuat Slope=FQuat::Slerp(FQuat::Identity,Frame*Level.Inverse(),FMath::SmoothStep(.35,.94,Phase));
    FVector Root=Step.At(Outside,Seat);
    int32 ClipFrame=Step.Frame;
    if(Side<0&&A.Gear&&A.Gear->Touring&&Phase<1.)
    {
        const int32 BodyStyle=A.Gear->DriverStyle;
        const double Lean=IslandActions::FDriverDoor::Lean(Step,BodyStyle);
        if(Lean>0.)Slope=FQuat(Level.RotateVector(FVector::ForwardVector),-Lean)*Slope;
        const FVector Delta=IslandActions::FDriverDoor::Feet(Step,Level.UnrotateVector(Outside-At),
            A.Gear->DriverHinge,BodyStyle);
        Root=At+Level.RotateVector(Delta)+(Seat-At)*Step.Slide;
        ClipFrame=IslandActions::FDriverDoor::Sample(Step);
    }
    P.Island->StreetPose(Person,Skin,Root,Yaw-Side*89*(1-Step.Turn),
        Cabin.GetData(),ClipFrame,true,0.f,142.7f,0,nullptr,false,&Slope);
}

