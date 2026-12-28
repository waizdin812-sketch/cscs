"""Passage from the southwestern docks to the northeastern waterfront.

The route, bridge watches and map icon use the same clock. In harbour the
ship shifts sideways under thrusters. Turns take place away from the berth.
The incoming heading is never flipped in place by changing the clock.
"""
from structures import *
from sites import height
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
import csv,struct,json
WEST=(-668.,2941.)
EAST=(2678.,86.)
WATER=-.06
DRAFT=6.85
LENGTH=224.
BREADTH=32.2
# Local x forward. The promenade and bow overhang the underwater shoulders.
RIBS=np.array([[-111.,10.28],[-104.,13.93],[-85.,15.96],[-59.,16.1],[49.,16.1],
               [73.,15.3],[92.,12.2],[103.,8.4],[110.,3.67],[113.,.56]])
def ease(t):
    return t*t*(3.-2.*t)
def straight(a,b,seconds):
    t=np.linspace(0.,1.,int(seconds*2)+1)
    return np.column_stack([seconds*t,a+(np.subtract(b,a))[None,:]*ease(t[:,None])])
def mainline(start,end,seconds,back):
    pts=np.array([start,(-345.,2951.),(0.,2910.),(346.,2804.),(872.,2701.),
        (1191.,2694.),(1471.,2801.),(1748.,2912.),(1973.,2962.),(2292.,2973.),
        (2595.,2972.),(2763.,2953.),(2888.,2894.),(2963.,2790.),(2993.,2597.),
        (3007.,2311.),(3014.,2011.),(3015.,1746.),(3002.,1448.),(3009.,1157.),
        (3016.,898.),(3022.,674.),(3011.,471.),(2949.,329.),(2852.,231.),end],float)
    if back:
        pts=np.array([start,*[q for q in pts[1:] if q[0]>start[0]+120.]],float)
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    route=CubicSpline(lengths,pts,bc_type=((1,[1.,0.]),(1,[0.,-1.])))
    arc=np.linspace(0.,lengths[-1],5001)
    xy=route(arc)
    heading=np.unwrap(np.arctan2(*route(arc,1).T[::-1]))
    radius=np.abs(np.gradient(heading,arc))
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    # Restrict the rate of turn and slow down in both channels. The
    # acceleration and braking envelope is a function of distance.
    ahead=np.sqrt(2.*.156*length)
    astern=np.sqrt(2.*.173*(length[-1]-length))
    def travel(v):
        speed=np.minimum.reduce([ahead,astern,np.sqrt(.272/np.maximum(radius,1e-7)),np.full_like(ahead,v)])
        speed=np.sqrt(np.minimum.accumulate(speed**2-.34*length)+.34*length)
        speed=np.sqrt(np.maximum(0.,np.minimum.accumulate((speed**2+.34*length)[::-1])[::-1]-.34*length))
        return np.r_[0.,np.cumsum(2.*np.diff(length)/(speed[:-1]+speed[1:]))]
    slow,fast=.8,16.75
    for _ in range(28):
        mid=(slow+fast)*.5
        if travel(mid)[-1]>seconds:slow=mid
        else:fast=mid
    clock=travel(fast)
    print('passage',start,end,'required',seconds,'minimum',round(travel(16.75)[-1],2),'speed',round(fast,2),flush=True)
    if abs(clock[-1]-seconds)>.025:raise ValueError(('infeasible crossing',clock[-1],seconds))
    frames=np.linspace(0.,seconds,int(seconds*2)+1)
    if back:clock=clock[-1]-clock[::-1];xy=xy[::-1];heading=heading[::-1]+pi
    course=np.column_stack([frames,np.interp(frames,clock,xy[:,0]),np.interp(frames,clock,xy[:,1]),
        np.interp(frames,clock,heading)*180./pi])
    return course

def chain(*parts):
    result=parts[0]
    for other in parts[1:]:
        if not np.allclose(result[-1,1:],other[0,1:],atol=.01):
            raise ValueError(('join',result[-1],other[0]))
        result=np.vstack([result,other[1:]+[result[-1,0],0.,0.,0.]])
    return result
