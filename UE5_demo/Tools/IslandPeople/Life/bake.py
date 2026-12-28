"""Bake the resident action, clothing, venue and audio supplements in isolation.

Only the output directory is created. Inspect its RidgeData tree before
installing. The basic game, resident rigs and map(s) are read-only inputs.
"""
from argparse import ArgumentParser
from pathlib import Path
import os, sys, shutil, subprocess, struct

def main():
    here=Path(__file__).resolve().parent
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('stage',type=Path,help='fresh output directory')
    parser.add_argument('--project',type=Path,default=here.parents[2])
    parser.add_argument('--tools',type=Path,help='UE5_demo/Tools')
    parser.add_argument('--font',type=Path,help='path to NotoSansSC.ttf')
    parser.add_argument('--classic',type=Path,help='RidgeData for an installed 8132 map')
    parser.add_argument('--compiled',type=Path,help='IslandFabric/compiled for 8133')
    parser.add_argument('--fabric',type=Path,help='matching 8133 RidgeData')
    args=parser.parse_args()
    project=args.project.resolve()
    tools=args.tools or project/'Tools'
    data=project/'Content/RidgeData'
    classic=args.classic
    if not classic and (data/'Union/Fabric.rdg').exists():
        with (data/'Union/Fabric.rdg').open('rb') as src:
            if struct.unpack('<i',src.read(4))[0]==8132:classic=data
    fabric=args.fabric or data
    if args.fabric and not args.compiled:parser.error('--fabric requires --compiled')
    if not classic and not args.compiled:parser.error('Provide a classic map or the compiled directory for 8133.')
    font=args.font or project.parent/'assets/ui/NotoSansSC.ttf'
    assert font.is_file() and (tools/'IslandPeople/staff.py').is_file()
    citizens=data/'Citizens'
    stage=args.stage.resolve()
    stage.mkdir(parents=True,exist_ok=False)
    out=stage/'RidgeData'
    dest=out/'Citizens'
    dest.mkdir(parents=True)
    raw=stage/'Patterns'
    raw.mkdir()
    env=os.environ.copy()
    paths=[tools/'IslandPeople',tools/'IslandBorough',tools/'IslandFabric']
    env['PYTHONPATH']=os.pathsep.join([str(p) for p in paths]+[env.get('PYTHONPATH','')])
    def run(tool,*values):
        subprocess.run([sys.executable,'-B','-u',here/tool,*values],env=env,check=True)
    run(tools/'IslandPeople/staff.py',citizens,raw)
    for f in raw.glob('*.bin'):shutil.copyfile(f,dest/f.name)
    run('restwear.py',citizens,raw)
    run('loungewear.py',citizens,raw,dest)
    run('thread.py',citizens,dest,dest)
    run('restmotion.py',citizens,dest)
    run('lunch.py',citizens,dest)
    run('house_sounds.py',dest)
    run('CafeScreen.py',font,dest)
    run('LifeMedia.py',project,font,out)
    if classic:run('flatkit.py',classic,dest,stage/'Clearance')
    if args.compiled:
        run('bedrooms.py',args.compiled,dest,fabric)
        run('leisure.py',args.compiled,fabric,dest)
    print('Review',out,'before installing')
if __name__=='__main__':main()
