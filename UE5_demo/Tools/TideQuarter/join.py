"""Append a verified quarter to the independent Ridge development build."""
from pathlib import Path
import numpy as np,sys,struct,shutil
a,out,root,q=map(Path,sys.argv[1:])
src=root/'Source/Ridge'
data=root/'Content/RidgeData'
def rewrite(name,body):
 p=data/name
 tmp=p.with_suffix('.addition')
 tmp.write_bytes(body)
 tmp.replace(p)
original=(data/'Preview.bin').read_bytes()
coast=(a/'shore/coast.bin').read_bytes()
assert original.endswith(coast)
mat,n,m=struct.unpack_from('<iii',coast)
assert mat==2
rewrite('Preview.bin',original[:-len(coast)]+coast[12+44*n+4*m:]+(q/'quarter.bin').read_bytes())
rewrite('Salt.png',(q/'Salt.png').read_bytes())
rewrite('Cleared.bin',np.maximum(np.fromfile(data/'Cleared.bin','u1'),np.fromfile(q/'row.u8','u1')).tobytes())
p=src/'Ridge.cpp'
t=p.read_text()
assert t.count('FMemoryReader Reader132(Data132);')==2
t=t.replace('FMemoryReader Reader132(Data132);','''TArray<uint8> SaltData48;
                verify(FFileHelper::LoadFileToArray(SaltData48,*(SiteRoot/TEXT("Salt.png"))));
                auto* Stucco48=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanwan/M_LanScan.M_LanScan")),Island.Get());
                Stucco48->SetTextureParameterValue(TEXT("Albedo"),FImageUtils::ImportBufferAsTexture2D(SaltData48));
                FMemoryReader Reader132(Data132);''')
t=t.replace('if(Mat132==51)','if(Mat132==52)Mesh132->SetMaterial(0,Stucco48);else if(Mat132==51)')
t=t.replace('Index+ViewOffset132>=40&&Index+ViewOffset132<46','Index+ViewOffset132>=140&&Index+ViewOffset132<146')
p.write_text(t)
# Shop walk shares the existing weather state and visitor pose data.
p=src/'Resort.inl'
t=p.read_text().replace('const bool Bath48=Sun48','const bool Row48=J48>=22;\n        const bool Bath48=!Row48&&Sun48').replace('!Bath48&&Mix48%3==0','!Bath48&&(Row48||Mix48%3==0)').replace('-421.,0.','Row48?0.:-421.,0.')
p.write_text(t.replace('103.85,-36,0','60.85,-36,-6.0'))
with (out/'Beds48.inl').open('a') as fp:
 for i,y in enumerate([931,941,955,971,982,998,1016,1030,1048,1060]):
    print('{%d,%d,400,90},'%(256500+(i%3)*77,y*100),file=fp)
with (out/'Shots132.inl').open('a') as fp,(out/'views.tsv').open('a') as log:
 for i,(name,x,y,angle,pitch,hour) in enumerate([('盐湾南街',2566,978,115,5,14),('旅店小巷',2566,944,-129,10,11),('盐蚀墙面',2563,939,155,3,15),('海滩回望',2589,950,158,6,10),('沙丘小径',2572,993,18,-7,11),('街口',2544,948,5,4,14),('晒台',2566,1021,-121,12,16),('海边长街',2566,1060,-104,3,14),('浴场',2590,940,177,-15,14)],37):
    print('{%s,%s,5.73,%s,%s,%s,0,0},'%(x,y,angle,pitch,hour),file=fp)
    print(i,name,x,y,5.73,angle,pitch,hour,0,sep='\t',file=log)
for name in ('Shots132.inl','Beds48.inl'):shutil.copyfile(out/name,src/name)
