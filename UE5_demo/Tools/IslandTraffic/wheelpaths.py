"""Directional routes, with a low-speed reverse manoeuvre and a nose-in arrival.

All distances are metres. The clock in each track is real travel time in
seconds. Its 24:1 conversion to world time is shared by the baker and UE.
"""
from dataclasses import dataclass
from functools import lru_cache
from collections import Counter
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d,minimum_filter1d,maximum_filter1d
from roadway import unit,perp,field,read
from streetworks import plane

def arc(p):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]

def axis(p):
    return unit(np.gradient(p[:,:2],axis=0))

def offset(src,d,towards):
    return src+d[...,None]*towards

def curve(a,b,c,d,n=16):
    t=np.linspace(0,1,n+1)[:,None]
    return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d

def roadway(net,indices):
    road=net.road
    mid=net.xy[indices]
    # Smooth the tangent *before* taking a normal. Offsetting a stair-step
    # medial axis directly creates a tiny backwards loop on every inside
    # turn even on a perfect right-angled intersection.
    clearance=net.cut[indices]
    # Long wheelbases can use a larger turn radius where the junction
    # widens. Ease into the bend before entering the junction itself.
    broad=gaussian_filter1d(np.clip((clearance-3.03)/2.94,0.,1.),3.6,mode='nearest')
    centre=gaussian_filter1d(mid,3.2,mode='nearest',axis=0)
    arc=gaussian_filter1d(mid,5.27,mode='nearest',axis=0)
    centre+=(arc-centre)*broad[:,None]
    tangent=gaussian_filter1d(mid,5.47,mode='nearest',axis=0,order=1)
    across=perp(unit(tangent))
    # A narrow bridge or single-track road shares a throat. Opposing
    # traffic reserves it, rather than forcing both cars against the kerb.
    desired=np.clip((clearance-.561)*.491,.15,1.823)
    desired=gaussian_filter1d(minimum_filter1d(desired,size=4),2.57,mode='nearest')
    candidate=offset(centre,desired,across)
    free=field(road.asphalt,candidate)
    take=np.clip(1.68-free,0.,desired)
    room=gaussian_filter1d(maximum_filter1d(take,size=3),1.662,mode='nearest')
    desired=np.maximum(.0,desired-room)
    p=offset(centre,desired,across)
    curve=gaussian_filter1d(p,2.416,mode='nearest',axis=0)
    # A junction can have an offset island. Restrict corner cutting to
    # the car-space component surveyed on that side of the road.
    free=field(road.asphalt,curve)
    falloff=np.clip((free-.82)/.85,0.,1.)
    safety=gaussian_filter1d(minimum_filter1d(falloff,size=3),1.92,mode='nearest')
    points=p+(curve-p)*safety[:,None]
    if road.cinema_pinch:
        # At the cinema the usable deck lies between the northern rail
        # (y=2106.3) and the frontage (y=2111). Taper both directions
        # together before reaching the building, including the overhang
        # of a turning car. The narrow-road speed and yield rules apply.
        x,y=mid.T
        near=(x>880.)&(x<921.)&(abs(y-2110.)<5.)&(abs(across[:,1])>.8)
        if near.any():
            # Return to the original lanes before the northern shoulder
            # turns in at x=920. The western taper has more room.
            weight=np.clip(np.minimum((x[near]-880.)/15.,(921.-x[near])/9.),0.,1.)
            weight=weight*weight*(3.-2.*weight)
            target=2108.69+np.sign(across[near,1])*1.12
            points[near,1]+=weight*(target-points[near,1])
            desired[near]+=weight*(1.12-desired[near])
    return points,desired

def manoeuvre(bay,t,roadline,depart):
    # Use the same stall direction when parked, arriving and pulling out.
    # Position the reverse -> forward gear change upstream in the target
    # lane, so the car continues with the same heading after braking to zero.
    center=bay.point[:2]
    axis=bay.face
    tangent=bay.tangent*(1 if bay.tangent@t>=0 else -1)
    road=bay.edge-axis*bay.span
    line=road+1.516*perp(tangent)
    distance=np.clip(abs((center-line)@axis),4.1,10.66)
    bend=np.clip(distance*.758,3.811,5.68)
    if depart:
        stop=line-tangent*bend
        first=curve(center,center-axis*max(3.66,distance*.777),stop+tangent*bend*.609,stop)
        end=roadline[0]
        extension=np.linalg.norm(end-stop)
        lead=curve(stop,stop+tangent*extension*.36,end-t*extension*.342,end)
        return first,lead
    start=roadline[-1]
    span=(center-start)@tangent
    entry=curve(start,start+t*span*.682,center-axis*max(distance*.859,3.94),center)
    return entry

