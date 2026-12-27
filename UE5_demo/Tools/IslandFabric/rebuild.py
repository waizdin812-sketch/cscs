"""Bake the Union add-on and validate it in a fresh output directory."""
import argparse,sys,subprocess
from pathlib import Path
from zipfile import ZipFile
import shutil

def rebuild():
    source=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path,help='Ridge/Content/RidgeData')
    parser.add_argument('out',type=Path,help='new staging directory')
    parser.add_argument('font',type=Path,help='NotoSansSC.ttf')
    parser.add_argument('--lots',type=Path,default=source/'lots.json')
    parser.add_argument('--mask',type=Path,default=source/'Tide_R.png')
    args=parser.parse_args()
    base=args.out/'base'
    layer=args.out/'compiled'
    for p in [args.data/'Union/Map00.rdg',args.data/'Lanwan/Doors.tsv',args.font,args.mask,args.lots]:
        if not p.is_file():parser.error('missing '+str(p))
    args.out.mkdir(parents=True,exist_ok=False)
    # Use the pre-expansion cost field even when regenerating from the installed game.
    base.mkdir()
    (base/'Union').symlink_to((args.data/'Union').resolve(),target_is_directory=True)
    with ZipFile(source/'initial.zip') as archive:
        for name in ('Route.bin','Navigator/Roof.bin','Relief/Blocks.bin','Chart.png'):
            dst=base/'Lanwan'/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(archive.read(name))
    shutil.copyfile(args.data/'Lanwan/Doors.tsv',base/'Lanwan/Doors.tsv')
    for script,params in [('build.py',[base,args.lots,layer,args.mask,args.font]),
                          ('validate.py',[base,layer]),
                          ('patina.py',[layer]),
                          ('names.py',[layer,layer]),
                          ('eerie.py',[args.out/'Citizens']),
                          ('samples.py',[args.out/'Art/Fabric']),
                          ('displays.py',[args.out/'Art/Fabric/LW_Displays.png',args.font])]:
        subprocess.run([sys.executable,'-Bu',str(source/script),*params],check=True)
    shutil.copyfile(layer/'LW_Courts.png',args.out/'Art/Fabric/LW_Courts.png')
if __name__=='__main__':rebuild()
