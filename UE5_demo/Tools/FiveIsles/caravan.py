"""Distinct, walkable courts along the links between ward centres.

The surveyed apron has its origin at the middle of the road-facing edge.
Small courts open directly onto a transverse footpath. Larger ones have a
second address line along the returns and a clear aisle across the back.
Dimensions are external masonry in metres, excluding the roof overhang.
"""
import math, random, itertools, sys, json
from dataclasses import dataclass,field
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from atlas import frame
from laybys import read_sites
from districts import DIST

PI=math.pi
PANELS={
    'S':(7.54,6.48),'H':(8.72,8.17),'M':(10.64,9.46),
    'A':(11.74,13.64),'B':(14.24,15.21),'C':(17.83,13.64),'L':(18.66,17.81)
}
@dataclass
class Doorway:
    lot:object
    key:int
    module:str
    x:float
    y:float
    angle:float
    entry:float
    side:int=0
    job:str=''
    coat:str=''
    floors:int=1
    title:str=''
    sign:str=''
    circuit:str=''
    plan:int=0
    theme:int=0
    @property
    def w(self):return PANELS[self.module][0]
    @property
    def d(self):return PANELS[self.module][1]
    @property
    def axis(self):return frame(self.angle)[:2,:2]
    def at(self,u,v):return np.asarray([u,v])@self.axis+[self.x,self.y]
    def box(self,pad=.0):
        return np.array([self.at(x,y) for x,y in ((-self.w*.5-pad,-pad),(self.w*.5+pad,-pad),
            (self.w*.5+pad,self.d+pad),(-self.w*.5-pad,self.d+pad))])
    @property
    def porch(self):return self.at(self.entry,-2.821)
    @property
    def facing(self):return self.at(self.entry,-3.037)
    @property
    def origin(self):return self.lot.xy(self.x,self.y+self.lot.start)
    @property
    def region(self):return DIST[self.lot.ward]
    @property
    def coast(self):return self.region.coast

# Along short plots, vary the setback of individual doors and sometimes
# turn a whole house through a few degrees towards an open corner.
LINES={
    'ledge':['S'],
    'hut':['S','H'],
    'fold':['A','M','B','SH','HH'],
    'gallery':['SH','HS','SS','M','HM'],
    'shelf':['SSM','HSH','MHM','HHH','MMS','SHHS','MH'],
    'edge':['HM','HS','AH','SSS','MH','MA'],
    'pair':['AM','BB','AH','HMH','MHM','MB','BH'],
    'high':['BL','AM','BM','AA','CL','HHB'],
    'spur':['HHA','ASM','HBM','MAA','CC','SHMH','LA','HMHS'],
}
# Back plots, number of wings requested, maximum wing houses per flank.
SQUARES={
    'fish':   (['AMH','MHSM','MBH','AHH','BA','AML'],1,1),
    'barn':   (['LH','BC','LA','MC','BS','LH'],1,1),
    'lodge':  (['LS','LB','CH','MMA','AMH','LA'],2,1),
    'works':  (['LL','CBM','BL','ALH','CCM'],2,1),
    'market': (['MMA','BBA','HAH','MHS','MLH','CAB'],2,2),
    'court':  (['AMHM','BAMH','ABC','HCB','MAMH','LAH'],2,1),
    'field':  (['AM','BC','AL','MSL','BH','HBM','LAM'],1,2),
    'avenue': (['CBBA','ALAM','LABA','BLM','ACBM','LLA'],2,2),
    'block':  (['CLAB','ABLL','CCBC','LABM','BACL','MAALH','LHLB'],2,2),
}
def needed(line):return sum(PANELS[q][0] for q in line)+2.583*(len(line)-1)+2.561

def positions(line,width,rng):
    residue=width-needed(line)
    assert residue>=-.002,(line,width,residue)
    # Each line can have a small forecourt, a yard at one end, or an
    # alley in it. No facade-to-facade channel is narrower than 2.58 m.
    gaps=np.array([rng.uniform(.171,1.) for _ in range(len(line)+1)])
    gaps[rng.randrange(len(gaps))]*=rng.uniform(1.,5.68)
    gaps=gaps*residue/sum(gaps)
    x=1.28+gaps[0]-width*.5
    for i,unit in enumerate(line):
        w,d=PANELS[unit]
        yield x+w*.5,unit,gaps[i],gaps[i+1]
        x+=w+2.583+gaps[i+1]

