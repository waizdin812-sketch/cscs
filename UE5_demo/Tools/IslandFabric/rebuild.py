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
    parser.add_argument('--streets',type=Path,help='Reserved bays, grade sections and daily traffic prepared for this layout')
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
    extra=[args.streets] if args.streets else []
    for script,params in [('build.py',[base,args.lots,layer,args.mask,args.font,*extra]),
                          ('workplaces.py',[args.data,layer]),
                          ('tenements.py',[args.data,layer]),
                          ('../IslandBorough/districts.py',[args.data,layer]),
                          ('../IslandPeople/staff.py',[args.data/'Citizens',layer]),
                          ('validate.py',[base,layer]),
                          ('patina.py',[layer]),
                          ('names.py',[layer,layer]),
                          ('eerie.py',[args.out/'Citizens']),
                          ('samples.py',[args.out/'Art/Fabric']),
                          ('forest_samples.py',[args.out/'Art/Fabric',args.font]),
                          ('displays.py',[args.out/'Art/Fabric/LW_Displays.png',args.font])]:
        subprocess.run([sys.executable,'-Bu',str(source/script),*params],check=True)
    shutil.copyfile(layer/'LW_Courts.png',args.out/'Art/Fabric/LW_Courts.png')
    if args.streets:
        import struct,zlib
        stream=(args.streets/'Services.rdg').read_bytes()
        header=zlib.decompress(stream[4:])
        assert struct.unpack_from('<I',stream)[0]==len(header)
        # Keep the same address order and collision field used by the trip solver.
        pages=(layer/'Office.bin',layer/'Homes.bin',layer/'Route.bin',args.data/'Lanwan/PoliceRoads.bin')
        assert struct.unpack_from('<4I',header,16)==tuple(zlib.crc32(p.read_bytes()) for p in pages)
        for asset in ('Services.rdg','Fleet.rdg','stalls.tsv','sections.tsv','fronts.tsv','roadworks.tsv',
                      'itineraries.tsv','roads.tsv','traffic.json','access.tsv'):
            shutil.copyfile(args.streets/asset,layer/asset)
if __name__=='__main__':rebuild()