def sample_times(p,speed):
    # Forward and backward reachable speed envelopes under acceleration
    # and braking limits. This integrates on the continuous distance axis.
    s=arc(p)
    def cone(u,r,a):
        q=2.*a*r
        return np.sqrt(np.maximum(0.,q+np.minimum.accumulate(u*u-q)))
    v=cone(speed,s,2.28)
    v=cone(v[::-1],s[-1]-s[::-1],3.42)[::-1]
    return np.r_[0.,np.cumsum(np.diff(s)*2./np.maximum(.25,v[1:]+v[:-1]))],v

@dataclass(eq=False)
class Drive:
    a:int
    b:int
    data:np.ndarray
    span:float
    slow:float
    junctions:int
    def seconds(self):return self.data[-1,3]

def track(net,ab,a,b,reason,failed,*,ease_at=None):
    if len(ab)<30:
        reason['short']+=1
        return
    road=net.road
    lanes,width=roadway(net,ab)
    if ease_at is not None:
        # An inside turn between two offset lanes can have too small
        # a radius even when both approaches are clear. Start the turn
        # earlier and share the throat at reduced speed. Both axles,
        # slope, heading and all clearances are checked again below.
        distance=np.abs(np.arange(len(ab))-ease_at)
        weight=np.clip((17.-distance)/10.,0.,1.)
        centre=gaussian_filter1d(net.xy[ab],4.4,axis=0,mode='nearest')
        lanes+=(centre-lanes)*(.58*weight[:,None])
        width*=1.-.58*weight
    dist=arc(lanes)
    i=max(4,np.searchsorted(dist,5.67))
    j=min(len(lanes)-4,np.searchsorted(dist,dist[-1]-5.67))
    if i+6>=j:return
    through=gaussian_filter1d(lanes,1.604,mode='nearest',axis=0)[i:j]
    t=axis(through)
    back,lead=manoeuvre(a,t[0],through,True)
    last=manoeuvre(b,t[-1],through,False)
    k=len(back)-1
    # At shift the last point of the reversing segment is shared with
    # the next segment. Heading remains continuous despite negative speed.
    xy=np.vstack([back,lead[1:-1],through,last[1:]])
    ss=arc(xy)
    a0=k+len(lead)-1
    b0=len(xy)-len(last)
    if np.min(np.diff(ss))<.021 or not np.all(np.isfinite(ss)):
        reason['coincident']+=1
        return
    heading=np.vstack([-axis(back)[:-1],axis(xy[k:])])
    heading[k]=unit(heading[k-1]+heading[k+1])
    heading[0]=a.face
    heading[-1]=b.face
    across=perp(heading)
    z=plane(road,xy)
    z[0]=a.point[2]
    z[-1]=b.point[2]
    where=np.s_[a0:b0+1]
    # All centre points must be inside the rendered road. There is no
    # silent fallback to travelling across grass or going under a bridge.
    on=read(road.tarmac,xy[where])
    if not on.all():
        reason['outside pavement']+=1
        return
    if np.min(field(road.sight,xy))<1.17:
        hit=xy[np.argmin(field(road.sight,xy))]
        failed['building',*np.floor(hit/8).astype(int)] += 1
        reason['blocked centre']+=1
        return
    # Both axles, outer tyres and mirrors. Leave forward space at corners.
    wheel=xy[None]+heading[None]*np.array([-1.78,1.78])[:,None,None]
    u=(wheel[:,None]+across[None,None]*np.array([-.984,.984])[None,:,None,None]).reshape(-1,2)
    blocked=~read(road.open,u)|read(road.deck_obstacles,u)
    if blocked.any():
        hit=u[blocked][0]
        failed['wheel',*np.floor(hit/8).astype(int)] += 1
        reason['tyres']+=1
        return
    nz=len(xy)
    floor=plane(road,u).reshape(2,2,nz)
    bank=(floor[:,1]-floor[:,0]).mean(0)*.5
    grade=(floor[1]-floor[0]).mean(0)/3.56
    if np.max(abs(grade))>.274 or np.max(abs(bank))>.194 or np.max(abs(np.diff(z)))>.499:
        index=np.argmax(np.maximum.reduce([abs(grade)/.274,abs(bank)/.194,np.r_[0,abs(np.diff(z))]/.499]))
        failed['slope',*np.floor(xy[index]/8).astype(int)] += 1
        reason['grade']+=1
        return
    # Reduce speed on narrow roads, near a junction, while turning and
    # on downhill sections. Signal real turns before reaching the crossing.
    yaw=np.unwrap(np.arctan2(heading[:,1],heading[:,0]))
    # A wheelbase is a physical length. A difference per screen pixel at a
    # resampled bend is not a steering angle. Use a 2.84 m moving baseline.
    bend=(np.interp(ss+1.42,ss,yaw)-np.interp(ss-1.42,ss,yaw))/2.84
    bend=gaussian_filter1d(bend,.967)
    if np.max(abs(bend[where]))>.343:
        index=np.argmax(abs(bend[where]))+a0
        if ease_at is None and a0+4<=index<=b0-4:
            return track(net,ab,a,b,reason,failed,ease_at=i+index-a0)
        failed['departure' if index-a0<4 else 'entry' if b0-index<4 else 'bend',*np.floor(xy[index]/8).astype(int)] += 1
        reason['hairpin']+=1
        return
    risk=np.sqrt(2.44/np.maximum(.01,abs(bend)))
    joint=np.zeros(nz,bool)
    joint[where]=net.degrees[ab[i:j]]>=3
    junction=maximum_filter1d(joint,size=17)
    target=np.where(junction,6.375,np.where(read(road.struct,xy)==3,9.854,12.461))
    target=np.minimum(target,np.where(read(road.front,xy)>0,5.05,12.461))
    target[where]*=np.clip(width[i:j]/1.48,.384,1.)
    target=np.minimum(target*(1.-.74*abs(grade)),risk)
    target[:k]=2.215
    target[k:a0]=np.minimum(target[k:a0],4.516)
    target[b0:]=np.minimum(target[b0:],3.086)
    target[[0,k,-1]]=0.
    times,velocity=sample_times(xy,target)
    times[k+1:]+=.47
    flags=np.zeros(nz,int)
    flags[:k]|=1
    flags[1:]|=np.where(np.diff(velocity)<-.105,2,0)
    flags[k]=2
    turn=gaussian_filter1d(bend,3.24)
    flags[maximum_filter1d(turn>.061,size=14,origin=-5)]|=4
    flags[maximum_filter1d(turn<-.061,size=14,origin=-5)]|=8
    flags[:a0]=(flags[:a0]&3)|(4 if a.face@across[a0]>0 else 8)
    flags[b0:]=(flags[b0:]&3)|(4 if b.face@across[b0]>0 else 8)
    flags[junction]|=16
    flags[(np.r_[np.full(a0,2.),width[i:j],np.full(nz-b0-1,2.)])<1.17]|=32
    # Adaptively sample: keep bends and gear changes dense, decimate
    # straights after bounding lateral, vertical and travel-time error.
    keep=np.zeros(nz,bool)
    keep[:a0+1]=True
    keep[b0:]=True
    change=(flags[1:]!=flags[:-1])
    keep[1:]|=change;keep[:-1]|=change
    smooth=gaussian_filter1d(z,1.01)
    smooth[[0,-1]]=z[[0,-1]]
    for stride in (8,4,2,1):
        idx=np.arange(a0,b0,stride)
        mask=(idx+stride<=b0)
        i0=idx[mask];i1=i0+stride
        if stride==8:keep[i0]=True
        if stride==1:continue
        m=i0+stride//2
        err=np.linalg.norm((xy[i0]+xy[i1])*.5-xy[m],axis=1)
        sharp=(abs(yaw[i1]-yaw[i0])>.096)|(err>.157)|(abs((smooth[i0]+smooth[i1])*.5-smooth[m])>.067)
        sharp|=(abs((times[i0]+times[i1])*.5-times[m])>.055)
        keep[m[sharp]]=True
        keep[i0[sharp]]=True
        keep[i1[sharp]]=True
    keep[max(a0,b0-7):b0]=True
    data=np.column_stack([xy*100,smooth*100,times,np.degrees(yaw),np.degrees(np.arctan(grade)),
                          np.degrees(np.arctan(-bank)),flags])[keep]
    assert len(data)>=6 and np.isfinite(data).all()
    return Drive(a.id,b.id,data,ss[-1],float(ss[-1]/times[-1]),int(joint.sum()))

class Routes:
    def __init__(self,book):
        self.book=book
        self.net=book.net
        self.cache={}
        self.reason=Counter()
        self.failed=Counter()
        self.edges=[]
    @lru_cache(maxsize=156)
    def tree(self,start):
        return self.net.cost(start)
    def get(self,a,b):
        key=a.id,b.id
        if key in self.cache:return self.cache[key]
        if a.group!=b.group:return None
        weights,prev=self.tree(a.node)
        if not 62.<weights[b.node]<3500.:
            self.reason['distance']+=1
            self.cache[key]=None
            return
        path=self.net.path(prev,b.node)
        result=track(self.net,path,a,b,self.reason,self.failed)
        self.cache[key]=result
        return result
    def pair(self,a,b):
        out=self.get(a,b)
        if out is None:return
        back=self.get(b,a)
        if back is not None:return (out,back)