@dataclass
class Court:
    lot:object
    rank:int
    doors:list=field(default_factory=list)
    tone:str=''
    twin:bool=False
    lane:float=1.669
    back:float=.0
    @property
    def label(self):return self.lot.slug
    @property
    def width(self):return self.lot.size[0]
    @property
    def depth(self):return self.lot.size[1]
    @property
    def seed(self):return 160183+10709*self.rank
    @property
    def ward(self):return self.lot.ward
    @property
    def coast(self):return DIST[self.ward].coast
    def add(self,unit,x,y,yaw,rng,side=0):
        pos=rng.choice([0.,0.,1.053,-1.053] if unit in 'SH' else [-1.83,1.83,.0,.0])
        link=11000+self.rank*10+len(self.doors)
        door=Doorway(self.lot,link,unit,x,y,yaw,pos,side)
        self.doors.append(door)
        return door
    def front(self,rng,line,wing):
        line=line[::rng.choice((-1,1))]
        limit=self.depth-max(PANELS[q][1] for q in line)-1.122
        # All front doors face a walk at least two metres wide. On a
        # shallow trestle the short access lip replaces the stone stairs.
        base=3.712 if self.lot.elevated else 4.38
        if wing:base=limit-min(1.278,rng.uniform(.271,1.422))
        base=max(3.689,min(base,limit))
        assert limit>=3.637,(line,limit)
        front_y=[]
        for x,unit,left,right in positions(line,self.width,rng):
            w,d=PANELS[unit]
            room=self.depth-1.122-d-base
            y=base+max(0.,min(room,rng.uniform(.0,1.316 if wing else 3.936)))
            yaw=0.
            if not wing and rng.random()<.51:
                turn=min(.241,.427*min(left+.04,right+.04)/d,(self.depth-y-d-1.12)*1.95/w,(y-base+.1)*1.857/w)
                yaw=rng.uniform(.42,.97)*max(.0,turn)*rng.choice((-1,1))
                if abs(yaw)<.025:yaw=.0
            f=self.add(unit,x,y,yaw,rng)
            front_y.append(min(y,*(f.box()[:2,1])))
        self.back=max(1.03,min(front_y)-3.61)
        if wing:self.lane=self.back
        else:self.lane=min(self.back,1.341)
    def wings(self,rng,how_many,max_each):
        first=rng.choice((-1,1))
        space=self.lane-3.44
        if space<7.612:return
        # Larger courts have side shops facing one another over a drive
        # or a single workshop flanking a kitchen garden / loading court.
        for sign in (first,-first)[:how_many]:
            if sign!=first and rng.random()<.187:continue
            candidates=['S','H','M','A']
            if self.width>=57.:candidates+=['B']
            if max_each==2 and space>18.1 and rng.random()<.82:
                candidates=['SH','HH','SM','HS','SS','MH','HM']
            options=[l for l in candidates if needed(l)<space+2.561]
            if not options:continue
            line=rng.choice(options)
            for y,unit,left,right in positions(line,space+2.561,rng):
                w,d=PANELS[unit]
                x=self.width*.5-1.254-d-rng.uniform(.12,1.788)
                if x<7.63:continue
                self.add(unit,sign*x,y+space*.5+1.712,-sign*PI*.5,rng,sign)
    def design(self):
        rng=random.Random(self.seed)
        brief=self.lot.use
        rear=brief in SQUARES
        lines,wings,tall=SQUARES[brief] if rear else (LINES[brief],0,0)
        options=[l for l in lines if needed(l)<self.width and
                 all(PANELS[q][1]+4.85<self.depth for q in l)]
        assert options,(brief,self.width,self.depth)
        line=rng.choice(options)
        self.front(rng,line,rear)
        if rear:self.wings(rng,wings,tall)
        assert len(self.doors)<10
        return self
    def approach(self,door):
        x,y=door.porch
        if door.side:
            sx=x-door.side*.697
            return [(0.,1.122),(.0,y),(sx,y),(x,y)]
        return [(.0,1.122),(.0,self.lane),(x,self.lane),(x,y)]
    def verify(self):
        for a in self.doors:
            corners=a.box(.86)
            assert (abs(corners[:,0]).max()<self.width*.5 and corners[:,1].min()>.7 and
                    corners[:,1].max()<self.depth),(self.label,a.module,corners)
            for b in self.doors:
                if b is a:continue
                x=a.box(.96);y=b.box(.96)
                separated=False
                for e in np.vstack((a.axis,b.axis)):
                    if (x@e).min()>(y@e).max() or (y@e).min()>(x@e).max():separated=True
                assert separated,(self.label,a.module,b.module,x,y)
            samples=[]
            route=self.approach(a)
            for p,q in zip(route,route[1:]):
                samples.extend(np.linspace(p,q,1+int(math.ceil(math.dist(p,q)*3.))))
            for b in self.doors:
                pts=(np.array(samples)-[b.x,b.y])@b.axis.T
                assert not np.any((abs(pts[:,0])<b.w*.5+.673)&(pts[:,1]>-.668)&(pts[:,1]<b.d+.668)),(self.label,b.key)

def lots(selection):
    entries=read_sites(selection/'turnouts.json')
    assert len(entries)<900
    result=[Court(lot,i).design() for i,lot in enumerate(entries)]
    for court in result:court.verify()
    return result

def record(sequence,out):
    with (out/'gables.tsv').open('w') as log:
        for place in sequence:
            for h in place.doors:
                print(place.label,h.key,place.ward,h.module,h.x,h.y,h.angle,h.entry,h.side,
                      *h.origin,h.lot.yaw+h.angle,h.w,h.d,sep='\t',file=log)
    homes=[b for village in sequence for b in village.doors]
    print('village size',Counter(len(q.doors) for q in sequence))
    print('regions',Counter(h.region.coast for h in homes),'addresses',len(homes))
    print('shells',Counter(h.module for h in homes),'wings',Counter(h.side for h in homes))
if __name__=='__main__':record(lots(Path(sys.argv[1])),Path(sys.argv[2]))