def basin(h):
    # Find a turning circle with space for both overhangs. Take the
    # southwestern pier face and map boundary into account.
    import cv2
    y,x=np.mgrid[2500:3073:2,-980:880:2]
    bed=height(h,np.stack((x,y),axis=2))
    empty=(bed<-(DRAFT+1.19)).astype('u1')
    empty[(y<2920)&(x< -512)]=0
    empty[:,[0,-1]]=0
    empty[0]=0;empty[-1]=0
    radius=cv2.distanceTransform(empty,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)*2.
    for width in (117.5,115.,113.6):
        ok=(radius>width)&(x> -470)&(x<=-193)
        if ok.any():
            choices=np.column_stack([x[ok],y[ok]])
            i=np.argmin(choices[:,0]+.13*abs(choices[:,1]-2941.))
            pick=choices[i].tolist()
            print('western swing basin',pick,radius[ok][i])
            return tuple(pick)
    return (57.,2904.)

def voyages(h):
    b=basin(h)
    e=(2801.,87.)
    # The main line connects the outboard position at each stop. The
    # eastbound vessel arrives bow first. Westbound she backs into berth
    # after turning in the surveyed basin, bow out for the next sailing.
    arc1=mainline(WEST,e,724.,False)
    outward=chain(arc1,straight((*e,-90.),(*EAST,-90.),66.))
    up=straight((*EAST,-90.),(*e,-90.),59.)
    turn=straight((*e,-90.),(*e,90.),80.)
    # Keep the basin join in increasing x even when its survey position
    # differs slightly between terrain revisions.
    tail=max(85.,math.ceil(np.linalg.norm(np.subtract(WEST,b))*.337))
    seconds=881.-59-80-76-tail
    arc2=mainline(b,e,seconds,True)
    home=chain(up,turn,arc2,straight((*b,180.),(*b,360.),76.),
               straight((*b,360.),(*WEST,360.),tail))
    return [outward,home]

def check(h,route):
    xs=np.linspace(-111,113,113)
    half=np.interp(xs,RIBS[:,0],RIBS[:,1])
    # Test the full beam and keel, including intermediate orientations
    # during slow slewing. The underside is conservatively flat here.
    samples=np.stack(np.broadcast_arrays(xs,np.linspace(-1,1,17)[:,None]*half),axis=-1).reshape(-1,2)
    top=-1000.;bounds=np.ones(2)*1.e6
    worst=None
    for frames in np.array_split(route,36):
        angle=frames[:,3]*pi/180
        dx=np.stack([np.cos(angle),np.sin(angle)],axis=1)
        dy=dx[:,::-1]*[-1,1]
        p=frames[:,None,1:3]+dx[:,None]*samples[None,:,0,None]+dy[:,None]*samples[None,:,1,None]
        depth=height(h,p)
        if depth.max()>top:
            j,k=np.unravel_index(np.argmax(depth),depth.shape)
            worst=[*map(float,frames[j]),*map(float,p[j,k])]
            top=float(depth[j,k])
        bounds=np.minimum(bounds,np.minimum(p+1024.,3072.-p).min((0,1)))
    speed=np.linalg.norm(np.diff(route[:,1:3],axis=0),axis=1)/np.diff(route[:,0])
    distance=float(np.linalg.norm(np.diff(route[:,1:3],axis=0),axis=1).sum())
    print('voyage',round(distance,2),'clearance',-top-DRAFT+WATER,'closest',worst,'edges',bounds,'elapsed',route[-1,0],flush=True)
    return dict(metres=round(distance,2),seconds=route[-1,0],top=top,
                keel_margin=-top-DRAFT+WATER,critical=worst,map_margin=bounds.tolist(),
                max_speed=float(np.max(speed)),frames=len(route))

def write(raw,out):
    result=voyages(raw)
    info=[check(raw,q) for q in result]
    for k,v in enumerate(result):
        np.savetxt(out/('passage_%d.tsv'%k),v,fmt='%.5f',delimiter='\t',header='time\tx\ty\theading',comments='')
    (out/'passages.json').write_text(json.dumps(info,indent=1))
    if any(min(r['map_margin'])<1.5 or r['keel_margin']<.74 for r in info):
        raise ValueError('ship channel unavailable')
    return result

if __name__=='__main__':
    write(np.load(sys.argv[1])['raw'],Path(sys.argv[2]))
