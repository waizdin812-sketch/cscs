"""Real off-road bays, the path to the porch and the two steering locks.

The space in front of a compound is left clear for pedestrians. At a wide
forecourt only the outside strips are used. The driver always gets out on
the path side. One parking place is assigned to just one vehicle.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from pathlib import Path
import math,sys
import numpy as np
from motorgraph import (motorways,joined,bezier,chain,heading,sample,eased,unit,
                         cross,axis,clean,check)
from scree import packed
from verges import landing_section,parcel_frame,settle
from caravan import lots
from postmarks import HOME,assign
from yardwalks import doorway
from stops import walk_in

@dataclass
class Manoeuvre:
    station:float
    branch:np.ndarray
    tail:np.ndarray
    def turn(self,reverse):
        # branch goes from the lane to the stall. The tail is the
        # overshoot from the level road to the gear change, when needed.
        if reverse:return self.tail,self.branch
        return self.branch,

class Slot:
    def __init__(self,court,r,sign,detailed,rows,door,pair):
        self.court=court
        self.r=r
        self.sign=sign
        self.pair=pair
        self.door=door
        self.number=court.rank*2+int(sign>0)
        self.key='p'+str(self.number)
        self.l=court.lot
        self.rows=rows
        self.rear=sign>0
        self.wide=detailed
        self.u=sign*(2.58 if detailed else 1.248)
        self.v=self.l.start-3.576
        self.park=self.surface(np.array([[self.u,self.v]]))[0]
        self.facing=np.degrees(self.l.yaw)-sign*90.
        self.walk=self.steps()
        self.moving={}
        self.lanes=pair
        for travel,road in pair.items():
            self.moving[travel,True]=self.approach(road,travel,self.rear)
            self.moving[travel,False]=self.approach(road,travel,not self.rear)

    def surface(self,xy):
        x,y=xy.T
        t=self.l
        # The ramp has an intermediate grade break. The gutter may also
        # lean with the horizontal alignment. Use the same three sections.
        heights=[];stations=[]
        for row in self.rows:
            heights.append(np.interp(x,row[:,0],row[:,2])+t.doorbase)
            stations.append(np.interp(x,row[:,0],row[:,1])+t.start)
        i=(y>=stations[1]).astype(int)
        j=np.arange(len(x))
        low=np.asarray(stations)[i,j]
        up=np.asarray(stations)[i+1,j]
        o=np.clip((y-low)/(up-low),0.,1.)
        z=np.asarray(heights)[i,j]*(1.-o)+np.asarray(heights)[i+1,j]*o
        crown=self.r.at(t.chain+t.side*x)[:,2]+.019
        mix=eased((y-self.r.half+.59)/np.maximum(.9,stations[0]-self.r.half+.59))
        z=mix*z+(1.-mix)*crown
        return np.column_stack((xy@t.axes+[t.x,t.y],z+.009))

    def steps(self):
        # Park facing into the left-hand strip and out of the right-hand
        # strip. The footway reaches the centre walk in front of both bays.
        t=self.l
        start=self.u-self.sign*1.683
        xy=np.array([[start,self.v],[.0,self.v+.637],[.0,t.start+.06]])
        path=list(self.surface(xy))
        if not self.door.side:path.append([*t.xy(.0,t.start+self.court.lane),t.doorbase])
        for x,y,z in reversed(doorway(self.court,self.door)):
            path.append([*t.xy(x,t.start+y),t.doorbase+z])
        self.sill=np.asarray(path[-2])
        level=path[-1][2]
        for u,v in walk_in(self.door):
            x,y=self.door.at(u,v)
            path.append([*t.xy(x,t.start+y),level])
        return clean(path)

    def approach(self,lane,travel,backing):
        # At a reversing bay the car first passes the entrance. For a
        # forward bay reverse this manoeuvre on the way out. In either
        # case the chassis has the same orientation on both sides of the
        # gear change. On the far lane use a broader turning arc.
        t=self.l
        inbound=self.rear==backing
        direction=travel*t.side
        sign=direction*(-1 if backing else 1)*(1 if inbound else -1)
        turn=5.97 if direction>0 else 7.16
        start=self.u*(.465 if self.wide else .446)
        # The net shop and its neighbour share a deep sloping forecourt
        # at the west end of ward 41. Use both sides of the paved throat.
        # Move each turn as a whole, preserving the steering radius when
        # a reversing arrival passes the other car on its way out.
        if self.wide and t.link=='oyster' and 94.<t.x<107.:
            shift=self.sign*.56
            start+=shift
            turn-=sign*shift
        distance=lane.where(t.chain)
        where=distance-direction*sign*turn
        origin=lane.at(where)
        y0=((origin[:2]-[t.x,t.y])@t.axes.T)[1]
        a=(origin[:2]-[t.x,t.y])@t.axes.T
        q=(lane.at(where+1.16)-lane.at(where-1.16))[:2]@t.axes.T
        tangent=unit(q)*sign*direction
        y=np.clip(y0+(6.2 if direction>0 else 8.56),self.r.half+1.5,self.v-4.136)
        b=np.array([start,y])
        reach=(b[0]-a[0])*sign
        phi=bezier(a,b,tangent,np.array([.0,1.]),.546*reach,(y-y0)*.603,19)
        s=np.linspace(0.,1.,15)
        mi=np.c_[start+(self.u-start)*eased(s*1.141),y+(self.v-y)*s]
        xyz=self.surface(np.vstack((phi,mi[1:])))
        xyz[0]=origin
        xyz[-1]=self.park
        tail=lane.slice(distance-18.33,where) if inbound else lane.slice(where,distance+18.33)
        return Manoeuvre(distance+(-18.33 if inbound else 18.33),xyz,tail)

def spaces(world,selection,entrances,streets,dem=None):
    if dem is None:
        dem=np.frombuffer(packed(world/'Terrain.rdg'),'<i2').reshape(3073,3073,4)[:,:,0]*.02
    by_name=defaultdict(list)
    for r in streets.values():
        by_name[r.source].append(r)
    for court in assign(lots(selection)):
        t=court.lot
        pair={l.direction:l for l in by_name[t.link]
              if min(l.stations)+23.1<t.chain<max(l.stations)-23.1}
        if len(pair)!=2 or min(t.start-t.edge,t.start-6.)<8.136:continue
        if set(pair)!={-1,1}:continue
        r=entrances[t.link]
        rows=landing_section(t,r)
        settle(parcel_frame(None,t),t,dem,rows)
        wide=t.lane>3.
        homes=[h for h in court.doors if h.job in HOME]
        trade=[h for h in court.doors if h.sign]
        possible=[h for h in court.doors if h not in homes and h not in trade]
        # Put one home and one commercial visit in a mixed forecourt.
        # Other frontages use the next separate doorway.
        order=homes[:1]+trade[:1]+possible+homes[1:]+trade[1:]
        for k,door in enumerate(order[:1+int(wide)]):
            sign=(-1 if k==0 else 1) if len(order)>1 else (-1 if court.seed%3 else 1)
            yield Slot(court,r,sign,wide,rows,door,pair)

def survey(world,selection,out):
    entrances,lanes=motorways(world)
    count=Counter()
    with (out/'bays.views').open('w') as f,(out/'bays.tsv').open('w') as g,(out/'arrivals.views').open('w') as walk:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=f)
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=walk)
        for s in spaces(world,selection,entrances,lanes):
            print(s.key,s.l.slug,s.l.ward,s.door.key,s.door.job,s.sign,int(s.door.job in HOME),
                  *s.park.round(3),s.facing,round(chain(s.walk)[-1],1),file=g,sep='\t')
            count[s.door.job in HOME,bool(s.door.sign)]+=1
            for (direction,enter),motion in s.moving.items():
                label=s.key+('+' if direction>0 else '-')+('a' if enter else 'b')
                check(f,label,motion.branch,.631)
            v=chain(s.walk)
            for j,p in enumerate(sample(s.walk,v,np.linspace(0.,v[-1],1+math.ceil(v[-1]/.418)))):
                print(s.key+'.'+str(j),*p.round(5),file=walk,sep='\t')
    print('assignable',count)

if __name__=='__main__':survey(*map(Path,sys.argv[1:]))

