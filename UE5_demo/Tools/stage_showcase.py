"""Configure an isolated Ridge copy for the motion review take."""
from pathlib import Path
p=Path('scene/Ridge/Source/Ridge')
assert not (p.parents[1]/'Content/Sentry').exists()
def edit(file,a,b):
    path=p/file
    text=path.read_text()
    assert text.count(a)==1,a
    path.write_text(text.replace(a,b))
edit('Sentry.h','bool Waiting=false;', 'bool Waiting=false;\n    void Review(int Frame);')
with (p/'Sentry.cpp').open('a') as f:
    f.write("""
void ARidgeSentry::Review(int Frame)
{
    Silhouette->SetVisibility(false);
    Silhouette->SetCastShadow(false);
    Body->SetVisibility(true);
    Body->SetCastShadow(true);
    Body->SetPosition(Frame/30.f,false);
    if(Frame>=208 && Frame<268) StepTo(GetActorLocation()+FVector(0,100,0),68,1.f/30);
    const bool Shot=Frame==58 || Frame==83 || Frame==174;
    if(Frame==0)
    {
        auto* Fill=NewObject<UPointLightComponent>(this);
        Fill->SetMobility(EComponentMobility::Movable);
        Fill->SetCastShadows(false);
        Fill->SetIntensityUnits(ELightUnits::Lumens);
        Fill->SetAttenuationRadius(490);
        Fill->SetLightColor(FLinearColor(1,.92,.82));
        Fill->SetIntensity(365);
        Fill->SetupAttachment(Capsule);
        Fill->SetRelativeLocation(FVector(166,117,155));
        Fill->RegisterComponent();
        Flash->AttachToComponent(Body,FAttachmentTransformRules::SnapToTargetNotIncludingScale,TEXT("muzzle"));
        Flame->AttachToComponent(Body,FAttachmentTransformRules::SnapToTargetNotIncludingScale,TEXT("muzzle"));
    }
    Flash->SetIntensity(Shot?1250:0);
    Flame->SetVisibility(Shot);
}
""")
edit('Ridge.cpp','Frame>=345','Frame>=450')
edit('Ridge.cpp','Point(93,73,132)','Point(88,-62,150)')
edit('Ridge.cpp','345,-274,113','455,-277,139')
edit('Ridge.cpp','SetFieldOfView(58)','SetFieldOfView(60)')
file=p/'Ridge.cpp'
a=file.read_text()
edit('Ridge.cpp',a[a.index('Sentry->Waiting=false;'):a.index('\n    }',a.index('Sentry->Waiting=false;'))],'Sentry->Review(Frame);')
script=Path('scene/Ridge/Tools/import_sentry.py')
script.write_text(script.read_text().replace('362/30','449/30'))
