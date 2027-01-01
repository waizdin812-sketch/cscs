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

def validate_pages(data,path,moving):
    # Mirror ReadCoastObjects' structural checks while the filename and
    # producer are still known. A duplicate moving model used to prevent
    # every island from loading, even for an unrelated shop on another coast.
    parts,pages=struct.unpack_from('<ii',data)
    assert 1<=parts<=600000 and 1<=pages<=195000,(path,parts,pages)
    pos=8
    for _ in range(parts):
        nv,ni=struct.unpack_from('<ii',data,pos)
        assert 3<=nv<=2500000 and ni>=3 and ni%3==0,(path,nv,ni)
        pos+=8+44*nv+4*ni
    for _ in range(pages):
        kind,_,_,key,count=struct.unpack_from('<5i',data,pos)
        assert 0<=kind<=20 and kind not in (9,19) and 0<count<=250000,(path,kind,count)
        if kind==20:
            assert 0<key<=65535 and key not in moving,('moving model',key,path,moving.get(key))
            moving[key]=path.name
        elif kind==12:assert count>1,(path,key)
        pos+=20+88*count
    assert pos==len(data),(path,pos,len(data))
def budget(counts):
    common=counts.get('all',0)
    for edition in ('default','classic'):
        size=common+counts.get(edition,0)
        if size>840*1024*1024:
            raise ValueError(('resident coast data',edition,size))

def assemble(dest,sources,*,packed=None,report=None):
    if packed is not None and (report is None or packed==dest or packed.exists()):
        raise ValueError('use a fresh output and a verification folder')
    dest.mkdir(exist_ok=False,parents=True)
    files=[]
    counts={}
    moving={}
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
                    validate_pages(raw,p,moving)
                    kind='default' if p.stem.endswith('Union') else 'classic' if p.stem.endswith('Classic') else 'all'
                    files.append((kind,p.name))
                    counts[kind]=counts.get(kind,0)+n
                else:
                    assert n==3073*3073*8
            shutil.copyfile(p,target)
            assert p.read_bytes()==target.read_bytes()
    for name in ('Terrain.rdg','Roads.rdg','Water.rdg','Districts.tsv','Outer.png','Roads.tsv'):assert (dest/name).is_file()
    if packed is None:budget(counts)
    catalog(dest,files)
    from register import consolidate
    consolidate(dest)
    directory=dest/'Directory.tsv'
    if directory.is_file():
        for record in directory.read_text(encoding='utf-8').splitlines():
            if record.startswith('rotor\t'):
                key=int(record.split('\t',2)[1])
                assert key in moving,('unresolved rotor',key,record)
    if packed is not None:
        # The work directory holds every builder's local model table.
        # The game receives only the verified and budgeted packed tables.
        from coastpack import pack
        print('source tables',counts,flush=True)
        counts=pack(dest,packed,report)
        budget(counts)
        dest=packed
    print('moving models',len(moving))
    print('data budget',counts)
    for f in sorted(dest.glob('*')):
        print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':
    if sys.argv[1]=='--pack':
        assemble(Path(sys.argv[2]),[Path(p) for p in sys.argv[5:]],
                 packed=Path(sys.argv[3]),report=Path(sys.argv[4]))
    else:assemble(Path(sys.argv[1]),[Path(p) for p in sys.argv[2:]])
