"""Directed lanes on the actual paving survey, in metres.

A route goes through the square, along a measured lane and over a chosen
turn. Two opposite lanes on the same deck are never a junction. A change
of direction needs a surveyed driveway, a roundabout or a block.
"""
from collections import defaultdict
from dataclasses import dataclass,field
from math import pi,ceil,atan2
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from districts import DIST
from roadbook import arms

GATES={'stone':('north',15),'west':('west',26),'viaduct':('east',31),
       'oyster':('sw',41),'basalt':('se',44)}
FORKS={'41_44':[(775.,3960.,'dunes')],'42_43':[(787.,4828.,'estuary')],
       '46_47':[(2208.,5244.,'river')]}
BRANCH={'inland':('dunes','estuary'),'baygate':('river',52)}
# Outer street spacing and camber are those of roads.pad_lanes.
BLOCK={'W':4.25,'S':4.3,'N':4.4,'E':7.0}

def chain(p):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]

def unit(d):
    return d/np.maximum(1.e-9,np.linalg.norm(d[...,:2],axis=-1,keepdims=True))

def cross(v):
    return np.stack((-v[...,1],v[...,0]),axis=-1)

def sample(p,s,k):
    return np.stack([np.interp(k,s,c) for c in p.T],axis=-1)

def eased(p):
    v=np.clip(p,0.,1.)
    return v*v*(3.-2.*v)

def clean(p,tol=.06):
    p=np.asarray(p,float)
    q=chain(p)
    good=np.r_[True,np.diff(q)>tol]
    if not good[-1]:good[-2]=False;good[-1]=True
    return p[good]

def bezier(a,b,u,v,s,t,n):
    p=np.linspace(0.,1.,n+1)[:,None]
    return a*(1.-p)**3+3.*(a+u*s)*p*(1.-p)**2+3.*(b-v*t)*p**2*(1.-p)+b*p**3

def joined(*blocks):
    points=[blocks[0]]
    for p in blocks[1:]:
        assert np.linalg.norm(points[-1][-1,:3]-p[0,:3])<.001,(points[-1][-1],p[0])
        points.append(p[1:])
    return np.concatenate(points)

def heading(d):
    return np.degrees(np.arctan2(d[...,1],d[...,0]))

def axis(p):
    s=chain(p)
    return unit(sample(p,s,s+1.)-sample(p,s,s-1.))

@dataclass
class Lane:
    key:str
    a:object
    b:object
    source:str
    # Road-oriented chainage is retained in either direction. Access
    # aprons use this, never the chord distance between two ward pins.
    stations:np.ndarray
    xyz:np.ndarray
    direction:int
    speed:float=13.28
    offset:float=1.754
    def __post_init__(self):
        self.s=chain(self.xyz)
        self.length=float(self.s[-1])
        assert self.length>19.,self.key
        self.first=unit(self.xyz[1]-self.xyz[0])
        self.last=unit(self.xyz[-1]-self.xyz[-2])
    def at(self,v):return sample(self.xyz,self.s,v)
    def where(self,chainage):
        d=self.direction
        return float(np.interp(chainage,self.stations[::d],self.s[::d]))
    def slice(self,a,b):
        assert 0.<=a<b and b<=self.length+.01,(self.key,a,b,self.length)
        knots=self.xyz[(self.s>a+.304)&(self.s<b-.304)]
        return np.vstack((self.at(a),knots,self.at(b)))

def ward_axis(r,ward,end):
    pin=np.array(DIST[ward].point,dtype=float)
    v=r.coords[-1 if end else 0]-pin
    v[2]=0.
    assert abs(np.linalg.norm(v)-119.9)<.7,(r.name,ward,v)
    pin[2]+=.021+.006*int(abs(v[1])>1.)
    return pin,unit(v)

