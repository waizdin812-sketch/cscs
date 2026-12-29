"""A closed, arc-length parameterized railway shared by track and timetable.

All distances in metres. Increasing chainage follows the outside of the main
islands clockwise. Stations have a 64 m straight through both train midpoints.
"""
import struct
import numpy as np
from math import pi,atan2
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree
from region import height,crc,writeint,Local

LEVEL=-54.
HALF=32.
TRACK=5.2
CARS=14.64

def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)

def smooth_track(xy):
    # Give bends into a short leg more space by weighting its end tangent.
    outgoing=np.roll(xy,-1,axis=0)-xy
    d=np.linalg.norm(outgoing,axis=1)
    a=unit(outgoing)
    # The westbound CBD link and the short turn by Nanbu use longer
    # neighbouring legs to turn their platforms toward the short bend.
    bias=np.ones_like(d)
    bias[[7,16]]=1.21
    bias[[8,17]]=.84
    heading=unit(a*bias[:,None]+np.roll(a,1,axis=0))
    legs=[];stops=[]
    for j,p in enumerate(xy):
        k=(j+1)%len(xy)
        v,u=heading[[j,k]]
        a=p+HALF*v;b=xy[k]-HALF*u
        tangent=np.stack((v,u))
        n=np.linalg.norm(a-b)
        assert n>60
        t=np.linspace(0.,1.,int(n*5)+7)
        # Find the tangent scale with the smallest peak curvature. The line
        # stays tangent to both station boxes, even across the last seam.
        opts=[]
        for f in (.27,.4,.56,.72,.8,.91,1.,1.12,1.24,1.37,1.53,1.66):
          for g in (.29,.45,.6,.77,.86,1.,1.14,1.27,1.42,1.61):
            fit=CubicHermiteSpline([0.,1.],np.stack([a,b]),tangent*n*np.array([[f],[g]]))
            s=np.linspace(0.,1.,201)
            dx,dy=fit(s,1).T;ddx,ddy=fit(s,2).T
            worst=np.max(abs(dx*ddy-dy*ddx)/(dx**2+dy**2)**1.5)
            over=max(0.,np.max(abs(fit(s)-1024))-2021)
            extra=(np.linalg.norm(np.diff(fit(s),axis=0),axis=1).sum()/n-1.)
            opts.append((max(worst,.008)+.006*extra+over,fit))
        fit=min(opts,key=lambda e:e[0])[1]
        curve=fit(t)
        dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
        query=np.linspace(0.,dist[-1],int(dist[-1]/3.2)+2)
        bend=np.stack([np.interp(query,dist,c) for c in curve.T],axis=1)
        legs.append(np.concatenate((p+v*np.arange(0,HALF,4)[:,None],bend[:-1],
                     xy[k]+u*np.arange(-HALF,0,4)[:,None])))
    begin=np.cumsum([0]+[len(q) for q in legs])
    chain=np.concatenate(legs)
    # Exclude neighbouring segments on the same rail. Any second point of
    # track within a tunnel width would make the tubes intersect.
    indices=cKDTree(chain).query_pairs(20.,output_type='ndarray')
    span=np.abs(indices[:,1]-indices[:,0])
    assert np.minimum(span,len(chain)-span).max()<10,'track fouling'
    chain=np.vstack((chain,xy[0]))
    step=np.diff(chain,axis=0)
    cum=np.r_[0.,np.cumsum(np.linalg.norm(step,axis=1))]
    force=np.linalg.norm(unit(step)-np.roll(unit(step),1,axis=0),axis=1)
    radius=np.linalg.norm(step,axis=1)/np.maximum(force,.00001)
    print('length',round(cum[-1],1),'stations',len(xy),'min R',round(radius.min(),2),'at',chain[radius.argmin()].round(1))
    print('extremes',chain.min(axis=0),chain.max(axis=0))
    for j,(start,end) in enumerate(zip(begin,begin[1:])):
        if radius[start:end].min()<75:print('sharp',j,xy[j],radius[start:end].min())
    assert np.max(abs(chain-[1024,1024]))<2037
    assert radius.min()>46
    return np.column_stack((chain,cum)),heading,begin[:-1]


