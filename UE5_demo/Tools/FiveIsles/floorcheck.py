"""Measure floor use from the cooked geometry of a district package.

The ledgers are read from generator outputs, not installed in the game. This
is an artist's screening pass. A large clear area can be a court, pool or
stairwell. The engine remains authoritative for door motion and traversability.
"""
import sys, math, struct, zlib
from collections import defaultdict
from pathlib import Path
import numpy as np
import cv2
from scipy.spatial import cKDTree
from atlas import frame
from flights import RISE

def records(paths,stem):
    for folder in paths:
        for src in sorted(folder.glob(stem+'_*.tsv')):
            package=src.stem[len(stem)+1:]
            for row in src.read_text('utf-8').splitlines():
                if row:yield package,row.split('\t')

class House:
    def __init__(self,package,row,q):
        self.package=package
        self.code,self.k=int(row[1]),int(row[2])
        self.category,self.name=row[3:5]
        v=q[1]-q[0];u=q[3]-q[0]
        self.width=np.linalg.norm(v)-.842
        self.depth=np.linalg.norm(u)-.842
        self.xy=(q[0]+q[1])*.5+u*.421/(self.depth+.842)
        self.z=float(row[7])
        self.a=math.atan2(v[1],v[0])
        self.axes=frame(-self.a)[:2,:2]
        self.polygon=q
        self.origin=q.mean(0)
        self.levels=1
        self.bins=defaultdict(list)
        self.anchors=defaultdict(list)
        self.excess=[]
    def local(self,xy):return (xy-self.xy)@self.axes
    def load(self,z,footprint,kind,highest,label):
        floor=int(np.floor((z-self.z+.347)/RISE))
        if not 0<=floor<40 or highest-self.z-floor*RISE<.17:return
        q=self.local(footprint)
        low=q.min(0);high=q.max(0)
        if low[0]>.5*self.width+.06 or high[0]<-.5*self.width-.06 or low[1]>self.depth+.081 or high[1]<-.081:return
        self.levels=max(self.levels,floor+1)
        if z>self.z+floor*RISE+2.273:return
        self.bins[floor].append((kind,q,highest-self.z-floor*RISE,label))
        excess=max(-low[0]-.5*self.width,high[0]-.5*self.width,-low[1],high[1]-self.depth)
        if excess>.32 and kind==13:self.excess.append((floor,excess,low,high,label))
    def level(self,n,dest,scale=6.):
        im=np.zeros((round(self.depth*scale),round(self.width*scale)),np.uint8)
        org=np.array([self.width*.5,0.])
        for kind,q,h,label in self.bins[n]:
            pts=np.rint((q+org)*scale).astype(np.int32)
            cv2.fillConvexPoly(im,pts,255 if kind==13 else 127)
        # Discard just the exterior trim before measuring furnished area.
        room=im[2:-2,2:-2]
        full=100.*np.count_nonzero(room)/room.size
        free=cv2.distanceTransform(np.pad((room==0).astype('u1'),1),cv2.DIST_L2,5)
        _,radius,_,pt=cv2.minMaxLoc(free)
        if max(self.width,self.depth)>9:
            vis=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
            vis[im==0]=(225,231,226)
            vis[im==255]=(56,64,73)
            vis[im==127]=(75,138,223)
            cv2.circle(vis,(pt[0]+1,pt[1]+1),round(radius),(64,113,70),1,cv2.LINE_AA)
            for point in self.anchors[n]:
                x,y=(np.array(point)+org)*scale
                cv2.circle(vis,(round(x),round(y)),1,(45,83,223),1)
            cv2.imwrite(str(dest/f'{self.code}_{n}.png'),vis)
        return (n,round(self.width*self.depth),len(self.bins[n]),round(full,2),round(float(radius)/scale,2),
                round((pt[0]+1)/scale-org[0],2),round((pt[1]+1)/scale,2))

def rooms(paths):
    sites=defaultdict(list)
    for book,s in records(paths,'Blocks'):
        if s[0]!='site':continue
        if s[3] in ('guest','door','activity','shifts','desk','park','vehicle'):continue
        sites[book].append(s)
    buildings={}
    for book,r in records(paths,'Plots'):
        if len(r)!=9 or r[0]!='0' or not sites[book]:continue
        q=np.array(r[1:],float).reshape(-1,2)
        v=q[1]-q[0];u=q[3]-q[0]
        w,d=np.linalg.norm(v)-.842,np.linalg.norm(u)-.842
        if min(w,d)<5.5 or max(w,d)>78.2:continue
        if abs(np.dot(u,v))>.173:continue
        centre=(q[0]+q[1])*.5
        for s in sites[book]:
            off=np.array(s[5:7],float)-centre
            if np.linalg.norm(off)>w*.51 or abs(np.dot(off,u)/(d+.842)-1.333)>.007:continue
            code=int(s[1])
            if code in buildings:continue
            buildings[code]=House(book,s,q)
            break
    return buildings