def motorways(world):
    links=arms(world)
    lanes={}
    for name,r in links.items():
        nodes=GATES.get(name,BRANCH.get(name))
        if not nodes:
            if '_' not in name:continue
            nodes=tuple(int(i) for i in name.split('_'))
        anchors=[(0.,nodes[0])]
        for x,y,key in FORKS.get(name,()):
            # The junction is the perpendicular projection on the actual
            # deck, which can differ by a few cm from the design spline.
            k=float(r.s[np.argmin(np.linalg.norm(r.coords[:,:2]-[x,y],axis=1))])
            v=np.linspace(max(.0,k-6.),min(r.run,k+6.),301)
            k=v[np.argmin(np.linalg.norm(r.at(v)[:,:2]-[x,y],axis=1))]
            anchors.append((k,key))
        anchors.append((r.run,nodes[-1]))
        for i,((u,a),(v,b)) in enumerate(zip(anchors,anchors[1:])):
            prefix=name+('.'+str(i) if len(anchors)>2 else '')
            side=min(2.69,max(1.46,r.half*.469))
            k0=10.2 if isinstance(a,int) or a not in ('north','se','sw','east','west') else .0
            k1=10.2
            start=u+k0;end=v-k1
            # The old street enters the side of each landing. Stop the
            # intercity ribbon at its tangent, before the surveyed turn.
            if not i and name in GATES:
                start={'stone':21.4,'west':14.5,'viaduct':16.6,'oyster':8.1,'basalt':14.9}[name]
            if isinstance(a,int):start-=119.9
            if isinstance(b,int):end+=119.9
            s=np.linspace(start,end,ceil((end-start)/3.817)+1)
            c=r.at(s)
            n=r.cross(s)
            step=np.full(len(s),side)
            if r.kind=='bridge':
                # Four marked lanes on the east crossing. Keep the inside
                # lane clear for passing and merge over the two approaches.
                outside=r.half*.75-.103
                step+=(outside-side)*eased((s-start)/67.)*eased((r.run-s)/61.)
            for ward,reverse in [(a,False),(b,True)]:
                if not isinstance(ward,int):continue
                pin,outward=ward_axis(r,ward,reverse)
                how=(r.run-s if reverse else s)+119.9
                pad=how<=119.9
                c[pad]=pin+how[pad,None]*outward
                n[pad]=cross(outward)*(-1. if reverse else 1.)
                step+=((2.29 if DIST[ward].coast=='E' else 1.813)-side)*eased((154.-how)/52.)
            for sign in (1,-1):
                key=prefix+('+' if sign==1 else '-')
                pos=c.copy()
                pos[:,:2]+=sign*step[:,None]*n
                pos[:,2]+=.018
                # Hold both lanes slightly inboard on the inside of the cut.
                if name=='basalt':
                    pos[:,:2]-=n*eased((48.-np.abs(s-267.))/33.)[:,None]*(1.16 if sign>0 else .815)
                speed=17.32 if name=='viaduct' else 15.64 if r.half>=5. else 13.71
                lanes[key]=Lane(key,a if sign>0 else b,b if sign>0 else a,name,
                                s[::sign],pos[::sign],sign,speed,side)
    return links,lanes

def square(a,b):
    """Transition on a street crossing. Leave both pavements for walkers."""
    assert a.b==b.a
    u,v=a.last,b.first
    p,q=a.xyz[-1],b.xyz[0]
    along=float(u[:2]@v[:2])
    if along<-.66:return None
    distance=np.linalg.norm((q-p)[:2])
    if distance<1.18:return None
    target=(q-p)[:2]
    if target@u[:2]<2.0 or target@v[:2]<2.0:return None
    # Enter turns earlier than a quadratic which pivots on the centre.
    # The rear wheels of a van stay inside the asphalt, clear of kerbs.
    h=.369*distance if along>.743 else .451*distance
    # At the two four-lane squares on the eastern waterfront, start
    # left turns sooner. Two opposing turning vans pass off-centre
    # without bringing their rear corners together on the diagonal.
    if a.b in (31,32) and abs(along)<.32 and cross(u)@v[:2]<-.82:
        h=.392*distance
    return bezier(p,q,u,v,h,h,ceil(distance/.713))

def town_turn(a,b):
    # At the two outlying terminal ports use the entire four-way square
    # for the return movement, well past the harbour bridge and the shops.
    u=unit(a.last[:2])
    side=cross(u)
    centre=np.asarray(DIST[a.b].point,float)
    points=[]
    # Leave room for the rear axle of a loaded box truck. Even its
    # outside front corner stays within the paved market square.
    radius=4.14
    for sign,p in [(1,a.xyz[-1]),(-1,b.xyz[0])]:
        v=p[:2]-centre[:2]
        t=np.linspace(0.,1.,21)
        z=p[2]+(a.xyz[-1,2]+b.xyz[0,2]-2.*p[2])*.5*eased(t)
        xy=centre[:2]+np.outer((v@u)*(1.-t),u)+np.outer((v@side)*(1.-eased(t))+sign*radius*eased(t),side)
        q=np.c_[xy,z]
        points.append(q)
    alpha=np.linspace(.0,np.pi,23)[1:-1]
    turn=centre[:2]+radius*(np.outer(np.sin(alpha),u)+np.outer(np.cos(alpha),side))
    return np.vstack((points[0],np.c_[turn,np.full(len(turn),points[0][-1,2])],points[1][::-1]))

def junctions(lanes):
    inbound=defaultdict(list)
    outbound=defaultdict(list)
    turns={}
    for r in lanes.values():
        inbound[r.b].append(r)
        outbound[r.a].append(r)
    for pivot,roads in inbound.items():
        for a in roads:
            for b in outbound[pivot]:
                if a.source==b.source and a.direction!=b.direction:
                    if pivot in (62,64):turns[a.key,b.key]=town_turn(a,b)
                    continue
                arc=square(a,b)
                if arc is not None:turns[a.key,b.key]=arc
    return turns

def oriented(p):
    f=axis(p)
    return np.c_[p,heading(f),np.degrees(np.arctan(f[:,2]))]

def check(f,label,p,step=1.351,roll=None):
    s=chain(p)
    if np.any(np.diff(s)<.002):raise ValueError(label)
    q=np.linspace(0.,s[-1],1+ceil(s[-1]/step))
    sites=sample(p,s,q)
    d=unit(sample(p,s,q+1.46)-sample(p,s,q-1.46))
    a=heading(d)
    rise=np.degrees(np.arctan(d[:,2]))
    roll=np.interp(q,s,roll) if roll is not None else np.zeros(len(q))
    for j,(x,y,z) in enumerate(sites):
        f.write(f"{label}:{j}\t{x:.4f}\t{y:.4f}\t{z:.4f}\t{a[j]:.3f}\t{rise[j]:.3f}\t{roll[j]:.3f}\n")

