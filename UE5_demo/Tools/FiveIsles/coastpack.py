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

def used_road_meshes(source,dest):
    """Discard only orphaned geometry after fitting the abutments.

    Road page order, placement order, collision flags and mesh bytes
    for every instance must pass the same independent witness as the
    merged banks. Other standalone catalogues retain their own indices.
    """
    data=read(source)
    models,pages=PAIR.unpack_from(data)
    pos=PAIR.size
    bounds=[pos]
    for _ in range(models):
        pos+=unit(data,pos)
        bounds.append(pos)
    records=bytearray(data[pos:])
    offsets=[]
    used=set()
    pos=0
    for _ in range(pages):
        count=PAGE.unpack_from(records,pos)[4]
        pos+=PAGE.size
        for _ in range(count):
            key=INDEX.unpack_from(records,pos)[0]
            if not 0<=key<models:raise ValueError((source,pos,key))
            used.add(key)
            offsets.append((pos,key))
            pos+=BYTES
    if pos!=len(records):raise ValueError(source)
    if len(used)==models:
        shutil.copyfile(source,dest)
        return
    table={old:new for new,old in enumerate(sorted(used))}
    buf=bytearray(PAIR.pack(len(table),pages))
    for key in table:
        buf.extend(data[bounds[key]:bounds[key+1]])
    for offset,key in offsets:INDEX.pack_into(records,offset,table[key])
    buf.extend(records)
    stored=HEADER.pack(18305,len(buf),zlib.crc32(buf))+zlib.compress(buf,5)
    if len(stored)>=LIMIT:raise ValueError((source,len(stored)))
    dest.write_bytes(stored)
    print('unused road models',models-len(used),'bytes saved',len(data)-len(buf))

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

def intervals(folder,cluster):
    """Cost every consecutive group, interning identical mesh records.

    The previous midpoint split separated the halls and their shop fittings,
    keeping a second copy of the same display furniture in resident memory.
    Count page records in full. A model saves bytes only in the same group.
    """
    weights=[]
    for _,filename in cluster:
        path=folder/filename
        view=memoryview(read(path))
        count,pages=PAIR.unpack_from(view)
        pos=PAIR.size
        geometry={}
        for _ in range(count):
            size=unit(view,pos)
            geometry[hashlib.sha256(view[pos:pos+size]).digest()]=size
            pos+=size
        weights.append((pages,len(view)-pos,geometry,path.stat().st_size/len(view)))
    options={}
    for first in range(len(weights)):
        seen=set()
        size=PAIR.size
        pages=0
        estimate=0.
        for end in range(first,len(weights)):
            count,records,items,ratio=weights[end]
            more=records+sum(amount for key,amount in items.items() if key not in seen)
            seen.update(items)
            size+=more
            pages+=count
            estimate+=more*ratio
            if end>first and (size>TARGET or len(seen)>600000 or pages>195000):break
            options[first,end+1]=size,estimate
    return options

def partition(folder,cluster):
    """Find cuts preserving the complete page stream. Check actual encoded
    lengths before writing anything and re-plan any oversized combinations.
    """
    options=intervals(folder,cluster)
    encoded={}
    count=len(cluster)
    while True:
        best=[(0,0,0,())]
        for end in range(1,count+1):
            candidates=[]
            for start in range(end):
                key=start,end
                if key not in options:continue
                amount,estimate=options[key]
                if end-start>1 and estimate>LIMIT*.98:continue
                used,files,peak,cuts=best[start]
                candidates.append((used+amount,files+1,max(peak,amount),cuts+(key,)))
            best.append(min(candidates))
        chosen=best[-1][-1]
        encoded={k:b for k,b in encoded.items() if k in chosen}
        for start,end in chosen:
            key=start,end
            if end-start<2 or key in encoded:continue
            buf=combine([folder/f for _,f in cluster[start:end]])
            if buf is None:
                del options[key]
                break
            if HEADER.unpack_from(buf)[1]!=options[key][0]:raise ValueError(key)
            encoded[key]=buf
        else:
            for key in chosen:
                yield cluster[slice(*key)],encoded.get(key)
            return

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
            write(cluster,None)
            return
        for rows,buf in partition(source,cluster):
            write(rows,buf)
    def write(cluster,buf):
        if len(cluster)==1:
            mode,name=cluster[0]
            if name=='Roads.rdg':used_road_meshes(source/name,dest/name)
            else:shutil.copyfile(source/name,dest/name)
            result.append((mode,name))
            mapping.append((name,name))
            return
        if buf is None:raise ValueError(cluster)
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
