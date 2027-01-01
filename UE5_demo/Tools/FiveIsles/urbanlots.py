"""Survey and lay out back streets on the grade of each settlement.

Frontage is measured in the frame of the new lane. An approach may only
bridge the known roadside drainage cut. Beyond the first level point every
building, terrace and footway needs free, level land. Work with the occupied
mask after public courts and before planting.
"""
from dataclasses import dataclass
import numpy as np
from clearings import Strip,basis
from streetplan import XY,SIZE,SCALE
from districts import DIST

@dataclass
class Landing:
    front:float     # centre along the street
    face:int        # -1 or +1 side of street
    span:float
    depth:float
    kind:str
    def frame(self,t,lane):
        return t.shift(x=self.face*(lane.half+lane.verge),y=self.front,theta=-self.face*np.pi*.5)
    def corners(self,lane,margin=.0):
        P=lane.base()
        x0=lane.half+lane.verge
        return [P.local(self.face*x,self.front+sign*(self.span*.5+margin)) for sign in (-1,1)
                for x in (lane.half-margin,x0+self.depth+margin)]

@dataclass
class Street:
    axis:int
    u:float
    edge:float
    gap:float
    half:float
    verge:float
    reach:float
    addresses:list
    def base(self):
        return Strip(self.axis,*map(float,np.array([self.u,self.edge])@basis(self.axis)),
            self.half*2,self.reach,.0)

# Front face x depth. Commercial homes, ordinary walk-ups, terraces and
# industrial side buildings use different structural bays. Each type has a
# built entrance, occupied rooms and a window arrangement for its use.
CIVIC=[('row',14.5,13.),('court',19.,16.),('corner',22.,18.),('arcade',29.,16.)]
COMPACT=[('row',14.5,13.),('terrace',11.,11.5),('lodge',16.,12.)]
SMALL=[('lodge',16.,12.),('house',14.,13.),('garden',16.,14.5)]
WORKS=[('loft',19.,17.),('hall',23.,17.),('bay',29.,21.),('row',14.5,13.)]

def schedule(k):
    if k in (31,32,33,34,35,36):return CIVIC,6,19
    if k in (37,38,39,40,62):return WORKS,5,14
    if k in (15,16,17,24,25,26,28,30,41,42,43,44,45,47,51,52,55,56,61):return COMPACT,3,7
    if k in (18,19,20,23,27,29,46,48,49,50,57,59,60):return SMALL,2,4
    return SMALL,1,2

