"""Vacant land beside a built street. Work in the same quarter-metre survey
frame as the curb and route planner. A site can abut a walk, never a door
sweep, a vehicle turn, a pedestrian route or an existing planter.
"""
import math,sys,struct,zlib
from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass
import cv2
import numpy as np
from streetplan import Block,RADIUS,SIZE,SCALE,XY
from walklinks import SETTS,BOARD,END
from districts import DIST
from neighbourhoods import QUARTERS

def basis(n):
    return np.array((((1,0),(0,1)),((0,1),(-1,0)),((-1,0),(0,-1)),((0,-1),(1,0)))[n%4],float)

@dataclass(frozen=True)
class Strip:
    axis:int
    x:float
    y:float
    width:float
    depth:float
    gap:float
    @property
    def yaw(self):return self.axis*math.pi*.5
    @property
    def xy(self):return np.array([self.x,self.y])
    def local(self,u,v):return self.xy+np.array([u,v])@basis(self.axis)
    def shape(self,margin=0.):
        h=self.width*.5+margin
        return np.array([self.local(s*h,y) for y in (-margin,self.depth+margin) for s in (-1,1)])
    def frame(self,p):return p.shift(self.x,self.y,.0,self.yaw)

def gardens(world):
    data=zlib.decompress((world/'Gardens.bin').read_bytes()[12:])
    code,n=struct.unpack_from('<ii',data)
    assert code==1 and len(data)==8+28*n
    return list(struct.iter_unpack('<i6f',data[8:]))

