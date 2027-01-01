"""Reduce resident model memory while retaining the existing archive format.

Consolidate adjacent banks only, in their input order. Tile order, the
hinge pivot record, material indices, player-facing IDs and moving part
IDs are preserved. No source model is approximated or re-triangulated.
The output goes into a fresh directory, never into the input version.
"""
import hashlib
from pathlib import Path
import shutil
import struct
import sys
import zlib

from assemble import validate_pages,budget
from atlas import catalog

PAIR=struct.Struct('<ii')
PAGE=struct.Struct('<5i')
HEADER=struct.Struct('<iiI')
INDEX=struct.Struct('<i')
BYTES=88
# Alternate layouts stay at the same place in both catalogues. Keep
# the first roads and inland waters individually addressable by tools.
FIXED={'Roads.rdg','Water.rdg'}
TARGET=440*1024*1024
LIMIT=47_900_000

def entries(folder):
    rows=[tuple(line.split()) for line in (folder/'Catalog.txt').read_text().splitlines() if line]
    if not rows or len({file for _,file in rows})!=len(rows):
        raise ValueError('missing or repeated bank')
    for mode,file in rows:
        if mode not in ('all','default','classic') or file!=Path(file).name or not file.endswith('.rdg'):
            raise ValueError((mode,file))
    return rows

def read(p):
    buf=p.read_bytes()
    kind,n,check=HEADER.unpack_from(buf)
    data=zlib.decompress(buf[HEADER.size:])
    if kind!=18305 or len(data)!=n or n>480*1024*1024 or zlib.crc32(data)!=check:
        raise ValueError(p)
    return data

def unit(data,offset):
    v,i=PAIR.unpack_from(data,offset)
    if not (v>2 and i>2 and i%3==0):
        raise ValueError((v,i))
    return PAIR.size+44*v+4*i

def combine(sources):
    """Intern exact vertex and index bytes, including all UVs and normals."""
    geometry=bytearray()
    records=bytearray()
    table={}
    pages=0
    for path in sources:
        block=read(path)
        view=memoryview(block)
        pieces,count=PAIR.unpack_from(view)
        if pages+count>195000:return None
        pos=PAIR.size
        remap=[]
        for i in range(pieces):
            n=unit(view,pos)
            token=view[pos:pos+n]
            tag=hashlib.sha256(token).digest()
            if tag not in table:
                table[tag]=(len(table),len(geometry),n)
                geometry.extend(token)
                if len(table)>600000:return None
            k,base,length=table[tag]
            if n!=length or token!=geometry[base:base+length]:
                raise ValueError(('model bytes differ',path,i,k))
            remap.append(INDEX.pack(k))
            pos+=n
        start=len(records)
        records.extend(view[pos:])
        for _ in range(count):
            number=PAGE.unpack_from(view,pos)[4]
            pos+=PAGE.size
            start+=PAGE.size
            for j in range(number):
                model=INDEX.unpack_from(view,pos)[0]
                if model<0 or model>=pieces:raise ValueError((path,pos,model))
                records[start:start+4]=remap[model]
                start+=BYTES
                pos+=BYTES
        if pos!=len(block):raise ValueError(path)
        pages+=count
        if len(records)+len(geometry)+PAIR.size>TARGET:return None
    buf=bytearray(PAIR.pack(len(table),pages))
    buf.extend(geometry)
    buf.extend(records)
    enc=zlib.compress(buf,5)
    if len(enc)>=LIMIT:return None
    return HEADER.pack(18305,len(buf),zlib.crc32(buf))+enc

def witness(folder,rows):
    # Validate independently after re-reading the bytes on disk. Replace
    # each local model index with the digest of the referenced raw mesh.
    # All 84 remaining bytes of every placement must be unchanged.
    state=hashlib.sha256()
    count=parts=pages=raw=disk=0
    movers={}
    for mode,name in rows:
        file=folder/name
        data=read(file)
        validate_pages(data,file,movers)
        raw+=len(data)
        disk+=file.stat().st_size
        view=memoryview(data)
        n,m=PAIR.unpack_from(view)
        parts+=n
        pages+=m
        end=PAIR.size
        keys=[]
        for _ in range(n):
            size=unit(view,end)
            keys.append(hashlib.sha256(view[end:end+size]).digest())
            end+=size
        for _ in range(m):
            state.update(mode.encode('ascii')+b'\0')
            state.update(view[end:end+PAGE.size])
            instances=PAGE.unpack_from(view,end)[4]
            end+=PAGE.size
            for j in range(instances):
                ordinal=INDEX.unpack_from(view,end)[0]
                if not 0<=ordinal<n:raise ValueError((file,end,ordinal,n))
                state.update(keys[ordinal])
                state.update(view[end+4:end+BYTES])
                end+=BYTES
            count+=instances
        if end!=len(view):raise ValueError(file)
    return state.hexdigest(),pages,count,len(movers),parts,raw,disk

def pack(source,dest,log):
    before=entries(source)
    dest.mkdir(parents=True,exist_ok=False)
    log.mkdir(parents=True,exist_ok=True)
    banks={name for _,name in before}
    for path in source.iterdir():
        if path.name not in banks and path.name!='Catalog.txt':
            if path.is_dir():shutil.copytree(path,dest/path.name)
            else:shutil.copyfile(path,dest/path.name)
    result=[]
    mapping=[]
    def group(cluster):
        if not cluster:return
        if len(cluster)==1:
            mode,name=cluster[0]
            shutil.copyfile(source/name,dest/name)
            result.append((mode,name))
            mapping.append((name,name))
            return
        buf=combine([source/file for _,file in cluster])
        if buf is None:
            # Keep groups stable across tiny variations of the compressed
            # size. A binary split retains the order of all page records.
            mid=len(cluster)//2
            group(cluster[:mid]);group(cluster[mid:])
            return
        label='Archipelago'+str(len(result)).zfill(3)+'.rdg'
        if label in banks or (dest/label).exists():raise ValueError(label)
        (dest/label).write_bytes(buf)
        mapping.extend((file,label) for _,file in cluster)
        result.append(('all',label))
        print('group',label,len(cluster),HEADER.unpack_from(buf)[1],len(buf),flush=True)
    chunk=[]
    for row in before:
        if row[0]!='all' or row[1] in FIXED:
            group(chunk)
            chunk=[]
            group([row])
        else:chunk.append(row)
    group(chunk)
    if len(result)>192:raise ValueError(len(result))
    catalog(dest,result)
    after=entries(dest)
    a=witness(source,before)
    b=witness(dest,after)
    if a[:4]!=b[:4] or a[-2]<b[-2]:raise ValueError((a,b))
    counts={}
    for mode,name in after:
        with (dest/name).open('rb') as source_file:
            n=HEADER.unpack(source_file.read(HEADER.size))[1]
        counts[mode]=counts.get(mode,0)+n
    budget(counts)
    with (log/'pairs.tsv').open('w') as f:
        for row in mapping:print(*row,sep='\t',file=f)
    with (log/'counts.tsv').open('w') as f:
        print('banks','stream','pages','objects','moving','meshes','raw','disk',sep='\t',file=f)
        for paths,sums in ((before,a),(after,b)):
            print(len(paths),*sums,sep='\t',file=f)
            print(len(paths),*sums)
    return counts

if __name__=='__main__':pack(*map(Path,sys.argv[1:4]))
