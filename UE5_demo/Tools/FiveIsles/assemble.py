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

def check_service_signs(folder):
    """Separate builds of the shops and lay-bys must share the same type case."""
    from collections import Counter
    from register import lines
    from placards import desk_type,TYPE_TRAYS,PER_CASE,CASE,letter
    from atlas import Batch
    from roadbook import packed
    from depotlanes import CALLS
    alphabet=desk_type()
    trays={int(row[0]):row[1] for row in lines(folder.glob('Signs_*.tsv')) if int(row[-1])==CASE}
    for i,glyph in enumerate(alphabet):
        cell=TYPE_TRAYS[i//PER_CASE]
        offset=i%PER_CASE
        if trays.get(cell,'')[offset:offset+1]!=glyph:
            raise ValueError(('rebuild roadside sign sheet',cell,offset,glyph))
    names={int(row[1]):row[4] for row in lines([folder/'Blocks_ZZZService.tsv']) if row[0]=='site'}
    if names!={18420+v[0]:v[-1] for v in CALLS.values()}:
        raise ValueError('service directory does not match the current destination names')
    # Match the UVs on the actual signs too. An old unlettered bank can
    # have a matching directory and still leave blank boards in the game.
    font=Batch()
    glyphs={}
    for i,g in enumerate(alphabet):
        (model,_),=font.define(letter(g,i))
        glyphs[font.meshes[model]]=g
    data=packed(folder/'ZZZService.rdg')
    count,pages=struct.unpack_from('<ii',data)
    at=8
    keys=[]
    for _ in range(count):
        nv,nt=struct.unpack_from('<ii',data,at)
        end=at+8+44*nv+4*nt
        keys.append(glyphs.get(data[at:end]))
        at=end
    actual=Counter()
    for _ in range(pages):
        n=struct.unpack_from('<5i',data,at)[4]
        at+=20
        for _ in range(n):
            model,mat=struct.unpack_from('<ii',data,at)
            if mat==125:actual[keys[model]]+=1
            at+=88
    if actual!=Counter(''.join(names.values())):
        raise ValueError('rebuild service lettering with the roadside sign sheet')

def assemble(dest,sources,*,packed=None,report=None):
    if packed is not None and (report is None or packed==dest or packed.exists()):
        raise ValueError('use a fresh output and a verification folder')
    dest.mkdir(exist_ok=False,parents=True)
    files=[]
    counts={}
    moving={}
    kerbs=None
    for source in sources:
        for p in sorted(source.glob('*')):
            if not p.is_file():continue
            if p.name=='MarketAccess.tsv':
                if kerbs is not None:raise ValueError('repeated town survey')
                kerbs=p
                continue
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
    has_stands=(dest/'ZZZService.rdg').exists()
    if has_stands:
        check_service_signs(dest)
        # The shared streets now have through traffic. Recreate the
        # private approaches against the exact same divided road survey,
        # keeping addresses and keys from the original chapter intact.
        from drives import paths
        if not (dest/'Blocks_Lanes.tsv').is_file():raise ValueError('missing estate routes')
        paths(dest,(report or dest)/'estates',dest)
    if (dest/'ZZSpans.rdg').exists() or kerbs or has_stands:
        from atlas import store
        from roadbook import arms,packed as read_road
        path=dest/'Roads.rdg'
        data=read_road(path)
        before=len(data)
        if (dest/'ZZSpans.rdg').exists():
            from channels import clear
            data=clear(arms(dest),data,report)
        if kerbs:
            from insets import recess
            data=recess(dest,kerbs,data,report)
        if has_stands:
            from loadingbays import margins
            data=margins(dest,data,report)
        validate_pages(data,path,{})
        counts['all']+=len(data)-before
        store(path,data)
    if packed is None:budget(counts)
    # The apron and verge meshes are built with the road survey, but use
    # the same kerbs and street furniture as the shop fronts. Place the
    # three new overlays after the old coast banks so the lossless packer
    # can intern that geometry. Keep the order of every legacy page and
    # both sets of interior records. Roads and Water stay first.
    street=('all','ZStreets.rdg')
    if street in files:
        extra={'ZZAprons.rdg','ZZLandings.rdg','ZZWaysides.rdg'}
        frontage=[row for row in files if row[1] in extra]
        files=[row for row in files if row[1] not in extra]
        first=files.index(street)
        files[first:first]=frontage
        if packed is not None and ('classic','ZZBridgeClassic.rdg') in files:
            from roadstock import share
            report.mkdir(exist_ok=True,parents=True)
            share(dest,files,report)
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