class Registry:
    def __init__(self,world,walks):
        self.planted=gardens(world)
        self.trees=np.asarray([p[1:3] for p in self.planted])
        self.routes=defaultdict(list)
        for r in (walks/'Promenade.tsv').read_text().splitlines():
            i,_,_,_,x,y,z=r.split('\t')
            if int(i)//1000 in DIST:
                self.routes[int(i)//1000].append((int(i),float(x),float(y)))
        self.stations=defaultdict(list)
        for row in (world/'Directory.tsv').read_text().splitlines():
            t=row.split('\t')
            if t[0]=='site' and int(t[2]) in DIST and t[3] not in ('shifts','desk','clockwork'):
                self.stations[int(t[2])].append((int(t[1]),*map(float,t[5:8])))

class Clearing:
    def __init__(self,plots,k,register):
        a=self.block=Block.open(plots,k)
        self.k=k
        self.origin=a.origin[:2]
        self.edge=a.radius+3.07
        self.mask=a.land
        self.zone=a.z
        local=register.trees-self.origin
        for pt in np.flatnonzero(np.max(np.abs(local),axis=1)<138.):
            p=register.planted[pt]
            a.point(p[1:3],10,1.41 if p[0]<16 else .63)
        paths=defaultdict(list)
        for n,x,y in register.routes[k]:paths[n].append((x,y))
        for pts in paths.values():a.drive(pts,1.294)
        for n,x,y,z in register.stations[k]:
            if abs(z-a.origin[2])<3.:a.point((x,y),9,2.33)
        if k in SETTS or k==41:
            u,last,e=(BOARD,END,True) if k==41 else SETTS[k]
            path=np.array([[self.edge-.4,u],[last,u]])
            a.drive(self.origin+(path if e else path[:,::-1]),2.04)
        self.safe=(abs(XY)[None,:]<123.)&(abs(XY)[:,None]<123.)&(np.abs(a.z)<.046)
        self.strips=[]
        self.patch=[]
    def index(self,q):
        return np.rint((np.asarray(q)+RADIUS)*SCALE).astype('i')
    def ground(self,q):
        x,y=self.index(q)
        return float(self.zone[y,x])
    def take(self,strip,tag=13,margin=.857):
        self.block.draw(self.origin+strip.shape(margin),tag)
        if strip.gap>0:
            self.block.drive(self.origin+np.array([strip.local(.0,-strip.gap),strip.xy]),2.261)
        self.strips.append(strip)
    def options(self,width,depth,start=19.,end=109.,margin=.792):
        # In each view +Y points away from the pavement. The extent of
        # level land determines whether a short drop or longer path is needed.
        safe=(self.mask==0)&self.safe
        clear=np.maximum(0.,-self.zone)
        for axis in range(4):
            ok=np.rot90(safe,axis)
            land=np.rot90(self.mask,axis)
            z=np.rot90(clear,axis)
            # The base-road reserve is rasterised conservatively (+1
            # quarter cell at fractional widths). The approach starts
            # within that reserve and must clear the next free cell.
            edge=int(self.index(self.edge+.658))
            first=max(edge,int(self.index(self.edge+margin)))
            last=int(self.index(min(45.,self.edge+27.)))
            for u in np.arange(-end+width*.5,end-width*.5+.01,1.25):
                if abs(u)<start:continue
                left,right=self.index([u-width*.5-margin,u+width*.5+margin])
                centre=int(self.index(u))
                possible=ok[first:last,left:right+1].all(axis=1)
                hits=np.flatnonzero(possible)
                if hits.size==0:continue
                # An approach ramp needs its own clear strip through the verge.
                j=first+int(hits[0]);stop=j+math.ceil((depth+margin*2)*SCALE)
                if not ok[j:stop+1,left:right+1].all():continue
                if (land[edge:j+1,centre-7:centre+8]>0).any():continue
                if z[edge:j+1,centre-7:centre+8].max()>.91:continue
                py=XY[j]+margin
                pt=np.array([u,py])@basis(axis)
                yield Strip(axis,float(pt[0]),float(pt[1]),width,depth,py-self.edge)
    def best(self,w,d,seed,used=()):
        choices=list(self.options(w,d))
        if not choices:return
        def reward(item):
            delta=min([float(np.linalg.norm(item.xy-t.xy)) for t in used]+[119.])
            spread=24. if any(t.axis==item.axis for t in used) else 0.
            dist=np.linalg.norm(item.xy)
            return float(seed.uniform(0,12.)+delta*.17-item.gap*.51-abs(dist-38.)*.15-spread)
        return max(choices,key=reward)
    def deep(self,w,d,seed,axis=None):
        safe=((self.mask==0)&self.safe).astype('u1')
        axis=int(seed.integers(4)) if axis is None else axis
        dims=np.maximum(3,np.ceil((np.array([w,d])+2.74)*SCALE).astype('i')|1)
        if axis%2:dims=dims[::-1]
        test=cv2.erode(safe,np.ones((dims[1],dims[0]),'u1'))
        y,x=np.where(test)
        if not len(x):return
        pick=int(seed.integers(len(x)))
        mid=np.array([XY[x[pick]],XY[y[pick]]])
        xy=mid-np.array([0.,d*.5])@basis(axis)
        return Strip(axis,*map(float,xy),w,d,0.)
    def map(self,proof):
        c=self.block.image()
        for i,s in enumerate(self.strips):
            x,y=self.index(s.local(.0,s.depth*.5))
            cv2.putText(c,str(i+1),(x-7,y+4),cv2.FONT_HERSHEY_SIMPLEX,.57,(255,255,255),2)
        cv2.imwrite(str(proof/f'plan{self.k}.png'),cv2.resize(c,(602,602),interpolation=cv2.INTER_AREA))

def survey(world,walks,plots,out):
    reg=Registry(world,walks)
    out.mkdir(parents=True,exist_ok=True)
    with (out/'space.tsv').open('w') as f:
        for k in QUARTERS:
            seed=np.random.default_rng(53*k+129)
            a=Clearing(plots,k,reg)
            area=int(((a.mask==0)&a.safe).sum()/SCALE**2)
            corners=[]
            for i,(w,d) in enumerate(((35.,26.),(24.,15.),(17.,8.),(11.,5.))):
                s=a.best(w,d,seed,a.strips)
                if s:a.take(s)
                corners.append('-' if not s else f'{s.axis}/{s.gap:.1f}')
            for _ in range(2):
                s=a.deep(45.,32.,seed)
                if s:a.take(s,14)
            a.map(out)
            print(k,DIST[k].name,area,*corners,len(a.strips),sep='\t',file=f)
if __name__=='__main__':survey(*map(Path,sys.argv[1:]))