# Concourse centres. Final pair points toward the connecting street or pier.
# Fourth column is an existing harbour level, None fits the natural ground.
STOPS=[
 ('北岸营区', -658,-745,15.69, -670,-745),
 ('石鲸湾',-42,-583,None,-63,-584),
 ('桥西',658,29,None,666,43),
 ('涧口火车站',1328,-138,4.86,1328,-146),
 ('北湾机场',1417,-628,26.41,1417,-640),
 ('东北客运港',2638,133,3.66,2638,117),
 ('新港街',2327,319,None,2305,325),
 ('北铸客运中心',2140,336,8.29,2140,348),
 ('榕市步行街',1846,240,5.04,1846,249),
 ('中心医院',1990,533,None,2005,517),
 ('玉湾大学',2333,635,None,2327,622),
 ('日光商场',2468,934,None,2459,934),
 ('明湾',1954,827,None,1954,818),
 ('海峡',1395,1186,None,1396,1177),
 ('旧港',2491,2552,None,2497,2574),
 ('天鹅岛',1728,2294,None,1725,2304),
 ('南埠学校',858,1828,None,858,1846),
 ('南岬',842,2119,None,846,2107),
 ('西南客运港',-620,2903,3.66,-642,2903),
 ('西汀',-714,2421,None,-703,2425),
 ('榕河',43,1871,None,43,1862),
 ('西岭',-332,593,None,-323,596),
 ('海风中学',-297,-54,None,-288,-54),
]

class Loop:
    def __init__(self,p):
        xy=np.array([[x,y] for name,x,y,*_ in STOPS],float)
        self.points,heads,self.stops=smooth_track(xy)
        self.shaft=[];self.concourse=[];self.halls={}
        for j,((name,x,y,z,rx,ry),heading) in enumerate(zip(STOPS,heads)):
            if z is None:z=round(float(height(p.h,xy[j:j+1])[0]),2)+.077
            self.shaft.append(Local(p,(x,y,z),atan2(rx-x,y-ry)))
            self.concourse.append(Local(p,(x,y,LEVEL),atan2(heading[1],heading[0])))
        depth=height(p.h,self.points[:,:2])-(LEVEL+6.4)
        assert depth.min()>12.
        p.stats.update(stations=len(xy),rail_metres=round(self.points[-1,-1]),
                       minimum_overburden=round(float(depth.min()),1))
    def save(self,p,survey):
        parts=[writeint(len(self.stops),len(self.points)),struct.pack('<fff',LEVEL,TRACK,CARS)]
        for j,s in enumerate(self.shaft):
            name=STOPS[j][0].encode('utf-8')
            assert len(name)<48
            parts.append(struct.pack('<i4f48s',int(self.stops[j]),*s.origin,s.angle,name))
        parts.append(np.ascontiguousarray(self.points,'<f4').tobytes())
        if self.halls:
            parts.append(writeint(len(self.halls)))
            for index,(s,label) in sorted(self.halls.items()):
                name=label.encode('utf-8')
                assert len(name)<48 and 12.<np.linalg.norm(s.origin[:2]-self.shaft[index].origin[:2])<140.
                parts.append(struct.pack('<i4f48s',index,*s.origin,s.angle,name))
        data=b''.join(parts)
        head=struct.pack('<iII',16004 if self.halls else 16003,survey,crc(data))
        (p.out/'Metro.rdg').write_bytes(head+data)
        with (p.out.parent/'stations.tsv').open('w') as f:
            for j,s in enumerate(self.shaft):
                q=self.concourse[j]
                print(j+1,STOPS[j][0],*np.round(s.origin,3),round(s.angle*180/pi,4),round(q.angle*180/pi,4),
                      round(self.points[int(self.stops[j]),2],2),sep='\t',file=f)

