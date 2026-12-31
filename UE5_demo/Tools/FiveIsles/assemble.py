"""Join strictly matching, independently authored bakes into one install tree.
Use a new output folder. This step never overwrites a live game.
"""
from pathlib import Path
import sys
import shutil
import zlib
import struct
import hashlib

from atlas import catalog
def assemble(dest,sources):
    dest.mkdir(exist_ok=False,parents=True)
    files=[]
    counts={}
    for source in sources:
        for p in sorted(source.glob('*')):
            if not p.is_file():continue
            target=dest/p.name
            if target.exists():raise ValueError(f'duplicate {p.name}')
            if p.suffix=='.rdg':
                b=p.read_bytes()
                tag,n,crc=struct.unpack_from('<iiI',b)
                raw=zlib.decompress(b[12:])
                assert tag==18305 and len(raw)==n and zlib.crc32(raw)==crc,p
                if p.stem!='Terrain':
                    kind='default' if p.stem.endswith('Union') else 'classic' if p.stem.endswith('Classic') else 'all'
                    files.append((kind,p.name))
                    counts[kind]=counts.get(kind,0)+n
                else:
                    assert n==3073*3073*8
            shutil.copyfile(p,target)
            assert p.read_bytes()==target.read_bytes()
    for name in ('Terrain.rdg','Roads.rdg','Water.rdg','Districts.tsv','Outer.png','Roads.tsv'):assert (dest/name).is_file()
    assert counts['all']+max(counts.get('default',0),counts.get('classic',0))<=840*1024*1024
    catalog(dest,files)
    from register import consolidate
    consolidate(dest)
    print('data budget',counts)
    for f in sorted(dest.glob('*')):
        print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':assemble(Path(sys.argv[1]),[Path(p) for p in sys.argv[2:]])