def rank(a,seed,choices,half,verge,count):
    # Survey the four sides together before deciding where to insert a lane.
    # Every 25 cm cell is checked, including corners and the open forecourt.
    depthlimit=136.5 if DIST[a.k].coast=='E' else 120.5
    taken=(a.mask!=0)
    steep=np.abs(a.zone)>.048
    drainage=(a.zone<-.954)|(a.zone>.052)
    start=int(a.index(a.edge+.708))
    end=int(a.index(depthlimit))
    b=int(np.ceil(SCALE*(half+.51)))
    step=max(6,round(2.196*SCALE))
    # Keep the street mouth clear of the lamps. Width includes vehicles
    # only where those lanes connect to the service roads.
    best=None
    score=.0
    order=list(range(4));seed.shuffle(order)
    for axis in order:
        used=np.rot90(taken,axis)[start:end]
        notflat=np.rot90(steep,axis)[start:end]
        obstacles=(used|np.rot90(drainage,axis)[start:end])
        blocked=used|notflat
        # Horizontal clear run to each side of every sample in one pass.
        bins=np.arange(SIZE,dtype='i4')[None,:]
        left=np.maximum.accumulate(np.where(blocked,bins,0),axis=1)
        right=np.minimum.accumulate(np.where(blocked,bins,SIZE)[:,::-1],axis=1)[:,::-1]
        for u in range(int(a.index(-113.))+int(seed.integers(0,step)),int(a.index(113.)),step):
            x=XY[u]
            if abs(x)<21.5 or min(abs(abs(x)-lamp) for lamp in (20.,68.,100.))<half+1.47:continue
            rows=slice(u-b,u+b+1)
            clamped=obstacles[:,rows].any(axis=1)
            hits=np.flatnonzero(clamped)
            last=int(hits[0]) if len(hits) else end-start
            if last<21*SCALE:continue
            changes=notflat[:last,rows].any(axis=1)
            safe=np.flatnonzero(~changes)
            if not len(safe):continue
            first=int(safe[0])
            if first>19*SCALE:continue
            corners=np.flatnonzero(changes[first:])
            if len(corners):last=first+int(corners[0])
            if last-first<14*SCALE:continue
            start_y=first+int(SCALE*1.5)
            curb=half+verge
            gaps=((-1,(u-left[:,u])/SCALE-curb),(1,(right[:,u]-u)/SCALE-curb))
            frontages=[]
            for side,extent in gaps:
                j=start_y
                while last-j>10*SCALE:
                    matches=[]
                    for kind,w,d in choices:
                        bld=int((w+1.5)*SCALE)
                        stop=j+bld
                        if stop>=last:continue
                        avail=extent[j:stop+1].min()
                        if avail>=d+.831:
                            matches.append((seed.uniform(.0,6.)+w*.38,kind,w,d,bld))
                    if not matches:
                        j+=3
                        continue
                    _,kind,w,d,bld=max(matches)
                    center=float(XY[start+j]+bld/(2.*SCALE)-a.edge)
                    frontages.append(Landing(center,side,w,d,kind))
                    j+=bld+int(seed.integers(1,5))
            if not frontages:continue
            frontages.sort(key=lambda v:v.front)
            frontages=frontages[:count]
            far=max(row.front+row.span*.5 for row in frontages)
            length=min(float(XY[start+last-1]-a.edge),far+1.64)
            if length<far+.067:continue
            gap=float(max(1.43,XY[start+first]-a.edge))
            score0=sum(row.span*row.depth for row in frontages)
            points=score0-4.1*length+seed.uniform(-68.,74.)-gap*2.
            if points>score:
                score=points
                best=Street(axis,float(x),a.edge,gap,half,verge,length,frontages)
    return best

def street_survey(a):
    seed=np.random.default_rng(66719+13*a.k)
    choices,allowed,quantity=schedule(a.k)
    lanes=[]
    urban=DIST[a.k].coast=='E'
    for i in range(allowed):
        half=(2.293 if urban else 1.847) if i<2 else 1.573
        verge=2.23 if urban else 1.73
        got=rank(a,seed,choices,half,verge,quantity)
        if not got:
            if i<2:continue
            break
        lanes.append(got)
        a.take(got.base(),14,.397)
        for b in got.addresses:
            a.block.draw(a.origin+b.corners(got,.573),14)
        quantity-=len(got.addresses)
        if quantity==0:break
    return lanes


def exports(book,k,lanes):
    for j,b in enumerate(lanes):
        for c in b.addresses:
            print(k,j,b.axis,b.u,b.gap,b.half,b.reach,c.kind,c.front,c.span,c.depth,c.face,sep='\t',file=book)

def sections(file):
    from collections import defaultdict
    groups=defaultdict(list)
    for line in file.read_text().splitlines():
        sk,sj,axis,u,gap,half,reach,kind,m,w,d,face=line.split('\t')
        k=int(sk);j=int(sj)
        lane=groups[k]
        if len(lane)==j:
            coast=DIST[k].coast
            edge={'N':4.4,'E':7.,'S':4.3,'W':4.25}[coast]+3.07
            lane.append(Street(int(axis),float(u),edge,float(gap),float(half),
                               2.23 if coast=='E' else 1.73,float(reach),[]))
        row=lane[j]
        assert row.u==float(u) and row.axis==int(axis) and row.reach==float(reach)
        row.addresses.append(Landing(float(m),int(face),float(w),float(d),kind))
    return groups

