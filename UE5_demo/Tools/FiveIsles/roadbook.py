"""Survey the carriageways which run between the settled ward squares.

Chainage is measured on the installed polyline in metres. Trips share
their exact join positions with the vehicles and wrist-map. Separate
open sea, centre, old towns and the ground suitable for roadside starts.
"""
from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass
import csv,sys,math
import numpy as np
from scipy.spatial import cKDTree
from land import EDGE,ORIGIN,PITCH,pixel,sample_world
from routes import arterials,ports
from roads import cap
from districts import DIST
from scree import packed

def read_rows(path):
    with path.open(encoding='utf-8-sig') as f:
        yield from csv.reader(f,delimiter='\t')

def spans(where):
    ends=np.flatnonzero(np.diff(np.r_[0,np.asarray(where,int),0])).reshape(-1,2)
    return [(int(start),int(end)) for start,end in ends]

def longest(where):
    return max([0,*[b-a for a,b in spans(where)]])

@dataclass
class Arm:
    name:str
    coast:str
    kind:str
    coords:np.ndarray
    half:float
    def __post_init__(self):
        self.shoulder=.34 if self.kind=='trail' else 2.31 if self.coast=='E' else 1.26
        self.edge=self.half+self.shoulder
        self.axes,self.s=cap(self.coords,.0)
        self.run=self.s[-1]
    def at(self,s):
        return np.stack([np.interp(s,self.s,column) for column in self.coords.T],axis=-1)
    def cross(self,s):
        a=np.stack([np.interp(s,self.s,column) for column in self.axes[:,:2].T],axis=-1)
        return a/np.linalg.norm(a,axis=-1,keepdims=True)

def arms(world):
    points=defaultdict(list)
    widths={}
    names={a.name:a for a in arterials()+ports()}
    for row in read_rows(world/'Roads.tsv'):
        key,x,y,z,w=row
        points[key].append((float(x),float(y),float(z)))
        widths[key]=float(w)
    assert not set(points).difference(names)
    return {n:Arm(n,names[n].side,names[n].kind,np.array(q),widths[n]*.5)
            for n,q in points.items()}

class Survey:
    def __init__(self,world,fields):
        self.world=world
        self.links=arms(world)
        data=np.load(fields)
        self.raw=np.frombuffer(packed(world/'Terrain.rdg'),dtype='u1').reshape(EDGE,EDGE,8)
        self.h=self.raw[:,:,:2].copy().view('<i2').reshape(EDGE,EDGE)*.02
        self.lots=np.frombuffer(packed(world/'Lots.bin'),'u1').reshape(EDGE,EDGE)
        self.cost=self.raw[:,:,3]
        self.ward=self.raw[:,:,7]
        self.region=data['region']
        self.wet=data['wet']
        self.road=data['road']
        self.top=data['top']
        self.slope=data['slope']
        assert np.all(np.abs(self.h-data['h'])<=.011)
        self.active=(self.h>.54)&(self.wet<.052)&(self.region>0)&(self.ward>=15)&(self.ward!=65)
        ax=ORIGIN+np.arange(EDGE,dtype='f')*PITCH
        inside=(ax>=-1026.)&(ax<=3074.)
        self.active&=~(inside[None,:]&inside[:,None])
    def ground(self,pts):
        return sample_world(self.h,pts[...,0],pts[...,1])
    def land(self,pts):
        col,row=pixel(pts[...,:2]).T
        return self.active[row,col]

def footprints(log,limit=None):
    buildings=[]
    for r in list(read_rows(log))[1:]:
        if int(r[9]) or limit is not None and int(r[0]) not in limit:continue
        x,y,_,a,w,d=map(float,r[3:9])
        right=np.array([math.cos(a),math.sin(a)])
        fwd=np.array([-right[1],right[0]])
        for u in np.linspace(-.5*w,.5*w,5):
            for v in np.linspace(.0,d,4):
                buildings.append(np.array([x,y])+right*u+fwd*v)
    return np.asarray(buildings)

def open_verge(info,link,chain):
    # An exposed road can run on an artificial shelf over a bank. A
    # single dry side suffices. Open crossings are counted separately.
    p=link.at(chain)
    n=link.cross(chain)
    banks=np.zeros((len(chain),2),bool)
    for j,side in enumerate((-1,1)):
        ledge=p[:,:2]+side*(link.edge+13.)*n
        banks[:,j]=info.land(ledge)&(np.abs(info.ground(ledge)-p[:,2])<9.5)
    if link.kind=='tube' or link.name in ('s8','falcon'):banks[:]=False
    return banks

def profile(info,floors,live,out):
    pairs=(('live',cKDTree(footprints(floors,live))),('plan',cKDTree(footprints(floors))))
    allruns=[]
    worst=[]
    with (out/'arteries.tsv').open('w') as h,(out/'sides.tsv').open('w') as f:
        print('name','coast','kind','length','land','old_90','old_45','old_gap','next_gap','first','second',sep='\t',file=h)
        for key,r in info.links.items():
            s=np.arange(0.,r.run,1.)
            q=r.at(s)
            banks=open_verge(info,r,s)
            eligible=banks.any(1)
            old,new=(t.query(q[:,:2])[0] for _,t in pairs)
            metrics=[len(q),int(eligible.sum()),int(((old>90.)&eligible).sum()),int(((old>45.)&eligible).sum())]
            allruns.append(metrics)
            lengths=[]
            gaps=(old>90.)&eligible
            for i,j in spans(gaps):
                worst.append([j-i,key,i,j,*np.round(q[(i+j)//2],3)])
            print(key,r.coast,r.kind,*metrics,longest(gaps),longest((new>90.)&eligible),
                  *banks.sum(0),sep='\t',file=h)
            for j in range(0,len(s),12):
                print(key,j,*np.round(q[j],2),*banks[j].astype(int),round(old[j],2),round(new[j],2),sep='\t',file=f)
    with (out/'open.tsv').open('w') as f:
        for row in sorted(worst,reverse=True):print(*row,sep='\t',file=f)
    print('total land no90 no45',np.sum(allruns,axis=0))
    print('longest',sorted(worst,reverse=True)[:3])

if __name__=='__main__':
    world,fields,floors,installed,output=map(Path,sys.argv[1:])
    cv={int(r[1]) for r in read_rows(installed/'Directory.tsv') if r[0]=='site'}
    profile(Survey(world,fields),floors,cv,output)

