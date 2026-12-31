// Degrees per second are integrated even outside the drawing radius. A
// rotating machine keeps its phase when the player changes vehicle or LOD.
void ARidgeIsland::UpdateMachinery(float Delta)
{
    const FVector Eye=Walker->GetActorLocation();
    const bool Underground=BelowStreet();
    const float Breeze=FMath::Max(0.f,float(Walker->Atmosphere.Speed));
    const auto Rim=CoastWheel::Sample(Walker->Lan.Playing?Walker->Lan.World.Time/24.:double(Hour)*150.);
    for(auto& Unit:Machinery)
    {
        // A wind rotor coasts down on calm days and in storm cutout.
        float Ratio=1.f;
        if(Unit.Mode==1)Ratio=Breeze>=25.f?0.f:FMath::Clamp((Breeze-2.4f)/8.6f,0.f,1.f);
        if(Unit.Mode==4)Ratio=FMath::Min(2.2f,Breeze/10.f);
        const float Demand=Unit.Rpm*Ratio;
        if(Unit.Mode==1)
            Unit.Drive=FMath::FInterpConstantTo(Unit.Drive,Demand,Delta,2.7f);
        else Unit.Drive=Demand;
        Unit.Angle=FMath::Fmod(Unit.Angle+6.*Delta*Unit.Drive,360.);
        bool Near=!Underground&&FVector::DistSquared(Eye,Unit.Pivot)<=Unit.ReachSquared;
        if(Unit.Mode==1&&Unit.Model<3000)
        {
            // The nacelle is in the 64 m skyline page at the blade pivot.
            const double DX=LastPage.X-64.*FMath::RoundToDouble(Unit.Pivot.X/6400.);
            const double DY=LastPage.Y-64.*FMath::RoundToDouble(Unit.Pivot.Y/6400.);
            Near=!Underground&&DX*DX+DY*DY<FMath::Square(LastPage.Z>85.?1640.:1050.);
        }
        if(Unit.Mode==5||Unit.Mode==6)
        {
            // Body and head use the same 32 metre cell and streaming
            // radius. The mount is quantised to cm before cell selection.
            const double CellX=32.*FMath::RoundToDouble(Unit.Pivot.X/3200.);
            const double CellY=32.*FMath::RoundToDouble(Unit.Pivot.Y/3200.);
            Near=!Underground&&FMath::Square(LastPage.X-CellX)+FMath::Square(LastPage.Y-CellY)<Unit.ReachSquared*.0001;
        }
        if(!Near)
        {
            if(Unit.Part.IsValid()&&Unit.Part->IsVisible())Unit.Part->SetVisibility(false);
            if(Unit.Beacon.IsValid()&&Unit.Beacon->IsVisible())Unit.Beacon->SetVisibility(false);
            continue;
        }
        if(!Unit.Part.IsValid()&&Unit.Model>=3000)
        {
            Unit.Part=MovingPart(Unit.Model);
            if(!Unit.Part.IsValid())continue;
        }
        if(!Unit.Part.IsValid())
        {
            const auto& Template=RollingStock.FindChecked(Unit.Model);
            FTile Module{};
            Module.Kind=Template.Kind;
            Module.Offset=Template.Offset;
            Module.Count=Template.Count;
            Load(Module,false);
            if(!Module.Parts.Num()||!Module.Parts[0].IsValid())continue;
            Unit.Part=Module.Parts[0];
            Unit.Part->SetWorldScale3D(FVector(Unit.Scale));
        }
        double Radians=FMath::DegreesToRadians(Unit.Angle);
        FVector WorldPivot=Unit.Pivot;
        FVector Axis=FVector::ForwardVector;
        if(Unit.Mode==2||Unit.Mode==4)Axis=FVector::UpVector;
        if(Unit.Mode==7||Unit.Mode==8)
        {
            // Re-entering a streamed street, loading a save and skipping a
            // train ride must all read the same island time on both dials.
            // The dials face local -Y, so +X points left to the viewer.
            Radians=-FMath::DegreesToRadians(double(Hour)*(Unit.Mode==7?30.:360.));
            Axis=FVector::RightVector;
        }
        if(Unit.Mode==9)
        {
            Radians=Rim.Angle;
            Axis=FVector::RightVector;
        }
        if(Unit.Mode==10)
        {
            const double Drop=Rim.Angle+Radians;
            WorldPivot+=Unit.Mount.RotateVector(Rim.Pin(Drop));
            Radians=Rim.Swing(Drop);
            Axis=FVector::RightVector;
        }
        if(Unit.Mode==3)
        {
            Radians=.164*FMath::Sin(Radians)+.055*FMath::Sin(3.*Radians+.92);
            Axis=FVector::RightVector;
        }
        FQuat RotationLocal(Axis,Radians);
        if(Unit.Mode==5||Unit.Mode==6)
        {
            // The fixed animal body includes the shoulder. The moving
            // part overlaps its neck at the pivot and includes both ears.
            const double PhaseSin=FMath::Sin(Radians);
            const double PhaseCos=FMath::Cos(Radians);
            double NodAngle,HeadTurn;
            if(Unit.Mode==5)
            {
                const bool Feeding=Unit.Model==22||Unit.Model==25||Unit.Model==26;
                NodAngle=Feeding?-.105+.102*PhaseSin+.013*FMath::Sin(6.*Radians):
                    .061+.139*PhaseSin+.044*FMath::Sin(3.*Radians+.983);
                HeadTurn=(Feeding?.097:.215)*PhaseCos+.034*FMath::Sin(3.*Radians);
            }
            else
            {
                // Low hens peck twice, then preen. The upright birds
                // turn when the others are down at the feed.
                const double Pulse=FMath::Square(FMath::Square(.5+.5*FMath::Cos(2.*Radians)));
                const bool Pecking=(Unit.Model&1)==0;
                NodAngle=Pecking?-.142+.354*Pulse+.027*PhaseSin:.093+.194*Pulse+.111*PhaseSin;
                HeadTurn=.276*PhaseSin+.09*FMath::Sin(4.*Radians+.613);
            }
            RotationLocal=FQuat(FVector::UpVector,HeadTurn)*FQuat(FVector::RightVector,NodAngle);
        }
        const FQuat FacingRotor=Unit.Mount*RotationLocal;
        Unit.Part->SetWorldLocationAndRotation(WorldPivot,FacingRotor,false,nullptr,ETeleportType::TeleportPhysics);
        // The hood faces local +X. Keep the light just outside its lens
        // and the roof struts, so the spot follows the visible rotation.
        if(Unit.Model>=3150&&Unit.Model<=3152)
        {
            const bool Lit=Hour<6.7f||Hour>=18.32f;
            if(Lit&&!Unit.Beacon.IsValid())
            {
                USpotLightComponent* BeamLight=NewObject<USpotLightComponent>(this);
                BeamLight->SetMobility(EComponentMobility::Movable);
                BeamLight->SetCastShadows(false);
                BeamLight->SetLightColor(Unit.Model==3150?FLinearColor(1.f,.76f,.46f):FLinearColor(.6f,.85f,1.f));
                BeamLight->SetIntensity(350000.f);
                BeamLight->SetAttenuationRadius(31700.f);
                BeamLight->SetInnerConeAngle(2.4f);
                BeamLight->SetOuterConeAngle(7.7f);
                BeamLight->SetVolumetricScatteringIntensity(2.8f);
                BeamLight->RegisterComponent();
                Unit.Beacon=BeamLight;
            }
            if(USpotLightComponent* Lantern=Unit.Beacon.Get())
            {
                if(Lantern->IsVisible()!=Lit)Lantern->SetVisibility(Lit);
                if(Lit)Lantern->SetWorldLocationAndRotation(WorldPivot+FacingRotor.RotateVector(FVector(233.,0.,0.)),
                    FacingRotor*FRotator(-4.8,0.,0.).Quaternion(),false,nullptr,ETeleportType::TeleportPhysics);
            }
        }
        if(!Unit.Part->IsVisible())Unit.Part->SetVisibility(true);
    }
}
