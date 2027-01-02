"""Inset kerb bays on the streets leading into the district squares.

Town drivers use the same side of the *same* signed lane on arrival and
departure. An apron is not a shortcut across the road, nor a place where
traffic may change direction. The extra walking distance is on the clock.
"""
from pathlib import Path
from types import SimpleNamespace
from dataclasses import dataclass
import csv
import math
import numpy as np
from districts import DIST
from motorgraph import BLOCK,chain,cross,heading,bezier,unit,check
from pullouts import Manoeuvre

# All dimensions refer to the road edge, not the back of the pavement.
INSET=.112
LIP=1.266
RAMP=1.827
FLAT=5.73
TAPER=9.22

@dataclass(frozen=True)
class Pocket:
    number:int
    ward:int
    road:str
    station:float
    def basis(self,lane):
        assert self.road==lane.key and self.ward==(lane.a if self.station>0 else lane.b)
        v=np.rint((lane.first if self.station>0 else lane.last)[:2])
        assert v@v==1.
        return v,cross(v)
    def here(self,lane):
        first,across=self.basis(lane)
        centre=np.array(DIST[self.ward].point,float)
        centre[:2]+=first*self.station+across*(BLOCK[DIST[self.ward].coast]+INSET)
        centre[2]+=.021+.006*abs(first[1])+.012
        return centre

class TownSlot:
    parallel=True
    def __init__(self,pocket,lane,code,job,hours,walk):
        self.key='q'+str(pocket.number)
        self.number=pocket.number
        self.l=SimpleNamespace(ward=pocket.ward)
        self.door=SimpleNamespace(key=code,job=job)
        self.hours=hours
        self.court=SimpleNamespace(rank=10000+self.number)
        self.park=pocket.here(lane)
        first,_=pocket.basis(lane)
        self.facing=float(heading(first))
        self.walk=walk
        self.sill=walk[-2]
        self.lanes={lane.direction:lane}
        self.moving={}
        target=(pocket.station-10.2 if pocket.station>0 else lane.length+pocket.station+10.2)
        reach=19.46 if DIST[pocket.ward].coast=='E' else 14.76
        for enter in (False,True):
            way=1 if enter else -1
            position=target-way*reach
            assert 2.1<position<lane.length-2.1,(self.key,lane.key,position)
            start=lane.at(position)
            tangent=unit(lane.at(position+1.3)-lane.at(position-1.3))
            assert tangent[:2]@first>.969,(self.key,lane.key,tangent,first)
            # Use a longer initial taper and align the wheels before
            # reaching the bay. Depart along the opposite half of the inset.
            arc=bezier(start,self.park,tangent*way,np.r_[first*way,.0],
                       reach*.368,reach*.46,32)
            if enter:
                branch,tail=arc[18:],arc[:19]
            else:
                branch,tail=arc[18:],arc[18::-1]
            self.moving[lane.direction,enter]=Manoeuvre(position,branch,tail)

def read(path,lanes):
    seen=set()
    with path.open() as f:
        for row in csv.reader(f,delimiter='\t'):
            number,ward,key,s,code,job,start,end,*coords=row
            if key not in lanes:
                from feeders import former
                key=former(lanes,key,int(ward),float(s)<0.).key
            pocket=Pocket(int(number),int(ward),key,float(s))
            assert 1600<=pocket.number<3200 and pocket.number not in seen
            seen.add(pocket.number)
            path=np.asarray(coords,float).reshape(-1,3)
            yield pocket,TownSlot(pocket,lanes[key],int(code),job,(int(start),int(end)),path)

def bays(lanes,path=None):
    if path is None:path=Path(__file__).with_name('MarketAccess.tsv')
    return [q for _,q in read(path,lanes)]

def checks(lanes,path,out):
    from motorgraph import sample
    with (out/'wheels.views').open('w') as car,(out/'foot.views').open('w') as feet:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=car)
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=feet)
        for pocket,s in read(path,lanes):
            for (d,enter),move in s.moving.items():
                curve=(np.vstack((move.tail,move.branch[1:])) if enter
                       else np.vstack((move.branch[:0:-1],move.tail)))
                check(car,s.key+('i' if enter else 'o'),curve,.46)
            v=chain(s.walk)
            for j,p in enumerate(sample(s.walk,v,np.linspace(0.,v[-1],1+math.ceil(v[-1]/.329)))):
                print(s.key+'.'+str(j),*p.round(5),file=feet,sep='\t')

