"""Compare installed interactive floors in their entrance frames, including mirrored layouts."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree
import cv2

TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(TOOLS/'IslandFabric'))
from pack import Pack
from inventory import Reader,unpack
from floorplans import floors
from mesh import axes

def kit(data,base,version):
    r=unpack(data/version/'Fabric.rdg')
    ver,n,m,added,changed,cull,bins=r.ints(7)
    assert n==len(base.models) and m==len(base.pages)
    models=[r.model() for _ in range(added)]
    r.ints(changed*4+cull*3)
    pages=[r.page() for _ in range(bins)]
    if ver==8132:
        r=Reader((data/'Citizens/ClassicFurniture.bin').read_bytes())
        tag,added,bins,_=r.ints(4)
        assert tag==13809
        models=[r.model() for _ in range(added)]
        pages=[r.page() for _ in range(bins)]
        n=0
    return n,models,pages

def assign(units,pages):
    centres=np.array([f.world((0,0,0)) for f in units])
    sizes=np.array([[f.w+.06,f.d+.06] for f in units])
    inverse=np.array([np.linalg.inv(axes(f.pose)[:,:3]) for f in units])
    out=defaultdict(list)
    levels=defaultdict(list)
    for i,f in enumerate(units):levels[round(float(f.pose[13]))].append(i)
    tree={k:cKDTree(centres[ii,:2]) for k,ii in levels.items()}
    unmatched=Counter()
    for page,(k,x,y,rows) in enumerate(pages):
        if k not in (17,18):continue
        for slot,row in enumerate(rows):
            anchor=row[[9,17,13]]
            z=round(float(anchor[2]))
            if z not in tree:
                unmatched[k]+=1
                continue
            for c in tree[z].query_ball_point(anchor[:2],35):
                j=levels[z][c]
                offset=inverse[j]@(anchor-centres[j])
                if abs(offset[2])<.1 and (abs(offset[:2])<sizes[j]).all():
                    out[j].append((page,slot,k,row,offset))
                    break
            else:unmatched[k]+=1
    print('indoor modules assigned',sum(map(len,out.values())),'unassigned',unmatched)
    return out

def fingerprint(points):
    if len(points)==0:return ()
    xy=np.array(points,dtype='f')
    patterns=[]
    for x,y in [(0,1),(1,0)]:
        for sx in (-1,1):
            for sy in (-1,1):
                pts=xy[:,[x,y]]*[sx,sy]
                pts-=np.min(pts,axis=0)
                patterns.append(tuple(sorted(map(tuple,np.rint(pts*10).astype('i')))))
    return min(patterns)

def read_desks(data):
    file=(data/'Union/Office.bin').read_bytes()
    assert struct.unpack_from('<i',file)[0]==13241
    return np.frombuffer(file,offset=16,dtype='<i4').reshape(-1,12)

def report(data,out):
    out.mkdir(exist_ok=True,parents=True)
    base=Pack(data,out)
    units=floors(base)
    print('floors',len(units),Counter(f.programme for f in units))
    desks=read_desks(data)
    for version in ('Union','Classic','Survey'):
        n,models,pages=kit(data,base,version)
        print('kit',version,n,len(models),len(pages))
        content=assign(units,pages)
        grouped=defaultdict(list)
        work=defaultdict(list)
        with (out/(version+'.tsv')).open('w',encoding='utf-8',newline='') as tab,(out/(version+'.detail')).open('w') as log:
            writer=csv.writer(tab,delimiter='\t')
            writer.writerow('door name level purpose width depth material_records modules desk_count group desk_group'.split())
            for j,f in enumerate(units):
                placements=content[j]
                pts=set()
                for page,kidx,k,r,offset in placements:
                    model,finish=r.view('<i4')[:2]
                    if k==18:
                        pts.add(tuple(np.round(offset[:2],2)))
                    if f.door in (10,11,13,44,2,1) and f.level in (1,3,7):
                        v,_=models[model-n]
                        xyz=v[:,[0,2,1]]
                        print(f.door,f.level,page,kidx,k,model,finish,*(round(float(t),3) for t in (*offset[:2],*xyz.min(0),*xyz.max(0),*r[[6,14]])),file=log)
                matches=desks[(desks[:,1]==f.door)&(desks[:,2]==f.level)]
                jobs=[f.local(row[8:11]*.01)[:2] for row in matches.view('<f4')] if version!='Classic' else []
                key=(f.door,f.level)
                a=grouped[fingerprint(list(pts))]
                a.append(key)
                b=work[fingerprint(jobs)]
                b.append(key)
                writer.writerow([f.door,base.names[f.door-1],f.level,f.programme,f.w,f.d,len(placements),len(pts),len(jobs),a[0],b[0]])
        for name,groups in [('sets',grouped),('occupied',work)]:
            duplicates=[g for p,g in groups.items() if len(p)>=3 and len(set(k[0] for k in g))>=2]
            print(version,name,len(duplicates),'cross-building groups',sum(map(len,duplicates)),'affected floors')
            with (out/(version+'.'+name)).open('w') as table:
                for group in sorted(duplicates,key=len,reverse=True): print(' '.join('%d/%d'%k for k in group),file=table)
    with (out/'views.tsv').open('w') as table:
        for f in units:
            if f.door in (1,2,3,4,10,11,12,13,14,15,16) and f.level in (1,3,7):
                a=f.world((0.,-f.d+1.4,0.))
                b=f.world((1.,0,0.))-a
                print(f'office{f.door}_{f.level}',*a[:2],-(a[2]+.67),np.degrees(np.arctan2(b[1],b[0])),-6,11.7,0,sep='\t',file=table)

if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