def objects(path):
    packed=path.read_bytes()
    raw=zlib.decompress(packed[12:])
    nm,nc=struct.unpack_from('<ii',raw)
    z=8
    cache=[]
    for i in range(nm):
        n,t=struct.unpack_from('<ii',raw,z)
        z+=8
        v=np.frombuffer(raw,'<f4',n*11,z).reshape(-1,11)
        x=v[:,0];y=v[:,2];h=v[:,1]
        plane=cv2.convexHull(np.stack([x,y],axis=-1)).reshape(-1,2)
        cache.append((h.min(),h.max(),plane))
        z+=n*44+t*4
    for i in range(nc):
        kind,px,py,flag,n=struct.unpack_from('<5i',raw,z);z+=20
        if kind not in (12,13):z+=88*n;continue
        seen={}
        for j in range(n):
            mid,mat,coll=struct.unpack_from('<iif',raw,z)
            matrix=raw[z+24:z+72]
            z+=88
            if coll<0. and kind!=12:continue
            if kind==12 and j>0:continue
            if matrix not in seen:seen[matrix]=[]
            seen[matrix].append(mid)
        for key,models in seen.items():
            m=np.frombuffer(key,'<f4').reshape(3,4)
            if kind==12:
                p=m[[0,2],3]
                if not p.any():continue
                w=.075*m[[0,2],0];u=1.494*m[[0,2],2]
                xy=[p-w,p+w,p+u+w,p+u-w]
                yield kind,m[1,3],m[1,3]+2.48,np.asarray(xy),f'{path.stem}:{i}.door'
                continue
            pieces=[cache[k] for k in set(models)]
            xy=cv2.convexHull(np.vstack([t[2] for t in pieces])).reshape(-1,2)
            xy=xy@m[[0,2]][:,[0,2]].T+m[[0,2],3]
            lo=m[1,3]+min(c[0] for c in pieces)*m[1,1]
            hi=m[1,3]+max(c[1] for c in pieces)*m[1,1]
            yield kind,lo,hi,xy,f'{path.stem}:{models[0]}'
    assert z==len(raw),path

def measure(paths,buildings):
    items=list(buildings.values())
    tree=cKDTree([t.origin for t in items])
    rad=max(math.hypot(t.width,t.depth) for t in items)*.5+3.623
    for folder in paths:
        # Fit-out banks add furniture to registered premises. They
        # intentionally contain no additional parcel or address of their own.
        if not any(folder.glob('Plots_*.tsv')) and not (folder/'Shopfitting.rdg').exists():continue
        for file in sorted(folder.glob('*.rdg')):
            if file.stem in ('Water','Roads','Terrain','Vessels','Coachwork'):continue
            for kind,z,top,poly,tag in objects(file):
                candidates=tree.query_ball_point(poly.mean(0),rad)
                for i in candidates:items[i].load(z,poly,kind,top,tag)
    return items,tree

def write(dest,items,tree,paths):
    out=dest/'levels';out.mkdir(exist_ok=True,parents=True)
    with (dest/'intersections.tsv').open('w',encoding='utf8') as log:
        for j,k in sorted(tree.query_pairs(102.)):
            a,b=items[j],items[k]
            area,_=cv2.intersectConvexConvex(a.polygon.astype('f'),b.polygon.astype('f'))
            if area>1.:print(a.code,a.name,b.code,b.name,round(area,2),sep='\t',file=log)
    with (dest/'floors.tsv').open('w',encoding='utf8') as log, (dest/'spills.tsv').open('w',encoding='utf8') as spills:
        print('code','name','book','x','y','base','yaw','width','depth','floor','area','groups','occupied %','clear m','X','Y',sep='\t',file=log)
        for a in sorted(items,key=lambda b:b.code):
            for j in range(a.levels):
                print(a.code,a.name,a.package,*(round(float(n),4) for n in (*a.xy,a.z,a.a,a.width,a.depth)),
                      *a.level(j,out),sep='\t',file=log)
            for j,e,lo,hi,label in a.excess:
                print(a.code,a.name,j,round(e,3),*np.round(np.r_[lo,hi],2),label,sep='\t',file=spills)
    taken={int(row[0]) for _,row in records(paths,'Signs')}
    print('houses',len(items),'levels',sum(a.levels for a in items),'lettering',len(taken))
    (dest/'slots.txt').write_text(' '.join(str(t) for t in sorted(set(range(512))-taken)),encoding='utf8')

if __name__=='__main__':
    folders=list(map(Path,sys.argv[2:]))
    items,tree=measure(folders,rooms(folders))
    write(Path(sys.argv[1]),items,tree,folders)

