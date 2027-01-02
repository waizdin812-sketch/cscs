"""Convert lane runs and parking motions into continuous timed wheel poses."""
from dataclasses import dataclass
import numpy as np
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from motorgraph import unit,chain,sample,joined,axis,heading,eased
from itineraries import respace

@dataclass
class Trip:
    start:object
    end:object
    why:int
    runs:list
    data:np.ndarray
    length:float
    bend:float
    steep:float
    kink:float
    @property
    def duration(self):return float(self.data[-1,3])

def yaw_of(slot,city):
    return city.stops[slot].yaw if isinstance(slot,int) else slot.facing
def foot(slot,city):
    return city.stops[slot].foot if isinstance(slot,int) else chain(slot.walk)[-1]
def angle(yaw):return (yaw+180.)%360.-180.

def tarmac(p,move):
    distance=chain(p)
    # A gear change has two travel tangents, but the same physical
    # orientation. Fit each end in its own gear before combining them.
    bounds=np.r_[0,np.flatnonzero(move[:-1]!=move[1:])+1,len(move)-1]
    turn=np.zeros_like(p)
    for i,j in zip(bounds[:-1],bounds[1:]):
        t=distance[i:j+1]
        x=p[i:j+1]
        heading=unit(sample(x,t,t+1.131)-sample(x,t,t-1.131))
        near=np.minimum(t-t[0],t[-1]-t)
        raw=unit(sample(x,t,t+.201)-sample(x,t,t-.201))
        heading+=(raw-heading)*eased((1.02-near)/1.02)[:,None]
        turn[i:j+1]+=heading*move[i]
    turn=unit(turn)
    radians=np.unwrap(np.arctan2(turn[:,1],turn[:,0]))
    bend=(np.interp(distance+1.42,distance,radians)-np.interp(distance-1.42,distance,radians))/2.84
    return distance,turn,radians,bend

def envelope(limits,length):
    def fit(s,v,a):
        q=2.*a*s
        return np.sqrt(np.maximum(.0,np.minimum.accumulate(v*v-q)+q))
    v=fit(length,limits,2.166)
    return fit(length[-1]-length[::-1],v[::-1],3.297)[::-1]

def through(runs,city,first,last,why,cruise):
    poly=[r.p for r in runs]
    p=joined(*poly)
    sizes=[len(part)-1 for part in poly]
    maxv=np.repeat([r.speed for r in runs],sizes)
    flags=np.repeat([r.flags for r in runs],sizes)
    flags=np.r_[flags,flags[-1]]
    flags=flags.astype('i4')
    direction=np.where(flags&1,-1,1)
    shifts=np.flatnonzero(np.diff(direction)!=0)+1
    length,tangents,radians,bend=tarmac(p,direction)
    assert np.min(np.diff(length))>1.e-4,[r.label for r in runs]
    # Measured parking headings prevent body rotation on boarding. Small
    # differences at the very first or last sample ease out within 1 m.
    yaw=np.degrees(radians)
    for at,slot in [(0,first),(-1,last)]:
        change=angle(yaw_of(slot,city)-yaw[at])
        yaw+=change*eased(1.-abs(length-length[at])/1.34)
    pitch=np.degrees(np.arctan(tangents[:,2]))
    roll=np.zeros(len(p))
    index=0
    for sec,n in zip(runs,sizes):
        if sec.label in ('S1+','S1-','G2+','G2-'):
            deck=city.express[0 if sec.label.startswith('S1') else 5]
            if sec.label.startswith('S1'):deck=deck[(deck[:,7]>=11.1)&(deck[:,7]<=deck[-1,7]-10.1)]
            sign=1 if sec.label.endswith('+') else -1
            roll[index:index+n+1]=-np.degrees(np.arctan(deck[::sign,6]))*sign
        index+=n
    maxv=np.r_[maxv,maxv[-1]]
    v=np.minimum(cruise*maxv*(1.-.689*abs(tangents[:,2])),np.sqrt(2.402/np.maximum(.002,np.abs(bend))))
    v[[0,-1]]=0.
    v[shifts]=0.
    speed=envelope(v,length)
    time=np.r_[0.,np.cumsum(2.*np.diff(length)/np.maximum(.25,speed[1:]+speed[:-1]))]
    for j in shifts:time[j+1:]+=.56
    flags[1:]|=np.where(np.diff(speed)<-.117,2,0)
    flags[shifts]|=2
    # Turn indicators for an actual change of direction. Use metres, not
    # a fixed number of nodes on the tightly sampled parking curves.
    turn=bend*direction
    for sign,mask in [(1,4),(-1,8)]:
        active=(turn*sign>.056)
        prefix=np.r_[0,np.cumsum(active)]
        before=np.searchsorted(length,length-1.)
        after=np.searchsorted(length,length+9.6)
        flags[prefix[after]-prefix[before]>0]|=mask
    flags[(flags&12)==12]&=~12
    # Both ramps divide into two strips. A driver signals right when
    # returning to the outside lane at the end of a four-lane crossing.
    cursor=0
    for sec,size in zip(runs,sizes):
        if sec.merge:
            part=slice(cursor,cursor+size)
            along=length[part]-length[cursor]
            lamps=flags[part]
            alert=(along>=sec.merge-68.)&(along<=sec.merge)
            lamps[alert]=(lamps[alert]&~12)|4
        cursor+=size
    # Steering back into alignment is part of the same parking movement.
    # Keep one signal until the driver straightens in the traffic lane.
    for slot,subset,signal in ((first,slice(None,sum(sizes[:2])),8),(last,slice(-sum(sizes[-2:])-1,None),4)):
        if getattr(slot,'parallel',False):flags[subset]=(flags[subset]&~12)|signal
    # Keep straight express sections sparse. All steering and lamp
    # changes are retained, along with both sides of every splice.
    hold=np.ones(len(p),bool)
    hold[1:-1]=False
    hold[np.r_[0,np.cumsum(sizes)]]=True
    flips=flags[1:]!=flags[:-1]
    hold[1:]|=flips;hold[:-1]|=flips
    hold|=(length<12.)|(length>length[-1]-12.)|(np.abs(bend)>.054)
    for stride in [2,4,8,16]:
        mid=np.arange(stride//2,len(p)-stride//2,stride)
        a=mid-stride//2;b=mid+stride//2
        bad=(length[b]-length[a]>7.94)|(abs(time[mid]-(time[a]+time[b])*.5)>.025)
        bad|=(np.linalg.norm(p[mid]-(p[a]+p[b])*.5,axis=1)>.052)
        bad|=(abs(yaw[b]-yaw[a])>6.9)|(abs(pitch[b]-pitch[a])>3.11)
        hold[mid[bad]]=True
        hold[a[bad]]=True;hold[b[bad]]=True
    hold[::16]=True
    hold[-15:]=True
    x=np.c_[p*100.,time,angle(yaw),pitch,roll,flags][hold].astype('<f4')
    assert np.max(np.linalg.norm(np.diff(x[:,:3],axis=0),axis=1))<1080.
    assert np.min(np.diff(x[:,3]))>0.
    return Trip(first,last,why,runs,x,length[-1],abs(bend).max(),abs(tangents[:,2]).max(),abs(np.diff(yaw)).max())

